import sys
from modules.evaluator import Evaluator
from modules.parser import Parser
from modules.lexer import tokenise
from modules.io import InputHandler
from dotenv import load_dotenv
import os

load_dotenv()

evaluator = Evaluator()

def run(code: str, evaluator: Evaluator):
    tokens = tokenise(code)
    parser = Parser(tokens)
    ast = parser.parse()
    result = evaluator.evaluate_program(ast)
    return ast, result

def main(*args, **kwargs):
    args = args[0]
    
    if len(args) > 2:
        raise Exception('Too many args')
    if len(args) <= 1:
        # raise Exception('Usage like this: python file filename')
        # args.append('/home/alex/Programming/AGPy/test_scripts/reduced_full.ajg')
        args.append('/home/alex/Programming/AGPy/test_scripts/function_workthrough.ajg')
    
    try:
        input_handle = InputHandler(args[1])
        content = input_handle.content
        _, result = run(content, evaluator)
        if result is not None:
            print('>', result)
        
    except Exception as err:
        print(f'#ERROR: {err}#')
        raise err

if __name__ == '__main__':
    main(sys.argv)