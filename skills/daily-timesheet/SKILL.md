---
name: daily-timesheet
description: Write the user's daily timesheet entries (and, if asked, a daily scrum update) by reading their local Claude Code session history for the day (desktop Code tab, VS Code extension, CLI, and Claude in Chrome actions recorded in those sessions). Use when the user says "write my timesheet", "daily timesheet", "today's timesheet", "yesterday's timesheet", "scrum update" or "daily update". The user should not have to list what they did. Part of the work-status plugin; uses the plugin's shared history script and the user's profile.
---

# Daily timesheet

Turn one day of the user's Claude session history into timesheet entries they can paste into their tracker. Collect the work yourself; do not ask the user what they did. The user files the timesheet: never submit or post anything.

Read `${CLAUDE_PLUGIN_ROOT}/reference/shared-rules.md` first. Every rule there applies here.

## 0. Load the profile

Read `<home>/.claude/work-status/profile.md` (shared-rules.md section 1). If it does not exist, run the first-run setup in `${CLAUDE_PLUGIN_ROOT}/reference/setup.md`, then come back here.

Use the personal template `<home>/.claude/work-status/templates/timesheet-format.md` if it exists, otherwise `${CLAUDE_PLUGIN_ROOT}/templates/timesheet-format.md`.

## 1. Pick the date

Work in the profile's time zone.

- If the user names a date or says "yesterday", use it.
- Otherwise: before the profile's "Today starts at" time (default 12:00), use the PREVIOUS working day (per the profile's working days, so Monday goes back to Friday); from that time on, use TODAY.
- Say the date you chose in your first line. Ask only if it is genuinely unclear.

## 2. Collect the work (read only, automatic)

Run the shared digest script for that single day:

```
<python> -I "${CLAUDE_PLUGIN_ROOT}/scripts/collect_history.py" --start YYYY-MM-DD --end YYYY-MM-DD --max-prompts 10
```

`<python>` is `python3` on macOS and Linux, `python` or `py -3` on Windows. The script takes the time zone from the profile. If it is missing or fails, tell the user, with the error, and stop.

Read each session's title, project and branch, the user's prompts, files edited, commands (tests, evals, deploys, cloud CLI), browser sites, and the last reply.

The history cannot see regular claude.ai chats, meetings, calls, work outside Claude, or git commits. Do NOT run any git command.

## 3. Decide what counts

Follow shared-rules.md sections 5 and 6: group by task, done only if confirmed, nothing invented, no HR or personal content.

If the history shows no activity for that date, say so and write no work entries.

## 4. Write the entries

Write the rows in the template's layout, with the columns and usual values from the profile (3 to 6 work rows by default, or the profile's number). Without tracker columns in the profile, use the short form:

`<Task / area> | <what was done, past tense, result first> | <hours> [confirm]`

- The reader is the profile's timesheet audience (default the manager), so be DETAILED and TECHNICAL: what was built, configured or debugged, the error and the fix, real product and feature names. This is not the short, non-technical style of the weekly status.
- Still no secrets, keys, credit or cost numbers, contract contents, or anything on the leave-out list (shared-rules.md sections 6 and 7). Technical terms and product or feature names are fine and wanted.
- Apply the profile's description rule (allowed characters, maximum length) to every description.

Fixed items from the profile:
- An item marked "every working day" (such as a daily scrum) goes in only on a working day that has activity in the history, or when the user confirms they worked that day. On a day with no activity, a holiday, or a non-working day, leave it out and ask.
- An item marked "only when I say it happened" (such as a KRA or admin item) goes in only when the user says it happened that day, as its label, hours and column values only (shared-rules.md section 6, the one exception). Never add it by default.
- On a day the user says they were on leave, write only the profile's leave-day row. Never assume leave from an empty history; ask.

Hours are the user's decision. The history shows when the user worked, not how long each task took.
- Suggest a split of the profile's standard day in proportion to the activity on each task, rounded to 0.5 hour, with fixed items counted first. Mark every figure `[confirm]`.
- Never suggest more hours than the day's activity plausibly supports. If the history covers much less than a full day, say so and ask for the rest (meetings, calls, learning).
- Do not round up or add filler to reach the total.

Filling the tracker: only when the user asks, and only at the tracker address in the profile. Fill the fields and stop; never press Submit or Save.

## 5. Optional scrum update

Only if the user asks for a "scrum update" or "daily update": add a second block in Done / Next form, plain English, every number explained, with the next day's items taken from what is still open in the history.

## 6. Ask only what history cannot know

After the digest, ask ONE short question, only if needed: meetings, calls or work done outside Claude to add (with hours), whether fixed "only when I say it happened" items happened, whether a day with no activity was leave, and any hours to change. If the user says "just write it", write it with the hours marked `[confirm]`.

## 7. Output

- One copyable block with the entries (and the scrum block if asked).
- Then a short "check before sending" list: every `[confirm]`, tasks with weak evidence, gaps (no activity, or fewer hours covered than the standard day), fixed items left out and why, what was left out on purpose, and what the history cannot see.
- Do not submit, post or save anything, and do not create files in a repository.
