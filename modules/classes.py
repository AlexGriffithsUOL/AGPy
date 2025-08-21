from .environments import Environment
from .exceptions import ReturnSignal

class BoundMethod:
    def __init__(self, method_node, instance):
        self.method_node = method_node
        self.instance = instance

    def call(self, positional_parameters, named_parameters, node, calling_env, evaluator):
        env = Environment(parent=calling_env)
        env.set_variable("this", self.instance)
        positional_values = [self.eval(arg, env) for arg in node.positional_parameters]
        named_values = {name: self.eval(expr, env) for name, expr in node.named_parameters.items()}
        for name, value in zip(self.method_node.parameters, positional_values):
            env.set_variable(name, value)
        try:
            for stmt in self.method_node.body:
                evaluator.eval(stmt, env)
        except ReturnSignal as ret:
            return ret.value
        
        

        # parameters = func_node.parameters
        # local_env = Environment(parent=env)

        # for i, val in enumerate(positional_values):
        #     if i >= len(parameters):
        #         raise Exception(f"Too many positional arguments for function '{func_obj.name}'")
        #     local_env.set_variable(parameters[i].name, val)

        # param_names = [p.name for p in parameters]
        # for name, val in named_values.items():
        #     if name not in param_names:
        #         raise Exception(f"Unknown named argument '{name}' in function '{func_obj.name}'")
        #     idx = param_names.index(name)
        #     if idx < len(positional_values):
        #         raise Exception(f"Parameter '{name}' assigned by position and name")
        #     local_env.set_variable(name, val)

        # for param in parameters:
        #     if param.name not in local_env.variables:
        #         if param.default_expr is not None:
        #             default_val = self.eval(param.default_expr, env)
        #             local_env.set_variable(param.name, default_val)
        #         else:
        #             raise Exception(f"Missing required argument '{param.name}' for function '{func_obj.name}'")

class InstanceObject:
    def __init__(self, class_obj):
        self.class_obj = class_obj
        self.fields = {}

    def get(self, name):
        if name in self.fields:
            return self.fields[name]
        if name in self.class_obj.methods:
            return BoundMethod(self.class_obj.methods[name], self)
        raise Exception(f"Undefined property: {name}")

    def set(self, name, value):
        self.fields[name] = value

class ClassObject:
    def __init__(self, name, methods):
        self.name = name
        self.methods = methods

    # def call(self, positional_parameters, named_parameters, args, caller_env, evaluator):
    #     instance = InstanceObject(self)
    #     init = self.methods.get("init")
    #     if init:
    #         init_env = Environment(parent=caller_env)
    #         init_env.set_variable("this", instance)
    #         for name, value in zip(init.parameters, args):
    #             init_env.set_variable(name, value)
    #         for stmt in init.body:
    #             evaluator.eval(stmt, init_env)
    #     return instance
    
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
                
            # for name, value in zip(init.parameters, positional_parameters):
            #     init_env.set_variable(name, value)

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