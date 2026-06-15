# C-minus Compiler - Phase 2 (Parser)
# Main driver for Phase 2 assignment
# Predictive Recursive Descent Parser

# Student Name: Mehran Bakhtiari
# Student Number: 400104801

# References:
# - Lecture Note 4: Predictive Recursive Descent Parsing
# - Kenneth C. Louden, Compiler Construction: Principles and Practice, 1st Ed., PWS Pub. Co., 1997

from Parser import Parser

def main():
    parser = Parser()
    parser.parse()
    parser.save_outputs()

if __name__ == '__main__':
    main()

