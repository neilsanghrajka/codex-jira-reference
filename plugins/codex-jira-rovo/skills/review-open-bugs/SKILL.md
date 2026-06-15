---
name: review-open-bugs
description: Review open Jira bugs in the team's primary project and prepare an engineering handoff summary. Use when the user asks Codex to review current bugs, triage open bugs, or create a bug-review summary.
---

# Review Open Bugs

1. Query open bugs in the primary Jira project:

   ```jql
   project = YOUR_DEFAULT_PROJECT_KEY AND issuetype = Bug AND statusCategory != Done ORDER BY priority DESC, updated DESC
   ```

2. Group the bugs by severity, owner, status, and blocked state when those fields are available.
3. Identify stale, duplicate-looking, or under-specified issues.
4. Call out issues that appear to have linked PRs or deployments through Teamwork Graph context.
5. Produce a concise handoff with recommended next actions.
6. Do not edit Jira unless the user explicitly asks for updates.

