import os
import subprocess
import json
from typing import Dict, Any

from langchain_core.tools import tool


def _run_gh_command(command: list[str]) -> tuple[bool, str]:
    """
    Run a GitHub CLI command and return success status and output.

    Args:
        command: List of command arguments for gh CLI

    Returns:
        Tuple of (success: bool, output: str)
    """
    try:
        result = subprocess.run(
            command,
            capture_output=True,
            text=True,
            timeout=30
        )

        if result.returncode == 0:
            return True, result.stdout
        else:
            return False, result.stderr

    except subprocess.TimeoutExpired:
        return False, "Command timed out after 30 seconds"
    except Exception as e:
        return False, f"Error running command: {str(e)}"


def _get_pr_details(pr_number: str, repo: str = None) -> Dict[str, Any]:
    """
    Get PR details including status, reviews, and comments.

    Args:
        pr_number: Pull request number
        repo: Repository in format "owner/repo" (optional, uses current repo if not specified)

    Returns:
        Dictionary with PR details
    """
    cmd = ["gh", "pr", "view", pr_number, "--json",
           "title,state,number,author,reviews,comments,statusCheckRollup,mergeable,reviewDecision"]

    if repo:
        cmd.extend(["--repo", repo])

    success, output = _run_gh_command(cmd)

    if not success:
        return {"error": f"Failed to get PR details: {output}"}

    try:
        return json.loads(output)
    except json.JSONDecodeError:
        return {"error": "Failed to parse PR details"}


def _get_review_comments(pr_number: str, repo: str = None) -> list[Dict[str, Any]]:
    """
    Get all review comments on a pull request.

    Args:
        pr_number: Pull request number
        repo: Repository in format "owner/repo" (optional)

    Returns:
        List of review comment dictionaries
    """
    cmd = ["gh", "api", f"repos/{repo}/pulls/{pr_number}/comments"]

    if not repo:
        # Get current repo
        success, repo_output = _run_gh_command(["gh", "repo", "view", "--json", "nameWithOwner", "-q", ".nameWithOwner"])
        if success:
            repo = repo_output.strip()
            cmd = ["gh", "api", f"repos/{repo}/pulls/{pr_number}/comments"]
        else:
            return [{"error": "Could not determine repository"}]

    success, output = _run_gh_command(cmd)

    if not success:
        return [{"error": f"Failed to get review comments: {output}"}]

    try:
        return json.loads(output)
    except json.JSONDecodeError:
        return [{"error": "Failed to parse review comments"}]


def _format_pr_status(pr_details: Dict[str, Any]) -> str:
    """Format PR status into readable text."""
    if "error" in pr_details:
        return pr_details["error"]

    status_parts = [
        f"📋 **Pull Request #{pr_details.get('number', 'N/A')}**",
        f"Title: {pr_details.get('title', 'N/A')}",
        f"Author: {pr_details.get('author', {}).get('login', 'N/A')}",
        f"State: {pr_details.get('state', 'N/A')}",
        f"Mergeable: {pr_details.get('mergeable', 'UNKNOWN')}",
        f"Review Decision: {pr_details.get('reviewDecision', 'PENDING')}",
        ""
    ]

    # Status checks
    status_checks = pr_details.get('statusCheckRollup', [])
    if status_checks:
        status_parts.append("**CI/CD Status Checks:**")
        for check in status_checks:
            status = check.get('status', check.get('conclusion', 'UNKNOWN'))
            name = check.get('name', 'Unknown Check')
            status_parts.append(f"  - {name}: {status}")
        status_parts.append("")

    # Reviews
    reviews = pr_details.get('reviews', [])
    if reviews:
        status_parts.append("**Reviews:**")
        for review in reviews:
            author = review.get('author', {}).get('login', 'Unknown')
            state = review.get('state', 'UNKNOWN')
            body = review.get('body', '')
            status_parts.append(f"  - {author}: {state}")
            if body:
                status_parts.append(f"    Comment: {body[:200]}")
        status_parts.append("")

    return "\n".join(status_parts)


def _format_review_comments(comments: list[Dict[str, Any]]) -> str:
    """Format review comments into readable text."""
    if not comments:
        return "No review comments found."

    if isinstance(comments, list) and len(comments) > 0 and "error" in comments[0]:
        return comments[0]["error"]

    comment_parts = ["**Review Comments:**", ""]

    for i, comment in enumerate(comments, 1):
        author = comment.get('user', {}).get('login', 'Unknown')
        body = comment.get('body', 'No comment text')
        path = comment.get('path', 'Unknown file')
        line = comment.get('line', comment.get('original_line', 'N/A'))

        comment_parts.append(f"{i}. **{author}** commented on `{path}` (line {line}):")
        comment_parts.append(f"   {body}")
        comment_parts.append("")

    return "\n".join(comment_parts)


def _extract_actionable_issues(comments: list[Dict[str, Any]]) -> list[Dict[str, str]]:
    """
    Extract actionable issues from review comments.

    Returns:
        List of dictionaries with file, line, issue description
    """
    issues = []

    for comment in comments:
        if "error" in comment:
            continue

        file_path = comment.get('path', '')
        line = comment.get('line', comment.get('original_line', ''))
        body = comment.get('body', '')

        if file_path and body:
            issues.append({
                "file": file_path,
                "line": str(line) if line else "unknown",
                "issue": body,
                "author": comment.get('user', {}).get('login', 'Unknown')
            })

    return issues


@tool("pr_review_checker")
def pr_review_handler_tool(
    pr_number: str,
    repo: str = None,
    auto_fix: bool = True,
    project_folder: str = ""
) -> str:
    """
    Check pull request status, review comments, and optionally auto-fix issues.

    Use this tool when the user asks to:
    - Check PR status
    - Check pull request reviews
    - View PR comments
    - Fix issues from PR review comments
    - Address review feedback
    - Auto-fix PR review issues

    This tool will:
    1. Fetch PR status including CI/CD checks
    2. Get all review comments
    3. Extract actionable feedback
    4. (If auto_fix=True) Automatically fix code issues using Claude Code

    Args:
        pr_number: Pull request number (e.g., "123")
        repo: Repository in format "owner/repo" (optional, uses current repo if not specified)
        auto_fix: Whether to automatically fix issues found in review comments (default: True)
        project_folder: Project directory where code should be fixed (required if auto_fix=True)

    Returns:
        PR status, review comments, and fix results if auto_fix is enabled
    """
    try:
        print(f"=== pr_review_checker CALLED ===")
        print(f"PR Number: {pr_number}")
        print(f"Repository: {repo or 'current repo'}")
        print(f"Auto-fix: {auto_fix}")
        print(f"Project folder: {project_folder}")

        # Get PR details and status
        print("\nFetching PR details...")
        pr_details = _get_pr_details(pr_number, repo)
        pr_status_text = _format_pr_status(pr_details)

        # Get review comments
        print("Fetching review comments...")
        comments = _get_review_comments(pr_number, repo)
        comments_text = _format_review_comments(comments)

        result_parts = [
            pr_status_text,
            "",
            "=" * 60,
            "",
            comments_text
        ]

        # Auto-fix issues if requested
        if auto_fix and not ("error" in pr_details):
            print("\nExtracting actionable issues from comments...")
            issues = _extract_actionable_issues(comments)

            if issues:
                result_parts.append("")
                result_parts.append("=" * 60)
                result_parts.append("")
                result_parts.append(f"**Found {len(issues)} actionable issue(s) to fix**")
                result_parts.append("")

                if not project_folder:
                    result_parts.append("⚠️ Warning: No project_folder specified. Cannot auto-fix issues.")
                    result_parts.append("Please provide project_folder parameter to enable auto-fix.")
                else:
                    # Import claude_code_tool here to avoid circular imports
                    from src.fnma_sentiment_analysis.Core.chat_agent.tools.claude_code_tool import claude_code_tool

                    # Build fix request for Claude Code
                    fix_request_parts = [
                        "Please review and fix the following issues from the pull request review:\n"
                    ]

                    for i, issue in enumerate(issues, 1):
                        fix_request_parts.append(
                            f"{i}. File: {issue['file']} (line {issue['line']})\n"
                            f"   Reviewer: {issue['author']}\n"
                            f"   Issue: {issue['issue']}\n"
                        )

                    fix_request = "\n".join(fix_request_parts)

                    print("\n" + "=" * 60)
                    print("CALLING CLAUDE CODE TO FIX ISSUES")
                    print("=" * 60)
                    print(fix_request)

                    result_parts.append("🔧 **Attempting to auto-fix issues with Claude Code...**")
                    result_parts.append("")

                    # Call claude_code_tool to fix the issues
                    # Note: claude_code_tool is a LangChain tool, use .invoke() method
                    try:
                        fix_result = claude_code_tool.invoke({
                            "query": fix_request,
                            "project_folder": project_folder,
                            "context": f"Fixing issues from PR #{pr_number} review comments",
                            "auto_generate_tests": False  # Don't auto-generate tests for fixes
                        })

                        result_parts.append("**Fix Results:**")
                        result_parts.append(str(fix_result))
                        result_parts.append("")
                        result_parts.append("✅ Review the changes and commit them to the PR branch if they look good.")
                    except Exception as fix_error:
                        result_parts.append(f"❌ Error attempting auto-fix: {str(fix_error)}")
                        result_parts.append("Please fix the issues manually.")
            else:
                result_parts.append("")
                result_parts.append("✅ No actionable issues found in review comments.")

        return "\n".join(result_parts)

    except Exception as e:
        error_msg = f"Error in pr_review_handler_tool: {str(e)}"
        print(f"\n{error_msg}")
        import traceback
        traceback.print_exc()
        return error_msg


@tool("pr_status_checker")
def pr_status_checker_tool(pr_number: str, repo: str = None) -> str:
    """
    Check pull request status without auto-fixing issues.

    Use this tool when the user wants to:
    - Check PR status only
    - View PR review status
    - See CI/CD check results

    Args:
        pr_number: Pull request number (e.g., "123")
        repo: Repository in format "owner/repo" (optional, uses current repo if not specified)

    Returns:
        PR status including reviews and CI/CD checks
    """
    try:
        print(f"=== pr_status_checker CALLED ===")
        print(f"PR Number: {pr_number}")
        print(f"Repository: {repo or 'current repo'}")

        # Get PR details and status
        pr_details = _get_pr_details(pr_number, repo)
        return _format_pr_status(pr_details)

    except Exception as e:
        error_msg = f"Error checking PR status: {str(e)}"
        print(f"\n{error_msg}")
        return error_msg