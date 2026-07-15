import json
import os
import logging
from threading import Lock
from typing import Dict, Any, Union

# Set up logger
logger = logging.getLogger("smart_campus_db")
logging.basicConfig(level=logging.INFO)

# Global lock for file writes to prevent race conditions
_db_lock = Lock()

def load_json(file_path: str) -> Dict[str, Any]:
    """
    Safely load a JSON file. If the file does not exist, or is invalid, 
    returns an empty dict or pre-defined empty structure.
    """
    if not os.path.exists(file_path):
        logger.warning(f"File {file_path} not found. Returning empty structure.")
        return {}
    
    with _db_lock:
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                content = f.read().strip()
                if not content:
                    return {}
                return json.loads(content)
        except json.JSONDecodeError as e:
            logger.error(f"Error decoding JSON from {file_path}: {e}. Returning empty structure.")
            return {}
        except Exception as e:
            logger.error(f"Unexpected error reading {file_path}: {e}")
            return {}

def save_json(file_path: str, data: Dict[str, Any]) -> bool:
    """
    Safely save data to a JSON file with pretty-printing.
    """
    os.makedirs(os.path.dirname(file_path), exist_ok=True)
    with _db_lock:
        try:
            with open(file_path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            return True
        except Exception as e:
            logger.error(f"Failed to save JSON to {file_path}: {e}")
            return False
