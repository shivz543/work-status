# Timesheet format template

<!--
Default layout for daily timesheet entries. To use your team's own layout, copy this file to
<home>/.claude/work-status/templates/timesheet-format.md and change it there.
Column names, usual values, fixed items, the leave-day row and the description rule
come from the profile, so this file holds only the layout and the writing rules.
-->

## Output layout

One row per line, columns in the order the profile's "Tracker row columns" gives, separated by ` | `.
With the default columns:

```
Date: <YYYY-MM-DD> (<weekday>)
<Project> | <Task> | <SubTask> | <Task Status> | <Hrs> [confirm] | <Description>
...
Total: <sum> of <standard hours> h
```

If the profile has no tracker columns, use the short form:

```
<Task / area> | <what was done, past tense, result first> | <hours> [confirm]
```

## Writing the description

- Audience and detail level come from the profile. By default the reader is the manager, so write 1 to 3 sentences per work row, DETAILED and TECHNICAL: what was built, configured, debugged or decided, with real technical terms (protocols, roles, APIs, tools, the error and the fix).
- This is a different style from the weekly status, which is short and non-technical. Do not mix the two.
- Apply the profile's description rule (allowed characters, maximum length) to every description, including fixed items. Rewrite rather than cut mid-sentence.
- Still leave out secrets, keys, credit or cost numbers, contract contents and the leave-out list.

## Picking column values

- Use the profile's usual values. Pick the SubTask that fits each row from the profile's options (for example Bug Fixing for a debugged failure, Analysis/Research for a review or POC investigation, Meeting for meetings).
- Task Status is Completed only when the history shows the work done and confirmed; otherwise In Progress.

## Fixed items and leave days

- Fixed items come first, written exactly as the profile gives them (label, hours, column values), on the days their "when" rule allows.
- On a day the user says they were on leave, write only the profile's leave-day row.

## Filling the tracker form

Only when the user asks, and only at the tracker address in the profile: fill the rows, follow the profile's form notes, and stop. Never press Submit, Save or anything that files the timesheet. The user reviews and submits.
