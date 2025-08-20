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
    LEFT_PARENTHESIS = enum.auto()
    RIGHT_PARENTHESIS = enum.auto()
    KEYWORD = enum.auto()
    COMMA = enum.auto
    LEFT_BRACE = enum.auto()
    RIGHT_BRACE = enum.auto()
    LESS_THAN = enum.auto()
    GREATER_THAN = enum.auto()
    GRE_EQ = enum.auto()
    LE_EQ = enum.auto()
    FUNCTION = enum.auto()
    IF = enum.auto()
    ELSE = enum.auto()
    RETURN = enum.auto()
    FOR = enum.auto()
    IN = enum.auto()
    LEFT_BRACKET = enum.auto()
    RIGHT_BRACKET = enum.auto()
    WHILE = enum.auto()
    CLASS = enum.auto()
    DOT = enum.auto()
    THIS = enum.auto()
    # AND = enum.auto()
    # OR = enum.auto()
    
KeywordMap = {
    'fn': TokenType.FUNCTION,
    'return': TokenType.RETURN,
    'if': TokenType.IF,
    'else': TokenType.ELSE,
    'for': TokenType.FOR,
    'in': TokenType.IN,
    'while': TokenType.WHILE,
    'cls': TokenType.CLASS,
    # 'this': TokenType.THIS
}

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
    
    @property
    def is_keyword(self):
        return self.t_type == TokenType.KEYWORD