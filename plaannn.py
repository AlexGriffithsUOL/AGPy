def eval_function_call(self, node, env):
        func_obj = self.eval(node.callee_expr, env)

        if isinstance(func_obj, BuiltinFunction):
            positional_values = [self.eval(arg, env) for arg in node.positional_parameters]
            named_values = {name: self.eval(expr, env) for name, expr in node.named_parameters.items()}
            return func_obj.call(positional_values, named_values)

        func_node = env.get_function(func_obj.name)
        if not func_node:
            raise Exception(f"Function '{func_obj.name}' not found")

        positional_values = [self.eval(arg, env) for arg in node.positional_parameters]
        named_values = {name: self.eval(expr, env) for name, expr in node.named_parameters.items()}

        parameters = func_node.parameters
        local_env = Environment(parent=env)

        for i, val in enumerate(positional_values):
            if i >= len(parameters):
                raise Exception(f"Too many positional arguments for function '{func_obj.name}'")
            local_env.set_variable(parameters[i].name, val)

        param_names = [p.name for p in parameters]
        for name, val in named_values.items():
            if name not in param_names:
                raise Exception(f"Unknown named argument '{name}' in function '{func_obj.name}'")
            idx = param_names.index(name)
            if idx < len(positional_values):
                raise Exception(f"Parameter '{name}' assigned by position and name")
            local_env.set_variable(name, val)

        for param in parameters:
            if param.name not in local_env.variables:
                if param.default_expr is not None:
                    default_val = self.eval(param.default_expr, env)
                    local_env.set_variable(param.name, default_val)
                else:
                    raise Exception(f"Missing required argument '{param.name}' for function '{func_obj.name}'")

        try:
            for stmt in func_node.body:
                self.eval(stmt, local_env)
        except ReturnSignal as rs:
            return rs.value

        return None
    
    
if init:
    init_env = Environment(parent=caller_env)
    init_env.set_variable("this", instance)
    for name, value in zip(init.parameters, positional_parameters):
        init_env.set_variable(name, value)
    for stmt in init.body:
        evaluator.eval(stmt, init_env)