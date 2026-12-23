---
name: weekly-status
description: Write the user's weekly status update for their manager by reading their local Claude Code session history for the week (desktop Code tab, VS Code extension, CLI, and Claude in Chrome actions recorded in those sessions). Use when the user says "write my weekly status", "weekly update", "status for the week of ...". Best run on Monday morning or Friday evening; the user should not have to list what they did. Part of the work-status plugin; uses the plugin's shared history script and the user's profile.
---

# Weekly status update

Write the user's weekly status in the team template. The reader is the profile's weekly audience (default the manager): keep it short and non-technical. Collect the work yourself from the session history. Do not ask the user what they did.

Read `${CLAUDE_PLUGIN_ROOT}/reference/shared-rules.md` first. Every rule there applies here.

## 0. Load the profile

Read `<home>/.claude/work-status/profile.md` (shared-rules.md section 1). If it does not exist, run the first-run setup in `${CLAUDE_PLUGIN_ROOT}/reference/setup.md`, then come back here.

Use the personal template `<home>/.claude/work-status/templates/weekly-status.md` if it exists, otherwise `${CLAUDE_PLUGIN_ROOT}/templates/weekly-status.md`. If `<home>/.claude/work-status/last-weekly-status.md` exists, read it for last week's technology list and open items.

## 1. Pick the dates

Work in the profile's time zone and working days (default Monday to Friday).

- If the user names a week, use it.
- Otherwise: on the first two days of the working week, use the PREVIOUS working week; from the third day on (weekends included), use the CURRENT working week.
- Say the dates you chose in your first line and let the user correct them. Ask only if it is genuinely unclear.

## 2. Collect the work (read only, automatic)

Run the shared digest script:

```
<python> -I "${CLAUDE_PLUGIN_ROOT}/scripts/collect_history.py" --start YYYY-MM-DD --end YYYY-MM-DD
```

`<python>` is `python3` on macOS and Linux, `python` or `py -3` on Windows. Add `--max-prompts 6` if the output is long. The script takes the time zone from the profile. If it is missing or fails, tell the user, with the error, and stop.

Read the digest day by day: session title, project and branch, the user's prompts, files edited, commands (tests, evals, deploys, cloud CLI), browser sites, and the last reply of each session.

If needed, read notes the user keeps for the work (for example a notes file named in a session) to confirm results. Read only; never change them.

The history cannot see regular claude.ai chats, meetings, work outside Claude, or git commits. Do NOT run any git command. If a git check would help, offer this as optional, with the real dates filled in and the user's name from the profile:

```
git log --since="YYYY-MM-DD 00:00" --until="YYYY-MM-DD 23:59:59" --author="<name>" --format="%h %ad %s" --date=short
```

(`--since` is the first day of the week and `--until` the last day, both in the user's local time.)

## 3. Decide what counts as work

Follow shared-rules.md sections 5 and 6. In addition:

- Group by theme across days, not by session.
- A day with no activity stays empty; never fill it in. Mention a gap day only if the user asks.
- Learning and R&D count when there is a real output (a document reviewed, a proof of concept built and tested).

## 4. Write it

Fill the template exactly: keep the field names and their order.

- Header: `{{name}}`, `{{manager}}`, `{{project}}` and `{{header_fields}}` come from the profile and are copied exactly as saved, even if they name a client (shared-rules.md section 7, fixed fields are exempt).
- Bullets: the profile's count (default 5 to 6), concise by default; the user may ask for "more concise" or "more detail". Each starts with a short label.
- State the result, not the method. No file names, function names, resource names, branch names or commands.
- Accuracy over impressiveness. Do not exaggerate or round up. If partly done, say what is not done yet.
- Leave out the defaults and the profile's leave-out list in the bullets (shared-rules.md section 7). The user can ask for any of these to be added.
- Technology list: the profile's list (or last week's, if saved), plus only what was really used this week (visible in the tools, commands and sites).

## 5. Mark what is unconfirmed

Any number, date or count that could not be confirmed goes in as `[confirm]` (for example `36 questions across [12/17 - confirm] documents`). If two sources disagree, show both; never pick silently.

## 6. Ask only what history cannot know

After the digest, ask ONE short set of questions, only for what is missing:
- Timesheet filled or not (never assume).
- Any issue or concern, plus open items the history suggests (list them for the user to confirm).
- Anything done outside Claude that should be added.

Skip what the user has already answered. If the user says "just write it", write it with `Timesheet: [confirm]` and `Any other issue/concern: [confirm]`.

## 7. Output

- One copyable block with the update in the template.
- Then a short "check before sending" list: every `[confirm]`, bullets with weak evidence, days with no activity, what was left out on purpose, and the limits from step 2.
- Do not post, send or save the update anywhere, and do not create files in a repository.
- Only if the user says the status is final and asks to save it, overwrite `<home>/.claude/work-status/last-weekly-status.md` with it. If the technology list changed, offer to update the profile's list too.
