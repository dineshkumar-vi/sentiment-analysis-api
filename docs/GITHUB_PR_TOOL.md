# GitHub Pull Request Tool

The GitHub Pull Request tool automatically creates pull requests for your code changes, streamlining the code review workflow.

## Overview

This tool automates the entire PR creation process:
1. Detects uncommitted changes in your git repository
2. Creates a new feature branch (or uses existing)
3. Stages and commits all changes
4. Pushes the branch to remote
5. Creates a Pull Request using GitHub CLI

## Prerequisites

### 1. Git Repository
Your project must be a git repository:
```bash
git init
git remote add origin https://github.com/username/repo.git
```

### 2. GitHub CLI (gh)
Install GitHub CLI:
```bash
# macOS
brew install gh

# Windows
winget install --id GitHub.cli

# Linux
sudo apt install gh
```

### 3. GitHub Authentication
Authenticate with GitHub:
```bash
gh auth login
```

## Usage

### Basic Usage

**Simple PR Creation:**
```
User: "Create a pull request for my changes"
```

The tool will:
- Auto-detect changed files
- Create a feature branch
- Commit changes
- Push to remote
- Open PR with auto-generated title and description

### After Creating Code

**Complete Workflow:**
```
User: "Create a user authentication module and open a PR"
```

The agent will:
1. Create authentication code with `claude_code_assistant`
2. Auto-generate unit tests
3. Create PR with `create_pull_request`

### Custom PR Details

**With Custom Title and Description:**
```
User: "Create a PR titled 'Add authentication' with description 'Implements JWT-based auth'"
```

## Tool Parameters

### Required Parameters

- **project_folder**: Path to the git repository

### Optional Parameters

- **pr_title**: Title for the pull request
  - Default: Auto-generated from commit message or branch name
  - Example: `"Add user authentication feature"`

- **pr_description**: Description/body for the PR
  - Default: Auto-generated with file changes and checklist
  - Example: `"This PR adds JWT authentication with tests"`

- **branch_name**: Name for the feature branch
  - Default: Auto-generated as `feature/auto-YYYYMMDD-HHMMSS`
  - Example: `"feature/add-auth"`

- **base_branch**: Base branch to merge into
  - Default: `"main"`
  - Options: `"main"`, `"master"`, `"develop"`, etc.

- **commit_message**: Commit message for changes
  - Default: Auto-generated based on changed files
  - Example: `"Add authentication module with tests"`

- **auto_detect_changes**: Automatically detect and describe changes
  - Default: `True`
  - Set to `False` to skip auto-detection

## Examples

### Example 1: Simple PR After Code Changes

**User Request:**
```
Create a calculator module in /projects/calc and create a PR
```

**What Happens:**
1. Creates `/projects/calc/calculator.py`
2. Auto-generates `/projects/calc/tests/test_calculator.py`
3. Creates feature branch `feature/auto-20250215-143022`
4. Commits: `"Auto-generated commit: 2 file(s) added"`
5. Pushes to remote
6. Creates PR with auto-generated details

**PR Output:**
```
✓ Successfully created Pull Request!

PR #42: Auto-generated commit: 2 file(s) added
URL: https://github.com/username/repo/pull/42
Base: main ← Head: feature/auto-20250215-143022

Changes:
2 files changed

Next steps:
1. Review the PR at: https://github.com/username/repo/pull/42
2. Address any code review comments
3. Merge when approved
```

### Example 2: Complete Workflow with Custom Details

**User Request:**
```
Clone https://github.com/myorg/api to /tmp/api, add email validation, and create PR titled "Add email validation"
```

**What Happens:**
1. Clones repository to `/tmp/api`
2. Creates email validation code
3. Auto-generates tests
4. Creates PR with custom title

**Agent Workflow:**
```
1. github_checkout(
     repo_url="https://github.com/myorg/api",
     checkout_location="/tmp/api"
   )

2. claude_code_assistant(
     query="add email validation",
     project_folder="/tmp/api"
   )
   -> Creates code and tests automatically

3. create_pull_request(
     project_folder="/tmp/api",
     pr_title="Add email validation"
   )
   -> Creates PR
```

### Example 3: Custom Branch and Base

**User Request:**
```
Create PR from feature/auth-update to develop branch
```

**Agent calls:**
```
create_pull_request(
    project_folder="/current/project",
    branch_name="feature/auth-update",
    base_branch="develop"
)
```

## Auto-Generated PR Description

When PR description is not provided, the tool generates a comprehensive description:

```markdown
## Changes

This PR includes the following changes:

### Added Files
- `src/auth/authenticator.py`
- `src/auth/jwt_handler.py`
- `tests/test_authenticator.py`

### Modified Files
- `src/config.py`
- `README.md`

## Testing
- [ ] Tests have been added/updated
- [ ] All tests pass
- [ ] Code has been reviewed

---
*This PR was automatically generated*
```

## Workflow Integration

### Full Development Workflow

**User Request:**
```
Create a REST API with CRUD operations in /api/users and submit a PR
```

**Complete Flow:**
```
Step 1: Create Code
└─> claude_code_assistant creates:
    ├─ /api/users/routes.py
    ├─ /api/users/models.py
    └─ /api/users/service.py

Step 2: Auto-Generate Tests
└─> Automatically creates:
    ├─ /api/users/tests/test_routes.py
    ├─ /api/users/tests/test_models.py
    └─ /api/users/tests/test_service.py

Step 3: Create PR
└─> create_pull_request:
    ├─ Creates feature branch
    ├─ Commits 6 files
    ├─ Pushes to remote
    └─ Opens PR #45
```

### With Existing Repository

**User Request:**
```
Add pagination to the API and create a PR
```

**Flow:**
```
1. Code is created in existing repo
2. Tests are auto-generated
3. PR is created from changes
```

## Branch Naming

The tool automatically generates branch names following best practices:

**Auto-Generated Pattern:**
```
feature/auto-YYYYMMDD-HHMMSS
```

**Examples:**
- `feature/auto-20250215-143022`
- `feature/auto-20250215-150530`

**Custom Branch Names:**
You can specify custom branch names:
- `feature/user-auth`
- `bugfix/login-error`
- `enhancement/add-logging`

## Commit Messages

Auto-generated commit messages describe the changes:

**Format:**
```
Auto-generated commit: X file(s) added, Y file(s) modified, Z file(s) deleted
```

**Examples:**
- `Auto-generated commit: 3 file(s) added`
- `Auto-generated commit: 2 file(s) added, 1 file(s) modified`
- `Auto-generated commit: 5 file(s) modified`

**Custom Commit Messages:**
Specify your own:
```
User: "Create PR with commit message 'Implement user authentication'"
```

## Error Handling

### Not a Git Repository

**Error:**
```
Error: /path/to/folder is not a git repository. Initialize git first: git init
```

**Solution:**
```bash
cd /path/to/folder
git init
git remote add origin https://github.com/username/repo.git
```

### GitHub CLI Not Found

**Error:**
```
Error: GitHub CLI (gh) not found. Please install it: https://cli.github.com/
```

**Solution:**
```bash
# Install GitHub CLI
brew install gh  # macOS
# or
winget install --id GitHub.cli  # Windows
```

### Not Authenticated

**Error:**
```
Error: Not authenticated with GitHub CLI. Run: gh auth login
```

**Solution:**
```bash
gh auth login
# Follow the prompts to authenticate
```

### No Changes to Commit

**Error:**
```
No changes to create PR. Working directory is clean and no commits ahead of base branch.
```

**Solution:**
- Make some code changes first
- Or if changes exist on a different branch, specify the branch name

### Push Failed

**Error:**
```
Error pushing branch: remote: Permission denied
```

**Solution:**
- Check repository permissions
- Verify GitHub authentication: `gh auth status`
- Ensure you have push access to the repository

## Best Practices

### 1. Work in Feature Branches

Always create feature branches for new work:
```
User: "Create a feature branch for user-profiles and add profile API"
```

### 2. Descriptive PR Titles

Provide clear, descriptive PR titles:
```
Good: "Add JWT authentication with refresh tokens"
Bad: "Auth stuff"
```

### 3. Comprehensive Descriptions

Include details in PR descriptions:
- What changed
- Why it changed
- How to test
- Related issues

### 4. Review Before Merging

Always review the PR before merging:
```
Next steps:
1. Review the PR at: https://github.com/username/repo/pull/42
2. Address any code review comments
3. Merge when approved
```

### 5. Run Tests Locally First

Before creating PR, verify tests pass:
```bash
pytest tests/ -v
npm test
mvn test
```

## Advanced Usage

### Multiple PRs for Different Features

Create separate PRs for different features:

```
User: "Add login feature and create PR"
[PR #41 created]

User: "Add logout feature and create another PR"
[PR #42 created]
```

### Update Existing PR

To update an existing PR, just push more commits:

```
User: "Add more validation to the auth module"
[Code is added and committed to same branch]
[PR is automatically updated]
```

### PR to Different Branches

Create PRs to different base branches:

```
User: "Create PR to develop branch"
-> base_branch: "develop"

User: "Create PR to staging branch"
-> base_branch: "staging"
```

## Integration with CI/CD

PRs created by this tool work seamlessly with CI/CD:

### GitHub Actions

```yaml
# .github/workflows/test.yml
name: Test PR

on:
  pull_request:
    branches: [ main, develop ]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Run tests
        run: pytest tests/ -v
```

### Auto-Merge on Success

Configure auto-merge for PRs that pass all checks:

```bash
gh pr merge --auto --squash
```

## Example Session

```
User: "Clone https://github.com/myorg/webapp to /tmp/webapp, add a new feature for user profiles, and create a pull request"

Agent: I'll help you with that complete workflow.

[1] Cloning repository...
✓ Successfully cloned repository to /tmp/webapp
Contents: src, tests, README.md, ... and 25 more

[2] Creating user profiles feature...
[Claude Code creates profile code]
✓ Successfully created/modified 4 files in /tmp/webapp

[3] Auto-generating unit tests...
✓ Successfully generated unit tests!
Test File: /tmp/webapp/tests/test_user_profiles.py
Framework: pytest
Test Count: 18 test cases

[4] Creating pull request...
✓ Successfully created Pull Request!

PR #53: Add user profiles feature
URL: https://github.com/myorg/webapp/pull/53
Base: main ← Head: feature/auto-20250215-143500

Changes:
8 files changed

Next steps:
1. Review the PR at: https://github.com/myorg/webapp/pull/53
2. Address any code review comments
3. Merge when approved

The PR is now ready for review!
```

## Troubleshooting

### Branch Already Exists

**Problem:** Branch name already exists

**Solution:**
- Specify a different branch name
- Or delete the old branch: `git branch -D branch-name`

### Conflicts with Base Branch

**Problem:** Conflicts when creating PR

**Solution:**
- Pull latest changes: `git pull origin main`
- Resolve conflicts manually
- Create PR again

### Large Number of Files

**Problem:** Too many files in PR

**Solution:**
- Consider splitting into multiple smaller PRs
- Each PR should focus on one feature/fix

## Summary

The GitHub PR tool provides:
- ✅ Automated PR creation workflow
- ✅ Auto-generated branch names and commit messages
- ✅ Comprehensive PR descriptions
- ✅ Integration with GitHub CLI
- ✅ Support for custom titles, descriptions, and branches
- ✅ Automatic change detection
- ✅ Seamless integration with code generation tools

Every time you complete a feature, you can create a PR with a simple request!