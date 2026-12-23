# First-run setup (and profile updates)

Use this when the profile file does not exist yet, or when the user asks to set up, change or show their work-status profile.

The goal is that nobody edits a file by hand. Ask once, save once.

## 1. Find the paths

Run the digest script with `--paths --check` (see shared-rules.md section 2 for which Python to use). It prints the profile path, the history folder, how many session files it found, and the machine's local time zone. If it finds no history folder, tell the user that Claude Code history was not found on this machine and that the skills need it; continue setup anyway.

## 2. Ask the questions

Ask in at most two short messages. Prefill whatever you can and let the user just confirm.

First message (needed for both skills):

1. Your name as it should appear on the status, and your manager's name.
2. Project or training name, exactly as it should appear on the weekly status.
3. Time zone. Suggest the one the script detected (for example `Asia/Kolkata, UTC+05:30`).
4. Working days and standard hours per day (default: Monday to Friday, 8 hours).
5. Fixed timesheet items, with hours and when they apply. Example: `Daily scrum | 1 h | every working day`, `KRA discussion | 0.5 h | only when I say so`. "None" is fine.

Second message (optional; offer defaults so the user can say "defaults are fine"):

6. Extra fixed header fields for the weekly status, in order, such as `Date of joining`, `College`, `Employee ID`. Default: none. Who reads the weekly status (default: manager).
7. Technologies currently worked on (starting list for the weekly status).
8. Time tracker details, if the user wants rows that paste straight in: the row columns, the usual values (project, task, subtask options, status), the description rule (allowed characters, maximum length), a leave-day row, and the tracker's web address if they want Claude to fill (never submit) the form. Default: skip, and use the short entry form.
9. Extra commands worth spotting in their history (for example an eval runner or a deploy script), and anything else to always leave out beyond the defaults.

If the user already has notes or reference files with these values (for example an older timesheet format file or last week's status), offer to read them and fill the profile from them instead of asking. Take only the field values the profile asks for, and none of the examples or notes about other people.

Never ask for or store passwords, keys, tokens, salary, ratings or other HR details. If the user offers one, leave it out and say so.

## 3. Save

Create the folder if needed and write the profile in the layout of `${CLAUDE_PLUGIN_ROOT}/templates/profile.example.md`. Show the saved profile back in one block and say where it is saved, so the user can correct anything.

If the user's team has its own weekly or timesheet layout, offer to save it as a personal template override in `<home>/.claude/work-status/templates/` (copy the default from `${CLAUDE_PLUGIN_ROOT}/templates/` and change it). Only do this when they ask.

## 4. Continue

Go straight on with the request that triggered setup (timesheet or weekly status). Do not ask the same questions again inside the skill.

## Updating later

When the user says something like "change my manager to ..." or "add Docker to my tech list", read the profile, change only that line, save, and say back the change in one line.
