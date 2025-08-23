from .parser import Parser
from .lexer import tokenise
from .io import InputHandler
from .exceptions import CannotLoadIncludeException
import pathlib
import os
    
class IncludeHandler:
    path: str
    
    def __init__(self, path: str):
        current_path = os.path.abspath(__file__)
        
        self.path = path
        
    def load_ast(self):
        try:
            input_handler = InputHandler(self.path)
            content = input_handler.content
            tokens = tokenise(content)
            parser = Parser(tokens)
            ast = parser.parse()
            return ast
        except:
            raise CannotLoadIncludeException(self.path)
        
def load_and_parse(path):
    include_handler = IncludeHandler(path)
    ast = include_handler.load_ast()
    return ast