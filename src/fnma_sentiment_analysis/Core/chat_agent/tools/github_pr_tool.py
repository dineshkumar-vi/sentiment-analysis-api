import os
import subprocess
import time
from datetime import datetime

from langchain_core.tools import tool


@tool("create_pull_request")
def github_pr_tool(
    project_folder: str,
    pr_title: str = "",
    pr_description: str = "",
    branch_name: str = "",
    base_branch: str = "main",
    commit_message: str = "",
    auto_detect_changes: bool = True
) -> str:
    """
    Create a GitHub Pull Request for code changes in a project.

    This tool will:
    1. Check for uncommitted changes in the git repository
    2. Create a new feature branch (or use existing)
    3. Stage and commit all changes
    4. Push the branch to remote
    5. Create a Pull Request using GitHub CLI

    Use this tool when:
    - User asks to create a PR
    - User asks to submit changes for review
    - After completing a feature/bugfix and wants to create PR
    - User says "create pull request", "open PR", "submit for review"

    Args:
        project_folder: Path to the git repository/project folder
        pr_title: Title for the pull request (auto-generated if not provided)
        pr_description: Description/body for the PR (auto-generated if not provided)
        branch_name: Name for the feature branch (auto-generated if not provided)
        base_branch: Base branch to merge into (default: "main")
        commit_message: Commit message (auto-generated if not provided)
        auto_detect_changes: Automatically detect and describe changes (default: True)

    Returns:
        Result with PR URL and details
    """
    try:
        print(f"=== create_pull_request CALLED ===")
        print(f"Project folder: {project_folder}")
        print(f"PR title: {pr_title if pr_title else 'auto-generate'}")
        print(f"Base branch: {base_branch}")

        # Validate project folder
        if not project_folder:
            return "Error: project_folder is required"

        project_path = os.path.abspath(project_folder)
        if not os.path.exists(project_path):
            return f"Error: Project folder not found at {project_path}"

        # Check if it's a git repository
        git_check = subprocess.run(
            ["git", "rev-parse", "--git-dir"],
            cwd=project_path,
            capture_output=True,
            text=True
        )

        if git_check.returncode != 0:
            return f"Error: {project_path} is not a git repository. Initialize git first: git init"

        print(f"✓ Git repository found at {project_path}")

        # Check for GitHub CLI
        gh_check = subprocess.run(
            ["which", "gh"],
            capture_output=True,
            text=True
        )

        if gh_check.returncode != 0:
            return "Error: GitHub CLI (gh) not found. Please install it: https://cli.github.com/"

        print("✓ GitHub CLI found")

        # Check if authenticated
        auth_check = subprocess.run(
            ["gh", "auth", "status"],
            cwd=project_path,
            capture_output=True,
            text=True
        )

        if auth_check.returncode != 0:
            return "Error: Not authenticated with GitHub CLI. Run: gh auth login"

        print("✓ GitHub CLI authenticated")

        # Auto-detect the default/base branch if not specified or if using generic "main"
        if base_branch in ["main", "master", ""]:
            print("Auto-detecting default branch...")
            # Try to get the default branch from remote
            default_branch_result = subprocess.run(
                ["git", "remote", "show", "origin"],
                cwd=project_path,
                capture_output=True,
                text=True
            )

            if default_branch_result.returncode == 0:
                # Parse output to find HEAD branch
                for line in default_branch_result.stdout.split('\n'):
                    if 'HEAD branch:' in line:
                        detected_branch = line.split(':')[1].strip()
                        print(f"Detected default branch: {detected_branch}")
                        base_branch = detected_branch
                        break

            # Fallback: check which branch exists (main or master)
            if base_branch in ["main", "master", ""]:
                # Check if main exists
                main_check = subprocess.run(
                    ["git", "rev-parse", "--verify", "origin/main"],
                    cwd=project_path,
                    capture_output=True,
                    text=True
                )
                if main_check.returncode == 0:
                    base_branch = "main"
                    print("Using 'main' as base branch")
                else:
                    # Try master
                    master_check = subprocess.run(
                        ["git", "rev-parse", "--verify", "origin/master"],
                        cwd=project_path,
                        capture_output=True,
                        text=True
                    )
                    if master_check.returncode == 0:
                        base_branch = "master"
                        print("Using 'master' as base branch")
                    else:
                        return "Error: Could not detect base branch. Please specify base_branch parameter (e.g., 'main' or 'master')"

        print(f"Base branch: {base_branch}")

        # Get current branch
        current_branch_result = subprocess.run(
            ["git", "branch", "--show-current"],
            cwd=project_path,
            capture_output=True,
            text=True
        )
        current_branch = current_branch_result.stdout.strip()
        print(f"Current branch: {current_branch}")

        # Check for uncommitted changes
        status_result = subprocess.run(
            ["git", "status", "--porcelain"],
            cwd=project_path,
            capture_output=True,
            text=True
        )

        has_changes = bool(status_result.stdout.strip())
        print(f"Has uncommitted changes: {has_changes}")

        if not has_changes:
            # Check if current branch has commits ahead of base
            # First, fetch latest from remote to ensure we have up-to-date refs
            print(f"Fetching latest from origin...")
            fetch_result = subprocess.run(
                ["git", "fetch", "origin", base_branch],
                cwd=project_path,
                capture_output=True,
                text=True
            )

            # Check commits ahead
            ahead_check = subprocess.run(
                ["git", "rev-list", f"origin/{base_branch}..HEAD", "--count"],
                cwd=project_path,
                capture_output=True,
                text=True
            )
            commits_ahead = int(ahead_check.stdout.strip()) if ahead_check.returncode == 0 else 0

            if commits_ahead == 0:
                return f"No changes to create PR. Working directory is clean and no commits ahead of origin/{base_branch}.\n\nTip: Make sure you have committed and your changes are different from the base branch."

            print(f"No uncommitted changes, but {commits_ahead} commits ahead of origin/{base_branch}")

        # Auto-detect changed files for better PR description
        changed_files = []
        if auto_detect_changes:
            # Get list of modified/added files
            diff_result = subprocess.run(
                ["git", "diff", "--name-status", "HEAD"],
                cwd=project_path,
                capture_output=True,
                text=True
            )

            # Also check untracked files
            untracked_result = subprocess.run(
                ["git", "ls-files", "--others", "--exclude-standard"],
                cwd=project_path,
                capture_output=True,
                text=True
            )

            if diff_result.stdout:
                for line in diff_result.stdout.strip().split('\n'):
                    if line:
                        parts = line.split('\t')
                        if len(parts) == 2:
                            status, filepath = parts
                            changed_files.append(f"{status}\t{filepath}")

            if untracked_result.stdout:
                for filepath in untracked_result.stdout.strip().split('\n'):
                    if filepath:
                        changed_files.append(f"A\t{filepath}")

            print(f"Detected {len(changed_files)} changed files")

        # Generate branch name if not provided
        if not branch_name:
            timestamp = datetime.now().strftime("%Y%m%d-%H%M%S")
            branch_name = f"feature/auto-{timestamp}"
            print(f"Generated branch name: {branch_name}")

        # Create and checkout new branch if needed
        if current_branch == base_branch or current_branch == "":
            if not has_changes:
                return f"Error: Cannot create PR. You are on the base branch '{base_branch}' with no uncommitted changes.\n\nPlease:\n1. Make your code changes first, OR\n2. Create a feature branch with: git checkout -b feature/your-feature-name"

            print(f"Creating new branch from {base_branch}: {branch_name}")
            checkout_result = subprocess.run(
                ["git", "checkout", "-b", branch_name],
                cwd=project_path,
                capture_output=True,
                text=True
            )
            if checkout_result.returncode != 0:
                return f"Error creating branch: {checkout_result.stderr}"
            print(f"✓ Created and checked out branch: {branch_name}")
        else:
            branch_name = current_branch
            print(f"Using existing branch: {branch_name}")

        # Validate: make sure we're not trying to PR from base to base
        if branch_name == base_branch:
            return f"Error: Cannot create PR from base branch '{base_branch}' to itself.\n\nPlease create a feature branch first:\ngit checkout -b feature/your-feature-name"

        # Stage and commit changes if there are uncommitted changes
        if has_changes:
            # Stage all changes
            print("Staging all changes...")
            add_result = subprocess.run(
                ["git", "add", "-A"],
                cwd=project_path,
                capture_output=True,
                text=True
            )
            if add_result.returncode != 0:
                return f"Error staging changes: {add_result.stderr}"

            # Force add important project files that might be in .gitignore
            important_files = [
                "package.json",
                "package-lock.json",
                "pom.xml",
                "build.gradle",
                "build.gradle.kts",
                "settings.gradle",
                "settings.gradle.kts",
                "requirements.txt",
                "setup.py",
                "pyproject.toml",
                "Cargo.toml",
                "go.mod",
                "go.sum",
                "Gemfile",
                "Gemfile.lock",
                "composer.json",
                "composer.lock",
                ".gitignore",
                "README.md",
                "Dockerfile",
                "docker-compose.yml",
                ".env.example",
                "tsconfig.json",
                "angular.json",
                "nest-cli.json"
            ]

            print("Force adding important project files if they exist...")
            for file in important_files:
                file_path = os.path.join(project_path, file)
                if os.path.exists(file_path):
                    force_add_result = subprocess.run(
                        ["git", "add", "-f", file],
                        cwd=project_path,
                        capture_output=True,
                        text=True
                    )
                    if force_add_result.returncode == 0:
                        print(f"  ✓ Force added: {file}")

            # Check what files are actually staged
            staged_result = subprocess.run(
                ["git", "diff", "--cached", "--name-only"],
                cwd=project_path,
                capture_output=True,
                text=True
            )

            if staged_result.returncode == 0 and staged_result.stdout.strip():
                staged_files = staged_result.stdout.strip().split('\n')
                print(f"\n📋 Files staged for commit ({len(staged_files)}):")
                for f in staged_files[:20]:  # Show first 20
                    print(f"  - {f}")
                if len(staged_files) > 20:
                    print(f"  ... and {len(staged_files) - 20} more files")
            else:
                print("⚠️ Warning: No files staged for commit")

            # Generate commit message if not provided
            if not commit_message:
                if changed_files:
                    # Categorize changes
                    added = sum(1 for f in changed_files if f.startswith('A'))
                    modified = sum(1 for f in changed_files if f.startswith('M'))
                    deleted = sum(1 for f in changed_files if f.startswith('D'))

                    change_parts = []
                    if added:
                        change_parts.append(f"{added} file(s) added")
                    if modified:
                        change_parts.append(f"{modified} file(s) modified")
                    if deleted:
                        change_parts.append(f"{deleted} file(s) deleted")

                    commit_message = f"Auto-generated commit: {', '.join(change_parts)}"
                else:
                    commit_message = "Auto-generated commit: Update files"

                print(f"Generated commit message: {commit_message}")

            # Commit changes
            print("Committing changes...")
            commit_result = subprocess.run(
                ["git", "commit", "-m", commit_message],
                cwd=project_path,
                capture_output=True,
                text=True
            )
            if commit_result.returncode != 0:
                return f"Error committing changes: {commit_result.stderr}"
            print("✓ Changes committed")

        # Show branch status before pushing
        print("\n" + "=" * 60)
        print("BRANCH STATUS SUMMARY")
        print("=" * 60)
        print(f"Current branch: {branch_name}")
        print(f"Base branch: {base_branch}")
        print(f"Uncommitted changes: {'Yes' if has_changes else 'No'}")

        # Get commit count
        commit_count_result = subprocess.run(
            ["git", "rev-list", "HEAD", "--count"],
            cwd=project_path,
            capture_output=True,
            text=True
        )
        if commit_count_result.returncode == 0:
            print(f"Total commits on branch: {commit_count_result.stdout.strip()}")

        # Show last commit
        last_commit_result = subprocess.run(
            ["git", "log", "-1", "--oneline"],
            cwd=project_path,
            capture_output=True,
            text=True
        )
        if last_commit_result.returncode == 0:
            print(f"Last commit: {last_commit_result.stdout.strip()}")
        print("=" * 60 + "\n")

        # Push branch to remote
        print(f"Pushing branch {branch_name} to remote...")
        push_result = subprocess.run(
            ["git", "push", "-u", "origin", branch_name, "--force-with-lease"],
            cwd=project_path,
            capture_output=True,
            text=True
        )
        if push_result.returncode != 0:
            # If push fails, provide helpful error message
            error_msg = push_result.stderr
            if "fetch first" in error_msg.lower() or "rejected" in error_msg.lower():
                return f"""Error pushing branch: The remote has changes that you don't have locally.

{error_msg}

Please try:
1. git fetch origin
2. git pull origin {branch_name}
3. Then try creating the PR again
"""
            else:
                return f"Error pushing branch: {error_msg}"
        print("✓ Branch pushed to remote")

        # Generate PR title if not provided
        if not pr_title:
            # Try to use commit message as title
            if commit_message:
                pr_title = commit_message.split('\n')[0]  # First line only
            else:
                pr_title = f"Changes from {branch_name}"
            print(f"Generated PR title: {pr_title}")

        # Generate PR description if not provided
        if not pr_description:
            description_parts = ["## Changes"]

            if changed_files:
                description_parts.append("\nThis PR includes the following changes:\n")

                # Group by type
                added_files = [f.split('\t')[1] for f in changed_files if f.startswith('A')]
                modified_files = [f.split('\t')[1] for f in changed_files if f.startswith('M')]
                deleted_files = [f.split('\t')[1] for f in changed_files if f.startswith('D')]

                if added_files:
                    description_parts.append("### Added Files")
                    for f in added_files[:10]:  # Limit to 10
                        description_parts.append(f"- `{f}`")
                    if len(added_files) > 10:
                        description_parts.append(f"- ... and {len(added_files) - 10} more")

                if modified_files:
                    description_parts.append("\n### Modified Files")
                    for f in modified_files[:10]:
                        description_parts.append(f"- `{f}`")
                    if len(modified_files) > 10:
                        description_parts.append(f"- ... and {len(modified_files) - 10} more")

                if deleted_files:
                    description_parts.append("\n### Deleted Files")
                    for f in deleted_files[:10]:
                        description_parts.append(f"- `{f}`")
                    if len(deleted_files) > 10:
                        description_parts.append(f"- ... and {len(deleted_files) - 10} more")

            description_parts.append("\n## Testing")
            description_parts.append("- [ ] Tests have been added/updated")
            description_parts.append("- [ ] All tests pass")
            description_parts.append("- [ ] Code has been reviewed")

            description_parts.append("\n---")
            description_parts.append("*This PR was automatically generated*")

            pr_description = '\n'.join(description_parts)

        # Final validation: Check if there are commits to compare
        print(f"Validating commits between origin/{base_branch} and {branch_name}...")
        compare_check = subprocess.run(
            ["git", "rev-list", f"origin/{base_branch}..{branch_name}", "--count"],
            cwd=project_path,
            capture_output=True,
            text=True
        )

        if compare_check.returncode == 0:
            commits_to_pr = int(compare_check.stdout.strip())
            print(f"Found {commits_to_pr} commit(s) to include in PR")

            if commits_to_pr == 0:
                return f"""Error: No commits to create PR.

Your branch '{branch_name}' has no commits that differ from 'origin/{base_branch}'.

Possible solutions:
1. Make sure you've committed your changes: git add . && git commit -m "Your message"
2. Check you're on the correct branch: git branch
3. Verify the base branch is correct (current: {base_branch})
4. Pull latest changes: git fetch origin && git pull origin {base_branch}
"""

        # Create Pull Request
        print(f"Creating pull request: {branch_name} -> {base_branch}...")
        pr_result = subprocess.run(
            [
                "gh", "pr", "create",
                "--base", base_branch,
                "--head", branch_name,
                "--title", pr_title,
                "--body", pr_description
            ],
            cwd=project_path,
            capture_output=True,
            text=True
        )

        if pr_result.returncode != 0:
            error_msg = pr_result.stderr
            # Provide helpful error messages for common issues
            if "No commits between" in error_msg or "no commits" in error_msg.lower():
                return f"""Error creating pull request: No commits to compare.

Branch: {branch_name}
Base: {base_branch}

This usually means:
1. Your branch is up to date with the base branch (no changes to merge)
2. You're trying to create a PR from the base branch to itself
3. The branches are identical

GitHub CLI error: {error_msg}

Please make sure you have committed changes on your branch that differ from {base_branch}.
"""
            elif "already exists" in error_msg.lower():
                return f"Error: A pull request already exists for {branch_name}.\n\nGitHub CLI error: {error_msg}"
            else:
                return f"Error creating pull request: {error_msg}\n\nPlease check your branch configuration and try again."

        # Extract PR URL from output
        pr_url = pr_result.stdout.strip()
        print(f"✓ Pull request created: {pr_url}")

        # Get PR details
        pr_number = pr_url.split('/')[-1] if '/' in pr_url else "unknown"

        success_message = f"""
✓ Successfully created Pull Request!

PR #{pr_number}: {pr_title}
URL: {pr_url}
Base: {base_branch} ← Head: {branch_name}

Changes:
{f'{len(changed_files)} files changed' if changed_files else 'Multiple commits included'}

Next steps:
1. Review the PR at: {pr_url}
2. Address any code review comments
3. Merge when approved

The PR is now ready for review!
"""
        return success_message

    except subprocess.TimeoutExpired:
        return "Error: Git/GitHub CLI command timed out"
    except Exception as e:
        error_msg = f"Error creating pull request: {str(e)}"
        print(error_msg)
        import traceback
        traceback.print_exc()
        return error_msg