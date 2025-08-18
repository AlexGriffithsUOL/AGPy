from typing import Any

class Expression:
    def __init__(self):
        pass

class VariableExpression(Expression):
    name: str
    value: Any
    
    def __init__(self, name, value):
        self.name = name
        self.value = value