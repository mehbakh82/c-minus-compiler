#!/bin/bash

# Test script for Phase 2 Compiler
# Tests all test cases in phase2-tests directory

TEST_DIR="phase2-tests"
ORIGINAL_DIR=$(pwd)
PASSED=0
FAILED=0
TOTAL=0

echo "=========================================="
echo "Phase 2 Compiler Test Suite"
echo "=========================================="
echo ""

# Function to compare files (ignoring trailing whitespace)
compare_files() {
    local file1="$1"
    local file2="$2"
    local name="$3"
    
    # Remove trailing whitespace and compare
    diff -q <(sed 's/[[:space:]]*$//' "$file1") <(sed 's/[[:space:]]*$//' "$file2") > /dev/null 2>&1
    return $?
}

# Test each test case
for test_dir in "$TEST_DIR"/T*; do
    if [ -d "$test_dir" ]; then
        TEST_NAME=$(basename "$test_dir")
        TOTAL=$((TOTAL + 1))
        
        echo "Testing $TEST_NAME..."
        
        # Copy input.txt to current directory
        cp "$test_dir/input.txt" input.txt
        
        # Run compiler
        python3 compiler.py > /dev/null 2>&1
        
        # Check if compiler ran successfully
        if [ $? -ne 0 ]; then
            echo "  ❌ FAILED: Compiler crashed or produced errors"
            FAILED=$((FAILED + 1))
            continue
        fi
        
        # Compare output files
        ALL_PASS=true
        
        # Check parse_tree.txt
        if [ -f "parse_tree.txt" ] && [ -f "$test_dir/parse_tree.txt" ]; then
            if ! compare_files "parse_tree.txt" "$test_dir/parse_tree.txt" "parse_tree.txt"; then
                echo "  ❌ parse_tree.txt mismatch"
                ALL_PASS=false
            fi
        elif [ ! -f "parse_tree.txt" ] && [ -f "$test_dir/parse_tree.txt" ]; then
            echo "  ❌ parse_tree.txt missing"
            ALL_PASS=false
        fi
        
        # Check syntax_errors.txt
        if [ -f "syntax_errors.txt" ] && [ -f "$test_dir/syntax_errors.txt" ]; then
            if ! compare_files "syntax_errors.txt" "$test_dir/syntax_errors.txt" "syntax_errors.txt"; then
                echo "  ❌ syntax_errors.txt mismatch"
                ALL_PASS=false
            fi
        elif [ ! -f "syntax_errors.txt" ] && [ -f "$test_dir/syntax_errors.txt" ]; then
            echo "  ❌ syntax_errors.txt missing"
            ALL_PASS=false
        fi
        
        if [ "$ALL_PASS" = true ]; then
            echo "  ✅ PASSED"
            PASSED=$((PASSED + 1))
        else
            FAILED=$((FAILED + 1))
        fi
        
        echo ""
    fi
done

echo "=========================================="
echo "Test Results: $PASSED/$TOTAL passed, $FAILED/$TOTAL failed"
echo "=========================================="

# Cleanup
rm -f input.txt parse_tree.txt syntax_errors.txt

exit $FAILED

