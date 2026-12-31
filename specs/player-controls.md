# Player controls

Checked on: Android alpha 3.50.07, 2026-12-31. iOS alpha 8.49.0 (iPhone 11, iOS 27.0.1), 2026-12-31.

## Behaviour seen
- On the video page, a tap on the video pauses or plays it, and a play icon shows while it is paused.
- The seek bar gives the playback position. It moves by dragging, not by tapping.
- Full screen turns the screen to landscape. It has play/pause, seek, mute, video settings and exit controls.
- Android shows its own hint the first time full screen opens.
- On iOS, the video page gives the position only in whole percents. Full screen shows the exact time.
- On iOS, the tests play the first result of 2 to 5 minutes, where one percent is at most 3 seconds.
- Android: an ad can play just before a video, or a few seconds after it starts. It hides the seek bar and shows
  "Ad". Some ads count down from 5 and then offer "Skip Ad". Others cannot be skipped and took 10 to 20 s.
  The screen can stay black while an ad loads.
- Ads are not part of these scenarios. On the Android emulator, the tests turn them off with the app's flag
  `android_ad_sdk_native`. Where that is not possible, they skip ads or wait for them to end.

## Scenarios

### PLAY-01: Play a video
Priority: P1 | Needs account: yes | Status: Automated
- Given the user is logged in
- When they open a video
- Then after any ad, playback time increases

### PLAY-02: Pause
Priority: P1 | Needs account: yes | Status: Automated
- Given a video is playing
- When the user pauses it
- Then playback time stops

### PLAY-03: Seek forward
Priority: P1 | Needs account: yes | Status: Automated
- Given a video is playing
- When the user moves to about the middle
- Then playback continues from about that point

### PLAY-04: Resume
Priority: P1 | Needs account: yes | Status: Automated
- Given a video is paused
- When the user plays it
- Then playback time increases from where it stopped

### PLAY-05: Enter full screen
Priority: P2 | Needs account: yes | Status: Automated
- Given a video is playing
- When the user opens full screen
- Then the video fills the screen and keeps playing

### PLAY-06: Leave full screen
Priority: P2 | Needs account: yes | Status: Automated
- Given a video is in full screen
- When the user leaves full screen
- Then the video page shows and playback continues

### PLAY-07: Full-screen controls hide by themselves
Priority: P3 | Needs account: yes | Status: Automated
- Given a video is in full screen and the controls are visible
- When the user does nothing for a few seconds
- Then the controls disappear

### PLAY-08: Return from the background
Priority: P2 | Needs account: yes | Status: Automated
- Given a video is playing
- When the user leaves the app and comes back
- Then the same video shows at about the same position

## To confirm
- Android: whether ads also show in full screen. None was seen there, so the tests may not recognise one.
- iOS: no ad was seen before a video. How ads affect these scenarios there is unknown.
- On Android, the tests use the first result for "music" (about 1 h 24 on 2026-12-31). A stable video owned by the team would be safer: a short or vertical one could break PLAY-03, 04, 05, 06 and 07.
- Mute and video settings (quality, speed, subtitles) have no scenarios yet.
