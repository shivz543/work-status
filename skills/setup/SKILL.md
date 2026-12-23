---
name: setup
description: Set up, show or change the user's work-status profile (name, manager, project, time zone, working hours, fixed timesheet items, weekly header fields, technology list, tracker fields). Use when the user says "set up work status", "set up my timesheet", "show my profile", "change my manager", "update my tech list", or similar. The daily-timesheet and weekly-status skills also run this automatically the first time, when no profile exists.
---

# Work-status profile setup

Follow `${CLAUDE_PLUGIN_ROOT}/reference/setup.md` exactly, and the rules in `${CLAUDE_PLUGIN_ROOT}/reference/shared-rules.md`.

- No profile yet: run the full first-run setup.
- Profile exists and the user asks to see it: show it in one block with its path.
- Profile exists and the user asks for a change: change only that line, save, and say the change back in one line.

Never store passwords, keys, tokens, salary, ratings or other HR details in the profile.
