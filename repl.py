from modules.evaluator import Evaluator
from modules.parser import Parser
from modules.lexer import tokenise

evaluator = Evaluator()

def run(code: str, evaluator: Evaluator):
    tokens = tokenise(code)
    parser = Parser(tokens)
    ast = parser.parse()
    result = evaluator.evaluate_program(ast)
    return ast, result

def main(*args, **kwargs):
    while(True):
        try:
            multi_line_mode = False
            user_input = input('>>> ')
            if len(user_input) > 0 and not multi_line_mode:
                if user_input.strip()[-1] == '{':
                    multi_line_mode = True
                
                intermediate_input = user_input
                
                while (multi_line_mode):
                    intermediate_input += input('... ')
                    closed = intermediate_input.count('{') == intermediate_input.count('}')
                    multi_line_mode = not closed
                
                if len(intermediate_input) > 0:
                    if intermediate_input.strip() == 'exit':
                        break
                    ast, result = run(intermediate_input, evaluator)
                else:
                    result = ''
                    
                if result is not None:
                    print(result)
        except Exception as err:
            print(f'#ERROR: {err}#')    
        

if __name__=='__main__':
    main()