class Environment:
    def __init__(self, parent = None, variables = dict(), functions = dict()):
        self.variables = variables
        self.functions = functions
        self.parent = parent
    
    def set_variable(self, name: str, value):
        if name in self.functions:
            del self.functions[name]
            
        self.variables[name] = value
    
    def set_function(self, name, function_node):
        if name in self.variables:
            del self.variables[name]
        
        self.functions[name] = function_node
        
    def get_variable(self, name):    
        if name in self.variables:
            return self.variables[name]
        
        elif self.parent:
            return self.parent.get_variable(name)
        
        else:
            raise Exception(f"Undefined variable: {name}")

    def get_function(self, name):
        if name in self.functions:
            return self.functions[name]
        
        elif self.parent:
            return self.parent.get_function(name)
        
        else:
            raise Exception(f"Undefined function: {name}")