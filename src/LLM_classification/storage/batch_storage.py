"""Batch file storage operations with atomic writes."""

import os
import json
import hashlib
from datetime import datetime
from typing import Dict, Any


class BatchStorage:
    """Handles batch file operations with atomic writes and manifest management."""
    
    def __init__(self, batches_dir: str, manifest_name: str = "manifest.json"):
        self.batches_dir = batches_dir
        self.manifest_path = os.path.join(batches_dir, manifest_name)
        os.makedirs(batches_dir, exist_ok=True)
    
    @staticmethod
    def atomic_write(path: str, data: str):
        """Write string data to a tmp file and atomically replace target."""
        tmp = path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            f.write(data)
            f.flush()
            os.fsync(f.fileno())
        os.replace(tmp, path)
    
    def load_manifest(self) -> Dict:
        """Load the manifest file."""
        if os.path.exists(self.manifest_path):
            try:
                with open(self.manifest_path, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                return {}
        return {}
    
    def update_manifest(self, batch_key: str, info: Dict):
        """Update manifest with new batch information."""
        manifest = self.load_manifest()
        if "batches" not in manifest:
            manifest["batches"] = {}
        manifest["batches"][batch_key] = info
        self.atomic_write(
            self.manifest_path, 
            json.dumps(manifest, ensure_ascii=False, indent=2)
        )
    
    def save_batch(self, batch_results: Dict, batch_num: int):
        """Save a single batch atomically and update manifest."""
        batch_name = f"batch_{batch_num:04d}.json"
        batch_path = os.path.join(self.batches_dir, batch_name)
        self.atomic_write(
            batch_path, 
            json.dumps(batch_results, ensure_ascii=False, indent=2)
        )
        
        # Record metadata
        info = {
            "file": batch_name,
            "count": len(batch_results),
            "timestamp": datetime.utcnow().isoformat(),
            "hash": hashlib.md5(
                json.dumps(batch_results, ensure_ascii=False).encode()
            ).hexdigest(),
        }
        self.update_manifest(f"{batch_num:04d}", info)
    
    def load_all_results(self) -> Dict:
        """Load all results from batch files."""
        results = {}
        manifest = self.load_manifest()
        
        if manifest and manifest.get("batches"):
            for batch_key, info in manifest.get("batches", {}).items():
                batch_file = os.path.join(self.batches_dir, info.get("file", ""))
                if os.path.exists(batch_file):
                    try:
                        with open(batch_file, "r", encoding="utf-8") as bf:
                            data = json.load(bf)
                            for k, v in data.items():
                                results[str(k)] = v
                    except Exception as e:
                        print(f"Warning: could not load {batch_file}: {e}")
        return results
    
    def get_next_batch_number(self) -> int:
        """Calculate next batch number based on existing batches."""
        existing_batch_nums = []
        manifest = self.load_manifest()
        
        if manifest and manifest.get("batches"):
            for batch_key in manifest["batches"].keys():
                try:
                    existing_batch_nums.append(int(batch_key))
                except ValueError:
                    continue
        
        return max(existing_batch_nums) + 1 if existing_batch_nums else 0