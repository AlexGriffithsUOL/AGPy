from modules.token import TokenType, Token

class Lexer:
    cursor: int = 0
    content: str = None
    column: int = 1
    line: int = 1
    
    def __init__(self, content):
        self.content = content
    
    @property
    def current_value(self):
        return self.content[self.cursor]
    
    @property
    def is_at_end(self):
        return self.cursor >= (len(self.content))
    
    @property
    def next_val(self):
        return self.content[self.cursor + 1]
    
    def advance(self):
        if self.content[self.cursor] == '\n':
            self.line += 1
            self.column = 1
        else:
            self.column += 1
        self.cursor += 1
        
    def skip_whitespace(self):
        while (self.cursor < len(self.content) and self.current_value == ' '):
            self.advance()
    
    def lex(self, source: str):
        self.content = source
        while (self.current_value != '#'):
            if self.current_value != '\n':
                print(f'[{self.current_value}] ({self.column}, {self.line})')
            self.advance()
        print('EOF')
        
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
        return Token(TokenType.IDENTIFIER, self.content[start_cursor:self.cursor], self.line, start_column)
    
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
        return Token(TokenType.STRING_LITERAL, holder, self.line, start_column)
    
    def get_next_token(self):
        self.skip_whitespace()
        
        if (self.is_at_end):
            return self.make_token(TokenType.END_OF_FILE, '')
        
        # if self.current_value == 'f' or self.current_value == 't':
        #     return self.lex_boolean()

        if self.current_value.isalpha() or self.current_value == '_':
            return self.lex_identifier()
        
        if self.current_value.isdigit():
            return self.lex_number()
        
        if self.current_value == '\"':
            return self.lex_string()
        
        match (self.current_value):
            case '+':
                self.advance()
                return self.make_token(TokenType.PLUS, '+')
            case '-':
                self.advance()
                return self.make_token(TokenType.MINUS, '-')
            case '*':
                self.advance()
                return self.make_token(TokenType.STAR, '*')
            case '/':
                self.advance()
                return self.make_token(TokenType.SLASH, '/')
            case '=':
                return self.lex_assign_or_equals()
            case ';':
                self.advance()
                return self.make_token(TokenType.SEMI_COLON, ';')
            case _:
                self.advance()
                return self.make_token(TokenType.UNKNOWN, self.current_value)

    def produce_tokens(self):
        try:
            tokens = []
            while (not self.is_at_end):
                if self.cursor == 16:
                    print()
                tokens.append(self.get_next_token())
            return tokens
        except Exception as err:
            print(err)