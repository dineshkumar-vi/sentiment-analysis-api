# Batch Test Generation

The batch test generation feature generates unit tests for multiple files simultaneously, providing better performance and proper project structure support.

## Overview

Instead of generating tests one file at a time, the batch test generator:
- ✅ Generates tests for ALL files in a single operation
- ✅ Understands project structure (Maven, Gradle, Python, Node.js, etc.)
- ✅ For Java projects: Creates tests in `src/test/java` with proper package mirroring
- ✅ Significantly faster than sequential generation
- ✅ Automatically integrated with `claude_code_assistant`

## Key Improvements

### Before (Sequential)
```
Create file1.java → Generate test1
Create file2.java → Generate test2
Create file3.java → Generate test3
Total: ~6-9 minutes for 3 files
```

### After (Batch)
```
Create file1.java
Create file2.java
Create file3.java
↓
Generate ALL tests at once
Total: ~3-4 minutes for 3 files
```

## Java Project Support

### Maven Projects

**Source Structure:**
```
project/
├── pom.xml
└── src/
    └── main/
        └── java/
            └── com/
                └── example/
                    ├── UserService.java
                    └── OrderService.java
```

**Generated Test Structure:**
```
project/
└── src/
    └── test/
        └── java/
            └── com/
                └── example/
                    ├── UserServiceTest.java
                    └── OrderServiceTest.java
```

### Gradle Projects

**Source Structure:**
```
project/
├── build.gradle
└── src/
    └── main/
        └── java/
            └── org/
                └── myapp/
                    └── api/
                        ├── Controller.java
                        └── Service.java
```

**Generated Test Structure:**
```
project/
└── src/
    └── test/
        └── java/
            └── org/
                └── myapp/
                    └── api/
                        ├── ControllerTest.java
                        └── ServiceTest.java
```

## Project Type Detection

The tool automatically detects your project type:

| Indicator | Detected Type |
|-----------|--------------|
| `pom.xml` | Java Maven |
| `build.gradle` or `build.gradle.kts` | Java Gradle |
| `package.json` | Node.js |
| `setup.py` or `pyproject.toml` | Python |
| `go.mod` | Go |
| `Cargo.toml` | Rust |
| `Gemfile` | Ruby |

## Test Directory Structures

### Java (Maven/Gradle)
- **Test Dir:** `src/test/java/`
- **Structure:** Mirrors `src/main/java/` package structure
- **Naming:** `ClassNameTest.java`
- **Framework:** JUnit 5

### Python
- **Test Dir:** `tests/`
- **Naming:** `test_filename.py`
- **Framework:** pytest

### Node.js / TypeScript
- **Test Dir:** `__tests__/` or `tests/`
- **Naming:** `filename.test.js` or `filename.test.ts`
- **Framework:** Jest

### Go
- **Test Dir:** Same directory as source
- **Naming:** `filename_test.go`
- **Framework:** Go testing package

## Usage

### Automatic (via claude_code_assistant)

The batch test generator is **automatically used** by `claude_code_assistant`:

```
User: "Create a Java Spring Boot REST API in /project"

Agent:
  [1] Creates multiple Java files
  [2] Automatically batch generates tests for ALL files
  [3] Tests appear in src/test/java with proper structure
```

### Manual Usage

You can also call it directly:

```python
batch_test_generator_tool.invoke({
    "code_files": [
        "/project/src/main/java/com/example/User.java",
        "/project/src/main/java/com/example/Order.java",
        "/project/src/main/java/com/example/Product.java"
    ],
    "project_folder": "/project",
    "testing_framework": "auto",
    "coverage_target": "comprehensive"
})
```

## Example Output

### For Java Maven Project

```
✓ Successfully generated unit tests in batch!

Project: /home/user/my-api
Framework: JUnit 5
Files Processed: 5
Test Files Created: 5
Approximate Total Test Cases: 67
Time Taken: 3.45 seconds

Test Files Created:
  ✓ src/test/java/com/example/api/UserControllerTest.java (3456 bytes)
  ✓ src/test/java/com/example/api/OrderControllerTest.java (2987 bytes)
  ✓ src/test/java/com/example/service/UserServiceTest.java (4123 bytes)
  ✓ src/test/java/com/example/service/OrderServiceTest.java (3876 bytes)
  ✓ src/test/java/com/example/model/UserTest.java (2234 bytes)

Next steps:
1. Review the generated tests
2. Run the tests: mvn test
3. Adjust tests as needed for your specific requirements
```

### For Python Project

```
✓ Successfully generated unit tests in batch!

Project: /home/user/my-app
Framework: pytest
Files Processed: 3
Test Files Created: 3
Approximate Total Test Cases: 42
Time Taken: 2.12 seconds

Test Files Created:
  ✓ tests/test_user_service.py (2345 bytes)
  ✓ tests/test_order_service.py (1987 bytes)
  ✓ tests/test_product_service.py (2456 bytes)

Next steps:
1. Review the generated tests
2. Run the tests: pytest tests/ -v
3. Adjust tests as needed for your specific requirements
```

## Complete Workflow Example

### Java Spring Boot API

**User Request:**
```
Create a Spring Boot REST API with User and Product endpoints in /tmp/api
```

**Execution:**

```
[1] Claude Code creates Java files:
    ✓ src/main/java/com/example/api/UserController.java
    ✓ src/main/java/com/example/api/ProductController.java
    ✓ src/main/java/com/example/service/UserService.java
    ✓ src/main/java/com/example/service/ProductService.java
    ✓ src/main/java/com/example/model/User.java
    ✓ src/main/java/com/example/model/Product.java
    ✓ src/main/java/com/example/repository/UserRepository.java
    ✓ src/main/java/com/example/repository/ProductRepository.java

[2] Batch test generation (automatic):
    ✓ Detected project type: Java Maven
    ✓ Test directory: src/test/java/
    ✓ Generating tests for 8 files in batch...

[3] Tests created in src/test/java:
    ✓ com/example/api/UserControllerTest.java
    ✓ com/example/api/ProductControllerTest.java
    ✓ com/example/service/UserServiceTest.java
    ✓ com/example/service/ProductServiceTest.java
    ✓ com/example/model/UserTest.java
    ✓ com/example/model/ProductTest.java
    ✓ com/example/repository/UserRepositoryTest.java
    ✓ com/example/repository/ProductRepositoryTest.java

[4] Result:
    ✓ 8 source files created
    ✓ 8 test files created
    ✓ 95 total test cases generated
    ✓ Time: 4.2 seconds
```

## Benefits of Batch Generation

### 1. Performance
- **Sequential:** ~1-2 minutes per file = 8-16 minutes for 8 files
- **Batch:** ~3-5 minutes total for all 8 files
- **Speed up:** 3-5x faster

### 2. Consistency
- All tests generated with same style and approach
- Uniform test structure across all files
- Consistent naming and organization

### 3. Context Awareness
- Understands relationships between files
- Better mock/stub generation for dependencies
- More comprehensive integration tests

### 4. Project Structure
- Automatically follows project conventions
- Correct directory structure (especially for Java)
- Proper package mirroring

### 5. Less Overhead
- Single Claude Code CLI invocation
- Less context switching
- Reduced tool invocation overhead

## Configuration

### Default Behavior

Batch test generation is **enabled by default** for `claude_code_assistant`:

```python
claude_code_assistant(
    query="Create API",
    project_folder="/project",
    auto_generate_tests=True  # Default
)
```

### Disable Auto-Generation

```python
claude_code_assistant(
    query="Create API",
    project_folder="/project",
    auto_generate_tests=False  # No tests
)
```

## Project Structure Examples

### Maven Multi-Module

```
project/
├── pom.xml
├── module-api/
│   └── src/
│       ├── main/java/com/example/api/
│       └── test/java/com/example/api/
└── module-service/
    └── src/
        ├── main/java/com/example/service/
        └── test/java/com/example/service/
```

### Gradle with Kotlin

```
project/
├── build.gradle.kts
└── src/
    ├── main/kotlin/org/myapp/
    └── test/kotlin/org/myapp/
```

### Python with Poetry

```
project/
├── pyproject.toml
├── src/
│   └── myapp/
│       ├── __init__.py
│       ├── service.py
│       └── utils.py
└── tests/
    ├── test_service.py
    └── test_utils.py
```

## Troubleshooting

### Tests Created in Wrong Location

**Problem:** Tests not in src/test/java for Java project

**Solution:**
- Ensure `pom.xml` or `build.gradle` exists in project root
- Check that source files are in `src/main/java/`
- Verify project structure matches Maven/Gradle conventions

### Package Structure Not Mirrored

**Problem:** Test classes not in same package as source

**Solution:**
- Ensure source files have proper package declarations
- Check that source directory structure is correct
- Verify `src/main/java` exists

### Batch Generation Times Out

**Problem:** Timeout after 15 minutes

**Solution:**
- Reduce number of files per batch (though 15 min should handle 50+ files)
- Check Claude Code CLI is working correctly
- Try generating tests for subset of files

## Best Practices

### 1. Organize Code First

Create a proper project structure before generating tests:
```
✓ src/main/java/com/example/...
✗ Random Java files in project root
```

### 2. Use Standard Project Layouts

Follow standard conventions:
- Maven: `src/main/java` and `src/test/java`
- Gradle: Same as Maven
- Python: Source in `src/` or package name, tests in `tests/`

### 3. Generate Tests After Code is Complete

Don't generate tests for incomplete code:
```
✓ Write complete feature → Generate tests
✗ Write skeleton → Generate tests → Fill in code
```

### 4. Review Generated Tests

Always review tests after generation:
- Verify test logic
- Check assertions
- Adjust mocks/stubs as needed

## Comparison: Single vs Batch

| Aspect | Single File | Batch |
|--------|------------|-------|
| Speed per file | 1-2 min | 20-40 sec |
| Total time (8 files) | 8-16 min | 3-5 min |
| Consistency | Variable | Uniform |
| Context awareness | Limited | High |
| Project structure | Manual | Automatic |
| Integration tests | Difficult | Easy |

## Summary

The batch test generation feature:
- ✅ 3-5x faster than sequential generation
- ✅ Proper Java project structure (src/test/java)
- ✅ Automatic project type detection
- ✅ Package structure mirroring for Java
- ✅ Context-aware test generation
- ✅ Automatically integrated with claude_code_assistant
- ✅ Consistent test quality across all files

Every time you create multiple code files with `claude_code_assistant`, tests are automatically generated in batch with proper project structure!