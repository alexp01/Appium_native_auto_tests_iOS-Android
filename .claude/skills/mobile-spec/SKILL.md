---
name: mobile-spec
description: Create or update test specs (scenarios) for the Dailymotion mobile apps in specs/. Use it whenever someone asks for a spec, scenario, test case, acceptance criteria or test coverage for a screen or feature (login, search, player, profile...), when app behaviour changes, or before writing a test that has no scenario yet, even if the word "spec" is not used.
---

# Mobile specs

A spec says what the app should do and how we would notice if it did not. It is the contract that
`mobile-test` turns into code, so it holds behaviour, never locators or code.

## Create

1. Read `specs/scenarios.md` (the index) and any existing file for the feature. Extend rather than duplicate.
2. Look at the real screen: open it on the emulator, take a screenshot, run
   `.venv/bin/python tools/list_elements.py`. Try the unhappy paths too.
3. Write `specs/<feature>.md` from the template and link it in `specs/scenarios.md`.
4. Run the checklist below.

If a screen cannot be reached, still write the scenario from what the product should do, mark it
`Blocked` and put what is unverified under "To confirm". An assumption written as a fact becomes a wrong test.

## Update

1. Find out whether the app changed on purpose or has a bug. Do not edit a spec just to make a failing
   test pass: that hides the bug the test found. If it is unclear, ask.
2. Edit only the affected scenarios. Keep their IDs, because tests and reports refer to them.
3. Never reuse or renumber an ID. A dropped scenario gets the status `Removed` and a reason.
4. Update the matching test with `mobile-test`, or set the status back to `Ready`.

## Template

```markdown
# <Feature>

Checked on: Android <version>, <date>. iOS: not checked.

## Behaviour seen
- Facts observed in the app that the scenarios rely on.

## Scenarios

### SEARCH-02: Open a search result
Priority: P1 | Needs account: yes | Status: Ready
- Given the results for "music" are shown
- When the user opens the first video
- Then the video page shows the same title as the result

## To confirm
- Open questions and unverified assumptions.
```

- Priority: P1 blocks users, P2 is important, P3 is minor.
- Status: `Ready` (can be automated), `Automated` (the test exists and has passed), `Blocked` (say by what), `Removed`.

## Rules

- **One behaviour per scenario, one When.** A second When is usually a second scenario. When it fails, the
  name alone should say what broke.
- **Describe intent, not taps.** "When the user logs in", not "When the user taps the button at the bottom".
  A redesign should not rewrite the spec.
- **Make Then observable and specific.** "Playback time increases", not "the video works".
- **Stand alone.** Each scenario states its own starting point and never relies on another one having run.
- **Stay short:** 3 to 7 steps.
- **Choose data that survives.** Live content changes: compare the page with what was tapped, not with a
  fixed title or result count.
- **Cover** the main path, at least one failure, empty states and going back. Then consider app restart,
  background, rotation and no network where they matter.

## Avoid

| Mistake | Instead |
|---|---|
| "Then it works correctly" | Name the visible result |
| Login, search and play in one scenario | Three scenarios |
| Resource IDs or waits in the spec | Keep them in `pages/` |
| Credentials or real people's emails | "a valid test account"; `example.com` for unknown emails |
| Scenarios that create accounts, post or pay on production | Stop before submitting, or mark `Blocked` until there is a test environment |
| Guessing the text of an error | "An error shows", and list the text under "To confirm" |

## Checklist

- [ ] Every scenario has an ID, priority, account need and status
- [ ] One When each, and a Then that can fail
- [ ] Unverified behaviour is under "To confirm"
- [ ] Linked from `specs/scenarios.md`

Based on: [BDD 101: Writing Good Gherkin](https://automationpanda.com/2017/01/30/bdd-101-writing-good-gherkin/),
[Gherkin best practices](https://github.com/andredesousa/gherkin-best-practices),
[Gherkin scenarios: common mistakes](https://helpmetest.com/blog/gherkin-scenarios-best-practices/).
