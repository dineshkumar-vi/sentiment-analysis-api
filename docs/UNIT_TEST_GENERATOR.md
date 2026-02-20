# Unit Test Generator Tool

The Unit Test Generator tool automatically generates comprehensive unit test cases for your code using Claude Code CLI.

## Overview

This tool analyzes your source code and generates:
- Happy path tests (normal operation)
- Edge case tests (boundary values, empty inputs, null values)
- Error handling tests (invalid inputs, exceptions)
- Integration tests when applicable
- Proper mocking for external dependencies

## Supported Languages

The tool automatically detects the language and uses appropriate testing frameworks:

| Language | Default Framework | Test File Pattern |
|----------|------------------|-------------------|
| Python | pytest | `test_<filename>.py` |
| JavaScript | jest | `<filename>.test.js` |
| TypeScript | jest | `<filename>.test.ts` |
| Java | JUnit 5 | `<filename>Test.java` |
| Go | Go testing | `<filename>_test.go` |
| Ruby | RSpec | `<filename>_spec.rb` |
| PHP | PHPUnit | `<filename>Test.php` |
| C# | NUnit | `<filename>Tests.cs` |
| C++ | Google Test | `test_<filename>.cpp` |
| Rust | Built-in | `<filename>_test.rs` |

## Usage

### Basic Usage

Ask the agent to generate tests for a specific file:

```
"Generate unit tests for /path/to/mycode.py"
```

### After Creating New Code

```
"Create a Python calculator class in /project/calculator.py and generate tests for it"
```

The agent will:
1. Create the calculator code using `claude_code_assistant`
2. Automatically call `unit_test_generator` to create tests

### Custom Test Location

```
"Generate tests for /src/utils.py and save them to /tests/utils_test.py"
```

### Specify Testing Framework

```
"Generate unittest-based tests for calculator.py"
```

### Coverage Levels

You can specify the level of test coverage:

- **basic**: Core functionality tests only
- **comprehensive** (default): Thorough testing including edge cases
- **edge-cases**: Focus on boundary conditions and error handling

Example:
```
"Generate comprehensive tests with edge cases for mycode.py"
```

## Tool Parameters

### Required Parameters

- **code_file_path**: Path to the source code file that needs unit tests

### Optional Parameters

- **test_file_path**: Path where test file should be created
  - If not provided, follows language-specific conventions
  - Auto-creates test directories (`tests/`, `__tests__/`, etc.)

- **testing_framework**: Testing framework to use
  - Default: `"auto"` (detects from file extension)
  - Options: `pytest`, `unittest`, `jest`, `mocha`, `junit`, etc.

- **coverage_target**: Level of test coverage
  - Default: `"comprehensive"`
  - Options: `basic`, `comprehensive`, `edge-cases`

## Examples

### Example 1: Python with pytest

**User request:**
```
Generate tests for examples/calculator.py
```

**Result:**
- Creates: `examples/tests/test_calculator.py`
- Framework: pytest
- Includes: Tests for all methods, edge cases, error conditions

### Example 2: JavaScript with jest

**User request:**
```
Create a user service in /src/services/user.js and generate tests
```

**Result:**
- Creates: `/src/services/user.js`
- Creates: `/src/services/__tests__/user.test.js`
- Framework: jest
- Includes: Mocked dependencies, async tests

### Example 3: Custom framework

**User request:**
```
Generate JUnit 4 tests for MyClass.java
```

**Result:**
- Creates tests using JUnit 4 instead of default JUnit 5

## What Gets Tested

The tool generates tests for:

### 1. Happy Path Tests
- Normal operation with valid inputs
- Expected return values
- Standard workflows

### 2. Edge Cases
- Boundary values (min, max, zero)
- Empty inputs
- Null/undefined values
- Very large inputs

### 3. Error Handling
- Invalid input types
- Out-of-range values
- Exception throwing
- Error messages

### 4. State Management
- Object initialization
- State changes
- Side effects

### 5. Dependencies
- Mocking external services
- Database interactions
- API calls
- File I/O

## Running Generated Tests

After generation, run tests with:

```bash
# Python (pytest)
pytest tests/test_calculator.py -v

# Python (unittest)
python -m unittest tests/test_calculator.py

# JavaScript/TypeScript (jest)
npm test

# Java (Maven)
mvn test

# Go
go test ./...

# Rust
cargo test
```

## Integration with CI/CD

Generated tests are designed to work with CI/CD pipelines:

1. **Consistent naming**: Follows project conventions
2. **Independent tests**: Each test runs in isolation
3. **Fast execution**: Efficient test structure
4. **Clear output**: Descriptive test names and assertions

## Best Practices

### 1. Review Generated Tests
Always review generated tests to ensure they match your requirements:
- Verify test scenarios cover your use cases
- Adjust assertion values if needed
- Add additional tests for specific business logic

### 2. Maintain Tests
Update tests when code changes:
- Regenerate tests after major refactoring
- Manually update tests for minor changes

### 3. Run Tests Regularly
- Run tests before committing code
- Include tests in pre-commit hooks
- Set up CI/CD to run tests automatically

### 4. Use with Version Control
Commit generated tests to version control:
```bash
git add tests/
git commit -m "Add unit tests for calculator module"
```

## Troubleshooting

### Test File Not Created

**Problem**: Tool completes but no test file appears

**Solution**:
- Check the output for the actual path where tests were created
- Verify you have write permissions for the directory
- Check that Claude Code CLI is properly installed

### Tests Fail After Generation

**Problem**: Generated tests fail when run

**Solution**:
- Review test assertions - they may need adjustment for your specific implementation
- Check that all dependencies are installed
- Ensure your code file is syntactically correct

### Wrong Testing Framework

**Problem**: Generated tests use wrong framework

**Solution**:
- Explicitly specify the framework: "Generate pytest tests for mycode.py"
- Check your project's dependencies to ensure the framework is installed

### Missing Test Coverage

**Problem**: Some functions not tested

**Solution**:
- Use "comprehensive" or "edge-cases" coverage target
- Explicitly request: "Generate tests including edge cases for all methods"

## Advanced Usage

### Testing Private Methods

Request explicitly:
```
"Generate tests for myclass.py including private methods"
```

### Integration Tests

Request explicitly:
```
"Generate integration tests for the API module"
```

### Mocking External Dependencies

The tool automatically identifies and mocks:
- Database calls
- API requests
- File system operations
- External services

### Performance Tests

Request explicitly:
```
"Generate performance tests for the sorting algorithm"
```

## Example Output

For the `calculator.py` example:

```python
# examples/tests/test_calculator.py
import pytest
from examples.calculator import Calculator, calculate_average, is_even


class TestCalculator:
    """Test suite for Calculator class."""

    def test_add_positive_numbers(self):
        """Test addition of positive numbers."""
        calc = Calculator()
        assert calc.add(5, 3) == 8

    def test_add_negative_numbers(self):
        """Test addition of negative numbers."""
        calc = Calculator()
        assert calc.add(-5, -3) == -8

    def test_divide_by_zero_raises_error(self):
        """Test that dividing by zero raises ValueError."""
        calc = Calculator()
        with pytest.raises(ValueError, match="Cannot divide by zero"):
            calc.divide(10, 0)

    # ... more tests
```

## Next Steps

After generating tests:

1. **Review**: Check that tests cover your requirements
2. **Run**: Execute tests to verify they pass
3. **Refine**: Adjust tests as needed
4. **Integrate**: Add to your CI/CD pipeline
5. **Maintain**: Update tests when code changes

## Support

For issues or questions:
- Check tool output for detailed error messages
- Verify Claude Code CLI is installed and accessible
- Ensure source code file exists and is readable
- Check file permissions for test directory