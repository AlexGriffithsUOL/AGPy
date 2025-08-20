from typing import Union, Any
from modules.ast import (
    ASTNode, 
    NumberNode,
    VariableNode, 
    BinaryOperationNode, 
    AssignmentNode,
    StringNode,
    FunctionDeclarationNode,
    FunctionCallNode,
    ReturnNode,
    IfNode,
    ForNode,
    ListNode,
    IndexListNode,
    ClassDeclarationNode,
    PropertyAccessNode,
    PropertyAssignNode
)
from modules.builtins import BuiltinFunction
from modules.token import TokenType
from modules.exceptions import DivisionByZeroException, UnknownVariableException
import os
from modules.builtins import BuiltInLoader

class ReturnSig(Exception):
    def __init__(self, value):
        self.value = value

class Environment:
    def __init__(self, parent = None, variables = dict(), functions = dict()):
        self.variables = variables
        self.functions = functions
        self.parent = parent
        
        for name, func in BuiltInLoader.get_builtins().items():
            self.set_function(name, func)
            
    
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
        except ReturnSig as ret:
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

class Evaluator:
    def __init__(self):
        self.env: Environment = Environment()
        
    def eval_function_declaration(self, node, env):
        env.set_function(node.name, node)
    
    def eval_return_statement(self, node, env):
        value = self.eval(node.value, env)
        raise ReturnSig(value)

    def eval_function_call(self, node, env):
        func_node = env.get_function(node.name)
        
        if isinstance(func_node, BuiltinFunction):
            args = [self.eval(arg, env) for arg in node.parameters]
            return func_node.call(args)
        
        if not func_node:
            raise Exception(f"Function '{node.name}' not found")

        if len(node.parameters) != len(func_node.parameters):
            raise Exception(f"Function '{node.name}' expects {len(func_node.parameters)} arguments")

        arg_values = [self.eval(arg, env) for arg in node.parameters]

        local_env = Environment(parent=self.env)

        for param_name, value in zip(func_node.parameters, arg_values):
            local_env.set_variable(param_name, value)

        try:
            for stmt in func_node.body:
                self.eval(stmt, local_env)
        except ReturnSig as rs:
            return rs.value

        return None

    def evaluate_program(self, statements):
        result = None
        for stmt in statements:
            result = self.eval(stmt, self.env)
        return result

    def eval(self, node: ASTNode, env: Environment = None) -> Union[int, None]:
        if env is None:
            env = self.env
            
        if isinstance(node, NumberNode):
            return node.value
        
        elif isinstance(node, StringNode):
            return node.value
        
        elif isinstance(node, VariableNode):
            try:
                return env.get_variable(node.name)
            except Exception:
                try: # specifically built for builtin functions
                    return env.get_function(node.name)
                except Exception:
                    raise UnknownVariableException(node.name)
        
        elif isinstance(node, BinaryOperationNode):
            left = self.eval(node.left, env)
            right = self.eval(node.right, env)
            
            match (node.op.t_type):
                case (TokenType.PLUS):
                    return left + right
                
                case (TokenType.MINUS):
                    return left - right
                
                case (TokenType.STAR):
                    return left * right
                
                case (TokenType.SLASH):
                    if right == 0:
                        raise DivisionByZeroException()
            
                    return left // right
                
                case (TokenType.GRE_EQ):
                    return left >= right
                
                case (TokenType.GREATER_THAN):
                    return left > right
                
                case (TokenType.EQUAL):
                    return left == right
                
                case (TokenType.LESS_THAN):
                    return left < right
                
                case (TokenType.LE_EQ):
                    return left <= right
                
                case _:
                    raise ValueError(f"Unknown operator {node.op}")

        elif isinstance(node, AssignmentNode):
            value = self.eval(node.expr, env)
            env.set_variable(node.name, value)
            return value
        
        elif isinstance(node, FunctionDeclarationNode):
            self.eval_function_declaration(node, env)
            
        # elif isinstance(node, FunctionCallNode):
        #     return self.eval_function_call(node, env)
        
        elif isinstance(node, FunctionCallNode):
            callee = self.eval(node.callee_expr, env)
            args = [self.eval(arg, env) for arg in node.parameters]

            if hasattr(callee, 'call'):
                return callee.call(args, env, self)
            else:
                try:
                    callee(*args) # for builtins
                except:
                    raise Exception("Method call failure")

            
        elif isinstance(node, ReturnNode):
            value = self.eval(node.expression, env) if node.expression else None
            raise ReturnSig(value)
        
        elif isinstance(node, IfNode):
            condition_value = self.eval(node.condition, env)
            if condition_value:
                for stmt in node.then_branch:
                    self.eval(stmt, env)
            elif node.else_branch:
                for stmt in node.else_branch:
                    self.eval(stmt, env)
                    
        elif isinstance(node, ListNode):
            return [self.eval(elem, env) for elem in node.elements]
        
        elif isinstance(node, IndexListNode):
            iterable = env.get_variable(node.list_node)
            return iterable[node.index]
        
        elif isinstance(node, ForNode):
            iterables = self.eval(node.iterable, env)
            
            for iterable in iterables:
                loop_env = Environment(parent=env)
                loop_env.set_variable(node.target.name, iterable)
                for statement in node.body:
                    self.eval(statement, loop_env)
                    
        elif isinstance(node, ClassDeclarationNode):
            methods = {m.name: m for m in node.methods}
            env.set_variable(node.name, ClassObject(node.name, methods))
        
        elif isinstance(node, PropertyAccessNode):
            obj = self.eval(node.object_expr, env)

            if hasattr(obj, "get"):
                return obj.get(node.property_name)
            else:
                raise Exception(f"Object of type {type(obj)} has no properties")

        
        elif isinstance(node, PropertyAssignNode):
            obj = self.eval(node.object_expr, env)
            value = self.eval(node.value_expr, env)
            obj.set(node.property_name, value)
            return value
        
        else:
            raise TypeError(f"Unknown AST node type: {type(node)}")
        
