from .token import Token, TokenType, KeywordMap
from typing import List
from .exceptions import UnknownTokenException, IncludeNonStringException
from pathlib import Path

from .ast import (
    AssignmentNode,
    BinaryOperationNode,
    VariableNode,
    NumberNode,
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
    Parameter,
    DictionaryNode,
    TryCatchNode,
    ThrowNode,
    IncludeNode,
    DeleteNode
)

class Parser:
    tokens: list
    pos: int
    initial_path: str
    
    def __init__(self, tokens: List[Token], initial_path: str | Path = None):
        self.tokens = tokens
        self.pos = 0
        
        if initial_path is not None:
            if isinstance(initial_path, str):
                initial_path = Path(initial_path).parent
        self.initial_path = initial_path

    @property
    def current_keyword(self):
        return self.current.value in KeywordMap

    @property
    def current(self):
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        
    @property
    def next(self):
        return self.tokens[self.pos + 1] if self.pos + 1 < len(self.tokens) else self.tokens[-1]
        

    def consume(self, expected_type=None):
        token = self.current
        if expected_type and token.t_type != expected_type:
            raise SyntaxError(f'Expected {expected_type}, got {token.t_type}')
        self.pos += 1
        return token

    def parse(self):
        statements = []
        while self.current and self.current.t_type != TokenType.END_OF_FILE:
            statements.append(self.statement())
        return statements
    
    def parse_include(self):
        self.consume(TokenType.INCLUDE)
        
        if self.current.t_type != TokenType.STRING_LITERAL:
            raise IncludeNonStringException(value = self.next.lexeme)
        
        relative = self.current.lexeme[0] == '.'
        
        module: Token = self.consume(TokenType.STRING_LITERAL)
        
        if relative:
            module_path = Path(module.lexeme)
            module.lexeme = str((self.initial_path / module_path).resolve())
        
        if self.current.t_type == TokenType.AS:
            self.consume(TokenType.AS)
            alias = self.consume(TokenType.IDENTIFIER).lexeme
            return IncludeNode(module, alias)
        
        return IncludeNode(module)
        

    def statement(self):        
        match (self.current.t_type):
            case (TokenType.THROW):
                return self.parse_throw()
                
            case (TokenType.FUNCTION):
                return self.parse_function()
            
            case (TokenType.IF):
                return self.parse_if()
            
            case (TokenType.INCLUDE):
                return self.parse_include()
            
            case (TokenType.RETURN):
                self.consume(TokenType.RETURN)
                return ReturnNode(self.expression())
            
            case (TokenType.FOR):
                return self.parse_for()
            
            case (TokenType.WHILE):
                return self.parse_while()
            
            case (TokenType.BREAK):
                self.consume(TokenType.BREAK)
                return BreakNode()
            
            case (TokenType.CONTINUE):
                self.consume(TokenType.CONTINUE)
                return ContinueNode()
            
            case (TokenType.IDENTIFIER):
                if self.next.t_type in {
                    TokenType.ASSIGN,
                    TokenType.PLUS_EQUAL,
                    TokenType.MINUS_EQUAL,
                    TokenType.STAR_EQUAL,
                    TokenType.SLASH_EQUAL
                }:
                    name = self.consume(TokenType.IDENTIFIER).lexeme
                    op = self.consume().t_type
                    expr = self.expression()
                    return AssignmentNode(name, expr, op)
                
            case (TokenType.CLASS):
                return self.parse_class_declaration()
                
        expr = self.expression()

        if isinstance(expr, PropertyAccessNode) and self.current.t_type in {
            TokenType.ASSIGN,
            TokenType.PLUS_EQUAL,
            TokenType.MINUS_EQUAL,
            TokenType.STAR_EQUAL,
            TokenType.SLASH_EQUAL
        }:
            op = self.consume().t_type
            value = self.expression()
            return PropertyAssignNode(expr.object_expr, expr.property_name, value, op)
        
        if isinstance(expr, VariableNode) and self.current.t_type in {
            TokenType.ASSIGN,
            TokenType.PLUS_EQUAL,
            TokenType.MINUS_EQUAL,
            TokenType.STAR_EQUAL,
            TokenType.SLASH_EQUAL
        }:
            op = self.consume().t_type
            value = self.expression()
            return AssignmentNode(expr.name, value, op)
        
        if isinstance(expr, IndexListNode) and self.current.t_type in {
            TokenType.ASSIGN,
            TokenType.PLUS_EQUAL,
            TokenType.MINUS_EQUAL,
            TokenType.STAR_EQUAL,
            TokenType.SLASH_EQUAL
        }:
            op = self.consume().t_type
            value = self.expression()
            return PropertyAssignNode(expr.object_expr, expr.index, value, op)

        return expr
    
    def parse_extends(self):
        self.consume(TokenType.EXTENDS)
        parent_class = self.consume(TokenType.IDENTIFIER).lexeme
        return parent_class
        
    
    def parse_class_declaration(self):
        self.consume(TokenType.CLASS)
        name = self.consume(TokenType.IDENTIFIER).lexeme
        
        if self.current.t_type == TokenType.EXTENDS:
            parent_class_name = self.parse_extends()
            parent_class = VariableNode(parent_class_name)
        else:
            parent_class = NullNode()
        
        self.consume(TokenType.LEFT_BRACE)

        fields = dict()
        methods = []

        while self.current.t_type != TokenType.RIGHT_BRACE:
            if self.current.t_type == TokenType.FUNCTION:
                method = self.parse_function()
                methods.append(method)
                
            elif self.current.t_type == TokenType.IDENTIFIER:    
                if (self.next.t_type == TokenType.ASSIGN):
                    expr = self.statement()
                    fields.update({expr.name: expr.expr})
                    continue
                
                field_name = self.consume(TokenType.IDENTIFIER).lexeme
                fields[field_name] = NullNode()
                
            else:
                raise SyntaxError(f"Unexpected token in class body: {self.current.t_type} ({self.current.lexeme})")

        self.consume(TokenType.RIGHT_BRACE)
        return ClassDeclarationNode(name, fields, methods, parent_class)

    def parse_throw(self):
        self.consume(TokenType.THROW)
        expr = self.expression()
        return ThrowNode(expr)

    def parse_primary(self):
        node = self.factor()

        while self.current and self.current.t_type == TokenType.DOT:
            self.consume(TokenType.DOT)
            property_token = self.consume(TokenType.IDENTIFIER)
            node = PropertyAccessNode(node, property_token.lexeme)

        return node
    
    def parse_if(self):
        self.consume(TokenType.IF)
        self.consume(TokenType.LEFT_PARENTHESIS)
        condition = self.expression()
        self.consume(TokenType.RIGHT_PARENTHESIS)

        self.consume(TokenType.LEFT_BRACE)
        then_branch = []
        while self.current.t_type != TokenType.RIGHT_BRACE:
            then_branch.append(self.statement())
        self.consume(TokenType.RIGHT_BRACE)

        else_branch = None
        if self.current.t_type == TokenType.ELSE:
            self.consume(TokenType.ELSE)
            self.consume(TokenType.LEFT_BRACE)
            else_branch = []
            while self.current.t_type != TokenType.RIGHT_BRACE:
                else_branch.append(self.statement())
            self.consume(TokenType.RIGHT_BRACE)

        return IfNode(condition, then_branch, else_branch)
    
    def parse_for(self):
        self.consume(TokenType.FOR)
        self.consume(TokenType.LEFT_PARENTHESIS)
        target = self.term()
        self.consume(TokenType.IN)
        iterable = self.expression()
        self.consume(TokenType.RIGHT_PARENTHESIS)
        self.consume(TokenType.LEFT_BRACE)
        body = []
        while self.current.t_type != TokenType.RIGHT_BRACE:
            body.append(self.statement())
        self.consume(TokenType.RIGHT_BRACE)
        
        return ForNode(body=body, iterable=iterable, target=target)
    
    def parse_while(self):
        self.consume(TokenType.WHILE)
        self.consume(TokenType.LEFT_PARENTHESIS)
        condition = self.expression()
        self.consume(TokenType.RIGHT_PARENTHESIS)
        self.consume(TokenType.LEFT_BRACE)
        body = []
        
        while self.current.t_type != TokenType.RIGHT_BRACE:
            body.append(self.statement())
        self.consume(TokenType.RIGHT_BRACE)
        return WhileNode(condition, body)

    def expression(self):
        node = self.term()
        while self.current.t_type in (
            TokenType.GRE_EQ, 
            TokenType.LE_EQ, 
            TokenType.LESS_THAN, 
            TokenType.GREATER_THAN,
            TokenType.PLUS, 
            TokenType.MINUS,
            TokenType.NOT_EQUAL,
            TokenType.EQUAL, 
            TokenType.IN,
            TokenType.AND,
            TokenType.OR,
            TokenType.INSTANCE_OF,
            TokenType.IS
            ):
            op = self.consume()
            right = self.expression()
            node = BinaryOperationNode(node, op, right)
        return node

    def term(self):
        node = self.factor()
        while self.current.t_type in (TokenType.STAR, TokenType.SLASH):
            op = self.consume()
            right = self.factor()
            node = BinaryOperationNode(node, op, right)
        return node

    def parse_parameters(self):
        params = []
        if self.current.t_type == TokenType.RIGHT_PARENTHESIS:
            return params

        while True:
            if self.current.t_type != TokenType.IDENTIFIER:
                raise SyntaxError(f"Expected parameter name, got {self.current.t_type}")
            param_name = self.consume(TokenType.IDENTIFIER).lexeme
            params.append(param_name)

            if self.current.t_type == TokenType.COMMA:
                self.consume(TokenType.COMMA)
            else:
                break
        return params
    
    def parse_parameters(self):
        params = []
        if self.current.t_type == TokenType.RIGHT_PARENTHESIS:
            return params

        while True:
            if self.current.t_type != TokenType.IDENTIFIER:
                raise SyntaxError(f"Expected parameter name, got {self.current.t_type}")

            param_name = self.consume(TokenType.IDENTIFIER).lexeme

            default_expr = None
            if self.current.t_type == TokenType.ASSIGN:
                self.consume(TokenType.ASSIGN)
                default_expr = self.expression()

            params.append(Parameter(param_name, default_expr))

            if self.current.t_type == TokenType.COMMA:
                self.consume(TokenType.COMMA)
            else:
                break

        return params


    def parse_function(self):
        self.consume(TokenType.FUNCTION)
        name = self.consume(TokenType.IDENTIFIER).lexeme
        self.consume(TokenType.LEFT_PARENTHESIS)
        parameters = self.parse_parameters()
        self.consume(TokenType.RIGHT_PARENTHESIS)

        self.consume(TokenType.LEFT_BRACE)
        body = []
        while self.current.t_type != TokenType.RIGHT_BRACE:
            stmt = self.statement()
            body.append(stmt)
        self.consume(TokenType.RIGHT_BRACE)

        return FunctionDeclarationNode(name, parameters, body)
    
    def parse_function_call(self, callee_expr):
        self.consume(TokenType.LEFT_PARENTHESIS)
        arguments = []

        if self.current.t_type != TokenType.RIGHT_PARENTHESIS:
            while True:
                arguments.append(self.expression())
                if self.current.t_type == TokenType.COMMA:
                    self.consume(TokenType.COMMA)
                else:
                    break

        self.consume(TokenType.RIGHT_PARENTHESIS)
        return FunctionCallNode(callee_expr, arguments)
    
    def parse_function_call(self, callee_expr):
        self.consume(TokenType.LEFT_PARENTHESIS)

        positional_args = []
        named_args = {}

        if self.current.t_type != TokenType.RIGHT_PARENTHESIS:
            while True:
                if self.current.t_type == TokenType.IDENTIFIER and self.next.t_type == TokenType.ASSIGN:
                    arg_name = self.consume(TokenType.IDENTIFIER).lexeme
                    self.consume(TokenType.ASSIGN)
                    expr = self.expression()
                    if arg_name in named_args:
                        raise SyntaxError(f"Duplicate named argument '{arg_name}'")
                    named_args[arg_name] = expr
                else:
                    if named_args:
                        raise SyntaxError("Positional arguments cannot follow named arguments")
                    positional_args.append(self.expression())

                if self.current.t_type == TokenType.COMMA:
                    self.consume(TokenType.COMMA)
                else:
                    break

        self.consume(TokenType.RIGHT_PARENTHESIS)
        return FunctionCallNode(callee_expr, positional_args, named_args)

    
    def parse_list(self):
        l = []
        self.consume(TokenType.LEFT_BRACKET)
        
        while (self.current.t_type != TokenType.RIGHT_BRACKET):
            l.append(self.expression())
            
            if self.current.t_type == TokenType.COMMA:
                self.consume(TokenType.COMMA)
            else:
                break
        self.consume(TokenType.RIGHT_BRACKET)
        return ListNode(elements=l)
    
    def parse_iterable_index(self, object_expr):
        self.consume(TokenType.LEFT_BRACKET)
        index_expr = self.expression()
        self.consume(TokenType.RIGHT_BRACKET)
        return IndexListNode(object_expr, index_expr)
    
    def parse_try(self):
        self.consume(TokenType.TRY)
        self.consume(TokenType.LEFT_BRACE)
        try_block = []
        while self.current.t_type != TokenType.RIGHT_BRACE:
            try_block.append(self.statement())
        self.consume(TokenType.RIGHT_BRACE)

        catch_block = None
        catch_var = None
        if self.current.t_type == TokenType.CATCH:
            self.consume(TokenType.CATCH)
            
            if self.current.t_type == TokenType.LEFT_PARENTHESIS:
                self.consume(TokenType.LEFT_PARENTHESIS)
                catch_var = self.consume(TokenType.IDENTIFIER).lexeme
                self.consume(TokenType.RIGHT_PARENTHESIS)
            self.consume(TokenType.LEFT_BRACE)
            catch_block = []
            while self.current.t_type != TokenType.RIGHT_BRACE:
                catch_block.append(self.statement())
            self.consume(TokenType.RIGHT_BRACE)

        return TryCatchNode(try_block, catch_var, catch_block)

    
    def finish_postfix_chain(self, node):
        while True:
            if self.current.t_type == TokenType.DOT:
                self.consume(TokenType.DOT)
                property_name = self.consume(TokenType.IDENTIFIER).lexeme
                node = PropertyAccessNode(node, property_name)

            elif self.current.t_type == TokenType.LEFT_PARENTHESIS:
                node = self.parse_function_call(node)

            elif self.current.t_type == TokenType.LEFT_BRACKET:
                node = self.parse_iterable_index(node)

            else:
                break

        return node
    
    def parse_dict(self):
        self.consume(TokenType.LEFT_BRACE)
        pairs = []

        if self.current.t_type != TokenType.RIGHT_BRACE:
            while True:
                key = self.expression()
                self.consume(TokenType.COLON)
                value = self.expression()
                pairs.append((key, value))

                if self.current.t_type == TokenType.COMMA:
                    self.consume(TokenType.COMMA)
                else:
                    break

        self.consume(TokenType.RIGHT_BRACE)
        return DictionaryNode(pairs)
    
    def parse_delete(self):
        self.consume(TokenType.DELETE)
        name = self.consume(TokenType.IDENTIFIER).lexeme
        return DeleteNode(name)

    def factor(self):
        token_type, token_value = self.current.t_type, self.current.lexeme

        match (token_type):
            case TokenType.LEFT_BRACE:
                return self.parse_dict()
            
            case TokenType.TRY: 
                return self.parse_try()
            
            case TokenType.NOT:
                operation = self.current
                self.consume(TokenType.NOT)
                value = self.factor()
                return UnaryNode(operation, value)
            
            case TokenType.MINUS:
                operation = self.current
                self.consume(TokenType.MINUS)
                value = self.factor()
                return UnaryNode(operation, value)
            
            case TokenType.NUMBER_LITERAL:
                self.consume()
                return NumberNode(token_value)

            case TokenType.STRING_LITERAL:
                self.consume()
                return StringNode(token_value)

            case TokenType.IDENTIFIER:
                name = self.consume().lexeme
                node = VariableNode(name)
                return self.finish_postfix_chain(node)

            case TokenType.LEFT_PARENTHESIS:
                self.consume()
                expr = self.expression()
                self.consume(TokenType.RIGHT_PARENTHESIS)
                return expr

            case TokenType.LEFT_BRACKET:
                return self.parse_list()
            
            case (TokenType.TRUE):
                self.consume(TokenType.TRUE)
                return BooleanNode(True)
            
            case (TokenType.FALSE):
                self.consume(TokenType.FALSE)
                return BooleanNode(False)
            
            case (TokenType.NULL):
                self.consume(TokenType.NULL)
                return NullNode()
            
            case (TokenType.DELETE):
                return self.parse_delete()

            case _:
                raise UnknownTokenException(token_value, self.current.line, self.current.column)
