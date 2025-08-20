from typing import Union
from .ast import (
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
    PropertyAssignNode,
    BooleanNode,
    UnaryNode,
    WhileNode,
    BreakNode, 
    ContinueNode,
    NullNode
)
from .builtins import BuiltinFunction
from .token import TokenType
from .exceptions import DivisionByZeroException, UnknownVariableException
from .environments import Environment
from .exceptions import ReturnSignal, BreakSignal, ContinueSignal
from .classes import ClassObject, InstanceObject
from .builtins import BuiltInLoader

class Evaluator:
    def __init__(self):
        self.env: Environment = BuiltInLoader.install_builtins(Environment())
        
        
    def eval_function_declaration(self, node, env):
        env.set_function(node.name, node)
    
    def eval_return_statement(self, node, env):
        value = self.eval(node.value, env)
        raise ReturnSignal(value)

    def eval_function_call(self, node, env):
        func_node = env.get_function(self.eval(node.callee_expr, env).name)
        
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
        except ReturnSignal as rs:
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
                
                case (TokenType.AND):
                    return left and right
                
                case (TokenType.OR):
                    return left or right
                
                case (TokenType.IS):
                    return left is right
                
                case (TokenType.INSTANCE_OF):
                    if isinstance(left, InstanceObject):
                        return left.class_obj.name == right.name
                    return type(left) == right
                        
                case _:
                    raise ValueError(f"Unknown operator {node.op}")

        elif isinstance(node, AssignmentNode):
            value = self.eval(node.expr, env)
            env.set_variable(node.name, value)
            return value
        
        elif isinstance(node, BooleanNode):
            return node.value
        
        elif isinstance(node, FunctionDeclarationNode):
            self.eval_function_declaration(node, env)
            
        elif isinstance(node, UnaryNode):
            value = self.eval(node.value, env)
            
            match (node.operation.t_type):
                case (TokenType.NOT):
                    return not value
                case (TokenType.MINUS):
                    return -1 * value
                case _:
                    raise Exception("Unkown unary operator:", node.operation.lexeme)
            
        elif isinstance(node, WhileNode):
            loop_env = Environment(parent=env)
            
            while self.eval(node.condition, loop_env):
                try:
                    for stmt in node.body:
                        self.eval(stmt, loop_env)
                except ContinueSignal:
                    continue
                except BreakSignal:
                    break
            
        elif isinstance(node, FunctionCallNode):
            callee = self.eval(node.callee_expr, env)
            args = [self.eval(arg, env) for arg in node.parameters]
            
            if isinstance(callee, FunctionDeclarationNode):
                return self.eval_function_call(node, env)
                
            elif hasattr(callee, 'call'):
                return callee.call(args, env, self)
            
            else:
                try:
                    callee(*args) # for builtins
                except:
                    raise Exception("Method call failure")

            
        elif isinstance(node, ReturnNode):
            value = self.eval(node.expression, env) if node.expression else None
            raise ReturnSignal(value)
        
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
        
        elif isinstance(node, BreakNode):
            raise BreakSignal()
        
        elif isinstance(node, ContinueNode):
            raise ContinueSignal()
        
        elif isinstance(node, IndexListNode):
            iterable = env.get_variable(node.list_node)
            return iterable[node.index]
        
        elif isinstance(node, ForNode):
            iterables = self.eval(node.iterable, env)
            
            for iterable in iterables:
                try:
                    loop_env = Environment(parent=env)
                    loop_env.set_variable(node.target.name, iterable)
                    for statement in node.body:
                        self.eval(statement, loop_env)
                except ContinueSignal:
                    continue
                except BreakSignal:
                    break
                    
        elif isinstance(node, ClassDeclarationNode):
            methods = {m.name: m for m in node.methods}
            env.set_variable(node.name, ClassObject(node.name, methods))
        
        elif isinstance(node, PropertyAccessNode):
            obj = self.eval(node.object_expr, env)

            if hasattr(obj, "get"):
                return obj.get(node.property_name)
            else:
                raise Exception(f"Object of type {type(obj)} has no properties")

        elif isinstance(node, NullNode):
            return None
        
        elif isinstance(node, PropertyAssignNode):
            obj = self.eval(node.object_expr, env)
            value = self.eval(node.value_expr, env)
            obj.set(node.property_name, value)
            return value
        
        else:
            raise TypeError(f"Unknown AST node type: {type(node)}")
        
