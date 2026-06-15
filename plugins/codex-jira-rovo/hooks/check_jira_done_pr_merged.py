#!/usr/bin/env python3
"""Example Codex hook: block Jira Done transitions unless a PR is merged.

This is a sample guardrail, not a universal policy.

Expected hook:
- Event: PreToolUse
- Tool: mcp__atlassian_rovo_remote.transitionJiraIssue

What it does:
1. Reads the Codex hook JSON from stdin.
2. Extracts the Jira issue key from the transitionJiraIssue tool input.
3. Checks whether the target transition appears to be a "Done" transition.
4. Uses GitHub CLI to search for merged PRs mentioning the issue key.
5. Blocks the tool call if no merged PR is found.

Adapt this for your team:
- Replace GitHub search with Teamwork Graph or Jira Development panel data.
- Add repo allowlists if your organization has several GitHub repos.
- Add exceptions for docs-only or no-code Jira issue types.
"""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
from typing import Any


DONE_TRANSITION_IDS = {
    # Replace with your Jira workflow transition IDs for "Done", "Closed", etc.
    # Use the Rovo MCP tool getTransitionsForJiraIssue to discover these.
    "31",
    "41",
}

GITHUB_REPO = os.environ.get("JIRA_POLICY_GITHUB_REPO", "YOUR_GITHUB_OWNER/YOUR_GITHUB_REPO")


def emit_allow(additional_context: str | None = None) -> None:
    # For PreToolUse, exit 0 with no output means "continue".
    # Return additional context only when there is something useful for Codex to see.
    if not additional_context:
        return

    print(
        json.dumps(
            {
                "hookSpecificOutput": {
                    "hookEventName": "PreToolUse",
                    "additionalContext": additional_context,
                }
            }
        )
    )


def emit_deny(reason: str) -> None:
    print(
        json.dumps(
            {
                "hookSpecificOutput": {
                    "hookEventName": "PreToolUse",
                    "permissionDecision": "deny",
                    "permissionDecisionReason": reason,
                }
            }
        )
    )


def read_hook_input() -> dict[str, Any]:
    try:
        return json.load(sys.stdin)
    except Exception:
        return {}


def get_tool_input(hook_input: dict[str, Any]) -> dict[str, Any]:
    tool_input = hook_input.get("tool_input")
    return tool_input if isinstance(tool_input, dict) else {}


def looks_like_done_transition(tool_input: dict[str, Any]) -> bool:
    transition = tool_input.get("transition")
    transition_id = None
    if isinstance(transition, dict):
        transition_id = str(transition.get("id") or "")

    if transition_id in DONE_TRANSITION_IDS:
        return True

    # Some MCP clients may send richer transition fields. Keep this as a fallback.
    transition_blob = json.dumps(transition or {}, sort_keys=True).lower()
    return bool(re.search(r"\b(done|closed|complete|completed)\b", transition_blob))


def merged_pr_exists(issue_key: str) -> bool:
    if not issue_key or "YOUR_GITHUB_" in GITHUB_REPO:
        return False

    query = f"{issue_key} repo:{GITHUB_REPO} is:pr is:merged"
    try:
        result = subprocess.run(
            ["gh", "search", "prs", query, "--json", "number,title,url", "--limit", "1"],
            check=False,
            text=True,
            capture_output=True,
            timeout=20,
        )
    except Exception:
        return False

    if result.returncode != 0:
        return False

    try:
        prs = json.loads(result.stdout or "[]")
    except json.JSONDecodeError:
        return False

    return bool(prs)


def main() -> None:
    hook_input = read_hook_input()
    tool_input = get_tool_input(hook_input)

    if not looks_like_done_transition(tool_input):
        emit_allow()
        return

    issue_key = str(tool_input.get("issueIdOrKey") or "")
    if not issue_key:
        emit_deny("Blocked Jira Done transition: issue key was missing from transitionJiraIssue input.")
        return

    if merged_pr_exists(issue_key):
        emit_allow(f"Verified merged PR for Jira issue {issue_key}.")
        return

    emit_deny(
        "Blocked Jira Done transition: no merged GitHub PR was found for "
        f"{issue_key}. Link or merge the associated PR, or ask a maintainer to override the policy."
    )


if __name__ == "__main__":
    main()
