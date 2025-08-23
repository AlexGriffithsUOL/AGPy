from .environments import Environment
from .exceptions import ReturnSignal, LangRuntimeError
import copy

class BoundMethod:
    def __init__(self, method_node, instance):
        self.method_node = method_node
        self.instance = instance

    def call(self, positional_parameters, named_parameters, calling_env, evaluator):
        env = Environment(parent=calling_env)
        env.set_variable("this", self.instance)
        
        positional_values = positional_parameters
        named_values = named_parameters
        
        parameters = self.method_node.parameters
        
        for i, val in enumerate(positional_parameters):
            if i >= len(parameters):
                raise Exception(f"Too many positional arguments for function '{self.instance.class_obj.name}'")
            env.set_variable(parameters[i].name, val)

        param_names = [p.name for p in parameters]
        for name, val in named_values.items():
            if name not in param_names:
                raise Exception(f"Unknown named argument '{name}' in function '{self.instance.class_obj.name}'")
            idx = param_names.index(name)
            if idx < len(positional_parameters):
                raise Exception(f"Parameter '{name}' assigned by position and name")
            env.set_variable(name, val)
            
        for param in parameters:
            if param.name not in env.variables:
                if param.default_expr is not None:
                    default_val = evaluator.eval(param.default_expr, calling_env)
                    env.set_variable(param.name, default_val)
                else:
                    raise Exception(f"Missing required argument '{param.name}' for function '{self.instance.class_obj.name}'")
        
        for name, value in zip(self.method_node.parameters, positional_values):
            env.set_variable(name, value)
        try:
            for stmt in self.method_node.body:
                evaluator.eval(stmt, env)
        except ReturnSignal as ret:
            return ret.value

class InstanceObject:
    def __init__(self, class_obj):
        self.class_obj = class_obj
        self.fields = copy.deepcopy(class_obj.fields)

    def get(self, name):
        if name == 'fields':
            return self.fields
        
        if name in self.fields:
            return self.fields[name]
        
        if name in self.class_obj.methods:
            return BoundMethod(self.class_obj.methods[name], self)
        
        if self.class_obj.parent_class is not None:
            indeterminate_attribute = self.class_obj.parent_class.get(name)
            return indeterminate_attribute
        
        raise Exception(f"Undefined property: {name}")

    def set(self, name, value):
        self.fields[name] = value

class ClassObject:
    def __init__(self, name, methods, fields, parent_class=None):
        self.name = name
        self.methods = methods
        self.fields = fields
        self.parent_class = parent_class
        
    def get(self, name):
        if name == 'fields':
            return self.fields
        if name in self.fields:
            return self.fields[name]
        if name in self.methods:
            return BoundMethod(self.methods[name], self)
        raise Exception(f"Undefined property: {name}")
    
    def set(self, name, value):
        self.fields[name] = value
    
    def call(self, positional_parameters, named_parameters, caller_env, evaluator):
        instance = InstanceObject(self)
        init = self.methods.get("init")
        if init:
            init_env = Environment(parent=caller_env)
            init_env.set_variable("this", instance)
            
            init_pos_params = positional_parameters
            init_name_params = named_parameters
            
            parameters = init.parameters
            
            for i, val in enumerate(init_pos_params):
                if i >= len(parameters):
                    raise Exception(f"Too many positional arguments for function '{self.name}'")
                init_env.set_variable(parameters[i].name, val)

            param_names = [p.name for p in parameters]
            for name, val in init_name_params.items():
                if name not in param_names:
                    raise Exception(f"Unknown named argument '{name}' in function '{self.name}'")
                idx = param_names.index(name)
                if idx < len(init_pos_params):
                    raise Exception(f"Parameter '{name}' assigned by position and name")
                init_env.set_variable(name, val)
                
            for param in parameters:
                if param.name not in init_env.variables:
                    if param.default_expr is not None:
                        default_val = self.eval(param.default_expr, caller_env)
                        init_env.set_variable(param.name, default_val)
                    else:
                        raise Exception(f"Missing required argument '{param.name}' for function '{self.name}'")


            for stmt in init.body:
                evaluator.eval(stmt, init_env)
        return instance