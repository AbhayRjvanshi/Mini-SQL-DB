"""
Storage Manager - Handles file-based storage of tables and records
"""

import json
import os
from dataclasses import dataclass, asdict
from typing import List, Dict, Any, Optional
from parser import ColumnDefinition, DataType
from datetime import datetime

@dataclass
class TableSchema:
    """Schema of a table"""
    table_name: str
    columns: List[Dict[str, Any]]  # [{'name': 'id', 'type': 'INT', 'is_primary_key': True}, ...]
    created_at: str
    row_count: int = 0

@dataclass
class Row:
    """A row in a table"""
    row_id: int
    values: Dict[str, Any]

class StorageManager:
    """Manages file-based storage"""
    
    def __init__(self, data_dir: str = "data"):
        self.data_dir = data_dir
        if not os.path.exists(data_dir):
            os.makedirs(data_dir)
        
        self.metadata_file = os.path.join(data_dir, "metadata.json")
        self._load_metadata()
    
    def _load_metadata(self):
        """Load metadata from file"""
        if os.path.exists(self.metadata_file):
            with open(self.metadata_file, 'r') as f:
                self.metadata = json.load(f)
        else:
            self.metadata = {"tables": {}}
    
    def _save_metadata(self):
        """Save metadata to file"""
        with open(self.metadata_file, 'w') as f:
            json.dump(self.metadata, f, indent=2)
    
    def create_table(self, table_name: str, columns: List[ColumnDefinition]) -> bool:
        """Create a new table"""
        if table_name in self.metadata["tables"]:
            raise ValueError(f"Table {table_name} already exists")
        
        # Validate at least one column
        if not columns:
            raise ValueError("Table must have at least one column")
        
        # Convert columns to dictionary
        col_dicts = [
            {
                "name": col.name,
                "type": col.type.value,
                "is_primary_key": col.is_primary_key
            }
            for col in columns
        ]
        
        # Store table metadata
        schema = TableSchema(
            table_name=table_name,
            columns=col_dicts,
            created_at=datetime.now().isoformat(),
            row_count=0
        )
        
        self.metadata["tables"][table_name] = {
            "schema": asdict(schema),
            "rows": []
        }
        
        self._save_metadata()
        return True
    
    def table_exists(self, table_name: str) -> bool:
        """Check if table exists"""
        return table_name in self.metadata["tables"]
    
    def get_schema(self, table_name: str) -> Optional[TableSchema]:
        """Get schema of a table"""
        if not self.table_exists(table_name):
            return None
        
        schema_dict = self.metadata["tables"][table_name]["schema"]
        return TableSchema(**schema_dict)
    
    def get_columns(self, table_name: str) -> List[Dict[str, Any]]:
        """Get columns of a table"""
        schema = self.get_schema(table_name)
        if schema:
            return schema.columns
        return []
    
    def insert_row(self, table_name: str, values: Dict[str, Any]) -> bool:
        """Insert a row into a table"""
        if not self.table_exists(table_name):
            raise ValueError(f"Table {table_name} does not exist")
        
        schema = self.get_schema(table_name)
        
        # Validate column count
        if len(values) != len(schema.columns):
            raise ValueError(f"Expected {len(schema.columns)} values, got {len(values)}")
        
        # Get current row count to generate row_id
        current_rows = self.metadata["tables"][table_name]["rows"]
        row_id = len(current_rows)
        
        # Create row with row_id
        row_data = {"__row_id__": row_id}
        row_data.update(values)
        
        # Add to metadata
        current_rows.append(row_data)
        
        # Update row count in schema
        self.metadata["tables"][table_name]["schema"]["row_count"] += 1
        
        self._save_metadata()
        return True
    
    def get_all_rows(self, table_name: str) -> List[Dict[str, Any]]:
        """Get all rows from a table"""
        if not self.table_exists(table_name):
            raise ValueError(f"Table {table_name} does not exist")
        
        return self.metadata["tables"][table_name]["rows"]
    
    def filter_rows(self, table_name: str, column: str, operator: str, value: Any) -> List[Dict[str, Any]]:
        """Filter rows based on a condition"""
        rows = self.get_all_rows(table_name)
        filtered = []
        
        for row in rows:
            if column not in row:
                continue
            
            row_value = row[column]
            
            # Perform comparison
            if operator == "=":
                if row_value == value:
                    filtered.append(row)
            elif operator == "!=":
                if row_value != value:
                    filtered.append(row)
            elif operator == "<":
                if row_value < value:
                    filtered.append(row)
            elif operator == ">":
                if row_value > value:
                    filtered.append(row)
            elif operator == "<=":
                if row_value <= value:
                    filtered.append(row)
            elif operator == ">=":
                if row_value >= value:
                    filtered.append(row)
        
        return filtered
    
    def validate_value_type(self, value: Any, expected_type: str) -> bool:
        """Validate if value matches expected type"""
        if expected_type == "INT":
            return isinstance(value, int)
        elif expected_type == "TEXT":
            return isinstance(value, str)
        elif expected_type == "BOOL":
            return isinstance(value, bool)
        elif expected_type == "FLOAT":
            return isinstance(value, (int, float))
        return False
    
    def validate_primary_key(self, table_name: str, values: Dict[str, Any]) -> bool:
        """Validate primary key uniqueness"""
        schema = self.get_schema(table_name)
        
        # Find primary key column
        pk_column = None
        for col in schema.columns:
            if col.get("is_primary_key"):
                pk_column = col["name"]
                break
        
        if not pk_column or pk_column not in values:
            return True
        
        pk_value = values[pk_column]
        existing_rows = self.get_all_rows(table_name)
        
        for row in existing_rows:
            if row.get(pk_column) == pk_value:
                return False
        
        return True
    
    def list_tables(self) -> List[str]:
        """List all tables"""
        return list(self.metadata["tables"].keys())
    
    def drop_table(self, table_name: str) -> bool:
        """Drop a table"""
        if table_name not in self.metadata["tables"]:
            raise ValueError(f"Table {table_name} does not exist")
        
        del self.metadata["tables"][table_name]
        self._save_metadata()
        return True
