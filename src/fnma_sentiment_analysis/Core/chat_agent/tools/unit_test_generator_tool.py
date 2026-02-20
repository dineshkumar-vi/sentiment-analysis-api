import os
import subprocess
import time

from langchain_core.tools import tool


@tool("unit_test_generator")
def unit_test_generator_tool(
    code_file_path: str,
    test_file_path: str = "",
    testing_framework: str = "auto",
    coverage_target: str = "comprehensive"
) -> str:
    """
    Generate unit test cases for code files using Claude Code CLI.

    Use this tool when:
    - New code has been created and needs unit tests
    - User asks to generate test cases
    - User asks to create tests for specific functions or classes
    - After implementing features to ensure test coverage

    Args:
        code_file_path: Path to the code file that needs unit tests
        test_file_path: Path where test file should be created (optional, auto-generated if not provided)
        testing_framework: Testing framework to use (auto, pytest, unittest, jest, mocha, junit, etc.)
        coverage_target: Level of test coverage (basic, comprehensive, edge-cases)

    Returns:
        Result of test generation including path to created test file
    """
    try:
        print(f"=== unit_test_generator CALLED ===")
        print(f"Code file: {code_file_path}")
        print(f"Test file: {test_file_path if test_file_path else 'auto-generated'}")
        print(f"Testing framework: {testing_framework}")
        print(f"Coverage target: {coverage_target}")

        # Validate code file exists
        if not os.path.exists(code_file_path):
            return f"Error: Code file not found at {code_file_path}"

        # Get absolute path
        code_file_path = os.path.abspath(code_file_path)
        code_dir = os.path.dirname(code_file_path)
        code_filename = os.path.basename(code_file_path)

        # Auto-generate test file path if not provided
        if not test_file_path:
            # Determine test file naming convention based on file extension
            file_name, file_ext = os.path.splitext(code_filename)

            # Common test file naming patterns
            if file_ext in ['.py']:
                test_filename = f"test_{file_name}{file_ext}"
                test_dir = os.path.join(code_dir, "tests")
            elif file_ext in ['.js', '.ts', '.jsx', '.tsx']:
                test_filename = f"{file_name}.test{file_ext}"
                test_dir = os.path.join(code_dir, "__tests__")
            elif file_ext in ['.java']:
                test_filename = f"{file_name}Test{file_ext}"
                test_dir = os.path.join(code_dir, "test")
            elif file_ext in ['.go']:
                test_filename = f"{file_name}_test{file_ext}"
                test_dir = code_dir
            else:
                test_filename = f"test_{file_name}{file_ext}"
                test_dir = os.path.join(code_dir, "tests")

            # Create test directory if it doesn't exist
            os.makedirs(test_dir, exist_ok=True)
            test_file_path = os.path.join(test_dir, test_filename)
        else:
            test_file_path = os.path.abspath(test_file_path)
            test_dir = os.path.dirname(test_file_path)
            os.makedirs(test_dir, exist_ok=True)

        print(f"Test file will be created at: {test_file_path}")

        # Read the code file
        try:
            with open(code_file_path, 'r') as f:
                code_content = f.read()
            print(f"Read {len(code_content)} characters from {code_file_path}")
        except Exception as e:
            return f"Error reading code file: {str(e)}"

        # Detect language from file extension
        _, file_ext = os.path.splitext(code_file_path)
        language_map = {
            '.py': 'Python',
            '.js': 'JavaScript',
            '.ts': 'TypeScript',
            '.jsx': 'JavaScript React',
            '.tsx': 'TypeScript React',
            '.java': 'Java',
            '.go': 'Go',
            '.rb': 'Ruby',
            '.php': 'PHP',
            '.cs': 'C#',
            '.cpp': 'C++',
            '.c': 'C',
            '.rs': 'Rust'
        }
        language = language_map.get(file_ext, 'Unknown')

        # Detect testing framework if auto
        if testing_framework == "auto":
            framework_map = {
                '.py': 'pytest',
                '.js': 'jest',
                '.ts': 'jest',
                '.jsx': 'jest with React Testing Library',
                '.tsx': 'jest with React Testing Library',
                '.java': 'JUnit 5',
                '.go': 'Go testing package',
                '.rb': 'RSpec',
                '.php': 'PHPUnit',
                '.cs': 'NUnit',
                '.cpp': 'Google Test',
                '.rs': 'Rust built-in test framework'
            }
            testing_framework = framework_map.get(file_ext, 'appropriate testing framework')

        # Check for Claude Code CLI
        cli_commands = ["claude-code", "claude", "cde"]
        cli_found = None

        for cmd in cli_commands:
            check = subprocess.run(
                ["which", cmd],
                capture_output=True,
                text=True,
                timeout=5,
                shell=False
            )
            if check.returncode == 0:
                cli_found = cmd
                print(f"Found Claude Code CLI: {cmd}")
                break

        if not cli_found:
            return "Error: Claude Code CLI not found. Please install Claude Code CLI first."

        # Create prompt for test generation
        prompt = f"""You are a unit test generation expert. Generate comprehensive unit tests for the provided code.

SOURCE CODE FILE: {code_file_path}
TEST FILE TO CREATE: {test_file_path}
LANGUAGE: {language}
TESTING FRAMEWORK: {testing_framework}
COVERAGE TARGET: {coverage_target}

SOURCE CODE:
```
{code_content}
```

=== MANDATORY REQUIREMENTS ===

1. YOU MUST CREATE THE TEST FILE
   - Use the Write tool to create: {test_file_path}
   - Do NOT just provide the code in chat
   - The test file MUST be written to disk

2. TEST COVERAGE REQUIREMENTS
   - {coverage_target} coverage level
   - Test all public functions/methods
   - Test edge cases and error conditions
   - Test boundary conditions
   - Include positive and negative test cases

3. TEST STRUCTURE
   - Use {testing_framework} framework
   - Follow {language} best practices
   - Include proper setup and teardown
   - Use descriptive test names
   - Add comments explaining what each test validates

4. TEST CATEGORIES TO INCLUDE
   - Happy path tests (normal operation)
   - Edge case tests (boundary values, empty inputs, null values)
   - Error handling tests (invalid inputs, exceptions)
   - Integration tests if applicable
   - Mock external dependencies if needed

5. CODE QUALITY
   - Follow naming conventions for {language}
   - Use appropriate assertions
   - Make tests independent and repeatable
   - Ensure tests are maintainable

=== WORKFLOW ===

STEP 1: Analyze the source code
- Identify all functions/methods/classes
- Identify dependencies and external calls
- Identify edge cases and error conditions

STEP 2: Design test cases
- List all test scenarios needed
- Group related tests
- Plan mocking strategy for dependencies

STEP 3: CREATE THE TEST FILE
- Use Write tool: Write(file_path="{test_file_path}", content="test code here")
- Include all necessary imports
- Include all test cases
- Add helpful comments

STEP 4: Verify
- Confirm the test file was created
- List all test cases included

BEGIN NOW - ANALYZE THE CODE AND CREATE COMPREHENSIVE UNIT TESTS!"""

        # Set up environment
        env = os.environ.copy()
        env['CLAUDE_WORKSPACE'] = test_dir
        env['CLAUDE_ALLOW_FILE_WRITE'] = '1'
        env['NO_COLOR'] = '1'

        print(f"Starting Claude Code CLI to generate tests...")
        start_time = time.time()

        try:
            # Run Claude Code CLI with appropriate flags
            result = subprocess.run(
                [
                    cli_found,
                    "--print",  # Non-interactive mode
                    "--dangerously-skip-permissions",  # Bypass permission checks
                    "--permission-mode", "bypassPermissions",
                    "--output-format", "text"
                ],
                input=prompt,
                capture_output=True,
                text=True,
                cwd=test_dir,
                env=env,
                timeout=600  # 10 minutes for test generation
            )

            elapsed_time = time.time() - start_time
            print(f"Test generation completed in {elapsed_time:.2f} seconds")

            # Check if test file was created
            if os.path.exists(test_file_path):
                file_size = os.path.getsize(test_file_path)
                print(f"✓ Test file created: {test_file_path} ({file_size} bytes)")

                # Count test cases (rough estimate)
                try:
                    with open(test_file_path, 'r') as f:
                        test_content = f.read()

                    # Try to count test functions
                    test_count = 0
                    if file_ext == '.py':
                        test_count = test_content.count('def test_')
                    elif file_ext in ['.js', '.ts', '.jsx', '.tsx']:
                        test_count = test_content.count('it(') + test_content.count('test(')
                    elif file_ext == '.java':
                        test_count = test_content.count('@Test')
                    elif file_ext == '.go':
                        test_count = test_content.count('func Test')

                    success_msg = f"""
✓ Successfully generated unit tests!

Test File: {test_file_path}
Framework: {testing_framework}
Approximate Test Count: {test_count} test cases
File Size: {file_size} bytes

{result.stdout}

Next steps:
1. Review the generated tests
2. Run the tests: {_get_test_command(file_ext, test_file_path)}
3. Adjust tests as needed for your specific requirements
"""
                    return success_msg
                except Exception as e:
                    print(f"Warning: Could not analyze test file: {e}")
                    return f"✓ Test file created at {test_file_path}\n\n{result.stdout}"
            else:
                return f"⚠ Claude Code completed but test file not found at {test_file_path}\n\nOutput:\n{result.stdout}\n\nStderr:\n{result.stderr}"

        except subprocess.TimeoutExpired:
            return f"Error: Test generation timed out after 10 minutes"
        except Exception as e:
            return f"Error generating tests: {str(e)}"

    except Exception as e:
        error_msg = f"Error in unit_test_generator: {str(e)}"
        print(error_msg)
        import traceback
        traceback.print_exc()
        return error_msg


def _get_test_command(file_ext: str, test_file_path: str) -> str:
    """Get the command to run tests based on file extension."""
    commands = {
        '.py': f'pytest {test_file_path} -v',
        '.js': 'npm test',
        '.ts': 'npm test',
        '.jsx': 'npm test',
        '.tsx': 'npm test',
        '.java': f'mvn test',
        '.go': f'go test {test_file_path}',
        '.rb': f'rspec {test_file_path}',
        '.php': f'phpunit {test_file_path}',
        '.rs': 'cargo test'
    }
    return commands.get(file_ext, 'run your test command')