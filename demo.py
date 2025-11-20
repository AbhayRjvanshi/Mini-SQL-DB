#!/usr/bin/env python3
"""
Demonstration Script for SQLite-Lite Database Engine
Shows practical usage of all major features
"""

import sys
import os

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from lexer import Lexer
from parser import Parser
from storage import StorageManager
from index_manager import IndexManager
from executor import QueryExecutor
import tempfile
import shutil

class DatabaseDemo:
    """Demonstrates SQLite-Lite features"""
    
    def __init__(self):
        self.temp_dir = tempfile.mkdtemp()
        self.storage = StorageManager(self.temp_dir)
        self.index_manager = IndexManager(self.temp_dir)
        self.executor = QueryExecutor(self.storage, self.index_manager)
    
    def __del__(self):
        """Cleanup"""
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)
    
    def execute_query(self, sql: str) -> dict:
        """Execute SQL query"""
        try:
            lexer = Lexer(sql)
            tokens = lexer.tokenize()
            parser = Parser(tokens)
            command = parser.parse()
            return self.executor.execute(command)
        except Exception as e:
            return {"success": False, "error": str(e)}
    
    def print_result(self, sql: str, result: dict):
        """Print result"""
        print(f"\nQuery: {sql}")
        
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
            print(f"({result.get('row_count')} rows)")
    
    def _print_table(self, headers: list, rows: list):
        """Print formatted table"""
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
    
    def demo_1_basic_operations(self):
        """Demo 1: Basic CRUD operations"""
        print("\n" + "="*70)
        print("DEMO 1: Basic CRUD Operations")
        print("="*70)
        
        queries = [
            "CREATE TABLE employees (emp_id INT, emp_name TEXT, salary INT);",
            "INSERT INTO employees VALUES (1, 'Alice', 50000);",
            "INSERT INTO employees VALUES (2, 'Bob', 60000);",
            "INSERT INTO employees VALUES (3, 'Charlie', 55000);",
            "SELECT * FROM employees;",
        ]
        
        for sql in queries:
            result = self.execute_query(sql)
            self.print_result(sql, result)
    
    def demo_2_where_clause(self):
        """Demo 2: WHERE clause filtering"""
        print("\n" + "="*70)
        print("DEMO 2: WHERE Clause Filtering")
        print("="*70)
        
        queries = [
            "SELECT * FROM employees WHERE salary = 60000;",
            "SELECT * FROM employees WHERE salary > 55000;",
            "SELECT * FROM employees WHERE emp_name = 'Alice';",
            "SELECT * FROM employees WHERE salary != 50000;",
        ]
        
        for sql in queries:
            result = self.execute_query(sql)
            self.print_result(sql, result)
    
    def demo_3_indexing(self):
        """Demo 3: Indexing system"""
        print("\n" + "="*70)
        print("DEMO 3: Indexing System")
        print("="*70)
        
        # Create index
        print("\nCreating index on salary column...")
        self.index_manager.create_index("employees", "salary")
        print("✓ Index created on 'salary'")
        
        # Re-insert data with index tracking
        print("\nInserting data with index tracking...")
        queries = [
            "INSERT INTO employees VALUES (4, 'Diana', 65000);",
            "INSERT INTO employees VALUES (5, 'Eve', 52000);",
        ]
        
        for sql in queries:
            result = self.execute_query(sql)
            self.print_result(sql, result)
        
        # Query using index
        print("\nQueries using index:")
        sql = "SELECT * FROM employees WHERE salary > 55000;"
        result = self.execute_query(sql)
        self.print_result(sql, result)
    
    def demo_4_primary_key(self):
        """Demo 4: Primary key constraint"""
        print("\n" + "="*70)
        print("DEMO 4: Primary Key Constraint")
        print("="*70)
        
        # Create table with primary key
        sql = "CREATE TABLE products (product_id INT, product_name TEXT);"
        result = self.execute_query(sql)
        self.print_result(sql, result)
        
        # Insert valid data
        queries = [
            "INSERT INTO products VALUES (1, 'Laptop');",
            "INSERT INTO products VALUES (2, 'Mouse');",
        ]
        
        for sql in queries:
            result = self.execute_query(sql)
            self.print_result(sql, result)
        
        # Try to insert duplicate primary key
        print("\nTrying to insert duplicate primary key...")
        sql = "INSERT INTO products VALUES (1, 'Keyboard');"
        result = self.execute_query(sql)
        self.print_result(sql, result)
    
    def demo_5_data_types(self):
        """Demo 5: Different data types"""
        print("\n" + "="*70)
        print("DEMO 5: Different Data Types")
        print("="*70)
        
        # Create table with mixed types
        sql = "CREATE TABLE records (id INT, description TEXT, quantity INT);"
        result = self.execute_query(sql)
        self.print_result(sql, result)
        
        # Insert data
        queries = [
            "INSERT INTO records VALUES (1, 'Type A', 100);",
            "INSERT INTO records VALUES (2, 'Type B', 250);",
            "INSERT INTO records VALUES (3, 'Type C', 175);",
        ]
        
        for sql in queries:
            result = self.execute_query(sql)
            self.print_result(sql, result)
        
        # Query
        sql = "SELECT * FROM records;"
        result = self.execute_query(sql)
        self.print_result(sql, result)
    
    def demo_6_error_handling(self):
        """Demo 6: Error handling"""
        print("\n" + "="*70)
        print("DEMO 6: Error Handling")
        print("="*70)
        
        error_queries = [
            ("Table doesn't exist", "SELECT * FROM nonexistent;"),
            ("Type mismatch", "INSERT INTO employees VALUES (10, 'Test', 'invalid');"),
            ("Column count mismatch", "INSERT INTO employees VALUES (10, 'Test');"),
            ("Invalid syntax", "INVALID SQL QUERY;"),
        ]
        
        for description, sql in error_queries:
            print(f"\n{description}:")
            result = self.execute_query(sql)
            self.print_result(sql, result)
    
    def run_all_demos(self):
        """Run all demonstrations"""
        print("\n" + "█"*70)
        print("█" + " "*68 + "█")
        print("█" + "  SQLite-Lite Database Engine - Demonstration".center(68) + "█")
        print("█" + " "*68 + "█")
        print("█"*70)
        
        self.demo_1_basic_operations()
        self.demo_2_where_clause()
        self.demo_3_indexing()
        self.demo_4_primary_key()
        self.demo_5_data_types()
        self.demo_6_error_handling()
        
        print("\n" + "="*70)
        print("✓ All demonstrations completed successfully!")
        print("="*70 + "\n")

def main():
    """Run demonstration"""
    demo = DatabaseDemo()
    demo.run_all_demos()

if __name__ == "__main__":
    main()
