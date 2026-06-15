#!/bin/bash

# Test a single test case
# Usage: ./test_single.sh T01

if [ -z "$1" ]; then
    echo "Usage: ./test_single.sh <test_name>"
    echo "Example: ./test_single.sh T01"
    exit 1
fi

TEST_NAME="$1"
TEST_DIR="phase1-tests/$TEST_NAME"

if [ ! -d "$TEST_DIR" ]; then
    echo "Error: Test directory $TEST_DIR not found"
    exit 1
fi

echo "Testing $TEST_NAME..."
echo ""

# Copy input.txt
cp "$TEST_DIR/input.txt" input.txt

# Run compiler
echo "Running compiler..."
python3 compiler.py

if [ $? -ne 0 ]; then
    echo "❌ Compiler failed!"
    exit 1
fi

echo ""
echo "Comparing outputs..."
echo ""

# Compare tokens.txt
echo "=== tokens.txt ==="
if [ -f "tokens.txt" ] && [ -f "$TEST_DIR/tokens.txt" ]; then
    if diff -q tokens.txt "$TEST_DIR/tokens.txt" > /dev/null 2>&1; then
        echo "✅ tokens.txt matches"
    else
        echo "❌ tokens.txt differs:"
        diff -u "$TEST_DIR/tokens.txt" tokens.txt | head -20
    fi
else
    echo "❌ tokens.txt file missing"
fi
echo ""

# Compare symbol_table.txt
echo "=== symbol_table.txt ==="
if [ -f "symbol_table.txt" ] && [ -f "$TEST_DIR/symbol_table.txt" ]; then
    if diff -q symbol_table.txt "$TEST_DIR/symbol_table.txt" > /dev/null 2>&1; then
        echo "✅ symbol_table.txt matches"
    else
        echo "❌ symbol_table.txt differs:"
        diff -u "$TEST_DIR/symbol_table.txt" symbol_table.txt | head -20
    fi
else
    echo "❌ symbol_table.txt file missing"
fi
echo ""

# Compare lexical_errors.txt
echo "=== lexical_errors.txt ==="
if [ -f "lexical_errors.txt" ] && [ -f "$TEST_DIR/lexical_errors.txt" ]; then
    if diff -q lexical_errors.txt "$TEST_DIR/lexical_errors.txt" > /dev/null 2>&1; then
        echo "✅ lexical_errors.txt matches"
    else
        echo "❌ lexical_errors.txt differs:"
        diff -u "$TEST_DIR/lexical_errors.txt" lexical_errors.txt | head -20
    fi
else
    echo "❌ lexical_errors.txt file missing"
fi
echo ""

# Cleanup
# Uncomment the next line if you want to auto-cleanup
# rm -f input.txt tokens.txt symbol_table.txt lexical_errors.txt

