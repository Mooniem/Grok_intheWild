"""Batch processing orchestration."""

import asyncio
import json
from typing import Dict, Callable, Optional, Set, List, Tuple
from ..storage.batch_storage import BatchStorage
from ..storage.migration import StorageMigrator


class BatchProcessor:
    """Orchestrates batch processing of conversations."""
    
    def __init__(
        self,
        storage: BatchStorage,
        model_client,
        batch_size: int = 10,
        max_concurrent: int = 4,
        print_frequency: int = 20
    ):
        self.storage = storage
        self.model_client = model_client
        self.batch_size = batch_size
        self.max_concurrent = max_concurrent
        self.print_frequency = print_frequency
    
    async def process_single_conversation(
        self,
        triplet_id: str,
        conversation_data: Dict,
        semaphore: asyncio.Semaphore
    ) -> Tuple[str, Dict, Dict]:
        """Process a single conversation with concurrency control."""
        async with semaphore:
            cleaned_conversation = conversation_data['cleaned_conversation']
            try:
                model_output = await self.model_client.query_async(cleaned_conversation)
                record = {
                    "model_output": model_output,
                    "status": "success" if model_output else "failed",
                    "last_error": None,
                }
            except Exception as e:
                record = {
                    "model_output": None,
                    "status": "failed",
                    "last_error": str(e),
                }
            
            return triplet_id, conversation_data, record
    
    def categorize_conversations(
        self, 
        conversations: Dict, 
        results: Dict
    ) -> Tuple[Set[str], List[str], List[str]]:
        """Categorize conversations into successful, failed, and never processed."""
        successful_ids = set()
        failed_ids = []
        never_processed_ids = []
        
        for tid in conversations.keys():
            if tid in results:
                if results[tid].get("status") == "success":
                    successful_ids.add(tid)
                else:
                    failed_ids.append(tid)
            else:
                never_processed_ids.append(tid)
        
        return successful_ids, failed_ids, never_processed_ids
    
    async def process_all(
        self,
        conversations: Dict,
        retry_failed_first: bool = True
    ) -> Dict:
        """Process all conversations in batches."""
        # Load existing results
        print("Loading existing results...")
        results = self.storage.load_all_results()
        print(f"Loaded {len(results)} existing results")
        
        # Categorize conversations
        successful_ids, failed_ids, never_processed_ids = self.categorize_conversations(
            conversations, results
        )
        
        total_items = len(conversations)
        
        print(f"\n{'='*60}")
        print(f"Status Summary:")
        print(f"  Total conversations: {total_items}")
        print(f"  Successfully processed: {len(successful_ids)}")
        print(f"  Failed (need retry): {len(failed_ids)}")
        print(f"  Never processed: {len(never_processed_ids)}")
        print(f"{'='*60}\n")
        
        # Determine processing order
        if retry_failed_first:
            remaining_ids = failed_ids + never_processed_ids
            print(f"Processing {len(failed_ids)} failed + {len(never_processed_ids)} new\n")
        else:
            remaining_ids = never_processed_ids
            print(f"Processing {len(never_processed_ids)} new entries only\n")
        
        if not remaining_ids:
            print("All conversations already successfully processed!")
            return results
        
        # Get starting batch number
        next_batch_num = self.storage.get_next_batch_number()
        print(f"Starting from batch: {next_batch_num:04d}\n")
        
        # Process in batches
        semaphore = asyncio.Semaphore(self.max_concurrent)
        total_completed = len(successful_ids)
        failed_ids_set = set(failed_ids)
        
        for batch_start in range(0, len(remaining_ids), self.batch_size):
            batch_end = min(batch_start + self.batch_size, len(remaining_ids))
            batch_ids = remaining_ids[batch_start:batch_end]
            
            current_batch_num = next_batch_num + (batch_start // self.batch_size)
            total_batches = (len(remaining_ids) - 1) // self.batch_size + 1
            
            retry_count = sum(1 for tid in batch_ids if tid in failed_ids_set)
            new_count = len(batch_ids) - retry_count
            
            print(f"\n{'='*60}")
            print(f"Batch {current_batch_num:04d} ({batch_start // self.batch_size + 1}/{total_batches})")
            print(f"Items: {len(batch_ids)} (🔄 {retry_count} retries, ✨ {new_count} new)")
            print(f"{'='*60}")
            
            # Create tasks
            tasks = [
                self.process_single_conversation(tid, conversations[tid], semaphore)
                for tid in batch_ids
            ]
            
            batch_results = {}
            completed = 0
            successes = 0
            failures = 0
            
            for task in asyncio.as_completed(tasks):
                try:
                    triplet_id, conversation_data, item_record = await task
                    
                    batch_results[triplet_id] = {
                        "triplet_id": triplet_id,
                        "tweets": conversation_data['original_tweets'],
                        "model_output": item_record.get("model_output"),
                        "status": item_record.get("status"),
                        "last_error": item_record.get("last_error")
                    }
                    
                    completed += 1
                    if item_record.get("status") == "success":
                        successes += 1
                        total_completed += 1
                        status_icon = "✓"
                    else:
                        failures += 1
                        status_icon = "✗"
                    
                    if completed % self.print_frequency == 0 or completed == len(batch_ids):
                        retry_marker = "🔄" if triplet_id in failed_ids_set else "✨"
                        print(f"  {status_icon} {retry_marker} [{completed}/{len(batch_ids)}] (✓{successes} ✗{failures})")
                    
                except Exception as e:
                    print(f"✗ Error: {e}")
                    continue
            
            # Save batch
            if batch_results:
                print(f"\nBatch {current_batch_num:04d}: ✓ {successes} succeeded, ✗ {failures} failed")
                self.storage.save_batch(batch_results, current_batch_num)
                print(f"✓ Batch saved: batch_{current_batch_num:04d}.json")
                print(f"Total progress: {total_completed}/{total_items}")
        
        # Return final results
        return self.storage.load_all_results()