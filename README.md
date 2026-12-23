# work-status plugin for Claude Code

Writes your **daily timesheet entries** and your **weekly status update** from your own local Claude Code history, so you don't have to list what you did.

It reads the sessions that the Claude desktop app's Code tab, the VS Code extension and the Claude Code CLI save on your computer (including Claude in Chrome actions inside those sessions). It is read only: it never submits a timesheet, never posts a status, and never runs git.

| Skill | Say | What you get |
|---|---|---|
| `work-status:daily-timesheet` | "write my timesheet", "yesterday's timesheet", "scrum update" | Rows ready to paste into your tracker, hours marked `[confirm]` |
| `work-status:weekly-status` | "write my weekly status", "weekly update" | The status in your team's template, short and non-technical |
| `work-status:setup` | "set up work status", "change my manager to ..." | Creates or edits your personal profile |

## Why each person installs it

The history lives only on your own computer, in `~/.claude/projects/`. So the plugin has to be installed on each person's machine. Uploading it as a claude.ai skill would not work, because claude.ai cannot read local files.

## Requirements

- Claude Code (desktop app Code tab, VS Code extension or CLI), recent enough to support plugins.
- Python 3.9 or later on your PATH (`python3 --version` on Mac or Linux, `python --version` or `py -3 --version` on Windows).

## Install

### Option A: from a shared Git repository (recommended for a team)

Someone puts this folder in a Git repository your team can reach (it already contains `.claude-plugin/marketplace.json`). Then each person runs, in a terminal:

```bash
claude plugin marketplace add <org>/<repo>
claude plugin install work-status@team-work-status
```

Or inside a Claude Code session: `/plugin marketplace add <org>/<repo>`, then `/plugin install work-status@team-work-status`.

To get later versions: `claude plugin update work-status@team-work-status`. Bump `version` in `.claude-plugin/plugin.json` whenever you publish a change, or users keep the old copy.

### Option B: copy the folder

Copy the whole `work-status` folder (with its hidden `.claude-plugin` folder) to your computer, then add it as a local marketplace:

```bash
claude plugin marketplace add /path/to/work-status
claude plugin install work-status@team-work-status
```

Windows example: `claude plugin marketplace add C:\Users\<you>\Downloads\work-status`

To try it for one session without installing: `claude --plugin-dir /path/to/work-status`.

### Check it loaded

In a Claude Code session, run `/plugin` and look for **work-status** with three skills. Then ask: "set up work status".

## First run

1. Ask Claude: **"set up work status"** (or just "write my timesheet"; setup starts by itself when no profile exists).
2. Answer a few questions: your name, manager, project name, time zone, working days and hours, and fixed timesheet items such as a daily scrum. A second, optional round covers the weekly header fields, your technology list, your time tracker's columns and character rules, and a leave-day row. If you have old notes with these values, Claude can read them instead of asking.
3. Claude saves your profile and shows it back. From then on, just ask for your timesheet or status.

## Where your files live

Your personal files are kept outside the plugin, so updates never overwrite them:

| File | Windows | macOS / Linux |
|---|---|---|
| Profile | `C:\Users\<you>\.claude\work-status\profile.md` | `~/.claude/work-status/profile.md` |
| Your own templates (optional) | `...\.claude\work-status\templates\` | `~/.claude/work-status/templates/` |
| Last saved weekly status (optional) | `...\.claude\work-status\last-weekly-status.md` | `~/.claude/work-status/last-weekly-status.md` |

If you set `CLAUDE_CONFIG_DIR`, these move with it. To print the exact paths on your machine:

```bash
python3 -I <plugin folder>/scripts/collect_history.py --paths --check
```

## Using your team's own layout

The default layouts are in `templates/weekly-status.md` and `templates/timesheet-format.md`. To change a layout for yourself, copy the file into your personal `templates` folder and edit it there. To change it for the whole team, edit the file in the shared repository and bump the version.

## Time zones

The history is stored in UTC. The script converts every entry to the time zone in your profile, so work late in your evening stays on the right day. On Windows, Python sometimes lacks the time-zone database; the script then uses the profile's `UTC offset fallback` (for example `+05:30`). A fixed offset doesn't follow daylight saving, so people in zones with summer time should keep the zone name working, for example by installing the `tzdata` Python package.

## What it can't see

Regular claude.ai chats (they're stored online), meetings and calls, work done outside Claude, and your git commits. Each draft ends with a "check before sending" list that says so, and asks you to add anything missing.

## Safety rules built in

- Read only. It never submits, posts, sends or saves your timesheet or status, and never runs git.
- No HR or personal content (appraisal, ratings, salary, leave details, job search, anything about other people). The only exception is a fixed timesheet item you put in your own profile, written as its label and hours only, on a day you say it happened.
- No secrets, keys, tokens, cost numbers or contract contents. Client names are left out of what Claude writes, but fixed header fields you saved (such as the project name) are kept as you wrote them.
- Every hour, and every number it couldn't confirm, is marked `[confirm]` for you to check.

## Folder layout

```text
work-status/
├── .claude-plugin/
│   ├── plugin.json          plugin manifest
│   └── marketplace.json     lets a Git repo or folder act as an install source
├── skills/
│   ├── daily-timesheet/SKILL.md
│   ├── weekly-status/SKILL.md
│   └── setup/SKILL.md
├── scripts/
│   └── collect_history.py   read-only history digest, shared by both skills
├── reference/
│   ├── shared-rules.md      rules both skills follow
│   └── setup.md             first-run questions
└── templates/
    ├── profile.example.md
    ├── weekly-status.md
    └── timesheet-format.md
```

## Moving from the old personal skills

If you used the earlier `daily-timesheet` and `weekly-status` skills in `~/.claude/skills/`, install this plugin, run setup, and ask Claude to fill the profile from your old `timesheet-format.md` and `last-status.md`. Once the plugin works, remove the two old folders from `~/.claude/skills/` so the old and new skills don't both answer.
