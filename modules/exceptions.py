class LexerBaseException(BaseException):
    line: int
    column: int
    
    def __init__(self, token, line, column):
        self.token = token
        self.line = line
        self.column = column
        
    @property
    def location_string(self):
        return f'Line {self.line}, column {self.column},'

class UnknownTokenException(LexerBaseException):
    def __str__(self):
        return f'{self.location_string} unexpected token: {self.token}'
    
class UnfinishedStringLiteral(LexerBaseException):
    def __str__(self):
        return f'{self.location_string} unfinished string literal: [{self.token}]'

class EvaluatorBaseException(BaseException):
    pass

class DivisionByZeroException(EvaluatorBaseException):
    def __str__(self):
        return 'Division by zero detected, terminating evaluator'
    
class UnknownVariableException(EvaluatorBaseException):
    def __init__(self, variable_name, *args, **kwargs):
        self.variable_name = variable_name
        super().__init__(*args, **kwargs)
        
    def __str__(self):
        return f"Unknown variable detected: '{self.variable_name}'"
    
class IOException(BaseException):
    pass

class NoFileProvidedException(IOException):
    def __str__(self):
        return 'No file provided to IO Handler'
    
class TooManyFilesException(IOException):
    def __str__(self):
        return 'Too many files provided to IO Handler'
    
class IncorrectFileTypeException(IOException):
    filetype: str
    
    def __init__(self, filetype):
        self.filetype = filetype
        
    def __str__(self):
        return f"Cannot read file type '{self.filetype}'"

class CannotOpenFileException(IOException):
    traceback: str
    
    def __init__(self, trace):
        self.traceback = trace
        
    def __str__(self):
        return f'Cannot open file, due to error {self.traceback}'
    
class Signal(Exception): pass

class ReturnSignal(Signal):
    def __init__(self, value):
        self.value = value
        
class BreakSignal(Signal): pass

class ContinueSignal(Signal): pass

class LangRuntimeError(Exception):
    def __init__(self, value):
        self.value = value
        
class IncludeNonStringException(BaseException):
    def __init__(self, value):
        self.value = value
        
    def __str__(self):
        return f'Failed to include {self.value} as it is not a string literal'
    
class CannotLoadIncludeException(BaseException):
    def __init__(self, path):
        self.path = path
        
    def __str__(self):
        return f'Failed to include, could not resolve {self.path}'