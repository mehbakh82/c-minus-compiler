# Scanner for C-minus Compiler - Phase 2
# Adapted from Phase 1 for use with Predictive Recursive Descent Parser

# Define symbols
SYMBOLS = [';', ':', ',', '[', ']', '(', ')', '{', '}', '+', '-', '*', '/', '=', '<']

# Define whitespace characters
WHITESPACE = [' ', '\n', '\r', '\t', '\v', '\f']

# Define keywords (Phase 2 grammar includes: break, else, for, if, int, return, void)
KEYWORDS = ['break', 'else', 'for', 'if', 'int', 'return', 'void']

class Scanner:
    def __init__(self):
        try:
            with open('input.txt', 'r') as f:
                self.input = f.read()
        except FileNotFoundError:
            self.input = ""
        except Exception as e:
            self.input = ""
        
        self.index = 0
        self.lineno = 1
        self.in_comment = False
        self.in_unclosed_comment = False
        self.unclosed_comment_start_line = None
    
    def _get_line_number_at_index(self, idx):
        """Calculate line number at given index position in input."""
        if idx >= len(self.input):
            return self.input[:len(self.input)].count('\n') + 1
        return self.input[:idx].count('\n') + 1
        
    def get_next_token(self):
        """
        Returns the next token as a tuple (Token Type, Token String, Line Number).
        Returns ('EOF', '$', line_number) when end of file is reached.
        For errors, returns (Token Type, Token String, Error Message, Line Number).
        """
        while True:
            # Check for EOF
            if self.index >= len(self.input):
                return ('EOF', '$', self.lineno)
            
            current_char = self.input[self.index]
            
            # Update line number for newline
            if current_char == '\n':
                self.lineno += 1
            
            # Skip whitespace
            if current_char in WHITESPACE:
                self.index += 1
                continue
            
            # Capture line number where token starts (after skipping whitespace)
            token_start_line = self.lineno
            
            # Handle numbers
            if current_char.isdigit():
                return self._scan_number(token_start_line)
            
            # Handle identifiers and keywords (start with letter or underscore)
            if current_char.isalpha() or current_char == '_':
                return self._scan_identifier_or_keyword(token_start_line)
            
            # Check for stray closing comment */ (must check before handling * as symbol)
            if current_char == '*' and self.index + 1 < len(self.input) and self.input[self.index + 1] == '/':
                self.index += 2
                return ('ERROR', '*/', 'Stray closing comment', token_start_line)
            
            # Handle comments
            if current_char == '/':
                result = self._scan_comment_or_divide(token_start_line)
                if result is not None:
                    return result
                continue
            
            # Handle symbols
            if current_char in SYMBOLS:
                return self._scan_symbol(token_start_line)
            
            # Handle illegal characters
            error_string = current_char
            self.index += 1
            return ('ERROR', error_string, 'Illegal character', token_start_line)
    
    def _scan_number(self, start_line):
        """Scan a number token, checking for leading zeros and malformed numbers."""
        num_str = ''
        
        # Check for leading zero
        if self.index < len(self.input) and self.input[self.index] == '0':
            num_str = '0'
            self.index += 1
            
            # If there are more digits after 0, it's a leading zero error
            if self.index < len(self.input) and self.input[self.index].isdigit():
                # Collect all digits and any following invalid characters
                while self.index < len(self.input) and (self.input[self.index].isdigit() or 
                                                         self.input[self.index].isalpha() or
                                                         (self.input[self.index] not in SYMBOLS and 
                                                          self.input[self.index] not in WHITESPACE and
                                                          self.input[self.index] != '/')):
                    num_str += self.input[self.index]
                    self.index += 1
                return ('ERROR', num_str, 'Malformed number', start_line)
            
            # Just '0' is valid
            return ('NUM', '0', start_line)
        
        # Scan digits
        while self.index < len(self.input) and self.input[self.index].isdigit():
            num_str += self.input[self.index]
            self.index += 1
        
        # Check for malformed number (digit followed by letter or invalid char)
        if self.index < len(self.input):
            next_char = self.input[self.index]
            if next_char.isalpha() or (next_char not in SYMBOLS and 
                                      next_char not in WHITESPACE and 
                                      next_char != '/'):
                # Collect the invalid part
                error_str = num_str
                while self.index < len(self.input) and (self.input[self.index].isalpha() or
                                                         (self.input[self.index] not in SYMBOLS and 
                                                          self.input[self.index] not in WHITESPACE and
                                                          self.input[self.index] != '/')):
                    error_str += self.input[self.index]
                    self.index += 1
                return ('ERROR', error_str, 'Malformed number', start_line)
        
        return ('NUM', num_str, start_line)
    
    def _scan_identifier_or_keyword(self, start_line):
        """Scan an identifier or keyword."""
        id_str = ''
        
        # First character must be letter or underscore
        if self.index < len(self.input):
            if self.input[self.index].isdigit():
                # Identifier starting with digit is invalid
                error_str = self.input[self.index]
                self.index += 1
                return ('ERROR', error_str, 'Invalid identifier start', start_line)
            
            id_str += self.input[self.index]
            self.index += 1
        
        # Continue scanning identifier characters
        while self.index < len(self.input):
            char = self.input[self.index]
            if char.isalnum() or char == '_':
                id_str += char
                self.index += 1
            elif char in SYMBOLS or char in WHITESPACE or char == '/':
                break
            else:
                # Invalid character encountered
                illegal_chars = char
                self.index += 1
                
                # Special case: if we hit @, collect the following identifier as part of error
                if char == '@':
                    while self.index < len(self.input):
                        next_char = self.input[self.index]
                        if next_char.isalnum() or next_char == '_':
                            illegal_chars += next_char
                            self.index += 1
                        else:
                            break
                    error_str = id_str + illegal_chars
                    return ('ERROR', error_str, 'Illegal character', start_line)
                
                # For other illegal characters, collect consecutive illegal/symbol chars
                while self.index < len(self.input):
                    next_char = self.input[self.index]
                    if next_char in WHITESPACE:
                        break
                    if next_char in [')', ']', '}', ';', ',']:
                        break
                    if next_char in SYMBOLS:
                        break
                    if (next_char.isalpha() or next_char == '_') and len(illegal_chars) > 0:
                        prev_char = illegal_chars[-1]
                        if not (prev_char.isalnum() or prev_char == '_'):
                            illegal_chars += next_char
                            self.index += 1
                            continue
                    illegal_chars += next_char
                    self.index += 1
                error_str = id_str + illegal_chars
                return ('ERROR', error_str, 'Illegal character', start_line)
        
        # Check if it's a keyword
        if id_str in KEYWORDS:
            return ('KEYWORD', id_str, start_line)
        else:
            return ('ID', id_str, start_line)
    
    def _scan_symbol(self, start_line):
        """Scan a symbol token."""
        char = self.input[self.index]
        
        # Handle '=' which might be '==' or '='
        if char == '=':
            self.index += 1
            if self.index < len(self.input) and self.input[self.index] == '=':
                self.index += 1
                return ('SYMBOL', '==', start_line)
            else:
                return ('SYMBOL', '=', start_line)
        
        # Handle '<' (single character symbol)
        if char == '<':
            self.index += 1
            return ('SYMBOL', '<', start_line)
        
        # Handle other single character symbols
        self.index += 1
        return ('SYMBOL', char, start_line)
    
    def _scan_comment_or_divide(self, start_line):
        """
        Handle comments (// and /* */) or division operator.
        Returns None for comments (they should be skipped),
        or a token for division operator.
        """
        if self.index + 1 >= len(self.input):
            # Just '/' at end of file
            self.index += 1
            return ('SYMBOL', '/', start_line)
        
        next_char = self.input[self.index + 1]
        
        # Single line comment //
        if next_char == '/':
            self.index += 2
            # Skip until newline, \f, or EOF
            while self.index < len(self.input):
                char = self.input[self.index]
                if char == '\n' or char == '\f':
                    break
                self.index += 1
            if self.index < len(self.input) and self.input[self.index] == '\n':
                self.lineno += 1
                self.index += 1
            return None  # Comment, skip it
        
        # Multi-line comment /* */
        if next_char == '*':
            self.index += 2  # Skip '/*'
            comment_start_line = start_line
            comment_content = ''
            saved_index = self.index
            
            max_comment_scan = min(self.index + 1000, len(self.input))
            
            while self.index < max_comment_scan:
                char = self.input[self.index]
                
                # Check for comment end */
                if char == '*' and self.index + 1 < len(self.input) and self.input[self.index + 1] == '/':
                    self.index += 2  # Skip '*/'
                    self.in_unclosed_comment = False
                    return None  # Comment closed, skip it
                
                # Track newlines in comment
                if char == '\n':
                    self.lineno += 1
                
                comment_content += char
                self.index += 1
                
                if len(comment_content) > 7:
                    comment_content = comment_content[:7]
            
            # Didn't find comment end
            error_str = '/*' + comment_content
            if len(comment_content) >= 7:
                error_str += '...'
            self.index = saved_index
            self.lineno = self._get_line_number_at_index(self.index)
            self.in_unclosed_comment = True
            self.unclosed_comment_start_line = comment_start_line
            return ('ERROR', error_str, 'Open comment at EOF', comment_start_line)
        
        # Regular division operator
        self.index += 1
        return ('SYMBOL', '/', start_line)

