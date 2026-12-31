# Rules for specs

Shared by the `mobile-spec-create` and `mobile-spec-update` skills.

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
