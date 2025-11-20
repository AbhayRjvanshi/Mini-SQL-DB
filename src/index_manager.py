"""
Index Manager - Manages indexing for faster lookups
"""

import json
import os
from typing import List, Dict, Any, Optional, Tuple
from collections import defaultdict

class IndexManager:
    """Manages indexes on table columns"""
    
    def __init__(self, data_dir: str = "data"):
        self.data_dir = data_dir
        self.indexes_dir = os.path.join(data_dir, "indexes")
        if not os.path.exists(self.indexes_dir):
            os.makedirs(self.indexes_dir)
        
        self.indexes: Dict[str, Dict[str, Any]] = {}  # {table_col: {value: [row_ids]}}
        self._load_indexes()
    
    def _load_indexes(self):
        """Load indexes from disk"""
        # For now, we'll keep indexes in memory
        pass
    
    def _save_indexes(self):
        """Save indexes to disk"""
        # Save indexes to JSON files for persistence
        pass
    
    def create_index(self, table_name: str, column_name: str) -> bool:
        """Create an index on a column"""
        index_key = f"{table_name}_{column_name}"
        
        if index_key in self.indexes:
            return False  # Index already exists
        
        self.indexes[index_key] = {
            "table": table_name,
            "column": column_name,
            "type": "sorted_list",
            "values": {}  # {value: [row_ids]}
        }
        
        return True
    
    def index_exists(self, table_name: str, column_name: str) -> bool:
        """Check if index exists"""
        index_key = f"{table_name}_{column_name}"
        return index_key in self.indexes
    
    def add_to_index(self, table_name: str, column_name: str, value: Any, row_id: int) -> bool:
        """Add an entry to an index"""
        index_key = f"{table_name}_{column_name}"
        
        if index_key not in self.indexes:
            return False
        
        if value not in self.indexes[index_key]["values"]:
            self.indexes[index_key]["values"][value] = []
        
        self.indexes[index_key]["values"][value].append(row_id)
        return True
    
    def search_index(self, table_name: str, column_name: str, value: Any) -> List[int]:
        """Search using index"""
        index_key = f"{table_name}_{column_name}"
        
        if index_key not in self.indexes:
            return []
        
        return self.indexes[index_key]["values"].get(value, [])
    
    def range_search(self, table_name: str, column_name: str, 
                    operator: str, value: Any) -> List[int]:
        """Range search using index"""
        index_key = f"{table_name}_{column_name}"
        
        if index_key not in self.indexes:
            return []
        
        values_dict = self.indexes[index_key]["values"]
        result = []
        
        # Sort keys for range operations
        sorted_keys = sorted(values_dict.keys())
        
        for key in sorted_keys:
            if operator == "=" and key == value:
                result.extend(values_dict[key])
            elif operator == "!=" and key != value:
                result.extend(values_dict[key])
            elif operator == "<" and key < value:
                result.extend(values_dict[key])
            elif operator == ">" and key > value:
                result.extend(values_dict[key])
            elif operator == "<=" and key <= value:
                result.extend(values_dict[key])
            elif operator == ">=" and key >= value:
                result.extend(values_dict[key])
        
        return result
    
    def drop_index(self, table_name: str, column_name: str) -> bool:
        """Drop an index"""
        index_key = f"{table_name}_{column_name}"
        
        if index_key in self.indexes:
            del self.indexes[index_key]
            return True
        
        return False
    
    def list_indexes(self, table_name: str) -> List[str]:
        """List all indexes on a table"""
        return [
            f"{index['column']}"
            for key, index in self.indexes.items()
            if index["table"] == table_name
        ]
