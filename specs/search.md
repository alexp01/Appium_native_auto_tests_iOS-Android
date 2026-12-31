# Search

Checked on: Android alpha 3.50.07, 2026-12-31. iOS alpha 8.49.0 (iPhone 11, iOS 27.0.1), 2026-12-31.

## Behaviour seen
- Search opens from the icon at the top of the home feed, and shows suggested videos before a search.
- Results are split into Videos, Profiles, Hashtags and Playlists. Videos opens first, with the number of results.
- A search with no match says "We couldn't find anything for <term>".
- The video page shows age, title and description on one line.
- iOS also has a Live tab, and does not show the number of results.
- On iOS, tapping the search field opens a second screen with suggestions and a Cancel button.
- On iOS, the video page cuts long titles off with "...". The test compares the part that shows.

## Scenarios

### SEARCH-01: Search for a common term
Priority: P1 | Needs account: yes | Status: Automated
- Given the user is on the search screen
- When they search for "music"
- Then at least one video with a title shows

### SEARCH-02: Open a search result
Priority: P1 | Needs account: yes | Status: Automated
- Given the results for "music" are shown
- When the user opens the first video
- Then the video page shows the title of that result

### SEARCH-03: Search with no match
Priority: P2 | Needs account: yes | Status: Automated
- Given the user is on the search screen
- When they search for a random string
- Then a message says nothing was found, and no video shows

### SEARCH-04: Clear the search
Priority: P2 | Needs account: yes | Status: Automated
- Given a search term is entered
- When the user clears it
- Then the field is empty

### SEARCH-05: Return to the results
Priority: P2 | Needs account: yes | Status: Automated
- Given the user opened a video from the results
- When they go back
- Then the same term and results show

### SEARCH-06: Search with accents and symbols
Priority: P3 | Needs account: yes | Status: Automated
- Given the user is on the search screen
- When they search for "été & café"
- Then results or the no-match message show, without an error

## To confirm
- Profiles, Hashtags and Playlists tabs, the filters (sort, length, date) and the suggestions while typing have no scenarios yet.
