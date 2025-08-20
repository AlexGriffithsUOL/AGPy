import pathlib
from modules.exceptions import NoFileProvidedException, TooManyFilesException, IncorrectFileTypeException, CannotOpenFileException
from traceback import format_exc

GLOBAL_FILE_EXTENSION = '.ajg'

class InputHandler:
    file_extension: str
    location: str
    content: str
    
    def __init__(self, fp: str | pathlib.Path | None = None, raw_file: str | bytes = None):
        if fp is None and raw_file is None:
            raise NoFileProvidedException()
        
        if fp is not None and raw_file is not None:
            raise TooManyFilesException()
        
        if fp is not None:
            if isinstance(fp, pathlib.Path):
                fp = str(fp)
                
            extension = fp[-4:]
            if extension != GLOBAL_FILE_EXTENSION:
                raise IncorrectFileTypeException(extension)
            
            self.location = fp
            self.content = self.load_script()
            
        if raw_file is not None:
            if isinstance(raw_file, bytes):
                raw_file = raw_file.decode('utf-8')
            self.content = raw_file

    def load_script(self):
        try:
            file = open(self.location, 'r')
            content = file.read()
            file.close()
            return content
        except Exception as err:
            trace = format_exc()
            raise CannotOpenFileException(trace)