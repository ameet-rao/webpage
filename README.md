# Daily Dump

A notepad for each day. During the day, dump in links, repos, brand names, styles and screenshots. A Claude scheduled task processes the dump each evening, and you open the app to a clean, checkable list. It needs no API key and costs about $0 to run.

```
index.html  manifest.json  sw.js  icons/   ← the PWA (GitHub Pages)
apps-script/Code.gs                        ← backend + Sheet/Drive storage (your Google account)
agent/PROMPT.md                            ← the evening scheduled-task prompt
SETUP.md                                   ← step-by-step setup
```

**Try it now:** open the Pages URL with `?demo=1` to explore with sample data.

## Features

- **Dump tab:** paste anything and it auto-detects link, repo or text. Optional intent chips (Try · Look up · Test · Buy? · Read · custom). Add screenshots (compressed on the device) or paste images. Notes have dictation. Tap a card to edit it, swipe left to delete.
- **Tonight tab:** a checklist with ratings, short bullets, sources, category tags and a "Couldn't verify" badge. Claude's summary lists the calendar events it created, and your screenshots appear at the bottom.
- **Days:** swipe the date or use the arrows, or open the history sheet with a progress ring for each day.
- **Sync:** optimistic UI with an offline queue stored in IndexedDB. The app refreshes when it regains focus and every 60 seconds.
- **Feel:** a launch animation, spring animations throughout, dark mode by default with a light theme, and haptics on iOS 18 and later (through the native switch control) and on Android (through the Vibration API).
- **Capture:** an Android share target is built in, and the iOS Shortcut is described in SETUP.md.
