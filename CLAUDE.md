# Lost Abroad: handoff notes

Personal English-learning app for kaaiya (Indonesian, A2+ → C1). Reply to the user in Indonesian, short and mobile-friendly.

## What this repo is
- `www/index.html`: the whole app (engine script + UI script + CSS). Content lives in `www/s1.json` … `www/s5.json` (5 sections × 10 units, 300 levels). `www/dict.json` is the offline English→Indonesian glossary (~800 everyday words) for tapping words in stories.
- Note: the UI script is wrapped in a block, so its `let`/`const` (S1, D, today…) are not reachable from devtools/Playwright; use `window.__qa()` (with `#qa` in the URL) or function declarations.
- Packaged as an Android APK with Capacitor 9 (`capacitor.config.json`, appId `com.kaaiya.lostabroad`, name "Lost Abroad").
- `.github/workflows/build-apk.yml` builds the APK on every push to `main` and attaches `LostAbroad.apk` to a GitHub Release.
- `keystore/debug.keystore` is the fixed signing key (alias `androiddebugkey`, password `android`). Never regenerate it, or updates will no longer install over the old app.
- `scripts/fonts.mjs` bundles Plus Jakarta Sans for offline use; `scripts/patch-android.mjs` adds RECORD_AUDIO, speech/TTS `<queries>`, storage permissions for Android ≤10, copies the notification icon from `assets/notification/` into `res/drawable-*/ic_stat_la.png`, and sets versionCode from `GITHUB_RUN_NUMBER`.
- `assets/`: icon (Halo / Hi! speech bubbles on blush pink, chosen by the user) and splash images for `@capacitor/assets`.

## How the app works offline
- Voice: Capacitor `TextToSpeech` plugin, falling back to the browser's `speechSynthesis`.
- Mic: Capacitor `SpeechRecognition` plugin, falling back to Web Speech, then typing.
- Progress: `localStorage` key `la_az1`. Cloud sync only runs inside claude.ai, so it is skipped in the APK.
- Backup: Me → "Back up progress" / "Restore progress" (a compressed `LA2.` code).
- Android back button handled through the `App` plugin; `appStateChange` refreshes reminders when the app comes back.
- Daily reminder: `@capacitor/local-notifications`, ids 901–907, next 7 days at the chosen time (Me → Daily reminder). Today's is skipped once the user has practiced (`D.last===today()`). Rescheduled after every XP gain and on resume. Falls back to inexact alarms if exact alarms are not allowed.
- Vibration: `@capacitor/haptics` (light impact on right, error on wrong, success on finish), else `navigator.vibrate`. Toggle in Me.
- Certificates: drawn on a canvas (1080×1350). Save → `@capacitor/filesystem` to `Pictures/Lost Abroad/` (then Documents), Share → cache file + `@capacitor/share`. In claude.ai the web artifact uses the `downloads` capability.

## Features added 18 Dec 2026
- Mistakes notebook upgrade: `D.weak[k]={n,ok,st,due}`. Right twice → Fixed (st 1, check after 2 days) → st 2 (check after 5 days) → Mastered (deleted, `D.mast++`). "Your weak spots" groups mistakes by unit grammar topic with Drill (10 questions, `E.drill`) and Rule buttons. Mistakes are grouped, show ×count and the grammar reason. Nav dot shows how many are ready.
- Badges (Me): 8 badges × 5 tiers (`BADGES`, `D.bdg`). Counters: `D.bs` best streak, `D.gd` goal days, `D.perf` perfect lessons, `D.fixN` fixed mistakes.
- Section certificates (`D.cert[n]={d,w,x,v}`), shown on the end screen when a section is finished, listed in Me.

## Features added 18 Dec 2026 (evening)
- Today's plan (Practice tab): `E.coach` builds ~10 questions: up to 3 due mistakes, up to 3 due words, the rest from the focus skill. Finishing sets `D.td`, +10 XP, +1 heart.
- Skills: `skRec` logs first-try answers per day in `D.sk[g|v|l|s|w]`; `skStat` = last 14 days (trend vs the 14 before). `focusSk` = lowest skill under 90% with 6+ answers, else the least practiced. Listening/speaking are skipped when there is no voice/mic.
- Tap a word in stories (unit stories and Chapter 1): `tw()` wraps words, `wordSheet` shows meaning (unit vocab first, then `dict.json`), base form (went → go), phrases from unit vocab (used to), the line + translation, and Save to My words. Saved non-unit words are included in Smart review and Today's plan (`knownW`).
- Grammar book (`gbook` screen, Practice tab): every unit rule in unlocked sections, searchable; locked sections stay hidden.
- Untested on a real phone yet: notification look/timing, saving the picture to the gallery, vibration strength. Check these on the Xiaomi tablet after the first APK build.

## Local build steps (CI does the same)
Node 24+, Java 21, Android SDK:
`npm install && npm run fonts && npx cap add android && npx capacitor-assets generate --android && npm run patch && npx cap sync android && cd android && ./gradlew assembleDebug`

## Status
- Done: content S1–S5, dreamy glass theme (mint + blush on warm white), locked sections hide content, auto-resume at the current level, no zoom, backup/restore, icon and splash, smarter mistakes notebook, daily reminder, vibration, certificates, badges.
- Next: create the GitHub repo `kiuvr4/lost-abroad-app` (private), push, check that the Actions build passes, install the APK on the user's Xiaomi tablet.
- Idea still open: a section review mode.

## User preferences
- Never use default emoji in designs. If emoji are used, iPhone-style only and never at the start of text.
- Say when a step needs high effort (Opus high). Save tokens without lowering visual quality.
- Show visual changes as pictures first before putting them in the app (mascots, icons).
- Do not change lesson content when asked for visual changes.
