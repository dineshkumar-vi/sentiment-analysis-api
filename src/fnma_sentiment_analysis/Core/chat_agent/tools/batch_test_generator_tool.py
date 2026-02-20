import os
import subprocess
import time

from langchain_core.tools import tool


@tool("batch_test_generator")
def batch_test_generator_tool(
    code_files: list,
    project_folder: str,
    testing_framework: str = "auto",
    coverage_target: str = "comprehensive"
) -> str:
    """
    Generate unit test cases for multiple code files in batch using Claude Code CLI.
    This is more efficient than generating tests one by one.

    Use this tool when:
    - Multiple code files have been created and need unit tests
    - After code generation to create all tests at once
    - Better performance for bulk test generation

    Args:
        code_files: List of paths to code files that need unit tests
        project_folder: Root project directory
        testing_framework: Testing framework to use (auto, pytest, unittest, jest, junit, etc.)
        coverage_target: Level of test coverage (basic, comprehensive, edge-cases)

    Returns:
        Result of test generation including paths to all created test files
    """
    try:
        print(f"=== batch_test_generator CALLED ===")
        print(f"Number of files: {len(code_files)}")
        print(f"Project folder: {project_folder}")
        print(f"Testing framework: {testing_framework}")
        print(f"Coverage target: {coverage_target}")

        if not code_files:
            return "No code files provided for test generation"

        if not project_folder:
            return "Error: project_folder is required"

        project_path = os.path.abspath(project_folder)
        if not os.path.exists(project_path):
            return f"Error: Project folder not found at {project_path}"

        # Validate all code files exist
        valid_files = []
        for code_file in code_files:
            if os.path.exists(code_file):
                valid_files.append(os.path.abspath(code_file))
            else:
                print(f"Warning: File not found, skipping: {code_file}")

        if not valid_files:
            return "Error: No valid code files found"

        print(f"Valid files for test generation: {len(valid_files)}")

        # Detect project type and language
        project_type = _detect_project_type(project_path)
        print(f"Detected project type: {project_type}")

        # Determine test directory structure
        test_dir_info = _get_test_directory_structure(project_path, project_type)
        test_base_dir = test_dir_info['test_dir']
        os.makedirs(test_base_dir, exist_ok=True)
        print(f"Test base directory: {test_base_dir}")

        # Read all code files content
        files_content = {}
        for code_file in valid_files:
            try:
                with open(code_file, 'r') as f:
                    files_content[code_file] = f.read()
                print(f"Read {len(files_content[code_file])} characters from {os.path.basename(code_file)}")
            except Exception as e:
                print(f"Warning: Could not read {code_file}: {e}")

        if not files_content:
            return "Error: Could not read any code files"

        # Detect language from first file
        first_file = valid_files[0]
        _, file_ext = os.path.splitext(first_file)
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

        # Build file list for prompt
        file_list = []
        for code_file in valid_files:
            rel_path = os.path.relpath(code_file, project_path)
            file_list.append(f"- {rel_path}")

        file_list_str = '\n'.join(file_list)

        # Build comprehensive source code section
        source_code_sections = []
        for code_file, content in files_content.items():
            rel_path = os.path.relpath(code_file, project_path)
            source_code_sections.append(f"""
### File: {rel_path}
```
{content}
```
""")

        source_code_str = '\n'.join(source_code_sections)

        # Create comprehensive prompt for batch test generation
        prompt = f"""You are a unit test generation expert. Generate comprehensive unit tests for ALL the provided code files in a SINGLE BATCH.

PROJECT: {project_path}
TEST DIRECTORY: {test_base_dir}
PROJECT TYPE: {project_type}
LANGUAGE: {language}
TESTING FRAMEWORK: {testing_framework}
COVERAGE TARGET: {coverage_target}

FILES TO TEST ({len(valid_files)} files):
{file_list_str}

SOURCE CODE:
{source_code_str}

=== MANDATORY REQUIREMENTS ===

1. YOU MUST CREATE ALL TEST FILES IN BATCH
   - Generate tests for ALL {len(valid_files)} files
   - Use the Write tool for EACH test file
   - Follow the test directory structure for {project_type}
   - Do NOT generate tests one at a time - do ALL of them

2. TEST DIRECTORY STRUCTURE
   {_get_test_structure_instructions(project_type, test_dir_info)}

3. TEST COVERAGE REQUIREMENTS
   - {coverage_target} coverage level
   - Test all public functions/methods/classes
   - Test edge cases and error conditions
   - Test boundary conditions
   - Include positive and negative test cases

4. TEST STRUCTURE FOR EACH FILE
   - Use {testing_framework} framework
   - Follow {language} best practices
   - Include proper setup and teardown
   - Use descriptive test names
   - Add comments explaining what each test validates

5. TEST CATEGORIES TO INCLUDE
   - Happy path tests (normal operation)
   - Edge case tests (boundary values, empty inputs, null values)
   - Error handling tests (invalid inputs, exceptions)
   - Integration tests if applicable
   - Mock external dependencies if needed

=== WORKFLOW ===

STEP 1: Analyze ALL source files
- Review all {len(valid_files)} files provided above
- Identify all functions/methods/classes in each file
- Identify dependencies and external calls
- Identify edge cases and error conditions

STEP 2: Plan test files structure
- Determine test file names for each source file
- Determine test directory structure based on {project_type}
- Plan test organization and grouping

STEP 3: CREATE ALL TEST FILES AT ONCE
- For EACH source file, create corresponding test file
- Use Write tool for each test file with full path
- Include all necessary imports
- Include all test cases
- Add helpful comments

STEP 4: Verify
- Confirm ALL test files were created
- List all test files with their paths
- Confirm total number of test cases

IMPORTANT: Generate ALL {len(valid_files)} test files in this single session. Do NOT stop after one file.

BEGIN NOW - CREATE COMPREHENSIVE UNIT TESTS FOR ALL FILES!"""

        # Set up environment
        env = os.environ.copy()
        env['CLAUDE_WORKSPACE'] = project_path
        env['CLAUDE_ALLOW_FILE_WRITE'] = '1'
        env['NO_COLOR'] = '1'

        print(f"Starting Claude Code CLI for batch test generation...")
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
                cwd=project_path,
                env=env,
                timeout=900  # 15 minutes for batch generation
            )

            elapsed_time = time.time() - start_time
            print(f"Batch test generation completed in {elapsed_time:.2f} seconds")

            # Check which test files were created
            created_test_files = []
            test_file_sizes = {}

            for code_file in valid_files:
                test_file_path = _get_test_file_path(code_file, project_path, project_type, test_dir_info)
                if os.path.exists(test_file_path):
                    file_size = os.path.getsize(test_file_path)
                    created_test_files.append(test_file_path)
                    test_file_sizes[test_file_path] = file_size
                    print(f"✓ Test file created: {test_file_path} ({file_size} bytes)")

            if created_test_files:
                # Count total test cases (rough estimate)
                total_tests = 0
                for test_file in created_test_files:
                    try:
                        with open(test_file, 'r') as f:
                            test_content = f.read()

                        # Count based on language
                        if file_ext == '.py':
                            total_tests += test_content.count('def test_')
                        elif file_ext in ['.js', '.ts', '.jsx', '.tsx']:
                            total_tests += test_content.count('it(') + test_content.count('test(')
                        elif file_ext == '.java':
                            total_tests += test_content.count('@Test')
                        elif file_ext == '.go':
                            total_tests += test_content.count('func Test')
                    except:
                        pass

                # Build summary
                success_msg = f"""
✓ Successfully generated unit tests in batch!

Project: {project_path}
Framework: {testing_framework}
Files Processed: {len(valid_files)}
Test Files Created: {len(created_test_files)}
Approximate Total Test Cases: {total_tests}
Time Taken: {elapsed_time:.2f} seconds

Test Files Created:
"""
                for test_file in created_test_files:
                    rel_path = os.path.relpath(test_file, project_path)
                    size = test_file_sizes.get(test_file, 0)
                    success_msg += f"  ✓ {rel_path} ({size} bytes)\n"

                success_msg += f"""
{result.stdout}

Next steps:
1. Review the generated tests
2. Run the tests: {_get_test_command(file_ext, test_base_dir)}
3. Adjust tests as needed for your specific requirements
"""
                return success_msg
            else:
                return f"⚠ Claude Code completed but no test files found\n\nOutput:\n{result.stdout}\n\nStderr:\n{result.stderr}"

        except subprocess.TimeoutExpired:
            return f"Error: Batch test generation timed out after 15 minutes"
        except Exception as e:
            return f"Error generating tests: {str(e)}"

    except Exception as e:
        error_msg = f"Error in batch_test_generator: {str(e)}"
        print(error_msg)
        import traceback
        traceback.print_exc()
        return error_msg


def _detect_project_type(project_path: str) -> str:
    """Detect the type of project (Java Maven, Gradle, Python, Node, etc.)."""

    # Check for Java Maven
    if os.path.exists(os.path.join(project_path, "pom.xml")):
        return "java-maven"

    # Check for Java Gradle
    if os.path.exists(os.path.join(project_path, "build.gradle")) or \
       os.path.exists(os.path.join(project_path, "build.gradle.kts")):
        return "java-gradle"

    # Check for Python
    if os.path.exists(os.path.join(project_path, "setup.py")) or \
       os.path.exists(os.path.join(project_path, "pyproject.toml")) or \
       os.path.exists(os.path.join(project_path, "requirements.txt")):
        return "python"

    # Check for Node.js
    if os.path.exists(os.path.join(project_path, "package.json")):
        return "nodejs"

    # Check for Go
    if os.path.exists(os.path.join(project_path, "go.mod")):
        return "go"

    # Check for Rust
    if os.path.exists(os.path.join(project_path, "Cargo.toml")):
        return "rust"

    # Check for Ruby
    if os.path.exists(os.path.join(project_path, "Gemfile")):
        return "ruby"

    # Default based on files present
    for root, dirs, files in os.walk(project_path):
        for file in files:
            if file.endswith('.java'):
                return "java-standard"
            elif file.endswith('.py'):
                return "python"
            elif file.endswith(('.js', '.ts')):
                return "nodejs"
        break  # Only check root directory

    return "generic"


def _get_test_directory_structure(project_path: str, project_type: str) -> dict:
    """Get the test directory structure based on project type."""

    if project_type == "java-maven":
        # Maven standard structure: src/test/java
        src_main_java = os.path.join(project_path, "src", "main", "java")
        test_dir = os.path.join(project_path, "src", "test", "java")
        return {
            "test_dir": test_dir,
            "source_dir": src_main_java,
            "mirror_structure": True,
            "type": "maven"
        }

    elif project_type == "java-gradle":
        # Gradle standard structure: src/test/java
        src_main_java = os.path.join(project_path, "src", "main", "java")
        test_dir = os.path.join(project_path, "src", "test", "java")
        return {
            "test_dir": test_dir,
            "source_dir": src_main_java,
            "mirror_structure": True,
            "type": "gradle"
        }

    elif project_type == "java-standard":
        # Standard Java: src/test
        test_dir = os.path.join(project_path, "src", "test")
        return {
            "test_dir": test_dir,
            "source_dir": os.path.join(project_path, "src"),
            "mirror_structure": True,
            "type": "standard-java"
        }

    elif project_type == "python":
        # Python: tests/
        return {
            "test_dir": os.path.join(project_path, "tests"),
            "source_dir": project_path,
            "mirror_structure": False,
            "type": "python"
        }

    elif project_type == "nodejs":
        # Node.js: __tests__/ or tests/
        return {
            "test_dir": os.path.join(project_path, "__tests__"),
            "source_dir": project_path,
            "mirror_structure": False,
            "type": "nodejs"
        }

    elif project_type == "go":
        # Go: same directory as source
        return {
            "test_dir": project_path,
            "source_dir": project_path,
            "mirror_structure": False,
            "type": "go"
        }

    else:
        # Generic: tests/
        return {
            "test_dir": os.path.join(project_path, "tests"),
            "source_dir": project_path,
            "mirror_structure": False,
            "type": "generic"
        }


def _get_test_structure_instructions(project_type: str, test_dir_info: dict) -> str:
    """Get instructions for test structure based on project type."""

    if project_type in ["java-maven", "java-gradle"]:
        return f"""
   For Java {project_type.split('-')[1].upper()} projects:
   - Test files MUST go in: {test_dir_info['test_dir']}
   - Mirror the package structure from src/main/java
   - Example: src/main/java/com/example/User.java → src/test/java/com/example/UserTest.java
   - Use JUnit 5 annotations (@Test, @BeforeEach, @AfterEach)
   - Follow naming convention: ClassNameTest.java
"""
    elif project_type == "java-standard":
        return f"""
   For Java projects:
   - Test files go in: {test_dir_info['test_dir']}
   - Mirror the package structure
   - Follow naming convention: ClassNameTest.java
"""
    elif project_type == "python":
        return f"""
   For Python projects:
   - Test files go in: {test_dir_info['test_dir']}
   - Follow naming convention: test_filename.py
   - Use pytest framework
"""
    elif project_type == "nodejs":
        return f"""
   For Node.js projects:
   - Test files go in: {test_dir_info['test_dir']}
   - Follow naming convention: filename.test.js or filename.test.ts
   - Use Jest framework
"""
    else:
        return f"""
   - Test files go in: {test_dir_info['test_dir']}
   - Follow language-specific conventions
"""


def _get_test_file_path(code_file: str, project_path: str, project_type: str, test_dir_info: dict) -> str:
    """Generate the test file path for a given code file."""

    code_file = os.path.abspath(code_file)
    file_name, file_ext = os.path.splitext(os.path.basename(code_file))

    if project_type in ["java-maven", "java-gradle", "java-standard"]:
        # For Java, mirror package structure
        if test_dir_info['mirror_structure']:
            source_dir = test_dir_info['source_dir']
            test_dir = test_dir_info['test_dir']

            # Get relative path from source dir
            try:
                rel_path = os.path.relpath(os.path.dirname(code_file), source_dir)
                test_file_dir = os.path.join(test_dir, rel_path)
                test_filename = f"{file_name}Test{file_ext}"
                return os.path.join(test_file_dir, test_filename)
            except:
                # Fallback
                test_filename = f"{file_name}Test{file_ext}"
                return os.path.join(test_dir_info['test_dir'], test_filename)
        else:
            test_filename = f"{file_name}Test{file_ext}"
            return os.path.join(test_dir_info['test_dir'], test_filename)

    elif project_type == "python":
        test_filename = f"test_{file_name}{file_ext}"
        return os.path.join(test_dir_info['test_dir'], test_filename)

    elif project_type == "nodejs":
        test_filename = f"{file_name}.test{file_ext}"
        return os.path.join(test_dir_info['test_dir'], test_filename)

    elif project_type == "go":
        test_filename = f"{file_name}_test{file_ext}"
        return os.path.join(os.path.dirname(code_file), test_filename)

    else:
        test_filename = f"test_{file_name}{file_ext}"
        return os.path.join(test_dir_info['test_dir'], test_filename)


def _get_test_command(file_ext: str, test_dir: str) -> str:
    """Get the command to run tests based on file extension."""
    commands = {
        '.py': f'pytest {test_dir} -v',
        '.js': 'npm test',
        '.ts': 'npm test',
        '.jsx': 'npm test',
        '.tsx': 'npm test',
        '.java': 'mvn test',
        '.go': 'go test ./...',
        '.rb': f'rspec {test_dir}',
        '.php': f'phpunit {test_dir}',
        '.rs': 'cargo test'
    }
    return commands.get(file_ext, 'run your test command')