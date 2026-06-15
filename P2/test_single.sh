#!/bin/bash

# Test a single test case
# Usage: ./test_single.sh T01

if [ -z "$1" ]; then
    echo "Usage: ./test_single.sh <test_name>"
    echo "Example: ./test_single.sh T01"
    exit 1
fi

TEST_NAME="$1"
TEST_DIR="phase2-tests/$TEST_NAME"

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

# Compare parse_tree.txt
echo "=== parse_tree.txt ==="
if [ -f "parse_tree.txt" ] && [ -f "$TEST_DIR/parse_tree.txt" ]; then
    if diff -q parse_tree.txt "$TEST_DIR/parse_tree.txt" > /dev/null 2>&1; then
        echo "✅ parse_tree.txt matches"
    else
        echo "❌ parse_tree.txt differs:"
        diff -u "$TEST_DIR/parse_tree.txt" parse_tree.txt | head -20
    fi
else
    echo "❌ parse_tree.txt file missing"
fi
echo ""

# Compare syntax_errors.txt
echo "=== syntax_errors.txt ==="
if [ -f "syntax_errors.txt" ] && [ -f "$TEST_DIR/syntax_errors.txt" ]; then
    if diff -q syntax_errors.txt "$TEST_DIR/syntax_errors.txt" > /dev/null 2>&1; then
        echo "✅ syntax_errors.txt matches"
    else
        echo "❌ syntax_errors.txt differs:"
        diff -u "$TEST_DIR/syntax_errors.txt" syntax_errors.txt | head -20
    fi
else
    echo "❌ syntax_errors.txt file missing"
fi
echo ""

# Cleanup
# Uncomment the next line if you want to auto-cleanup
# rm -f input.txt parse_tree.txt syntax_errors.txt

