# Shared rules for the work-status skills

Both the daily-timesheet and weekly-status skills follow every rule in this file. Where a skill's own SKILL.md is stricter, the stricter rule wins.

## 1. Files and paths

| What | Where |
|---|---|
| Profile (one per person) | `<home>/.claude/work-status/profile.md` |
| Personal template overrides (optional) | `<home>/.claude/work-status/templates/weekly-status.md` and `.../timesheet-format.md` |
| Last saved weekly status (optional) | `<home>/.claude/work-status/last-weekly-status.md` |
| Default templates | `${CLAUDE_PLUGIN_ROOT}/templates/` |
| History digest script | `${CLAUDE_PLUGIN_ROOT}/scripts/collect_history.py` |

`<home>` is the user's home folder: `C:\Users\<name>` on Windows, `/Users/<name>` on macOS, `/home/<name>` on Linux. If the environment variable `CLAUDE_CONFIG_DIR` is set, use that folder in place of `<home>/.claude`. To be sure, run the script with `--paths`; it prints every path above for this machine.

Personal files live outside the plugin folder on purpose: plugin updates replace the plugin folder, and the profile must survive them.

## 2. Running the script

Use the first Python that works on this machine, and always pass `-I`:

- macOS / Linux: `python3 -I ...`
- Windows: `python -I ...`, or `py -3 -I ...` if `python` is not found

The script reads the time zone from the profile by itself, so days start and end at the user's local midnight, not UTC midnight. Pass `--tz` only to override it for one run. If the profile's zone name is not available on the machine (common on Windows), the script falls back to the profile's `UTC offset fallback` and says so in its first line.

The script also reads the profile's "Commands to note" section, so each person's own tools (evals, deploy scripts, cloud CLIs) show up in the digest.

If the script is missing or exits with an error, tell the user in one line, with the error, and stop. Never guess the day's or week's work.

## 3. No profile yet

If the profile file does not exist, run the first-run setup in `${CLAUDE_PLUGIN_ROOT}/reference/setup.md` before anything else, then continue with the original request.

## 4. Read only

- The script reads `~/.claude/projects/*/*.jsonl` and writes nothing.
- Never run git commands. When a git check would help, offer the command from the skill for the user to run, as optional.
- Never submit, post, send or save the timesheet or status anywhere. The only files these skills may write are the user's own profile, personal templates and last-weekly-status file, and only when the user asks (or during first-run setup).
- Never create files in a repository.

## 5. What counts as work

- Group by task or theme, not by session. Merge sessions that continue the same task.
- Count something as done only if the history shows it done and confirmed (a passing test, a run result, a confirmed change, a finished document). Otherwise write "started", "prepared", "in progress" or "pending".
- A day with no activity stays empty. Never invent entries or filler.
- Ignore sessions that are not project work.

## 6. What never goes in

- Personal or HR content: appraisal, KRA or goal-setting content, self-ratings, ratings, salary, leave, job search, and anything about other people.
- Secrets, keys, tokens, passwords, credit or cost numbers.
- Contract contents.

**One exception (fixed items):** a fixed item the user lists in their own profile, such as a "KRA discussion | 0.5 h" timesheet line, may appear as that single line with its label and hours only, and only on a day the user says it happened. Nothing about what was discussed goes in.

## 7. Leave out by default (the user can ask for any of these)

The profile's "Leave out" list, plus by default: client or customer names, cloud resource names, shared-account details.

**Fixed fields are exempt.** Header fields the user set in the profile (for example `Project Name: <client> – <project>`) are copied exactly as saved, even when they name a client. The leave-out list applies to the bullets and entries Claude writes, not to fields the user fixed.

## 8. Unconfirmed values

Any hour, number, date or count that the history does not confirm is marked `[confirm]`. If two sources disagree, show both; never pick one silently.

## 9. What the history cannot see

Regular claude.ai chats (stored online), meetings and calls, work done outside Claude, and the user's own git commits. Say so in the "check before sending" list.

## 10. Language

Write in plain English. Refer to the user by the name in the profile only where the template asks for it.
