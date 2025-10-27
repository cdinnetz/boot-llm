from functions.run_python_file import run_python_file

# Test 1: Run main.py without args (should show usage)
print("Test 1: main.py without args")
print(run_python_file("calculator", "main.py"))
print()

# Test 2: Run main.py with calculation
print("Test 2: main.py with '3 + 5'")
print(run_python_file("calculator", "main.py", ["3 + 5"]))
print()

# Test 3: Run tests.py
print("Test 3: tests.py")
print(run_python_file("calculator", "tests.py"))
print()

# Test 4: Try to run file outside working directory
print("Test 4: ../main.py (should error)")
print(run_python_file("calculator", "../main.py"))
print()

# Test 5: Non-existent file
print("Test 5: nonexistent.py (should error)")
print(run_python_file("calculator", "nonexistent.py"))
print()

# Test 6: Not a Python file
print("Test 6: lorem.txt (should error)")
print(run_python_file("calculator", "lorem.txt"))