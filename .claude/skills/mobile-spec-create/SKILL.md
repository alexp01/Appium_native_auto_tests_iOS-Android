---
name: mobile-spec-create
description: Write new test specs (scenarios) for the Dailymotion mobile apps in specs/. Use it whenever someone asks for a new spec, scenario, test case, acceptance criteria or more coverage for a screen or feature, or before automating something that has no scenario yet, even if the word "spec" is not used. To change scenarios that exist, use mobile-spec-update.
---

# Create a mobile spec

A spec says what the app should do and how we would notice if it did not. It is the contract that
`mobile-test-create` turns into code, so it holds behaviour, never locators or code.

First read `.claude/references/spec-rules.md`: the template, rules, mistakes to avoid and checklist.

## Steps

1. Read `specs/scenarios.md` (the index) and any existing file for the feature. Add to it rather than
   duplicate. If a scenario only needs changing, use `mobile-spec-update`.
2. Look at the real screen: open it on the emulator, take a screenshot, run
   `.venv/bin/python tools/list_elements.py`. Try the unhappy paths too.
3. Write `specs/<feature>.md` from the template and link it in `specs/scenarios.md`.
4. Give new scenarios the next free ID of their area. Never reuse a removed one.
5. Run the checklist in the rules.

If a screen cannot be reached, still write the scenario from what the product should do, mark it
`Blocked` and put what is unverified under "To confirm". An assumption written as a fact becomes a wrong test.
