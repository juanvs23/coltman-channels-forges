# YouTube OAuth Verification Demo (Consent Video)

Purpose: record the YouTube demo required by Google when requesting sensitive/restricted OAuth scopes for the channel-studio upload tools.

## Scope context (this repo)

- `tools/publish_episode.py`: `https://www.googleapis.com/auth/youtube.upload`, `https://www.googleapis.com/auth/youtube`
- `tools/youtube-multi/analytics_report.py`: `https://www.googleapis.com/auth/youtube.readonly`

## What to open

1. Screen recorder (full screen + optional mic).
2. Terminal in `/mnt/1TB/IA/video-channels/channel-studio`.
3. Browser test profile signed into the **test Google account** for the target test channel.
4. YouTube Studio for the test channel: `https://studio.youtube.com/`.

## Recording steps (no cuts in OAuth flow)

1. Show the desktop/terminal and the project context (internal channel-studio upload tool).
2. Run the test upload command/flow (`tools/publish_episode.py` or `tools/youtube-multi/` flow).
3. When OAuth opens, show:
   - the **"Google hasn't verified this app"** screen,
   - continue/advanced action,
   - the requested YouTube permission scopes,
   - test account selection and **Allow**.
4. Return to terminal and show successful upload output (video ID/URL).
5. Open YouTube Studio and show the uploaded test video (title/status).

## Recording rules

- Use a **test/staging Google Cloud project** or staging flow if the main app is active.
- Do not use production traffic for the demo.
- Keep the OAuth consent screens uncut.
- Upload the demo recording to YouTube as **Unlisted** and paste the link in the Google verification form.

## Channel note

- Long uploads (>15 min) require YouTube channel intermediate features (phone verification) on the target channel.
- "El Umbral" was pending intermediate-feature verification; use a channel that already has intermediate features enabled for the test.
