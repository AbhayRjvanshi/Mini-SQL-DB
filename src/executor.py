"""
Query Executor - Executes parsed SQL commands
"""

from typing import List, Dict, Any, Optional
from parser import CreateTableCommand, InsertCommand, SelectCommand, DataType
from storage import StorageManager
from index_manager import IndexManager
import sys

class QueryExecutor:
    """Executes SQL commands"""
    
    def __init__(self, storage: StorageManager, index_manager: IndexManager):
        self.storage = storage
        self.index_manager = index_manager
    
    def execute(self, command) -> Any:
        """Execute a command"""
        if isinstance(command, CreateTableCommand):
            return self._execute_create_table(command)
        elif isinstance(command, InsertCommand):
            return self._execute_insert(command)
        elif isinstance(command, SelectCommand):
            return self._execute_select(command)
        else:
            raise ValueError(f"Unknown command type: {type(command)}")
    
    def _execute_create_table(self, cmd: CreateTableCommand) -> Dict[str, Any]:
        """Execute CREATE TABLE command"""
        try:
            # Validate table name
            if not cmd.table_name or not cmd.table_name.isidentifier():
                raise ValueError(f"Invalid table name: {cmd.table_name}")
            
            # Validate columns
            if not cmd.columns:
                raise ValueError("Table must have at least one column")
            
            # Check for duplicate column names
            col_names = set()
            for col in cmd.columns:
                if col.name in col_names:
                    raise ValueError(f"Duplicate column name: {col.name}")
                col_names.add(col.name)
            
            # Create table
            self.storage.create_table(cmd.table_name, cmd.columns)
            
            return {
                "success": True,
                "message": f"Table '{cmd.table_name}' created successfully"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def _execute_insert(self, cmd: InsertCommand) -> Dict[str, Any]:
        """Execute INSERT command"""
        try:
            # Check if table exists
            if not self.storage.table_exists(cmd.table_name):
                raise ValueError(f"Table '{cmd.table_name}' does not exist")
            
            # Get schema
            schema = self.storage.get_schema(cmd.table_name)
            
            # Validate value count matches column count
            if len(cmd.values) != len(schema.columns):
                raise ValueError(
                    f"Column count mismatch: expected {len(schema.columns)}, "
                    f"got {len(cmd.values)}"
                )
            
            # Map values to columns
            row_data = {}
            for i, col in enumerate(schema.columns):
                value = cmd.values[i]
                
                # Type validation
                if not self.storage.validate_value_type(value.value, col["type"]):
                    raise ValueError(
                        f"Type mismatch for column '{col['name']}': "
                        f"expected {col['type']}, got {type(value.value).__name__}"
                    )
                
                row_data[col["name"]] = value.value
            
            # Primary key validation
            if not self.storage.validate_primary_key(cmd.table_name, row_data):
                raise ValueError("PRIMARY KEY constraint violated")
            
            # Insert row
            self.storage.insert_row(cmd.table_name, row_data)
            
            # Update indexes
            for col in schema.columns:
                if self.index_manager.index_exists(cmd.table_name, col["name"]):
                    row_id = len(self.storage.get_all_rows(cmd.table_name)) - 1
                    self.index_manager.add_to_index(
                        cmd.table_name,
                        col["name"],
                        row_data[col["name"]],
                        row_id
                    )
            
            return {
                "success": True,
                "message": "Row inserted successfully"
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def _execute_select(self, cmd: SelectCommand) -> Dict[str, Any]:
        """Execute SELECT command"""
        try:
            # Check if table exists
            if not self.storage.table_exists(cmd.table_name):
                raise ValueError(f"Table '{cmd.table_name}' does not exist")
            
            # Get schema
            schema = self.storage.get_schema(cmd.table_name)
            
            # Determine which columns to retrieve
            if cmd.columns == ["*"]:
                columns = [col["name"] for col in schema.columns]
            else:
                # Validate requested columns
                valid_cols = {col["name"] for col in schema.columns}
                for col in cmd.columns:
                    if col not in valid_cols:
                        raise ValueError(f"Column '{col}' does not exist in table '{cmd.table_name}'")
                columns = cmd.columns
            
            # Get rows
            if cmd.where_conditions:
                # Check if we can use index
                if self.index_manager.index_exists(cmd.table_name, cmd.where_conditions.column):
                    # Use index
                    row_ids = self.index_manager.range_search(
                        cmd.table_name,
                        cmd.where_conditions.column,
                        cmd.where_conditions.operator,
                        cmd.where_conditions.value.value
                    )
                    
                    all_rows = self.storage.get_all_rows(cmd.table_name)
                    rows = [row for row in all_rows if row.get("__row_id__") in row_ids]
                else:
                    # No index, use filter
                    rows = self.storage.filter_rows(
                        cmd.table_name,
                        cmd.where_conditions.column,
                        cmd.where_conditions.operator,
                        cmd.where_conditions.value.value
                    )
            else:
                rows = self.storage.get_all_rows(cmd.table_name)
            
            # Select only requested columns
            result_rows = []
            for row in rows:
                result_row = {}
                for col in columns:
                    result_row[col] = row.get(col)
                result_rows.append(result_row)
            
            return {
                "success": True,
                "columns": columns,
                "rows": result_rows,
                "row_count": len(result_rows)
            }
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
