# System Design Document

## SQLite-Lite Database Engine

### Architecture Overview

```
┌─────────────────────────────────────────────────────┐
│              User Interface (CLI)                    │
│  - Interactive command loop                         │
│  - Query input/output                               │
│  - Meta-commands (.tables, .describe, .exit)        │
└─────────────────────┬───────────────────────────────┘
                      │
┌─────────────────────▼───────────────────────────────┐
│            Query Processing Pipeline                │
├──────────────┬──────────────┬───────────────────────┤
│   LEXER      │    PARSER    │    EXECUTOR          │
│              │              │                       │
│ Tokenize     │ Build AST    │ Execute Command      │
│ Identify     │ Validate     │ Validate Types       │
│ Operators    │ Grammar      │ Check Constraints    │
└──────┬───────┴──────┬───────┴───────────┬──────────┘
       │              │                   │
       │              │        ┌──────────▼─────────┐
       │              │        │  Query Executor    │
       │              │        │  - CREATE TABLE    │
       │              │        │  - INSERT          │
       │              │        │  - SELECT          │
       │              │        └────────┬────────────┘
       │              │                 │
       └──────────────┴─────────────────┼───────────┐
                                        │           │
                    ┌───────────────────▼─┐    ┌────▼──────────┐
                    │  Storage Manager    │    │ Index Manager │
                    │  - Create Table     │    │ - Create Index│
                    │  - Insert Row       │    │ - Search Index│
                    │  - Filter Rows      │    │ - Range Query │
                    │  - Validate Primary │    │ - Sorted List │
                    └───────────────────┬─┘    └────┬──────────┘
                                        │           │
                                    ┌───┴───────────┘
                                    │
                        ┌───────────▼──────────┐
                        │  Persistent Storage  │
                        │  data/metadata.json  │
                        │  - Schema            │
                        │  - Rows              │
                        │  - Indexes           │
                        └──────────────────────┘
```

## Component Specifications

### 1. Lexer (lexer.py)

**Purpose**: Tokenize SQL queries into a stream of tokens

**Key Classes**:
- `TokenType`: Enum of all token types
- `Token`: Represents a single token
- `Lexer`: Main tokenization engine

**Responsibilities**:
- Break SQL strings into tokens
- Recognize keywords, identifiers, operators
- Handle string literals and numeric literals
- Track line and column for error reporting
- Skip comments

**Input**: SQL query string
**Output**: List of Token objects

**Key Methods**:
- `tokenize()`: Main tokenization method
- `_read_identifier()`: Read identifier or keyword
- `_read_string_literal()`: Read quoted string
- `_read_number()`: Read numeric literal

### 2. Parser (parser.py)

**Purpose**: Convert token stream into Abstract Syntax Tree

**Key Classes**:
- `DataType`: Enum for SQL data types (INT, TEXT, BOOL, FLOAT)
- `ColumnDefinition`: Represents a table column
- `CreateTableCommand`: AST node for CREATE TABLE
- `InsertCommand`: AST node for INSERT
- `SelectCommand`: AST node for SELECT
- `Condition`: Represents WHERE clause
- `Parser`: Recursive descent parser

**Responsibilities**:
- Validate SQL grammar
- Build AST from tokens
- Report syntax errors with line/column info
- Support CREATE TABLE, INSERT, SELECT

**Input**: List of tokens
**Output**: Command object (CreateTableCommand, InsertCommand, or SelectCommand)

**Parsing Rules**:
```
CREATE_TABLE := CREATE TABLE IDENTIFIER ( COLUMN_LIST )
COLUMN_LIST := COLUMN_DEF [, COLUMN_DEF]*
COLUMN_DEF := IDENTIFIER DATA_TYPE [PRIMARY KEY]
INSERT := INSERT INTO IDENTIFIER VALUES ( VALUE_LIST )
VALUE_LIST := VALUE [, VALUE]*
SELECT := SELECT COLUMNS FROM IDENTIFIER [WHERE CONDITION]
COLUMNS := * | IDENTIFIER [, IDENTIFIER]*
CONDITION := IDENTIFIER OPERATOR VALUE
```

### 3. Storage Manager (storage.py)

**Purpose**: Manage persistent storage of tables and rows

**Key Classes**:
- `TableSchema`: Metadata for a table
- `Row`: Represents a single row
- `StorageManager`: Main storage engine

**Responsibilities**:
- Create and manage tables
- Persist schema and data to JSON
- Insert and retrieve rows
- Filter rows based on conditions
- Validate primary keys and types
- Maintain metadata consistency

**Data Format**:
```json
{
  "tables": {
    "table_name": {
      "schema": {
        "table_name": "string",
        "columns": [
          {
            "name": "string",
            "type": "INT|TEXT|BOOL|FLOAT",
            "is_primary_key": boolean
          }
        ],
        "created_at": "ISO8601 timestamp",
        "row_count": integer
      },
      "rows": [
        {
          "__row_id__": integer,
          "col1": value,
          "col2": value,
          ...
        }
      ]
    }
  }
}
```

**Key Methods**:
- `create_table(name, columns)`: Create new table
- `insert_row(table, values)`: Insert a row
- `get_all_rows(table)`: Retrieve all rows
- `filter_rows(table, col, op, value)`: Retrieve filtered rows
- `validate_primary_key(table, values)`: Check PK uniqueness
- `validate_value_type(value, type)`: Check data type

### 4. Index Manager (index_manager.py)

**Purpose**: Manage indexes for fast lookups

**Key Classes**:
- `IndexManager`: Index creation and searching

**Responsibilities**:
- Create indexes on table columns
- Store index mappings in memory
- Support exact-match searches
- Support range searches (>, <, >=, <=)
- Update indexes on insert

**Index Structure**:
```python
{
  "table_col": {
    "table": "table_name",
    "column": "column_name",
    "type": "sorted_list",
    "values": {
      value1: [row_id1, row_id2, ...],
      value2: [row_id3, ...],
      ...
    }
  }
}
```

**Key Methods**:
- `create_index(table, column)`: Create index
- `add_to_index(table, column, value, row_id)`: Add entry
- `search_index(table, column, value)`: Exact match
- `range_search(table, column, op, value)`: Range query
- `index_exists(table, column)`: Check if index exists

**Query Using Index**:
```
SELECT * FROM table WHERE column = value
  1. Check if index exists on column
  2. IF yes: row_ids = index.search(value)
  3. Retrieve only rows with matching row_ids
  4. ELSE: Fall back to linear scan
```

### 5. Query Executor (executor.py)

**Purpose**: Execute parsed SQL commands

**Key Classes**:
- `QueryExecutor`: Command execution engine

**Responsibilities**:
- Execute CREATE TABLE
- Execute INSERT with validation
- Execute SELECT with optional filtering
- Enforce constraints (type, primary key)
- Update indexes
- Return formatted results

**Execution Flow**:

#### CREATE TABLE:
```
1. Validate table name not duplicate
2. Validate columns not empty
3. Check for duplicate column names
4. Validate column types
5. Store schema in metadata
6. Return success/error
```

#### INSERT:
```
1. Check table exists
2. Validate value count = column count
3. Map values to columns
4. Type validation for each value
5. Primary key uniqueness check
6. Insert row into storage
7. Update all indexes
8. Return success/error
```

#### SELECT:
```
1. Check table exists
2. Validate requested columns exist
3. If WHERE clause:
   a. Check for index on WHERE column
   b. If index exists: use index search
   c. Else: use linear filter
4. Project requested columns
5. Return rows in result set
```

**Key Methods**:
- `execute(command)`: Main execution dispatcher
- `_execute_create_table(cmd)`: Handle CREATE TABLE
- `_execute_insert(cmd)`: Handle INSERT
- `_execute_select(cmd)`: Handle SELECT

### 6. CLI Interface (main.py)

**Purpose**: Interactive command-line interface

**Key Classes**:
- `DatabaseEngine`: Main CLI engine

**Responsibilities**:
- Accept user input
- Route to appropriate handler
- Execute SQL queries
- Execute meta-commands
- Format output
- Handle errors gracefully

**Commands**:

SQL Commands:
- `CREATE TABLE table_name (col TYPE, ...)`
- `INSERT INTO table_name VALUES (...)`
- `SELECT * FROM table_name [WHERE ...]`

Meta-Commands:
- `.tables`: List all tables
- `.describe <table>`: Show table structure
- `.exit`: Exit program
- `.help`: Show help

**Output Formatting**:
```
✓ Command executed successfully

 column1 | column2 | column3
---------|---------|--------
 value1  | value2  | value3
 value4  | value5  | value6

(2 rows)
```

## Data Flow Diagrams

### Query Execution Flow

```
┌─────────────────┐
│  SQL Query      │
│ "SELECT * FROM  │
│  users WHERE... │
└────────┬────────┘
         │
         ▼
┌─────────────────────────────────────┐
│ Lexer: Tokenize                     │
│ Input: "SELECT * FROM users WHERE" │
│ Output: [SELECT, *, FROM, IDENTIFIER │
│          ("users"), WHERE, ...]     │
└────────┬────────────────────────────┘
         │
         ▼
┌──────────────────────────────────────┐
│ Parser: Build AST                    │
│ Input: Token stream                  │
│ Output: SelectCommand(               │
│   table="users",                     │
│   columns=["*"],                     │
│   where=Condition(...)               │
│ )                                    │
└────────┬─────────────────────────────┘
         │
         ▼
┌──────────────────────────────────────┐
│ Executor: Execute Command            │
│ 1. Verify table exists               │
│ 2. Get schema                        │
│ 3. Check for index                   │
│ 4. Retrieve/filter rows              │
│ 5. Project columns                   │
└────────┬─────────────────────────────┘
         │
         ▼
┌──────────────────────────────────────┐
│ Result: Dictionary                   │
│ {                                    │
│   "success": true,                   │
│   "columns": ["id", "name"],         │
│   "rows": [{...}, {...}],            │
│   "row_count": 2                     │
│ }                                    │
└──────────────────────────────────────┘
```

### Insert with Index Update

```
┌──────────────────────────┐
│ INSERT Command           │
│ table="products"         │
│ values=[1, "Laptop"]     │
└──────┬───────────────────┘
       │
       ▼
┌──────────────────────────┐
│ Type Validation          │
│ id: INT ✓                │
│ name: TEXT ✓             │
└──────┬───────────────────┘
       │
       ▼
┌──────────────────────────┐
│ Primary Key Check        │
│ Duplicate? No            │
└──────┬───────────────────┘
       │
       ▼
┌──────────────────────────┐
│ Insert into Storage      │
│ row_id: 42               │
└──────┬───────────────────┘
       │
       ├──────────────────────────┐
       │                          │
       ▼                          ▼
    ┌──────────────┐      ┌──────────────┐
    │ Index on id? │      │Index on name?│
    │   Yes        │      │   Yes        │
    └──────┬───────┘      └──────┬───────┘
           │                     │
           ▼                     ▼
    ┌──────────────────┐  ┌──────────────────┐
    │Add: 1 -> [42]    │  │Add: "Laptop" ->  │
    │                  │  │[42]              │
    └──────────────────┘  └──────────────────┘
```

## Error Handling Strategy

### Parse-Time Errors
```
SQLError
├── SyntaxError: Invalid SQL syntax
├── TokenError: Unknown token
└── ParseError: Unexpected token
```

Examples:
- `"SELECT FROM users"` → Missing columns
- `"SELET * FROM users"` → Typo in keyword
- `"SELECT * FROM users WHERE"` → Incomplete WHERE

### Execution-Time Errors
```
ExecutionError
├── TableError
│   ├── TableNotFound: "Table 'users' does not exist"
│   └── TableExists: "Table 'users' already exists"
├── ColumnError
│   ├── ColumnNotFound: "Column 'age' does not exist"
│   └── TypeMismatch: "Expected INT, got TEXT"
├── ConstraintError
│   ├── PrimaryKeyViolation: "Duplicate primary key"
│   └── UniqueViolation: "Value not unique"
└── DataError
    ├── ValueCount: "Column count mismatch"
    └── TypeValidation: "Invalid value for column"
```

## Performance Characteristics

### Time Complexity

| Operation | Implementation | Complexity | Notes |
|-----------|---|---|---|
| CREATE TABLE | Direct store | O(1) | No table scan |
| INSERT (no PK) | Direct append | O(1) | Single append |
| INSERT (with PK) | + PK check | O(n) | Scans for duplicates |
| INSERT (with index) | + index update | O(n log n) | Maintains sorted structure |
| SELECT * | Full scan | O(n) | Returns all rows |
| SELECT WHERE = | Without index | O(n) | Linear scan |
| SELECT WHERE = | With index | O(log n) | Binary search |
| SELECT WHERE > | Without index | O(n) | Full scan + filter |
| SELECT WHERE > | With index | O(m + log n) | Index range scan |

### Space Complexity

| Component | Space | Notes |
|-----------|-------|-------|
| Metadata | O(s) | s = schema size |
| Data Rows | O(n × r) | n = rows, r = row size |
| Index | O(n) | Per indexed column |
| Total | O(n × c) | n rows, c columns |

## Scalability Limitations

1. **Memory Usage**: All data loaded in memory (no buffer management)
2. **Concurrency**: Single-threaded (no locks)
3. **Query Optimization**: No cost-based optimizer
4. **Transaction Support**: No ACID guarantees
5. **Storage Format**: JSON format less efficient than binary

## Extension Points

### Future Enhancements

1. **Advanced Indexes**
   - B-tree indexes
   - Hash indexes
   - Composite indexes

2. **Query Features**
   - JOINs (INNER, LEFT, OUTER)
   - Aggregates (COUNT, SUM, AVG)
   - GROUP BY and HAVING
   - ORDER BY and LIMIT

3. **Update/Delete**
   - UPDATE statements
   - DELETE statements
   - Cascading deletes

4. **Transaction Support**
   - ACID guarantees
   - Rollback capability
   - Lock management

5. **Performance**
   - Query optimizer
   - Statistics collection
   - Query plan caching
