# Scenarios

Details and status for each feature:

- [Login](login.md)
- [Search](search.md)
- [Player controls](player-controls.md)
- [Profile page](profile.md)

App bugs and the tests that fail because of them: [Bugs](../Bugs/bugs.md)

Launch and home are listed here.

| ID | Scenario | Expected | Status |
|---|---|---|---|
| LAUNCH-01 | Open the app | It is in front and still running 5 s later | Automated |
| LAUNCH-02 | Close the app, then open it | It opens again | Automated |
| LAUNCH-03 | Send the app to the background for 2 s | It comes back to the front | Automated |
| HOME-01 | First launch | The consent screen shows and can be answered | Ready |
| HOME-02 | Open the home feed | At least one video with a title shows | Ready |
