from .token import TokenType, Token, KeywordMap
from .exceptions import UnknownTokenException, UnfinishedStringLiteral
import os

class Lexer:
    cursor: int = 0
    content: str = None
    column: int = 1
    line: int = 1
    
    def __init__(self, content):
        self.content = content
    
    @property
    def size(self):
        return len(self.content)
    
    @property
    def current_value(self):
        return self.content[self.cursor]
    
    @property
    def is_at_end(self):
        return self.cursor >= (self.size)
    
    @property
    def is_exceeding_end(self):
        return self.cursor >= (self.size + 1)
    
    @property
    def prev_val(self):
        return self.content[self.cursor - 1]
    
    @property
    def next_val(self):
        return self.content[self.cursor + 1]
    
    def advance(self):
        if not self.is_at_end:
            if self.content[self.cursor] == '\n':
                self.line += 1
                self.column = 1
            else:
                self.column += 1
        self.cursor += 1
        
    def check_against_keywords(self, value:str):
        if value in KeywordMap:
            return self.make_token(KeywordMap[value], value=value)
        return None
        
    def skip_whitespace(self):
        while (self.cursor < len(self.content) and (self.current_value == ' ' or self.current_value == '\n')):
            self.advance()
        
    def make_token(self, token_type: TokenType, value: str) -> Token:
        return Token(token_type, value, self.line, (self.column - len(value)))
    
    def lex_assign_or_equals(self) -> Token:
        start_column = self.column
        self.advance()
        
        if ((self.cursor < len(self.content)) and self.current_value == '='):
            self.advance()
            return Token(TokenType.EQUAL, '==', self.line, start_column)
        else:
            return Token(TokenType.ASSIGN, '=', self.line, start_column)
        
    def lex_greq(self) -> Token:
        start_column = self.column
        self.advance()
        
        if ((not self.is_at_end) and self.current_value == '='):
            self.advance()
            return Token(TokenType.GRE_EQ, '>=', self.line, start_column)
        else:
            return Token(TokenType.GREATER_THAN, '>', self.line, start_column)
        
    def lex_leeq(self) -> Token:
        start_column = self.column
        self.advance()
        
        if (not self.is_at_end and self.current_value == '='):
            return Token(TokenType.LE_EQ, '<=', self.line, start_column)
        else:
            return Token(TokenType.LESS_THAN, '<', self.line, start_column)
        
    def lex_number(self) -> Token:
        start_pos = self.cursor
        start_column = self.column
        while (not self.is_at_end and (self.current_value.isdigit() or self.current_value == '.')):
            self.advance()
        return Token(TokenType.NUMBER_LITERAL, self.content[start_pos:self.cursor], self.line, start_column)

    def lex_identifier(self) -> Token:
        start_cursor = self.cursor
        start_column = self.column
        
        while (not self.is_at_end and (self.current_value.isalnum() or self.current_value == '_')):
            self.advance()
        lexeme = self.content[start_cursor:self.cursor]
        
        keyword = self.check_against_keywords(lexeme)
        
        if keyword:
            return keyword
        
        return Token(TokenType.IDENTIFIER, lexeme, self.line, start_column)
    
    def lex_string(self) -> Token:
        start_column = self.column
        self.advance()
        holder = ''
        while (not self.is_at_end):
            current = self.current_value
            
            if current == '"':
                self.advance()
                break
            
            if current == '\\':
                self.advance()
                
                if self.cursor >= len(self.content):
                    break
                
                if (self.next_val == '"' or self.next_val == '\\'):
                    holder += self.next_val
                else:
                    holder += '\\'
                    holder += self.next_val
                    
                self.advance()
            else:
                holder += self.current_value
                self.advance()
        if self.is_exceeding_end:
            raise UnfinishedStringLiteral(holder, self.line, start_column)
        return Token(TokenType.STRING_LITERAL, holder, self.line, start_column)
    
    def get_next_token(self):
        self.skip_whitespace()
        
        if (self.is_at_end):
            self.advance()
            return self.make_token(TokenType.END_OF_FILE, '')

        if self.current_value.isalpha() or self.current_value == '_':
            return self.lex_identifier()
        
        if self.current_value.isdigit():
            return self.lex_number()
        
        if self.current_value == '\"':
            return self.lex_string()
        
        match (self.current_value):
            case '.':
                self.advance()
                return self.make_token(TokenType.DOT, '.')
            case '+':
                if self.next_val == '=':
                    self.advance()
                    self.advance()
                    return self.make_token(TokenType.PLUS_EQUAL, '+=')
                self.advance()
                return self.make_token(TokenType.PLUS, '+')
            case '-':
                if self.next_val == '=':
                    self.advance()
                    self.advance()
                    return self.make_token(TokenType.MINUS_EQUAL, '-=')
                self.advance()
                return self.make_token(TokenType.MINUS, '-')
            case '*':
                if self.next_val == '=':
                    self.advance()
                    self.advance()
                    return self.make_token(TokenType.STAR_EQUAL, '*=')
                self.advance()
                return self.make_token(TokenType.STAR, '*')
            case ':':
                self.advance()
                return self.make_token(TokenType.COLON, ':')
            case '/':
                if self.next_val == '/':
                    self.advance()
                    self.advance()
                    while not self.is_at_end and self.current_value != '\n':
                        self.advance()
                    return self.get_next_token()

                elif self.next_val == '*':
                    self.advance()
                    self.advance()
                    while not self.is_at_end:
                        if self.current_value == '*' and self.next_val == '/':
                            self.advance()
                            self.advance()
                            break
                        self.advance()
                    return self.get_next_token()
                
                elif self.next_val == '=':
                    self.advance()
                    self.advance()
                    return self.make_token(TokenType.SLASH_EQUAL, '/=')

                else:
                    self.advance()
                    return self.make_token(TokenType.SLASH, '/')
            case '=':
                return self.lex_assign_or_equals()
            case '<':
                return self.lex_leeq()
            case '>':
                return self.lex_greq()
            case ';':
                self.advance()
                return self.make_token(TokenType.SEMI_COLON, ';')
            case '(':
                self.advance()
                return self.make_token(TokenType.LEFT_PARENTHESIS, '(')
            case ')':
                self.advance()
                return self.make_token(TokenType.RIGHT_PARENTHESIS, ')')
            case '[':
                self.advance()
                return self.make_token(TokenType.LEFT_BRACKET, '[')
            case ']':
                self.advance()
                return self.make_token(TokenType.RIGHT_BRACKET, ']')
            case ',':
                self.advance()
                return self.make_token(TokenType.COMMA, ',')
            case '{':
                self.advance()
                return self.make_token(TokenType.LEFT_BRACE, '{')
            case '}':
                self.advance()
                return self.make_token(TokenType.RIGHT_BRACE, '}')
            case '!':
                self.advance()
                if self.current_value == '=':
                    self.advance()
                    return self.make_token(TokenType.NOT_EQUAL, '!=')
                return self.make_token(TokenType.NOT, 'not')
            case _:
                self.advance()
                raise UnknownTokenException(self.current_value, self.line, self.column)

    def produce_tokens(self):
        try:
            tokens = []
            
            while (not self.is_exceeding_end):
                tokens.append(self.get_next_token())
            
            return tokens
        
        except Exception as err:
            print(err)
            
def tokenise(content):
    lex = Lexer(content)
    return lex.produce_tokens()