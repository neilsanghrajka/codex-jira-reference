# Codex Jira Reference

This is a public, placeholder-safe reference package for connecting Codex to Jira through the official Atlassian Rovo MCP Server.

It uses the same repo-marketplace layout that `$plugin-creator` scaffolds for shared Codex plugins: a marketplace file at `.agents/plugins/marketplace.json`, with the installable plugin under `plugins/codex-jira-rovo/`.

It is designed for teams that want the same Jira connection, but team-specific behavior: default project keys, common JQL, issue creation rules, and workflow guardrails.

Plugin-only public gist: https://gist.github.com/neilsanghrajka/cf864d1b743bee4606525dfa363fbef6

![Architecture](docs/architecture.svg)

## What This Reference Shows

- Use the official Atlassian Rovo MCP Server endpoint: `https://mcp.atlassian.com/v1/mcp/authv2`.
- Package Jira workflows as Codex skills.
- Add optional hooks so teams can enforce their own rules.
- Keep project-specific values in one place.
- Avoid publishing personal Jira site IDs, cloud IDs, or project keys.

## When To Use A Plugin

Use a plugin when several teams in the same organization need the same base Jira integration, but each team wants its own workflow rules.

Examples:

- Team A defaults to project `KAN` and uses a simple Kanban flow.
- Team B defaults to project `PAY` and requires a release note on every Done transition.
- Platform wants one shared plugin that lets Jira permissions and project discovery handle access across teams.

If your org operates in a monorepo and only needs one Jira workflow, you may not need a plugin. You can check in project-scoped Codex config and skills:

```text
your-repo/
  .codex/
    config.toml
    hooks.json
    hooks/
      check_jira_done_pr_merged.py
  .agents/
    skills/
      jira/
        SKILL.md
```

That keeps the setup local to the repository. The plugin approach is better when you want a shared package that multiple teams can install and update independently.

## Files

```text
codex-jira-reference/
  .agents/
    plugins/
      marketplace.json
  docs/
    architecture.svg
  plugins/
    codex-jira-rovo/
      .codex-plugin/
        plugin.json
      .mcp.json
      skills/
        jira/
          SKILL.md
        review-open-bugs/
          SKILL.md
      hooks/
        hooks.json
        check_jira_done_pr_merged.py
```

## Marketplace Entry

The repo marketplace entry makes the plugin visible in Codex:

```json
{
  "name": "codex-jira-rovo",
  "source": {
    "source": "local",
    "path": "./plugins/codex-jira-rovo"
  },
  "policy": {
    "installation": "AVAILABLE",
    "authentication": "ON_INSTALL"
  },
  "category": "Productivity"
}
```

## Replace These Placeholders

Before using this in a real team, replace:

- `YOUR_ATLASSIAN_SITE_URL`
- `YOUR_ATLASSIAN_CLOUD_ID_OR_SITE_URL`
- `YOUR_DEFAULT_PROJECT_KEY`
- `YOUR_GITHUB_OWNER`
- `YOUR_GITHUB_REPO`

Do not commit OAuth tokens, API tokens, personal cloud IDs, or private project IDs unless your team explicitly wants those values in source control.

## Plugin Manifest

The plugin manifest points Codex to the skill folder, the MCP config, and the optional hooks:

```json
{
  "name": "codex-jira-rovo",
  "version": "1.0.0",
  "description": "Team Jira workflows for Codex using the official Atlassian Rovo MCP Server.",
  "homepage": "https://github.com/neilsanghrajka/codex-jira-reference",
  "repository": "https://github.com/neilsanghrajka/codex-jira-reference",
  "skills": "./skills/",
  "mcpServers": "./.mcp.json",
  "hooks": "./hooks/hooks.json"
}
```

## MCP Config

The `.mcp.json` uses the official Atlassian endpoint:

```json
{
  "mcpServers": {
    "atlassian": {
      "type": "http",
      "url": "https://mcp.atlassian.com/v1/mcp/authv2"
    }
  }
}
```

Users authenticate through Atlassian OAuth when Codex first uses the server.

## Skills

The parent `jira` skill contains defaults:

- Atlassian site
- Jira project key
- whether write actions are allowed
- preferred JQL patterns
- when Codex should ask before modifying Jira

The `review-open-bugs` skill is an example workflow skill. It reads open bugs, groups them, and prepares an engineering handoff without editing Jira.

You can add more skills, for example:

- `spec-to-jira-backlog`
- `triage-new-bugs`
- `prepare-sprint-planning`
- `summarize-blocked-work`
- `create-release-notes-from-done-issues`

## Customizing

You do not have to hand-write any of this. To change behavior, just tell Codex what you want in plain language and let it do the work:

- `$skill-creator` to add or edit a skill, for example: "Use $skill-creator to add a skill that turns a spec into backlog-ready Jira stories in project KAN."
- `$plugin-creator` to change the plugin itself, for example: "Use $plugin-creator to add the spec-to-backlog skill to my codex-jira-rovo plugin."

Codex scaffolds the files, wires them into the plugin, and you can refine from there.

## Optional Hook Example

The hook example guards Jira status transitions:

- Trigger: `PreToolUse`
- Matcher: `mcp__atlassian_rovo_remote.transitionJiraIssue` or `mcp__atlassian.transitionJiraIssue`, depending on the MCP server name in your Codex config.
- Rule: if Codex tries to move a Jira issue to Done, verify that a related GitHub PR is merged.
- If no merged PR is found, block the tool call and tell Codex what to do next.

This is intentionally an example. Teams can adapt it to their own source of truth:

- GitHub PR search with `gh`
- Jira Development panel links
- Atlassian Teamwork Graph using `getTeamworkGraphContext`
- a custom internal release API

## Useful Atlassian Rovo MCP Tools

Atlassian publishes the supported tool list here:

https://support.atlassian.com/atlassian-rovo-mcp-server/docs/supported-tools/

Common Jira tools include:

- `getVisibleJiraProjects`
- `getJiraIssue`
- `getJiraIssueTypeMetaWithFields`
- `getTransitionsForJiraIssue`
- `searchJiraIssuesUsingJql`
- `createJiraIssue`
- `editJiraIssue`
- `transitionJiraIssue`
- `addCommentToJiraIssue`
- `getTeamworkGraphContext`

If your workflow needs behavior that is not exposed by the Rovo MCP tools, build a custom integration on top of the Jira Cloud REST APIs and expose it through your own MCP server or tool.

## Install Locally

For a local test:

```bash
codex plugin marketplace add ./public/codex-jira-reference
```

Then open Codex, install **Codex Jira Rovo** from the **Codex Jira Reference** marketplace, authenticate with Atlassian when prompted, and start a new thread.

For a public GitHub repo, use the repo shorthand:

```bash
codex plugin marketplace add neilsanghrajka/codex-jira-reference
```

You can also use `$plugin-creator` to wire the plugin into a local or repo marketplace from inside Codex.

## Security Notes

- Use Atlassian admin permissions to decide which Rovo MCP permission groups are allowed.
- Use OAuth unless your admin policy requires API-token auth.
- Treat Codex-side tool allowlists and hooks as workflow guardrails, not as a replacement for Atlassian permissions.
- Keep secrets out of plugin files.
- Review hook scripts before trusting them.
