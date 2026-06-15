# C-minus Compiler - Phase 1 (Scanner)
# Main driver for Phase 1 assignment

# Student Name: Mehran Bakhtiari
# Student Number: 400104801

from Scanner import Scanner, KEYWORDS

def main():
    scanner = Scanner()
    
    # Initialize symbol table with keywords (sorted alphabetically)
    symbol_table = {}
    for keyword in KEYWORDS:
        symbol_table[keyword] = None  # Keywords don't have lexemes in symbol table
    
    # Track tokens and errors
    tokens_by_line = {}  # line_number -> list of (token_type, token_string)
    errors = []  # list of (line_number, error_string, error_message)
    identifiers_seen = set()  # Track unique identifiers
    
    # Main loop: get tokens until EOF
    while True:
        token_result = scanner.get_next_token()
        
        token_type = token_result[0]
        token_string = token_result[1]
        
        # Handle EOF
        if token_type == 'EOF':
            break
        
        # Handle errors
        if token_type == 'ERROR':
            error_string = token_result[1]
            error_message = token_result[2]
            # Line number is always the last element for errors
            error_line = token_result[-1] if len(token_result) > 3 else scanner.lineno
            
            # Check if this is an unclosed comment error
            if 'Open comment' in error_message:
                errors.append((error_line, error_string, error_message))
                # After unclosed comment, skip all subsequent tokens and errors
                continue
            
            # For other errors: if we're already in an unclosed comment, skip this error
            if scanner.in_unclosed_comment:
                continue
            
            errors.append((error_line, error_string, error_message))
            continue
        
        # Skip comments and whitespace (they're not recorded)
        if token_type == 'COMMENT' or token_type == 'WHITESPACE':
            continue
        
        # Get line number from token result (third element for regular tokens)
        current_line = token_result[2] if len(token_result) > 2 else scanner.lineno
        
        # In panic mode after unclosed comment: skip all tokens after the unclosed comment
        # Once a comment is unclosed, we should not generate any more tokens
        if scanner.in_unclosed_comment:
            # Skip all tokens after unclosed comment
            continue
        
        # Record token (even in panic mode after unclosed comment, we still generate tokens)
        if current_line not in tokens_by_line:
            tokens_by_line[current_line] = []
        tokens_by_line[current_line].append((token_type, token_string))
        
        # Add identifier to symbol table (but not if we're in an unclosed comment)
        if token_type == 'ID' and not scanner.in_unclosed_comment:
            if token_string not in identifiers_seen:
                identifiers_seen.add(token_string)
    
    # Write tokens.txt
    with open('tokens.txt', 'w') as f:
        sorted_lines = sorted(tokens_by_line.keys())
        for line_num in sorted_lines:
            line_tokens = tokens_by_line[line_num]
            f.write(f"{line_num}.\t")
            for token_type, token_string in line_tokens:
                f.write(f"({token_type}, {token_string}) ")
            f.write("\n")
    
    # Write symbol_table.txt
    # Format: keywords first (sorted), then identifiers (sorted)
    sorted_keywords = sorted(KEYWORDS, key=str.lower)
    sorted_identifiers = sorted(identifiers_seen, key=str.lower)
    all_symbols = sorted_keywords + sorted_identifiers
    
    with open('symbol_table.txt', 'w') as f:
        for idx, symbol in enumerate(all_symbols, 1):
            f.write(f"{idx}.\t{symbol}\n")
    
    # Write lexical_errors.txt
    with open('lexical_errors.txt', 'w') as f:
        if not errors:
            f.write("No lexical errors found.\n")
        else:
            # Group errors by line number
            errors_by_line = {}
            for line_num, error_str, error_msg in errors:
                if line_num not in errors_by_line:
                    errors_by_line[line_num] = []
                errors_by_line[line_num].append((error_str, error_msg))
            
            # Write errors sorted by line number
            for line_num in sorted(errors_by_line.keys()):
                line_errors = errors_by_line[line_num]
                f.write(f"{line_num}.\t")
                error_parts = []
                for error_str, error_msg in line_errors:
                    error_parts.append(f"({error_str}, {error_msg})")
                f.write(" ".join(error_parts))
                f.write("\n")

if __name__ == '__main__':
    main()

