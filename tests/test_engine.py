"""
Test Suite for SQLite-Lite Database Engine
"""

import sys
import os
import json

# Add src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '../src'))

from lexer import Lexer, TokenType
from parser import Parser, DataType, CreateTableCommand, InsertCommand, SelectCommand
from storage import StorageManager
from executor import QueryExecutor
from index_manager import IndexManager
import tempfile
import shutil

class TestRunner:
    """Test runner for database engine"""
    
    def __init__(self):
        self.tests_passed = 0
        self.tests_failed = 0
        self.temp_dir = tempfile.mkdtemp()
        self.storage = StorageManager(self.temp_dir)
        self.index_manager = IndexManager(self.temp_dir)
        self.executor = QueryExecutor(self.storage, self.index_manager)
    
    def __del__(self):
        """Cleanup"""
        if os.path.exists(self.temp_dir):
            shutil.rmtree(self.temp_dir)
    
    def run_all(self):
        """Run all tests"""
        print("\n" + "="*70)
        print("SQLite-Lite Database Engine - Test Suite")
        print("="*70 + "\n")
        
        self.test_lexer()
        self.test_parser()
        self.test_storage()
        self.test_executor()
        self.test_integration()
        
        self.print_summary()
    
    def test_lexer(self):
        """Test lexical analysis"""
        print("Testing Lexer...")
        
        # Test 1: Simple CREATE TABLE
        sql = "CREATE TABLE users (id INT, name TEXT)"
        lexer = Lexer(sql)
        tokens = lexer.tokenize()
        self.assert_equal(tokens[0].type, TokenType.CREATE, "Token 0 should be CREATE")
        self.assert_equal(tokens[1].type, TokenType.TABLE, "Token 1 should be TABLE")
        self.assert_equal(tokens[2].type, TokenType.IDENTIFIER, "Token 2 should be IDENTIFIER")
        self.assert_equal(tokens[2].value, "users", "Identifier should be 'users'")
        
        # Test 2: String literal
        sql = "INSERT INTO users VALUES (1, 'John')"
        lexer = Lexer(sql)
        tokens = lexer.tokenize()
        string_tokens = [t for t in tokens if t.type == TokenType.STRING_LITERAL]
        self.assert_equal(len(string_tokens), 1, "Should have one string literal")
        self.assert_equal(string_tokens[0].value, "John", "String value should be 'John'")
        
        print("✓ Lexer tests passed\n")
    
    def test_parser(self):
        """Test parsing"""
        print("Testing Parser...")
        
        # Test 1: Parse CREATE TABLE
        sql = "CREATE TABLE users (id INT, name TEXT)"
        lexer = Lexer(sql)
        tokens = lexer.tokenize()
        parser = Parser(tokens)
        cmd = parser.parse()
        
        self.assert_true(isinstance(cmd, CreateTableCommand), "Should parse CREATE TABLE")
        self.assert_equal(cmd.table_name, "users", "Table name should be 'users'")
        self.assert_equal(len(cmd.columns), 2, "Should have 2 columns")
        self.assert_equal(cmd.columns[0].name, "id", "First column should be 'id'")
        self.assert_equal(cmd.columns[0].type, DataType.INT, "First column should be INT")
        
        # Test 2: Parse INSERT
        sql = "INSERT INTO users VALUES (1, 'John')"
        lexer = Lexer(sql)
        tokens = lexer.tokenize()
        parser = Parser(tokens)
        cmd = parser.parse()
        
        self.assert_true(isinstance(cmd, InsertCommand), "Should parse INSERT")
        self.assert_equal(cmd.table_name, "users", "Table name should be 'users'")
        self.assert_equal(len(cmd.values), 2, "Should have 2 values")
        self.assert_equal(cmd.values[0].value, 1, "First value should be 1")
        self.assert_equal(cmd.values[1].value, "John", "Second value should be 'John'")
        
        # Test 3: Parse SELECT with WHERE
        sql = "SELECT * FROM users WHERE id = 1"
        lexer = Lexer(sql)
        tokens = lexer.tokenize()
        parser = Parser(tokens)
        cmd = parser.parse()
        
        self.assert_true(isinstance(cmd, SelectCommand), "Should parse SELECT")
        self.assert_equal(cmd.table_name, "users", "Table name should be 'users'")
        self.assert_equal(cmd.columns, ["*"], "Should select all columns")
        self.assert_true(cmd.where_conditions is not None, "Should have WHERE condition")
        
        print("✓ Parser tests passed\n")
    
    def test_storage(self):
        """Test storage layer"""
        print("Testing Storage Manager...")
        
        # Test 1: Create table
        from parser import ColumnDefinition
        cols = [
            ColumnDefinition("id", DataType.INT, is_primary_key=True),
            ColumnDefinition("name", DataType.TEXT, is_primary_key=False)
        ]
        self.storage.create_table("test_users", cols)
        self.assert_true(self.storage.table_exists("test_users"), "Table should exist")
        
        # Test 2: Insert row
        self.storage.insert_row("test_users", {"id": 1, "name": "Alice"})
        self.storage.insert_row("test_users", {"id": 2, "name": "Bob"})
        
        rows = self.storage.get_all_rows("test_users")
        self.assert_equal(len(rows), 2, "Should have 2 rows")
        
        # Test 3: Filter rows
        filtered = self.storage.filter_rows("test_users", "id", "=", 1)
        self.assert_equal(len(filtered), 1, "Should find 1 row with id=1")
        self.assert_equal(filtered[0]["name"], "Alice", "Name should be 'Alice'")
        
        # Test 4: Primary key validation
        is_valid = self.storage.validate_primary_key("test_users", {"id": 1, "name": "Charlie"})
        self.assert_false(is_valid, "Duplicate primary key should be invalid")
        
        print("✓ Storage tests passed\n")
    
    def test_executor(self):
        """Test query executor"""
        print("Testing Query Executor...")
        
        # Test 1: CREATE TABLE
        sql = "CREATE TABLE products (product_id INT, product_name TEXT)"
        lexer = Lexer(sql)
        tokens = lexer.tokenize()
        parser = Parser(tokens)
        cmd = parser.parse()
        result = self.executor.execute(cmd)
        
        self.assert_true(result["success"], "CREATE TABLE should succeed")
        self.assert_true(self.storage.table_exists("products"), "Table should be created")
        
        # Test 2: INSERT
        sql = "INSERT INTO products VALUES (1, 'Laptop')"
        lexer = Lexer(sql)
        tokens = lexer.tokenize()
        parser = Parser(tokens)
        cmd = parser.parse()
        result = self.executor.execute(cmd)
        
        self.assert_true(result["success"], "INSERT should succeed")
        
        # Test 3: SELECT
        sql = "SELECT * FROM products"
        lexer = Lexer(sql)
        tokens = lexer.tokenize()
        parser = Parser(tokens)
        cmd = parser.parse()
        result = self.executor.execute(cmd)
        
        self.assert_true(result["success"], "SELECT should succeed")
        self.assert_equal(result["row_count"], 1, "Should return 1 row")
        
        print("✓ Executor tests passed\n")
    
    def test_integration(self):
        """Integration tests"""
        print("Testing Integration...")
        
        # Test 1: Full workflow
        sql_commands = [
            "CREATE TABLE employees (emp_id INT, emp_name TEXT, salary INT)",
            "INSERT INTO employees VALUES (1, 'Alice', 50000)",
            "INSERT INTO employees VALUES (2, 'Bob', 60000)",
            "INSERT INTO employees VALUES (3, 'Charlie', 55000)",
            "SELECT * FROM employees",
        ]
        
        for sql in sql_commands:
            lexer = Lexer(sql)
            tokens = lexer.tokenize()
            parser = Parser(tokens)
            cmd = parser.parse()
            result = self.executor.execute(cmd)
            self.assert_true(result["success"], f"Command failed: {sql}")
        
        # Test 2: WHERE clause
        sql = "SELECT * FROM employees WHERE salary = 60000"
        lexer = Lexer(sql)
        tokens = lexer.tokenize()
        parser = Parser(tokens)
        cmd = parser.parse()
        result = self.executor.execute(cmd)
        
        self.assert_true(result["success"], "WHERE query should succeed")
        self.assert_equal(result["row_count"], 1, "Should find 1 employee")
        self.assert_equal(result["rows"][0]["emp_name"], "Bob", "Should be Bob")
        
        # Test 3: Comparison operators
        sql = "SELECT * FROM employees WHERE salary > 55000"
        lexer = Lexer(sql)
        tokens = lexer.tokenize()
        parser = Parser(tokens)
        cmd = parser.parse()
        result = self.executor.execute(cmd)
        
        self.assert_true(result["success"], "Greater than query should succeed")
        self.assert_equal(result["row_count"], 1, "Should find 1 employee")
        
        print("✓ Integration tests passed\n")
    
    def assert_equal(self, actual, expected, message=""):
        """Assert equality"""
        if actual == expected:
            self.tests_passed += 1
        else:
            self.tests_failed += 1
            print(f"  ❌ FAILED: {message}")
            print(f"     Expected: {expected}, Got: {actual}")
    
    def assert_true(self, condition, message=""):
        """Assert condition is true"""
        if condition:
            self.tests_passed += 1
        else:
            self.tests_failed += 1
            print(f"  ❌ FAILED: {message}")
    
    def assert_false(self, condition, message=""):
        """Assert condition is false"""
        if not condition:
            self.tests_passed += 1
        else:
            self.tests_failed += 1
            print(f"  ❌ FAILED: {message}")
    
    def print_summary(self):
        """Print test summary"""
        total = self.tests_passed + self.tests_failed
        print("="*70)
        print(f"Test Results: {self.tests_passed}/{total} passed")
        
        if self.tests_failed == 0:
            print("✓ All tests passed!")
        else:
            print(f"❌ {self.tests_failed} test(s) failed")
        
        print("="*70 + "\n")

if __name__ == "__main__":
    runner = TestRunner()
    runner.run_all()
