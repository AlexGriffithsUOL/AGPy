from .token import TokenType

class ASTNode: pass

class NumberNode(ASTNode):
    def __init__(self, value): 
        self.value = int(value)
    
    def __repr__(self): 
        return f"Number({self.value})"

class VariableNode(ASTNode):
    def __init__(self, name): 
        self.name = name
        
    def __repr__(self): 
        return f"Variable('{self.name}')"

class BinaryOperationNode(ASTNode):
    def __init__(self, left, op, right):
        self.left = left
        self.op = op
        self.right = right
        
    def __repr__(self): 
        return f"BinOp({self.left}, '{self.op}', {self.right})"

class AssignmentNode(ASTNode):
    def __init__(self, name, expr, operation):
        self.name = name
        self.expr = expr
        self.operation = operation
        
    def __repr__(self): 
        return f"Assignment('{self.name}', {self.expr})"

class StringNode(ASTNode):
    value: str
    
    def __init__(self, value):
        self.value = str(value)
        
    def __repr__(self):
        return f'String({self.value})'

class Parameter:
    def __init__(self, name: str, default_expr=None):
        self.name = name
        self.default_expr = default_expr

    def __repr__(self):
        return f"Parameter(name={self.name}, default_expr={self.default_expr})"


class Block(ASTNode):
    def __init__(self, statements):
        self.statements = statements
        
    def __repr__(self):
        return f'Block()'

class ReturnStatement(ASTNode):
    def __init__(self, value):
        self.value = value
        
    def __repr__(self):
        return f'Return({self.value})'
    
class FunctionDeclarationNode(ASTNode):
    name: str
    parameters: list[Parameter]
    body: Block
    
    def __init__(self, name, parameters, body):
        self.name = name
        self.parameters = parameters
        self.body = body            
        
class FunctionCallNode(ASTNode):
    name: str
    parameters: list[ASTNode]
    
    def __init__(self, callee_expr, positional_parameters: list[ASTNode], named_parameters):
        self.callee_expr = callee_expr
        self.positional_parameters = positional_parameters
        self.named_parameters = named_parameters

class ReturnNode(ASTNode):
    def __init__(self, expression):
        self.expression = expression
        
class IfNode(ASTNode):
    def __init__(self, condition, then_branch, else_branch=None):
        self.condition = condition
        self.then_branch = then_branch
        self.else_branch = else_branch
    
    def __repr__(self):
        return f'If({self.condition})'
        
class ForNode(ASTNode):
    def __init__(self, body, iterable, target):
        self.body = body
        self.iterable = iterable
        self.target = target
        
class ListNode:
    def __init__(self, elements):
        self.elements = elements
        
class IndexListNode:
    def __init__(self, list_node, index):
        self.list_node = list_node
        self.index = index
        
class CastNode(ASTNode):
    def __init__(self, expr, target_type):
        self.expr = expr
        self.target_type = target_type
        
class ClassDeclarationNode(ASTNode):
    def __init__(self, name, fields, methods, parent_class=None):
        self.name = name
        self.fields = fields
        self.methods = methods
        self.parent_class = parent_class
        
class PropertyAccessNode(ASTNode):
    def __init__(self, object_expr, property_name):
        self.object_expr = object_expr
        self.property_name = property_name
        
class PropertyAssignNode(ASTNode):
    def __init__(self, object_expr, property_name, value_expr, operation=TokenType.ASSIGN):
        self.object_expr = object_expr
        self.property_name = property_name
        self.value_expr = value_expr
        self.op = operation

class BooleanNode(ASTNode):
    def __init__(self, value: bool):
        self.value = value
        
class UnaryNode(ASTNode):
    def __init__(self, operation, value):
        self.operation = operation
        self.value = value
        
class WhileNode(ASTNode):
    def __init__(self, condition, body):
        self.condition = condition
        self.body = body
        
class BreakNode(ASTNode): pass

class ContinueNode(ASTNode): pass

class NullNode(ASTNode): pass

class DictionaryNode(ASTNode):
    def __init__(self, pairs):
        self.pairs = pairs
        
class TryCatchNode(ASTNode):
    def __init__(self, try_block, catch_var, catch_block):
        self.try_block = try_block
        self.catch_var = catch_var
        self.catch_block = catch_block
        
class ThrowNode(ASTNode):
    def __init__(self, expr):
        self.expr = expr
        
class IncludeNode(ASTNode):
    def __init__(self, path, alias=None):
        self.path = path
        
class ExtendsNode(ASTNode):
    def __init__(self, parent_class):
        self.parent_class = parent_class
        
class DeleteNode(ASTNode):
    def __init__(self, value):
        self.value = value