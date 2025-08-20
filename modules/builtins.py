class BuiltinFunction:
    def __init__(self, impl):
        self.impl = impl 

    def call(self, f_args, *n_args, **kwargs):
        return self.impl(*f_args)
    
def echo_builtin(args):
    print(args)
    
def length_builtin(arg):
    return len(arg)

def echo_in_builtin(arg):
    return input(f'{arg}')

def push_builtin(lst, item):
    if not isinstance(lst, list):
        raise Exception("push expects a list")
    lst.append(item)

def pop_builtin(lst):
    if not isinstance(lst, list):
        raise Exception("pop expects a list")
    return lst.pop()
    
def range_builtin_temp(size: int):
    return range(size)

def cast_int_builtin(value):
    return int(value)

def cast_string_builtin(value):
    return str(value)
    
class BuiltInLoader:
    @classmethod
    def get_builtins(cls):
        return {
            'echo': BuiltinFunction(echo_builtin),
            'length': BuiltinFunction(length_builtin),
            'echo_in': BuiltinFunction(echo_in_builtin),
            'push': BuiltinFunction(push_builtin),
            'pop': BuiltinFunction(pop_builtin),
            'range': BuiltinFunction(range_builtin_temp),
            'integer': BuiltinFunction(cast_int_builtin),
            'string': BuiltinFunction(cast_string_builtin),
        }