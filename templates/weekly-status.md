# Weekly status template

<!--
Default layout for the weekly status. To use your team's own layout, copy this file to
<home>/.claude/work-status/templates/weekly-status.md and change it there.
Placeholders in {{double braces}} are filled by the weekly-status skill:
  {{week_start}} {{week_end}}   e.g. "15 December" and "19 December 2026"
  {{name}} {{manager}} {{project}}   from the profile
  {{header_fields}}   the profile's "Weekly status header fields", one "Label: value" per line, in order
  {{bullets}}   the week's task bullets
  {{timesheet}}   "filled" or "not filled", as the user says, else [confirm]
  {{technologies}}   profile list plus anything really used this week
  {{issues}}   as the user says, or open items from the history marked [confirm]
Keep field names and their order exactly as below.
-->

```
Weekly Status: {{week_start}} – {{week_end}}
Your Name: {{name}}
{{header_fields}}
Manager Name: {{manager}}
Project Name/Training Name: {{project}}

Task Description (of the week)

{{bullets}}

Timesheet: {{timesheet}}
Current Technology Working On: {{technologies}}
Any other issue/concern: {{issues}}
```

## Bullet style

`* <Short label>: <one or two short sentences with the result>`
