import enum
from typing import Any

class TokenType(enum.Enum):
    PLUS = enum.auto()
    MINUS = enum.auto()
    SLASH = enum.auto()
    STAR = enum.auto()
    EQUAL = enum.auto()
    ASSIGN = enum.auto()
    IDENTIFIER = enum.auto()
    NUMBER_LITERAL = enum.auto()
    END_OF_FILE = enum.auto()
    STRING_LITERAL = enum.auto()
    SEMI_COLON = enum.auto()
    UNKNOWN = enum.auto()

class Token:
    t_type: TokenType
    lexeme: str
    literal: Any
    line: int
    column: int
    
    def __init__(self, token_type: TokenType, lexeme: str, line: int, column: int, literal: str | None = None):
        self.t_type = token_type
        self.lexeme = lexeme
        self.literal = literal
        self.line = line
        self.column = column
        
    def __str__(self):
        return f'TokenType.{self.t_type}: {self.lexeme} at ({self.column}, {self.line})'
        
TOKEN_LIBRARY = {
    
}