"""
Main Database Engine - CLI Interface and orchestration
"""

import sys
import os
from pathlib import Path

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from lexer import Lexer
from parser import Parser
from storage import StorageManager
from index_manager import IndexManager
from executor import QueryExecutor

class DatabaseEngine:
    """Main database engine"""
    
    def __init__(self, data_dir: str = "data"):
        self.data_dir = data_dir
        self.storage = StorageManager(data_dir)
        self.index_manager = IndexManager(data_dir)
        self.executor = QueryExecutor(self.storage, self.index_manager)
    
    def execute_query(self, sql: str):
        """Execute a SQL query"""
        try:
            # Tokenize
            lexer = Lexer(sql)
            tokens = lexer.tokenize()
            
            # Parse
            parser = Parser(tokens)
            command = parser.parse()
            
            # Execute
            result = self.executor.execute(command)
            
            return result
        except Exception as e:
            return {
                "success": False,
                "error": str(e)
            }
    
    def print_result(self, result: dict):
        """Print query result"""
        if not result.get("success"):
            print(f"❌ Error: {result.get('error')}")
            return
        
        if "message" in result:
            print(f"✓ {result['message']}")
        
        if "rows" in result and result.get("row_count", 0) > 0:
            columns = result.get("columns", [])
            rows = result.get("rows", [])
            
            # Print table
            self._print_table(columns, rows)
            print(f"\n({result.get('row_count')} rows)")
        elif "rows" in result:
            print("(0 rows)")
    
    def _print_table(self, headers: list, rows: list):
        """Print a formatted table"""
        if not headers or not rows:
            return
        
        # Calculate column widths
        col_widths = []
        for i, header in enumerate(headers):
            width = len(str(header))
            for row in rows:
                width = max(width, len(str(row.get(header, ""))))
            col_widths.append(width + 2)
        
        # Print header
        print()
        header_str = " | ".join(str(h).ljust(col_widths[i]) for i, h in enumerate(headers))
        print(header_str)
        print("-" * len(header_str))
        
        # Print rows
        for row in rows:
            row_str = " | ".join(str(row.get(h, "")).ljust(col_widths[i]) for i, h in enumerate(headers))
            print(row_str)
    
    def show_tables(self):
        """Show all tables"""
        tables = self.storage.list_tables()
        if tables:
            print("Tables:")
            for table in tables:
                schema = self.storage.get_schema(table)
                print(f"  - {table} ({schema.row_count} rows)")
        else:
            print("No tables exist")
    
    def describe_table(self, table_name: str):
        """Describe a table structure"""
        if not self.storage.table_exists(table_name):
            print(f"❌ Table '{table_name}' does not exist")
            return
        
        schema = self.storage.get_schema(table_name)
        
        print(f"\nTable: {table_name}")
        print(f"Created: {schema.created_at}")
        print(f"Rows: {schema.row_count}")
        print("\nColumns:")
        
        # Print column headers
        headers = ["Name", "Type", "Constraints"]
        col_widths = [max(len(h), 20) for h in headers]
        
        header_str = " | ".join(h.ljust(col_widths[i]) for i, h in enumerate(headers))
        print(header_str)
        print("-" * len(header_str))
        
        # Print columns
        for col in schema.columns:
            constraint = "PRIMARY KEY" if col.get("is_primary_key") else ""
            row_data = [col["name"], col["type"], constraint]
            row_str = " | ".join(str(row_data[i]).ljust(col_widths[i]) for i in range(len(headers)))
            print(row_str)
    
    def run_interactive(self):
        """Run interactive CLI"""
        print("\n" + "="*60)
        print("Welcome to SQLite-Lite Database Engine!")
        print("="*60)
        print("\nCommands:")
        print("  .tables              - Show all tables")
        print("  .describe <table>    - Describe table structure")
        print("  .exit                - Exit the program")
        print("  .help                - Show help")
        print("\nSQL Commands:")
        print("  CREATE TABLE ... (INT, TEXT, BOOL, FLOAT)")
        print("  INSERT INTO ... VALUES (...)")
        print("  SELECT ... FROM ... [WHERE ...]")
        print("\nSupported WHERE operators: =, !=, <, >, <=, >=")
        print("="*60 + "\n")
        
        while True:
            try:
                user_input = input("sqlite-lite> ").strip()
                
                if not user_input:
                    continue
                
                if user_input.lower() == ".exit":
                    print("Goodbye!")
                    break
                elif user_input.lower() == ".tables":
                    self.show_tables()
                elif user_input.lower().startswith(".describe"):
                    parts = user_input.split()
                    if len(parts) < 2:
                        print("Usage: .describe <table_name>")
                    else:
                        self.describe_table(parts[1])
                elif user_input.lower() == ".help":
                    print("\nAvailable commands:")
                    print("  .tables              - List all tables")
                    print("  .describe <table>    - Show table structure")
                    print("  .exit                - Exit")
                    print("\nSupported SQL: CREATE TABLE, INSERT, SELECT (with WHERE)")
                elif user_input.upper().startswith(("CREATE", "INSERT", "SELECT")):
                    result = self.execute_query(user_input)
                    self.print_result(result)
                else:
                    print("❌ Unknown command. Type .help for help.")
            
            except KeyboardInterrupt:
                print("\n\nInterrupted. Type .exit to quit.")
            except Exception as e:
                print(f"❌ Error: {str(e)}")

def main():
    """Main entry point"""
    engine = DatabaseEngine("data")
    engine.run_interactive()

if __name__ == "__main__":
    main()
