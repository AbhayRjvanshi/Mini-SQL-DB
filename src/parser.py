"""
Parser - Converts tokens into Abstract Syntax Tree (AST)
"""

from dataclasses import dataclass
from typing import List, Optional, Dict, Any
from enum import Enum
from lexer import Token, TokenType, Lexer

class DataType(Enum):
    INT = "INT"
    TEXT = "TEXT"
    BOOL = "BOOL"
    FLOAT = "FLOAT"

# AST Node Definitions
@dataclass
class ColumnDefinition:
    name: str
    type: DataType
    is_primary_key: bool = False

@dataclass
class CreateTableCommand:
    table_name: str
    columns: List[ColumnDefinition]

@dataclass
class Value:
    """Represents a literal value"""
    value: Any
    type: DataType

@dataclass
class InsertCommand:
    table_name: str
    values: List[Value]

@dataclass
class Condition:
    """Represents a WHERE condition"""
    column: str
    operator: str  # =, !=, <, >, <=, >=
    value: Value

@dataclass
class SelectCommand:
    table_name: str
    columns: List[str]  # ["*"] or specific columns
    where_conditions: Optional[Condition] = None

class Parser:
    """Parses SQL queries into AST"""
    
    def __init__(self, tokens: List[Token]):
        self.tokens = tokens
        self.position = 0
    
    def parse(self):
        """Parse tokens into an AST"""
        token = self._current_token()
        
        if token.type == TokenType.CREATE:
            return self._parse_create_table()
        elif token.type == TokenType.INSERT:
            return self._parse_insert()
        elif token.type == TokenType.SELECT:
            return self._parse_select()
        else:
            raise SyntaxError(f"Unexpected token: {token.value}")
    
    def _parse_create_table(self) -> CreateTableCommand:
        """Parse CREATE TABLE command"""
        self._expect(TokenType.CREATE)
        self._expect(TokenType.TABLE)
        
        table_name = self._expect(TokenType.IDENTIFIER).value
        self._expect(TokenType.LPAREN)
        
        columns = []
        while self._current_token().type != TokenType.RPAREN:
            col_name = self._expect(TokenType.IDENTIFIER).value
            col_type = self._parse_data_type()
            
            is_primary_key = False
            if self._current_token().type == TokenType.IDENTIFIER and self._current_token().value.upper() == "PRIMARY":
                self._advance()
                if self._current_token().type == TokenType.IDENTIFIER and self._current_token().value.upper() == "KEY":
                    self._advance()
                    is_primary_key = True
            
            columns.append(ColumnDefinition(col_name, col_type, is_primary_key))
            
            if self._current_token().type == TokenType.COMMA:
                self._advance()
            elif self._current_token().type != TokenType.RPAREN:
                raise SyntaxError(f"Expected comma or closing parenthesis, got {self._current_token().value}")
        
        self._expect(TokenType.RPAREN)
        self._skip_semicolon()
        
        return CreateTableCommand(table_name, columns)
    
    def _parse_insert(self) -> InsertCommand:
        """Parse INSERT command"""
        self._expect(TokenType.INSERT)
        self._expect(TokenType.INTO)
        
        table_name = self._expect(TokenType.IDENTIFIER).value
        
        self._expect(TokenType.VALUES)
        self._expect(TokenType.LPAREN)
        
        values = []
        while self._current_token().type != TokenType.RPAREN:
            value = self._parse_value()
            values.append(value)
            
            if self._current_token().type == TokenType.COMMA:
                self._advance()
            elif self._current_token().type != TokenType.RPAREN:
                raise SyntaxError(f"Expected comma or closing parenthesis")
        
        self._expect(TokenType.RPAREN)
        self._skip_semicolon()
        
        return InsertCommand(table_name, values)
    
    def _parse_select(self) -> SelectCommand:
        """Parse SELECT command"""
        self._expect(TokenType.SELECT)
        
        # Parse columns
        columns = []
        if self._current_token().type == TokenType.STAR:
            self._advance()
            columns = ["*"]
        else:
            while self._current_token().type != TokenType.FROM:
                col = self._expect(TokenType.IDENTIFIER).value
                columns.append(col)
                
                if self._current_token().type == TokenType.COMMA:
                    self._advance()
        
        self._expect(TokenType.FROM)
        table_name = self._expect(TokenType.IDENTIFIER).value
        
        where_conditions = None
        if self._current_token().type == TokenType.WHERE:
            self._advance()
            where_conditions = self._parse_where_condition()
        
        self._skip_semicolon()
        
        return SelectCommand(table_name, columns, where_conditions)
    
    def _parse_where_condition(self) -> Condition:
        """Parse WHERE condition"""
        column = self._expect(TokenType.IDENTIFIER).value
        
        operator_token = self._current_token()
        if operator_token.type in [TokenType.EQUAL, TokenType.NOT_EQUAL, TokenType.LESS_THAN,
                                    TokenType.GREATER_THAN, TokenType.LESS_EQUAL, TokenType.GREATER_EQUAL]:
            operator = operator_token.value
            self._advance()
        else:
            raise SyntaxError(f"Expected comparison operator, got {operator_token.value}")
        
        value = self._parse_value()
        
        return Condition(column, operator, value)
    
    def _parse_value(self) -> Value:
        """Parse a value (literal)"""
        token = self._current_token()
        
        if token.type == TokenType.INT_LITERAL:
            self._advance()
            return Value(int(token.value), DataType.INT)
        elif token.type == TokenType.STRING_LITERAL:
            self._advance()
            return Value(token.value, DataType.TEXT)
        else:
            raise SyntaxError(f"Expected value, got {token.value}")
    
    def _parse_data_type(self) -> DataType:
        """Parse a data type"""
        token = self._current_token()
        
        if token.type == TokenType.INT:
            self._advance()
            return DataType.INT
        elif token.type == TokenType.TEXT:
            self._advance()
            return DataType.TEXT
        elif token.type == TokenType.BOOL:
            self._advance()
            return DataType.BOOL
        elif token.type == TokenType.FLOAT:
            self._advance()
            return DataType.FLOAT
        else:
            raise SyntaxError(f"Expected data type, got {token.value}")
    
    def _current_token(self) -> Token:
        """Get current token"""
        if self.position < len(self.tokens):
            return self.tokens[self.position]
        return self.tokens[-1]  # Return EOF
    
    def _advance(self):
        """Move to next token"""
        if self.position < len(self.tokens):
            self.position += 1
    
    def _expect(self, token_type: TokenType) -> Token:
        """Expect a token of a specific type"""
        token = self._current_token()
        if token.type != token_type:
            raise SyntaxError(f"Expected {token_type}, got {token.type}")
        self._advance()
        return token
    
    def _skip_semicolon(self):
        """Skip optional semicolon"""
        if self._current_token().type == TokenType.SEMICOLON:
            self._advance()
