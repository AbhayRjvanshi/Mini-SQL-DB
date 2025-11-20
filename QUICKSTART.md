# Quick Start Guide - SQLite-Lite Database Engine

## Installation

### Prerequisites
- Python 3.7 or higher
- No external dependencies

### Setup
```bash
# Navigate to project directory
cd c:\Users\rajva\Downloads\DBMS(yash)

# No installation needed - ready to use!
```

## Running the Application

### Option 1: Interactive CLI
```bash
python src/main.py
```

This launches an interactive command-line interface where you can type SQL queries:
```
sqlite-lite> CREATE TABLE users (id INT, name TEXT);
sqlite-lite> INSERT INTO users VALUES (1, 'Alice');
sqlite-lite> SELECT * FROM users;
```

### Option 2: Run Tests
```bash
python tests/test_engine.py
```

Executes comprehensive unit tests covering:
- Tokenization (lexer)
- Parsing (parser)
- Storage operations
- Query execution
- Integration tests

### Option 3: View Demonstration
```bash
python demo.py
```

Shows practical examples of:
- Basic CRUD operations
- WHERE clause filtering
- Indexing system
- Primary key constraints
- Different data types
- Error handling

## Core Concepts

### 1. Tokenization
Breaking SQL into tokens:
```
"SELECT * FROM users" 
         ↓
[SELECT] [*] [FROM] [users] [EOF]
```

### 2. Parsing
Converting tokens to executable commands:
```
[SELECT] [*] [FROM] [users]
         ↓
SelectCommand(table="users", columns=["*"])
```

### 3. Execution
Running the command:
```
SelectCommand
         ↓
Retrieve all rows from users table
         ↓
Return data to user
```

### 4. Storage
Persisting data to disk:
```
data/metadata.json
{
  "tables": {
    "users": {
      "schema": {...},
      "rows": [...]
    }
  }
}
```

### 5. Indexing
Optimizing lookups:
```
Index on user_id:
  1 → [row_0]
  2 → [row_1]
  3 → [row_2]
```

## SQL Command Reference

### CREATE TABLE
```sql
CREATE TABLE table_name (
    column_name DATA_TYPE [PRIMARY KEY],
    column_name DATA_TYPE,
    ...
);
```

**Data Types**: INT, TEXT, BOOL, FLOAT

**Example**:
```sql
CREATE TABLE employees (
    emp_id INT PRIMARY KEY,
    emp_name TEXT,
    salary INT
);
```

### INSERT
```sql
INSERT INTO table_name VALUES (value1, value2, ...);
```

**Rules**:
- Value count must equal column count
- Values must match column types
- PRIMARY KEY values must be unique

**Example**:
```sql
INSERT INTO employees VALUES (1, 'Alice', 50000);
INSERT INTO employees VALUES (2, 'Bob', 60000);
```

### SELECT
```sql
SELECT * FROM table_name;
SELECT col1, col2 FROM table_name;
SELECT * FROM table_name WHERE condition;
```

**WHERE Operators**: =, !=, <, >, <=, >=

**Examples**:
```sql
-- All rows
SELECT * FROM employees;

-- Specific columns
SELECT emp_name, salary FROM employees;

-- With condition
SELECT * FROM employees WHERE salary > 55000;
```

## Meta-Commands

| Command | Purpose | Example |
|---------|---------|---------|
| `.tables` | List all tables | `sqlite-lite> .tables` |
| `.describe` | Show table structure | `sqlite-lite> .describe employees` |
| `.help` | Show help | `sqlite-lite> .help` |
| `.exit` | Exit program | `sqlite-lite> .exit` |

## Architecture Overview

```
┌─────────────────┐
│   CLI Input     │ User types SQL
└────────┬────────┘
         │
┌────────▼────────────┐
│ Lexer               │ Tokenize SQL
└────────┬────────────┘
         │
┌────────▼────────────┐
│ Parser              │ Build AST
└────────┬────────────┘
         │
┌────────▼────────────┐
│ Executor            │ Execute & Validate
└────────┬────────────┘
         │
    ┌────┴────┐
    │          │
┌───▼──┐  ┌───▼──────┐
│Store │  │  Index   │ Optimized Access
└──────┘  └──────────┘
    │          │
    └────┬─────┘
         │
    ┌────▼──────┐
    │ Result    │ Return to User
    └───────────┘
```

## File Structure

### Source Code
```
src/
├── lexer.py         → Tokenization (490 lines)
├── parser.py        → Parsing (320 lines)
├── storage.py       → File storage (280 lines)
├── index_manager.py → Indexing (170 lines)
├── executor.py      → Query execution (220 lines)
└── main.py          → CLI interface (210 lines)
```

### Tests
```
tests/
└── test_engine.py   → Comprehensive tests (420 lines)
```

### Documentation
```
docs/
├── REPORT.md        → Full project report
├── DESIGN.md        → System design
└── ER_DIAGRAM.md    → Data model
```

## Data Storage

Database files are stored in `data/` directory:
```
data/
└── metadata.json    → Complete database
```

**Example metadata.json**:
```json
{
  "tables": {
    "employees": {
      "schema": {
        "table_name": "employees",
        "columns": [
          {"name": "emp_id", "type": "INT", "is_primary_key": true},
          {"name": "emp_name", "type": "TEXT", "is_primary_key": false},
          {"name": "salary", "type": "INT", "is_primary_key": false}
        ],
        "created_at": "2025-11-20T10:30:00",
        "row_count": 2
      },
      "rows": [
        {"__row_id__": 0, "emp_id": 1, "emp_name": "Alice", "salary": 50000},
        {"__row_id__": 1, "emp_id": 2, "emp_name": "Bob", "salary": 60000}
      ]
    }
  }
}
```

## Error Messages

The engine provides helpful error messages:

```
❌ Error: Table 'users' does not exist
  → Create the table first

❌ Error: Column count mismatch: expected 3, got 2
  → INSERT value count doesn't match columns

❌ Error: Type mismatch for column 'age': expected INT, got TEXT
  → Value type doesn't match column type

❌ Error: PRIMARY KEY constraint violated
  → Trying to insert duplicate primary key
```

## Example Workflow

### Step 1: Start Database
```bash
python src/main.py
```

### Step 2: Create Table
```sql
sqlite-lite> CREATE TABLE products (
  id INT,
  name TEXT,
  price INT
);
✓ Table 'products' created successfully
```

### Step 3: Insert Data
```sql
sqlite-lite> INSERT INTO products VALUES (1, 'Laptop', 50000);
✓ Row inserted successfully

sqlite-lite> INSERT INTO products VALUES (2, 'Mouse', 500);
✓ Row inserted successfully
```

### Step 4: Query Data
```sql
sqlite-lite> SELECT * FROM products;

 id | name   | price  
----|--------|-------
 1  | Laptop | 50000  
 2  | Mouse  | 500    

(2 rows)
```

### Step 5: Filter Data
```sql
sqlite-lite> SELECT * FROM products WHERE price > 1000;

 id | name   | price  
----|--------|-------
 1  | Laptop | 50000  

(1 rows)
```

### Step 6: Inspect Tables
```sql
sqlite-lite> .tables
Tables:
  - products (2 rows)

sqlite-lite> .describe products

Table: products
Created: 2025-11-20T10:30:00
Rows: 2

Columns:
 Name   | Type   | Constraints
--------|--------|----
 id     | INT    |
 name   | TEXT   |
 price  | INT    |
```

### Step 7: Exit
```sql
sqlite-lite> .exit
Goodbye!
```

## Performance Tips

### 1. Create Indexes
```sql
-- For frequently searched columns
CREATE INDEX idx_salary ON employees(salary);
```

### 2. Use Primary Keys
```sql
-- Primary keys are automatically validated
CREATE TABLE users (id INT PRIMARY KEY, ...);
```

### 3. Efficient Queries
```sql
-- Good: Specific WHERE clause
SELECT * FROM employees WHERE salary > 50000;

-- Less efficient: Full table scan
SELECT * FROM employees;
```

## Troubleshooting

### Issue: "ModuleNotFoundError: No module named 'src.lexer'"
**Solution**: Run from project root directory
```bash
cd c:\Users\rajva\Downloads\DBMS(yash)
python src/main.py
```

### Issue: "FileNotFoundError: data/metadata.json"
**Solution**: The file is created automatically on first use

### Issue: "SyntaxError: Unexpected token"
**Solution**: Check SQL syntax - ensure proper spacing and semicolons
```sql
-- Correct
SELECT * FROM users WHERE id = 1;

-- Incorrect
SELECT*FROM users WHEREid=1;
```

## Learning Resources

### Documents to Read
1. **README.md** - Project overview
2. **docs/REPORT.md** - Detailed technical report
3. **docs/DESIGN.md** - System architecture
4. **docs/ER_DIAGRAM.md** - Data model

### Code to Study
1. **src/lexer.py** - How SQL is tokenized
2. **src/parser.py** - How tokens become commands
3. **src/executor.py** - How commands are executed
4. **tests/test_engine.py** - How components work together

## Advanced Usage

### Creating Complex Schema
```sql
CREATE TABLE departments (
    dept_id INT PRIMARY KEY,
    dept_name TEXT,
    budget INT
);

CREATE TABLE employees (
    emp_id INT PRIMARY KEY,
    emp_name TEXT,
    salary INT,
    dept_id INT
);
```

### Range Queries
```sql
-- Greater than
SELECT * FROM employees WHERE salary > 50000;

-- Less than or equal
SELECT * FROM employees WHERE salary <= 60000;

-- Not equal
SELECT * FROM employees WHERE emp_name != 'Bob';
```

### Working with Data Types
```sql
-- Integers
INSERT INTO products VALUES (1, 'Item', 100);

-- Text
INSERT INTO products VALUES (2, 'Another', 200);

-- Multiple types mixed
SELECT * FROM products;
```

## Next Steps

1. **Run tests** to verify installation
2. **Review documentation** to understand architecture
3. **Try interactive CLI** to execute queries
4. **Modify and extend** with new features
5. **Study code** to learn DBMS concepts

## Support

For issues or questions:
1. Check the error message carefully
2. Review the documentation
3. Examine test cases for examples
4. Study relevant source code files

---

**Last Updated**: November 20, 2025

Created as an educational DBMS project to demonstrate core database concepts.
