"""
Lexical Analyzer - Tokenizes SQL queries
"""

from enum import Enum
from dataclasses import dataclass
from typing import List, Optional

class TokenType(Enum):
    # Keywords
    CREATE = "CREATE"
    TABLE = "TABLE"
    INSERT = "INSERT"
    INTO = "INTO"
    VALUES = "VALUES"
    SELECT = "SELECT"
    FROM = "FROM"
    WHERE = "WHERE"
    AND = "AND"
    OR = "OR"
    
    # Data Types
    INT = "INT"
    TEXT = "TEXT"
    BOOL = "BOOL"
    FLOAT = "FLOAT"
    
    # Operators
    EQUAL = "="
    NOT_EQUAL = "!="
    LESS_THAN = "<"
    GREATER_THAN = ">"
    LESS_EQUAL = "<="
    GREATER_EQUAL = ">="
    
    # Delimiters
    LPAREN = "("
    RPAREN = ")"
    COMMA = ","
    SEMICOLON = ";"
    STAR = "*"
    
    # Literals and identifiers
    IDENTIFIER = "IDENTIFIER"
    INT_LITERAL = "INT_LITERAL"
    STRING_LITERAL = "STRING_LITERAL"
    
    # Special
    EOF = "EOF"
    UNKNOWN = "UNKNOWN"

@dataclass
class Token:
    type: TokenType
    value: str
    line: int
    column: int

class Lexer:
    """Tokenizes SQL queries"""
    
    KEYWORDS = {
        'CREATE': TokenType.CREATE,
        'TABLE': TokenType.TABLE,
        'INSERT': TokenType.INSERT,
        'INTO': TokenType.INTO,
        'VALUES': TokenType.VALUES,
        'SELECT': TokenType.SELECT,
        'FROM': TokenType.FROM,
        'WHERE': TokenType.WHERE,
        'AND': TokenType.AND,
        'OR': TokenType.OR,
        'INT': TokenType.INT,
        'TEXT': TokenType.TEXT,
        'BOOL': TokenType.BOOL,
        'FLOAT': TokenType.FLOAT,
    }
    
    def __init__(self, sql: str):
        self.sql = sql
        self.position = 0
        self.line = 1
        self.column = 1
        self.tokens: List[Token] = []
    
    def tokenize(self) -> List[Token]:
        """Tokenize the SQL query"""
        while self.position < len(self.sql):
            self._skip_whitespace()
            
            if self.position >= len(self.sql):
                break
            
            char = self.sql[self.position]
            
            # Comments
            if char == '-' and self._peek() == '-':
                self._skip_line_comment()
                continue
            
            # String literals
            if char == "'":
                self._read_string_literal()
            # Numbers
            elif char.isdigit():
                self._read_number()
            # Identifiers and keywords
            elif char.isalpha() or char == '_':
                self._read_identifier()
            # Operators and delimiters
            elif char == '(':
                self.tokens.append(self._make_token(TokenType.LPAREN, '('))
                self.position += 1
                self.column += 1
            elif char == ')':
                self.tokens.append(self._make_token(TokenType.RPAREN, ')'))
                self.position += 1
                self.column += 1
            elif char == ',':
                self.tokens.append(self._make_token(TokenType.COMMA, ','))
                self.position += 1
                self.column += 1
            elif char == ';':
                self.tokens.append(self._make_token(TokenType.SEMICOLON, ';'))
                self.position += 1
                self.column += 1
            elif char == '*':
                self.tokens.append(self._make_token(TokenType.STAR, '*'))
                self.position += 1
                self.column += 1
            elif char == '=':
                self.tokens.append(self._make_token(TokenType.EQUAL, '='))
                self.position += 1
                self.column += 1
            elif char == '!' and self._peek() == '=':
                self.tokens.append(self._make_token(TokenType.NOT_EQUAL, '!='))
                self.position += 2
                self.column += 2
            elif char == '<':
                if self._peek() == '=':
                    self.tokens.append(self._make_token(TokenType.LESS_EQUAL, '<='))
                    self.position += 2
                    self.column += 2
                else:
                    self.tokens.append(self._make_token(TokenType.LESS_THAN, '<'))
                    self.position += 1
                    self.column += 1
            elif char == '>':
                if self._peek() == '=':
                    self.tokens.append(self._make_token(TokenType.GREATER_EQUAL, '>='))
                    self.position += 2
                    self.column += 2
                else:
                    self.tokens.append(self._make_token(TokenType.GREATER_THAN, '>'))
                    self.position += 1
                    self.column += 1
            else:
                self.tokens.append(self._make_token(TokenType.UNKNOWN, char))
                self.position += 1
                self.column += 1
        
        self.tokens.append(self._make_token(TokenType.EOF, ''))
        return self.tokens
    
    def _skip_whitespace(self):
        """Skip whitespace characters"""
        while self.position < len(self.sql) and self.sql[self.position].isspace():
            if self.sql[self.position] == '\n':
                self.line += 1
                self.column = 1
            else:
                self.column += 1
            self.position += 1
    
    def _skip_line_comment(self):
        """Skip line comments"""
        while self.position < len(self.sql) and self.sql[self.position] != '\n':
            self.position += 1
        if self.position < len(self.sql):
            self.position += 1
            self.line += 1
            self.column = 1
    
    def _peek(self, offset: int = 1) -> Optional[str]:
        """Peek at next character"""
        pos = self.position + offset
        if pos < len(self.sql):
            return self.sql[pos]
        return None
    
    def _read_string_literal(self):
        """Read a string literal enclosed in single quotes"""
        start_col = self.column
        self.position += 1
        self.column += 1
        value = ""
        
        while self.position < len(self.sql) and self.sql[self.position] != "'":
            if self.sql[self.position] == '\\':
                self.position += 1
                self.column += 1
                if self.position < len(self.sql):
                    value += self.sql[self.position]
            else:
                value += self.sql[self.position]
            
            if self.sql[self.position] == '\n':
                self.line += 1
                self.column = 1
            else:
                self.column += 1
            self.position += 1
        
        if self.position < len(self.sql):
            self.position += 1
            self.column += 1
        
        token = Token(TokenType.STRING_LITERAL, value, self.line, start_col)
        self.tokens.append(token)
    
    def _read_number(self):
        """Read a numeric literal"""
        start_col = self.column
        value = ""
        
        while self.position < len(self.sql) and (self.sql[self.position].isdigit() or self.sql[self.position] == '.'):
            value += self.sql[self.position]
            self.position += 1
            self.column += 1
        
        token = Token(TokenType.INT_LITERAL, value, self.line, start_col)
        self.tokens.append(token)
    
    def _read_identifier(self):
        """Read an identifier or keyword"""
        start_col = self.column
        value = ""
        
        while self.position < len(self.sql) and (self.sql[self.position].isalnum() or self.sql[self.position] == '_'):
            value += self.sql[self.position]
            self.position += 1
            self.column += 1
        
        upper_value = value.upper()
        token_type = self.KEYWORDS.get(upper_value, TokenType.IDENTIFIER)
        token = Token(token_type, value, self.line, start_col)
        self.tokens.append(token)
    
    def _make_token(self, token_type: TokenType, value: str) -> Token:
        """Create a token"""
        return Token(token_type, value, self.line, self.column)
