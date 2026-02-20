import os
import subprocess

from langchain_core.tools import tool

# Default base directory for checking out repositories
DEFAULT_CHECKOUT_BASE = "/Users/dineshkumar/Documents/auto-code-agent"


def _create_gitignore(repo_path: str) -> bool:
    """
    Create a comprehensive .gitignore file in the repository.

    Args:
        repo_path: Path to the repository

    Returns:
        True if .gitignore was created, False otherwise
    """
    gitignore_path = os.path.join(repo_path, '.gitignore')

    # Check if .gitignore already exists
    if os.path.exists(gitignore_path):
        print(f".gitignore already exists at {gitignore_path}")
        return False

    # Comprehensive .gitignore content covering multiple languages and frameworks
    # IMPORTANT: Project configuration files are NOT ignored to ensure they're committed
    gitignore_content = """# Compiled files
*.class
*.o
*.so
*.dll
*.dylib
*.exe
*.out
*.app

# Build directories
build/
dist/
target/
out/
bin/
obj/
*.egg-info/
*.egg

# Java
*.jar
*.war
*.ear
.gradle/
gradle-app.setting
.gradletasknamecache

# Maven
pom.xml.tag
pom.xml.releaseBackup
pom.xml.versionsBackup
pom.xml.next
release.properties
dependency-reduced-pom.xml
buildNumber.properties
.mvn/timing.properties
.mvn/wrapper/maven-wrapper.jar

# Node.js - Dependencies but NOT package.json
node_modules/
npm-debug.log*
yarn-debug.log*
yarn-error.log*
lerna-debug.log*
.pnpm-debug.log*
.npm
.eslintcache
.node_repl_history
*.tgz
.yarn-integrity

# Python - Virtual environments but NOT requirements.txt
__pycache__/
*.py[cod]
*$py.class
.Python
env/
venv/
ENV/
env.bak/
venv.bak/
pip-log.txt
pip-delete-this-directory.txt
.tox/
.coverage
.coverage.*
.cache
nosetests.xml
coverage.xml
*.cover
.pytest_cache/
.mypy_cache/
.dmypy.json
dmypy.json
.hypothesis/

# Go - vendor but NOT go.mod/go.sum
vendor/

# Rust - target but NOT Cargo.toml
target/
**/*.rs.bk

# .NET
[Bb]in/
[Oo]bj/
[Ll]og/
[Ll]ogs/
*.user
*.userosscache
*.suo
*.cache
project.lock.json
project.fragment.lock.json
artifacts/
*.nuget.props
*.nuget.targets

# PHP - vendor but NOT composer.json
vendor/
composer.phar
.phpunit.result.cache

# Ruby
*.gem
*.rbc
/.config
/coverage/
/InstalledFiles
/pkg/
/spec/reports/
/spec/examples.txt
/test/tmp/
/test/version_tmp/
/tmp/
.bundle/
vendor/bundle

# IDEs and Editors
.idea/
.vscode/
*.swp
*.swo
*~
.project
.classpath
.settings/
*.sublime-project
*.sublime-workspace

# OS files
.DS_Store
.DS_Store?
._*
.Spotlight-V100
.Trashes
ehthumbs.db
Thumbs.db
Desktop.ini

# Logs and databases
*.log
*.sql
*.sqlite
*.db

# Environment files (keep .env.example)
.env
.env.local
.env.development.local
.env.test.local
.env.production.local
.env.*.local
*.key
*.pem
secrets.yml
secrets.json
credentials.json
.secrets/

# Test coverage
coverage/
*.cover
.coverage
htmlcov/
.tox/
.pytest_cache/

# Documentation builds
docs/_build/
site/
_site/

# Temporary files
*.tmp
*.temp
*.bak
*.backup
*~

# Cloud and deployment
.terraform/
*.tfstate
*.tfstate.*
.serverless/
.netlify/
.vercel/

# Misc
*.pid
*.seed
*.pid.lock
.sass-cache/
connect.lock
typings/
.angular/

# ============================================
# IMPORTANT: Project config files to INCLUDE
# ============================================
# These files should always be committed:
# - package.json, package-lock.json
# - pom.xml, build.gradle, settings.gradle
# - requirements.txt, setup.py, pyproject.toml
# - Cargo.toml
# - go.mod, go.sum
# - Gemfile, composer.json
# - Dockerfile, docker-compose.yml
# - .gitignore, README.md
# - tsconfig.json, angular.json, nest-cli.json
# - .env.example (example env file)
"""

    try:
        with open(gitignore_path, 'w') as f:
            f.write(gitignore_content)
        print(f"✓ Created .gitignore at {gitignore_path}")
        return True
    except Exception as e:
        print(f"Warning: Could not create .gitignore: {e}")
        return False


@tool("github_checkout")
def github_checkout_tool(
    repo_url: str,
    checkout_location: str = ""
) -> str:
    """
    Checkout code from a GitHub repository using personal access token from environment.

    Use this tool when the user asks to:
    - Clone a GitHub repository
    - Checkout code from GitHub
    - Download code from a Git repository
    - Pull code from GitHub

    The repository will be cloned into a subdirectory named after the repo.
    For example: https://github.com/user/myproject.git will be cloned to:
    /Users/dineshkumar/Documents/auto-code-agent/myproject

    Authentication:
    - For private repos, set GITHUB_TOKEN or GITHUB_PAT environment variable
    - The token will be automatically used for authentication

    Default checkout base directory: /Users/dineshkumar/Documents/auto-code-agent

    Args:
        repo_url: The GitHub repository URL (e.g., https://github.com/user/repo.git)
        checkout_location: Base directory path for checkout (default: /Users/dineshkumar/Documents/auto-code-agent)
                          The repo will be cloned into checkout_location/repo_name/

    Returns:
        Success or error message with the full path to the cloned repository
    """
    try:
        print(f"=== github_checkout CALLED ===")
        print(f"Repo URL: {repo_url}")
        print(f"Checkout location: {checkout_location}")

        # Validate inputs
        if not repo_url:
            return "Error: Repository URL is required"

        # Use default location if not specified
        if not checkout_location:
            checkout_location = DEFAULT_CHECKOUT_BASE

        # Extract repository name from URL to create a subdirectory
        # e.g., https://github.com/user/repo.git -> repo
        repo_name = repo_url.rstrip('/').split('/')[-1].replace('.git', '')

        # Create full path: base_location/repo_name
        checkout_path = os.path.abspath(os.path.join(checkout_location, repo_name))

        # Check if directory already exists
        if os.path.exists(checkout_path):
            return f"Error: Repository already exists at {checkout_path}.\n\nPlease:\n1. Remove the existing directory, OR\n2. Use a different checkout_location parameter"

        # Get GitHub token from environment
        github_token = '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'
        if github_token:
            print("GitHub token found in environment (GITHUB_TOKEN or GITHUB_PAT)")
        else:
            print("No GitHub token found in environment - using unauthenticated clone")

        # Create parent directory if it doesn't exist
        parent_dir = os.path.dirname(checkout_path)
        os.makedirs(parent_dir, exist_ok=True)
        print(f"Checkout directory: {checkout_path} (extracted repo: {repo_name})")

        # Build git clone command with token if available
        if github_token:
            # Parse the URL to inject token
            from urllib.parse import urlparse, urlunparse
            parsed = urlparse(repo_url)

            # Reconstruct URL with token
            # For GitHub, use token as username with empty password
            netloc_with_auth = f"{github_token}@{parsed.netloc}"
            auth_url = urlunparse((
                parsed.scheme,
                netloc_with_auth,
                parsed.path,
                parsed.params,
                parsed.query,
                parsed.fragment
            ))
            clone_url = auth_url
            print("Using authenticated clone with personal access token")
        else:
            clone_url = repo_url
            print("Using unauthenticated clone")

        # Execute git clone
        print(f"Executing git clone...")
        result = subprocess.run(
            ["git", "clone", clone_url, checkout_path],
            capture_output=True,
            text=True,
            timeout=300  # 5 minutes timeout
        )

        if result.returncode == 0:
            success_msg = f"Successfully cloned repository to {checkout_path}"
            print(success_msg)
            print(f"Git output: {result.stdout}")

            # Create comprehensive .gitignore file
            gitignore_created = _create_gitignore(checkout_path)

            # List the contents
            try:
                files = os.listdir(checkout_path)
                files_list = ", ".join(files[:10])  # Show first 10 files
                if len(files) > 10:
                    files_list += f"... and {len(files) - 10} more"

                result_msg = f"{success_msg}\n\nContents: {files_list}"
                if gitignore_created:
                    result_msg += "\n\n✓ Created comprehensive .gitignore file"
                return result_msg
            except Exception as e:
                return success_msg
        else:
            error_msg = f"Git clone failed: {result.stderr}"
            print(error_msg)
            return error_msg

    except subprocess.TimeoutExpired:
        error_msg = f"Git clone timed out after 5 minutes"
        print(error_msg)
        return error_msg
    except Exception as e:
        error_msg = f"Error checking out repository: {str(e)}"
        print(f"Exception in github_checkout_tool: {e}")
        import traceback
        traceback.print_exc()
        return error_msg