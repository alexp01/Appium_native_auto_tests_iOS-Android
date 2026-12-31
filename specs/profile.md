# Profile page

Checked on: Android alpha 3.50.07, 2026-12-31. iOS alpha 8.49.0 (iPhone 11, iOS 27.0.1), 2026-12-31.

## Behaviour seen
- Your own profile shows the name, member and follower counts, Edit, Share, and tabs for activity, chats, videos, private and about.
- Settings opens from the menu at the top right.
- Leaving a changed profile asks to save, discard or keep editing.
- iOS works the same way. Its menu holds Settings and Analytics.

## Scenarios

### PROFILE-01: See my profile
Priority: P1 | Needs account: yes | Status: Automated
- Given the user is logged in
- When they open their profile
- Then their own profile shows a name, and settings shows the account's email

### PROFILE-02: Open settings
Priority: P2 | Needs account: yes | Status: Automated
- Given the user is on their profile
- When they open settings
- Then the settings screen shows

### PROFILE-03: Leave settings
Priority: P3 | Needs account: yes | Status: Automated
- Given the user opened settings from their profile
- When they go back
- Then their profile shows

### PROFILE-04: Discard a profile edit
Priority: P2 | Needs account: yes | Status: Automated
- Given the user changed their name in the edit screen without saving
- When they cancel and discard the changes
- Then the profile still shows the original name

### PROFILE-05: Empty profile
Priority: P3 | Needs account: yes | Status: Blocked (account without videos)
- Given the test account has no videos
- When the user opens their profile
- Then an empty state shows instead of a blank screen

## To confirm
- Whether the empty state for videos exists: PROFILE-05 needs an account without videos.
- The tabs have no scenarios yet.
- Log out is covered by LOGIN-03.
