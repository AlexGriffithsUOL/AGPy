from modules.token import Token, TokenType
from modules.lexer import Lexer
import sys


def main(*args, **kwargs):
    file = open('./test.ajg')
    content = file.read()
    lexer = Lexer(content=content)
    for token in lexer.produce_tokens():
        print(token)
    
    
if __name__=='__main__':
    main(*sys.argv)