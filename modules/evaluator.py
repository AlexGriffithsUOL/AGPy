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
    NullNode,
    DictionaryNode,
    TryCatchNode,
    ThrowNode,
    IncludeNode,
    DeleteNode
)
from .builtins import BuiltinFunction
from .token import TokenType
from .exceptions import DivisionByZeroException, UnknownVariableException
from .environments import Environment
from .exceptions import ReturnSignal, BreakSignal, ContinueSignal, LangRuntimeError
from .classes import ClassObject, InstanceObject
from .builtins import BuiltInLoader
from .include import load_and_parse
from pathlib import Path

class Evaluator:
    def __init__(self, initial_path: str | Path | None=None):
        self.env: Environment = BuiltInLoader.install_builtins(Environment())
        self.initial_path = initial_path
        
        
    def eval_function_declaration(self, node, env):
        env.set_function(node.name, node)
    
    def eval_return_statement(self, node, env):
        value = self.eval(node.value, env)
        raise ReturnSignal(value)
    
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

    def evaluate_program(self, statements):
        result = None
        for stmt in statements:
            result = self.eval(stmt, self.env)
        return result
        
    def evaluate_import(self, node, env):
        module_ast = load_and_parse(node.path.lexeme)
        module_env = Environment()
        for statement in module_ast:
            self.eval(statement, module_env)
            
        for name, value in module_env.variables.items():
            if name in env.variables:
                # print(f"Import conflict: '{name}' already defined")
                continue
                # raise Exception(f"Import conflict: '{name}' already defined")
            env.set_variable(name, value)

        for name, func in module_env.functions.items():
            if name in env.functions:
                # print(f"Import conflict: function '{name}' already defined")
                continue
                # raise Exception(f"Import conflict: function '{name}' already defined")
            env.set_function(name, func)
        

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
                
        elif isinstance(node, IncludeNode):
            # return self.evaluate_import(node, env)
            return self.evaluate_import(node, env)
        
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
            
                    return left / right
                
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
                
                case (TokenType.NOT_EQUAL):
                    return left != right
                
                case (TokenType.INSTANCE_OF):
                    if isinstance(left, InstanceObject):
                        return left.class_obj.name == right.name
                    return type(left) == right
                        
                case _:
                    raise ValueError(f"Unknown operator {node.op}")

        elif isinstance(node, AssignmentNode):
            current = env.get_variable(node.name) if node.name in env.variables else None
            value = self.eval(node.expr, env)

            match node.operation:
                case TokenType.ASSIGN:
                    result = value
                case TokenType.PLUS_EQUAL:
                    result = current + value
                case TokenType.MINUS_EQUAL:
                    result = current - value
                case TokenType.STAR_EQUAL:
                    result = current * value
                case TokenType.SLASH_EQUAL:
                    if value == 0:
                        raise DivisionByZeroException()
                    result = current / value
                case _:
                    raise Exception(f"Unknown assignment operator: {node.operation}")

            env.set_variable(node.name, result)
            return result
        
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
            positional_values = [self.eval(arg, env) for arg in node.positional_parameters]
            named_values = {name: self.eval(expr, env) for name, expr in node.named_parameters.items()}
            
            if isinstance(callee, FunctionDeclarationNode):
                return self.eval_function_call(node, env)
                
            elif hasattr(callee, 'call'):
                return callee.call(positional_values, named_values, env, self)
            
            else:
                try:
                    callee(*positional_values, **named_values) # for builtins
                except:
                    raise Exception("Method call failure")

            
        elif isinstance(node, ReturnNode):
            value = self.eval(node.expression, env) if node.expression else None
            raise ReturnSignal(value)
        
        elif isinstance(node, DeleteNode):
            name = node.value
            if node.value in env.variables:
                del env.variables[name]
            
            if node.value in env.functions:
                del env.variables[name]
        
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
            target = self.eval(node.list_node, env)
            index = self.eval(node.index, env)
            key = self.eval(index, env) if isinstance(index, ASTNode) else index
            
            try:
                return target[key]
            except KeyError:
                raise Exception(f"Key {key} not found in dictionary")
        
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
                
        elif isinstance(node, TryCatchNode):
            try:
                for stmt in node.try_block:
                    self.eval(stmt, env)
            except LangRuntimeError as err:
                if node.catch_block is None:
                    pass
                else:
                    if node.catch_var is not None:
                        env.set_variable(node.catch_var,err.value)
                    for stmt in node.catch_block:
                        self.eval(stmt, env)
            except Exception as err:
                if node.catch_block is None:
                    pass
                else:
                    if node.catch_var is not None:
                        env.set_variable(node.catch_var, err.__str__())  
                    for stmt in node.catch_block:
                        self.eval(stmt, env)
                        
        elif isinstance(node, ThrowNode):
            error_value = self.eval(node.expr)
            raise LangRuntimeError(error_value)
                    
        elif isinstance(node, ClassDeclarationNode):
            methods = {m.name: m for m in node.methods}
            fields = {field_name: self.eval(expr, env) for field_name, expr in node.fields.items()}
            parent_class = self.eval(node.parent_class, env)
            env.set_variable(node.name, ClassObject(node.name, methods, fields, parent_class))
        
        elif isinstance(node, PropertyAccessNode):
            obj = self.eval(node.object_expr, env)

            if hasattr(obj, "get"):
                return obj.get(node.property_name)
            else:
                raise Exception(f"Object of type {type(obj)} has no properties")

        elif isinstance(node, NullNode):
            return None
        
        elif isinstance(node, DictionaryNode):
            result = {}
            for key_expr, value_expr in node.pairs:
                key = self.eval(key_expr, env)
                if not isinstance(key, (str, int, float, bool)):
                    raise Exception(f"Invalid dict key type: {type(key)}")
                value = self.eval(value_expr, env)
                result[key] = value
            return result
        
        elif isinstance(node, PropertyAssignNode):
            obj = self.eval(node.object_expr, env)

            if node.op == TokenType.ASSIGN:
                value = self.eval(node.value_expr, env)
            else:
                current = obj.get(node.property_name)
                right = self.eval(node.value_expr, env)

                match node.op:
                    case TokenType.PLUS_EQUAL:
                        value = current + right
                    case TokenType.MINUS_EQUAL:
                        value = current - right
                    case TokenType.STAR_EQUAL:
                        value = current * right
                    case TokenType.SLASH_EQUAL:
                        if right == 0:
                            raise DivisionByZeroException()
                        value = current // right
                    case _:
                        raise Exception(f"Unknown assignment operator: {node.op}")

            obj.set(node.property_name, value)
            return value
        
        else:
            raise TypeError(f"Unknown AST node type: {type(node)}")
        
