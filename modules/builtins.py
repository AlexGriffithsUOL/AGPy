from .classes import InstanceObject, ClassObject
from .exceptions import LangRuntimeError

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

def read_file(file_path):
    result = None
    with open(file_path, 'r') as file:
        result = file.read()
        file.close()
    
    if result is not None:
        return list(result)
    raise LangRuntimeError("File cannot be read")

def cast_string_builtin(value):
    return str(value)

def type_builtin(value):
    if isinstance(value, int):
        return "integer"
    
    elif isinstance(value, str):
        return "string"
    
    elif isinstance(value, bool):
        return "boolean"
    
    elif isinstance(value, list):
        return "list"
    
    elif isinstance(value, InstanceObject):
        return value.class_obj.name
    
    elif value is None:
        return "null"
    
    else:
        return "unknown"
    
class BuiltInLoader:
    @classmethod
    def builtins(cls):
        return {
            'echo': BuiltinFunction(echo_builtin),
            'length': BuiltinFunction(length_builtin),
            'echo_in': BuiltinFunction(echo_in_builtin),
            'push': BuiltinFunction(push_builtin),
            'pop': BuiltinFunction(pop_builtin),
            'range': BuiltinFunction(range_builtin_temp),
            'integer': BuiltinFunction(cast_int_builtin),
            'string': BuiltinFunction(cast_string_builtin),
            'type': BuiltinFunction(type_builtin),
            'read_file': BuiltinFunction(read_file)
        }
        
    @classmethod
    def install_builtins(cls, env):
        builtins = cls.builtins()
        for name, func in builtins.items():
            env.set_function(name, func)
        return env