# Work status profile

<!--
Saved by the work-status setup. Lives at <home>/.claude/work-status/profile.md,
outside the plugin, so plugin updates never overwrite it.
Edit it by hand, or ask Claude: "update my work-status profile".
Never put passwords, keys, salary, ratings or other HR details here.
Everything in <angle brackets> is a placeholder.
-->

## About me
- Name: <Your Name>
- Manager: <Manager Name>
- Project or training name: <Project or training name, exactly as the weekly status should show it>

## Weekly status header fields
<!-- Copied exactly as written, in this order, between "Your Name" and "Manager Name". Delete lines you don't need. -->
- Date of joining: <e.g. 1st September>
- College: <e.g. College, City>

## Time
- Time zone: <IANA name, e.g. Asia/Kolkata, Europe/London, America/New_York>
- UTC offset fallback: <e.g. +05:30>
  <!-- Used if this machine lacks the time-zone database (common on Windows). A fixed offset does not follow daylight saving. -->
- Working days: Monday to Friday
- Standard hours per day: 8
- "Today" starts at: 12:00
  <!-- Before this time, "write my timesheet" means the previous working day. -->

## Daily timesheet
- Audience: manager
- Detail level: detailed and technical, 1 to 3 sentences per work row
- Work rows per day: 3 to 6

### Tracker row columns
<!-- The columns of one row in your time tracker, in order. -->
- Columns: Project | Task | SubTask | Task Status | Hrs | Description

### Usual values
- Project: <project name as the tracker lists it>
- Task: <e.g. Development>
- SubTask options: <e.g. Meeting, Analysis/Research, Coding, Bug Fixing, Unit Testing, Deployment, Self Study>
- Task Status: Completed, or In Progress if unfinished
- Hours: steps of 0.5, at most <max per day> per day

### Description rule
- Allowed characters: <e.g. only letters, digits, spaces, commas and full stops; no &, brackets, colons, hyphens or quotes>
- Maximum length: <e.g. 250 characters>

### Fixed items (label | hours | column values | when)
<!-- "every working day" items are added only on days with activity in the history, or when you confirm you worked. -->
- Daily scrum | 1 | SubTask Meeting, description "daily scrum" | every working day
- <Recurring HR or admin item, e.g. KRA filling> | 0.5 | SubTask <...>, description "<...>" | only when I say it happened that day
- <Team discussion or other one-off> | 1 | SubTask Meeting | only when I say it happened that day
- Remaining hours of the standard day go to the work rows, split by activity, rounded to 0.5.

### Leave day row
<!-- Used only when you say you were on leave. Delete if your team doesn't log leave days. -->
- <hours> | <Task> / <SubTask> / <Status> | description "<e.g. on leave>"

### Tracker form (optional)
- Tracker web address: <optional; Claude fills the form only when you ask, and never submits>
- Form notes: <e.g. reload after changing the date; set Project, then Task, before SubTask; use Add Row for more rows>

## Weekly status
- Audience: <e.g. manager, or HR and PM>
- Style: short and non-technical, result not method
- Bullets: 5 to 6
- Current technology list: <e.g. Python, FastAPI, PostgreSQL, Git>

## Commands to note
<!--
Extra shell commands worth reporting from your history, one per line:  - <label> => <regex>
These add to the built-in list (git commit/push/merge, tests, build, deploy, docker, cloud cli, db migration).
Using the same label as a built-in one replaces it.
-->
- <e.g. evals run> => <e.g. \bevals?\b|deepeval>

## Leave out unless I ask
<!-- Added to the defaults: client names in bullets and entries, contract contents, secrets, keys, cloud resource names, cost numbers, shared-account details. -->
- (none)
