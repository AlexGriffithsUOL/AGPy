from .environments import Environment
from .exceptions import ReturnSignal

class BoundMethod:
    def __init__(self, method_node, instance):
        self.method_node = method_node
        self.instance = instance

    def call(self, args, calling_env, evaluator):
        env = Environment(parent=calling_env)
        env.set_variable("this", self.instance)
        for name, value in zip(self.method_node.parameters, args):
            env.set_variable(name, value)
        try:
            for stmt in self.method_node.body:
                evaluator.eval(stmt, env)
        except ReturnSignal as ret:
            return ret.value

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

    def call(self, args, caller_env, evaluator):
        instance = InstanceObject(self)
        init = self.methods.get("init")
        if init:
            init_env = Environment(parent=caller_env)
            init_env.set_variable("this", instance)
            for name, value in zip(init.parameters, args):
                init_env.set_variable(name, value)
            for stmt in init.body:
                evaluator.eval(stmt, init_env)
        return instance