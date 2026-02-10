import os
import asyncio
import json
from dotenv import load_dotenv
from LLM_classification.config.config_loader import ConfigLoader
from LLM_classification.storage.batch_storage import BatchStorage
from LLM_classification.storage.migration import StorageMigrator
from LLM_classification.api.gemini_client import GeminiClient
from LLM_classification.api.openai_client import OpenAIClient
from LLM_classification.processing.conversation_parser import ConversationParser
from LLM_classification.processing.batch_processor import BatchProcessor


async def main():
    """Main execution function."""
    load_dotenv()
    
    # Load configuration
    config_path = "./prompts/prompt_grok_roles.yaml"
    config = ConfigLoader.load(config_path)
    print(f"Configuration: {config['parameters']}")
    
    # Setup directories
    SAVE_DIR = './data/roles_classification'
    os.makedirs(SAVE_DIR, exist_ok=True)
    
    PARSE_FILE = "./data/taxonomy_classification/parsed_triplet_for_model/english_chained_conversation_with_full_2026-01-01_parsed_username_preserved_full_convo_without_ROOT.json"
    OUTPUT_FILE = f'{SAVE_DIR}/classification_{config["parameters"]["model"]}_{config["parameters"]["prompt_selection"]}_username_preserved_without_root.json'
    
    # Setup storage
    batches_dir = os.path.join(os.path.dirname(OUTPUT_FILE) or ".", "batches")
    storage = BatchStorage(batches_dir)
    
    # Migrate old monolithic file if needed
    StorageMigrator.migrate_to_batches(OUTPUT_FILE, storage)
    
    # Initialize API client
    GEMINI_API_KEY = os.environ.get('GEMINI_API_KEY')
    model_client = GeminiClient(GEMINI_API_KEY, config)
    
    # Load conversations
    print(f"Loading conversations from {PARSE_FILE}...")
    with open(PARSE_FILE, "r", encoding="utf-8") as f:
        conversations = json.load(f)
    
    # Initialize processor
    processor = BatchProcessor(
        storage=storage,
        model_client=model_client,
        batch_size=10,
        max_concurrent=10,
        print_frequency=20
    )
    
    # Process all conversations
    final_results = await processor.process_all(
        conversations=conversations,
        retry_failed_first=True
    )
    
    # Save monolithic output file
    print(f"\nSaving final results to {OUTPUT_FILE}...")
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(final_results, f, indent=2, ensure_ascii=False)
    
    # Print summary
    successful = sum(1 for v in final_results.values() if v.get("status") == "success")
    failed = len(final_results) - successful
    
    print(f"\n{'='*60}")
    print(f"Processing Complete!")
    print(f"  ✓ Successful: {successful}/{len(conversations)}")
    print(f"  ✗ Failed: {failed}/{len(conversations)}")
    print(f"{'='*60}")


if __name__ == "__main__":
    asyncio.run(main())