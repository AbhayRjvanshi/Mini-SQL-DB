# Entity-Relationship Diagram

## SQLite-Lite Database Engine - Metadata Model

Since SQLite-Lite is itself a DBMS, the ER diagram describes the metadata (internal structure) that the engine maintains about user-defined tables.

### ER Diagram

```
┌──────────────────────────────────────┐
│          DATABASE (System)            │
│  Stores metadata about user tables   │
└──────────────────────────────────────┘
         │
         │ Contains
         │
         ▼
    ┌─────────────┐
    │   TABLE     │
    ├─────────────┤
    │ PK table_id │◄───────┐
    │ name        │        │
    │ created_at  │        │
    │ row_count   │        │
    └─────────────┘        │
         │                 │
         │ Has many        │
         │                 │
         ├────────────────┐│
         │                ││
         ▼                ││
    ┌──────────────┐     ││
    │   COLUMN     │     ││
    ├──────────────┤     ││
    │ PK column_id │     ││
    │ FK table_id ──────┘│
    │ name         │     │
    │ type         │     │
    │ is_pk        │     │
    └──────────────┘     │
                         │
         ┌───────────────┘
         │
         │ Has many
         │
         ▼
    ┌──────────────┐
    │     ROW      │
    ├──────────────┤
    │ PK row_id    │
    │ FK table_id ─┘
    │ values       │ (JSON)
    └──────────────┘
         │
         │ Uses
         │
         ▼
    ┌──────────────────┐
    │     INDEX        │
    ├──────────────────┤
    │ PK index_id      │
    │ FK table_id      │
    │ FK column_id     │
    │ type             │
    │ structure        │ (JSON)
    └──────────────────┘
```

## Entity Definitions

### TABLE Entity

Represents a user-defined table in the database.

**Attributes**:
- **table_id** (Primary Key): Unique identifier
- **table_name**: Name of the table
- **created_at**: Timestamp of creation
- **row_count**: Current number of rows

**Example**:
```json
{
  "table_id": 1,
  "table_name": "users",
  "created_at": "2025-11-20T10:30:00",
  "row_count": 5
}
```

### COLUMN Entity

Represents a column in a table.

**Attributes**:
- **column_id** (Primary Key): Unique identifier
- **table_id** (Foreign Key): References TABLE
- **column_name**: Name of the column
- **data_type**: Type (INT, TEXT, BOOL, FLOAT)
- **is_primary_key**: Boolean flag for PK constraint

**Example**:
```json
{
  "column_id": 1,
  "table_id": 1,
  "column_name": "id",
  "data_type": "INT",
  "is_primary_key": true
}
```

### ROW Entity

Represents a single row (record) in a table.

**Attributes**:
- **row_id** (Primary Key): Unique identifier within table
- **table_id** (Foreign Key): References TABLE
- **values**: Dictionary of column values

**Example**:
```json
{
  "row_id": 1,
  "table_id": 1,
  "values": {
    "id": 101,
    "name": "Alice",
    "email": "alice@example.com"
  }
}
```

### INDEX Entity

Represents an index on a table column.

**Attributes**:
- **index_id** (Primary Key): Unique identifier
- **table_id** (Foreign Key): References TABLE
- **column_id** (Foreign Key): References COLUMN
- **index_type**: Type of index (sorted_list, hash, btree)
- **structure**: Index data structure (serialized)

**Example**:
```json
{
  "index_id": 1,
  "table_id": 1,
  "column_id": 1,
  "index_type": "sorted_list",
  "structure": {
    "101": [0],
    "102": [1],
    "103": [2]
  }
}
```

## Relationships

### TABLE ↔ COLUMN (1:N)
- One table has many columns
- Each column belongs to exactly one table
- Cardinality: 1..* 

### TABLE ↔ ROW (1:N)
- One table contains many rows
- Each row belongs to exactly one table
- Cardinality: 0..*
- Rows are created when data is inserted

### TABLE ↔ INDEX (1:N)
- One table can have multiple indexes
- Each index is created on one table
- Cardinality: 0..*
- Optional relationship

### COLUMN ↔ INDEX (1:N)
- One column can have multiple indexes (rare)
- Each index is created on one column
- Cardinality: 0..*

## Metadata Storage Structure

The entire metadata is stored in a single JSON file: `data/metadata.json`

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
        "created_at": "ISO8601",
        "row_count": integer
      },
      "rows": [
        {
          "__row_id__": integer,
          "column1": value,
          "column2": value
        }
      ]
    }
  }
}
```

## Logical Data Model

### User-Visible Schema

When a user creates a table:
```sql
CREATE TABLE users (
  id INT PRIMARY KEY,
  name TEXT,
  age INT
);
```

The engine stores internally:
```json
{
  "tables": {
    "users": {
      "schema": {
        "table_name": "users",
        "columns": [
          {"name": "id", "type": "INT", "is_primary_key": true},
          {"name": "name", "type": "TEXT", "is_primary_key": false},
          {"name": "age", "type": "INT", "is_primary_key": false}
        ],
        "created_at": "2025-11-20T10:30:00.123456",
        "row_count": 0
      },
      "rows": []
    }
  }
}
```

### After Insertions

After inserting rows:
```sql
INSERT INTO users VALUES (1, 'Alice', 25);
INSERT INTO users VALUES (2, 'Bob', 30);
```

The engine's metadata becomes:
```json
{
  "tables": {
    "users": {
      "schema": {
        "table_name": "users",
        "columns": [...],
        "created_at": "...",
        "row_count": 2
      },
      "rows": [
        {
          "__row_id__": 0,
          "id": 1,
          "name": "Alice",
          "age": 25
        },
        {
          "__row_id__": 1,
          "id": 2,
          "name": "Bob",
          "age": 30
        }
      ]
    }
  }
}
```

## Constraints

### Integrity Constraints

1. **Entity Integrity**
   - Each TABLE has a unique table_name
   - Each COLUMN has a unique (table_id, column_name) pair
   - Each ROW has unique row_id within a table

2. **Referential Integrity**
   - COLUMN.table_id must reference valid TABLE.table_id
   - ROW.table_id must reference valid TABLE.table_id
   - INDEX.table_id must reference valid TABLE.table_id

3. **Domain Constraints**
   - COLUMN.data_type ∈ {INT, TEXT, BOOL, FLOAT}
   - INDEX.index_type ∈ {sorted_list, hash, btree}
   - TABLE.row_count ≥ 0

4. **Business Rules**
   - Table must have at least one column
   - Primary key column cannot be NULL
   - PRIMARY KEY column must be unique
   - Column names must be valid identifiers

## Normalization

The metadata model is in **Boyce-Codd Normal Form (BCNF)**:

1. **1NF**: Each attribute contains atomic values
2. **2NF**: No partial dependencies on non-key attributes
3. **3NF**: No transitive dependencies
4. **BCNF**: Every determinant is a candidate key

This ensures efficient storage and retrieval of metadata.

## Extended ER Model

For future enhancements:

```
┌─────────────────┐
│  CONSTRAINT     │
├─────────────────┤
│ PK constraint_id│
│ FK table_id     │
│ type            │
│ definition      │
└─────────────────┘
         ▲
         │ Enforces
         │
    ┌────┴──────┐
    │            │
    │ PRIMARY    │ UNIQUE
    │ KEY        │
    │            │
    └────┬──────┘
         │
         │ On Column
         │
         ▼
    ┌──────────────┐
    │   COLUMN     │
    └──────────────┘


┌─────────────────┐      ┌─────────────────┐
│   RELATION      │◄─────│  FOREIGN KEY    │
│   (User View)   │      │  (Future)       │
├─────────────────┤      └─────────────────┘
│ relation_id     │
│ name            │
│ columns[]       │
└─────────────────┘


┌─────────────────┐
│    TRIGGER      │ (Future)
├─────────────────┤
│ trigger_id      │
│ name            │
│ table_id        │
│ event           │
│ procedure       │
└─────────────────┘
```

## Key Design Decisions

### 1. Single JSON File Storage
**Rationale**: Simplicity and inspectability
- Easy to debug and understand
- Human-readable format
- Suitable for educational purposes

### 2. Row-based Storage
**Rationale**: Simpler implementation
- Sequential storage of complete rows
- Direct access to all column values
- No need for column offset calculations

### 3. In-Memory Indexes
**Rationale**: Performance with manageable complexity
- No disk I/O for index operations
- Simple sorted list implementation
- Easily extendable to B-trees

### 4. Flat Column List
**Rationale**: Avoids Over-normalization
- Simple foreign key relationships
- Direct access to schema
- Suitable for small databases

## Summary

The SQLite-Lite metadata model demonstrates how a DBMS internally represents data:
- **Tables** map to entities
- **Columns** define attributes
- **Rows** contain instances
- **Indexes** optimize access

This ER model is the "data about data" that enables the engine to manage user-defined tables effectively.
