#!/bin/bash

# Test script for Phase 1 Compiler
# Tests all test cases in phase1-tests directory

TEST_DIR="phase1-tests"
ORIGINAL_DIR=$(pwd)
PASSED=0
FAILED=0
TOTAL=0

echo "=========================================="
echo "Phase 1 Compiler Test Suite"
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
        
        # Check tokens.txt
        if [ -f "tokens.txt" ] && [ -f "$test_dir/tokens.txt" ]; then
            if ! compare_files "tokens.txt" "$test_dir/tokens.txt" "tokens.txt"; then
                echo "  ❌ tokens.txt mismatch"
                ALL_PASS=false
            fi
        elif [ ! -f "tokens.txt" ] && [ -f "$test_dir/tokens.txt" ]; then
            echo "  ❌ tokens.txt missing"
            ALL_PASS=false
        fi
        
        # Check symbol_table.txt
        if [ -f "symbol_table.txt" ] && [ -f "$test_dir/symbol_table.txt" ]; then
            if ! compare_files "symbol_table.txt" "$test_dir/symbol_table.txt" "symbol_table.txt"; then
                echo "  ❌ symbol_table.txt mismatch"
                ALL_PASS=false
            fi
        elif [ ! -f "symbol_table.txt" ] && [ -f "$test_dir/symbol_table.txt" ]; then
            echo "  ❌ symbol_table.txt missing"
            ALL_PASS=false
        fi
        
        # Check lexical_errors.txt
        if [ -f "lexical_errors.txt" ] && [ -f "$test_dir/lexical_errors.txt" ]; then
            if ! compare_files "lexical_errors.txt" "$test_dir/lexical_errors.txt" "lexical_errors.txt"; then
                echo "  ❌ lexical_errors.txt mismatch"
                ALL_PASS=false
            fi
        elif [ ! -f "lexical_errors.txt" ] && [ -f "$test_dir/lexical_errors.txt" ]; then
            echo "  ❌ lexical_errors.txt missing"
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
rm -f input.txt tokens.txt symbol_table.txt lexical_errors.txt

exit $FAILED

