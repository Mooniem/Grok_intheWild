"""Migration utilities for converting monolithic files to batch format."""

import os
import json
from typing import Dict
from .batch_storage import BatchStorage


class StorageMigrator:
    """Handles migration from monolithic output files to batch format."""
    
    @staticmethod
    def migrate_to_batches(
        output_file: str, 
        storage: BatchStorage
    ) -> bool:
        """
        Migrate monolithic output_file to batch format.
        Returns True if migration created a batch, False otherwise.
        """
        if os.path.exists(storage.manifest_path):
            return False
        
        if not os.path.exists(output_file):
            return False
        
        try:
            with open(output_file, "r", encoding="utf-8") as f:
                old_results = json.load(f)
        except Exception:
            print("Warning: could not parse existing output_file; skipping migration.")
            return False
        
        # Normalize and filter valid entries
        normalized = {}
        for k, v in old_results.items():
            key = str(k)
            if v and (v.get("status") == "success" or v.get("model_output")):
                rec = v.copy()
                if "status" not in rec:
                    rec["status"] = "success" if rec.get("model_output") else "failed"
                normalized[key] = rec
        
        if not normalized:
            print("No fully successful items to migrate.")
            return False
        
        # Save as batch_0000
        storage.save_batch(normalized, 0)
        
        # Backup original file
        backup = output_file + ".pre_batch_migration.backup"
        try:
            if not os.path.exists(backup):
                os.replace(output_file, backup)
                print(f"Migrated to batch_0000.json, original moved to {backup}")
        except Exception:
            print("Could not move original to backup; left in place.")
        
        return True