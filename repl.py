from modules.evaluator import Evaluator
from modules.parser import Parser
from modules.lexer import tokenise
import platform

evaluator = Evaluator()

class CodeHandler:
    evaluator: Evaluator = Evaluator()
    
    def __init__(self):
        pass
    
    def create_ast(self, content):
        tokens = tokenise(content)
        parser = Parser(tokens)
        ast = parser.parse()
        return ast
    
    def interact(self, content):
        ast = self.create_ast(content)
        result = self.evaluator.evaluate_program(ast)
        return result
    
class UserInputHandler:
    def get_code(self):
        multi_line_mode = False
        user_input = input('>>> ')
        if user_input != '':
            if len(user_input) > 0 and not multi_line_mode:
                
                multi_line_mode = user_input.strip()[-1] == '{'
                
                intermediate_input = user_input
                
                while (multi_line_mode):
                    intermediate_input += input('... ')
                    closed = intermediate_input.count('{') == intermediate_input.count('}')
                    multi_line_mode = not closed
                
                if len(intermediate_input) > 0:
                    return intermediate_input.strip()
        return None

class REPLHandler:
    code_handler: CodeHandler = CodeHandler()
    input_handler: UserInputHandler = UserInputHandler()
    
    def display_entry_string(self):
        entry_lines = [
            f"AGPy 0.0.1 on {platform.system().lower()}",
            'This is my first language, written in Python',
            'LLVM IR development is ongoing',
            'I hope you enjoy!'
        ]
        for line in entry_lines:
            print(line)
    
    def runtime(self):
        self.display_entry_string()
        while(True):
            try:
                code = self.input_handler.get_code()
                if code == 'exit':
                    break
                if code is not None:
                    result = self.code_handler.interact(code)
                    if result is not None:
                        print(result)
            except Exception as err:
                print(f'Runtime error received: {err}')    
        print('Shutting down gracefully...')

def main(*args, **kwargs):
    repl_handler = REPLHandler()
    repl_handler.runtime()

if __name__=='__main__':
    main()