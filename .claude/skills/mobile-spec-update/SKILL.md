---
name: mobile-spec-update
description: Change existing test specs (scenarios) for the Dailymotion mobile apps in specs/. Use it whenever app behaviour changes, a scenario is wrong, outdated, unclear or blocked, a "To confirm" question gets answered, a scenario must be removed, or a failing test suggests the spec no longer matches the app. For new scenarios, use mobile-spec-create.
---

# Update a mobile spec

First read `.claude/references/spec-rules.md`: the template, rules, mistakes to avoid and checklist.

## Steps

1. Find out whether the app changed on purpose or has a bug. Do not edit a spec just to make a failing
   test pass: that hides the bug the test found. If it is unclear, ask.
2. Edit only the affected scenarios. Keep their IDs, because tests and reports refer to them.
3. Never reuse or renumber an ID. A dropped scenario gets the status `Removed` and a reason.
4. Check the new behaviour on the real screen and update "Checked on", "Behaviour seen" and "To confirm".
5. Update the matching test with `mobile-test-update`, or set the status back to `Ready`.
6. Run the checklist in the rules.
