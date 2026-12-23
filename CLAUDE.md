# Lost Abroad: handoff notes

Personal English-learning app for kaaiya (Indonesian, A2+ → C1). Reply to the user in Indonesian, short and mobile-friendly.

## What this repo is
- `www/index.html`: the whole app (engine script + UI script + CSS). Content lives in `www/s1.json` … `www/s5.json` (5 sections × 10 units, 300 levels). `www/dict.json` is the offline English→Indonesian glossary (~800 everyday words) for tapping words in stories.
- Note: the UI script is wrapped in a block, so its `let`/`const` (S1, D, today…) are not reachable from devtools/Playwright; use `window.__qa()` (with `#qa` in the URL) or function declarations.
- Packaged as an Android APK with Capacitor 9 (`capacitor.config.json`, appId `com.kaaiya.lostabroad`, name "Lost Abroad").
- `.github/workflows/build-apk.yml` builds the APK on every push to `main` or `claude/**` and attaches `LostAbroad.apk` to a GitHub Release.
- `keystore/debug.keystore` is the fixed signing key (alias `androiddebugkey`, password `android`). Never regenerate it, or updates will no longer install over the old app.
- `scripts/fonts.mjs` bundles Plus Jakarta Sans for offline use; `scripts/patch-android.mjs` adds RECORD_AUDIO, speech/TTS `<queries>`, storage permissions for Android ≤10, copies the notification icon from `assets/notification/` into `res/drawable-*/ic_stat_la.png`, and sets versionCode from `GITHUB_RUN_NUMBER`.
- `assets/`: icon (hijab girl with passport, plane and "EN" bubble, chosen by the user 19 Dec 2026, original in `assets/source/app-icon-mochi.png`; full bleed, no border: `icon-only.png` is the picture edge to edge; `icon-background.png` is the same edge-to-edge picture (the user's Xiaomi/HyperOS launcher shows the whole adaptive layer, so no margin or edge padding; stock Android crops it to the middle 66%); transparent foreground; `assets/launcher/` holds full-bleed legacy `ic_launcher(_round).png` that `patch-android.mjs` copies over the bordered ones capacitor-assets makes) and splash (same picture centered), both used by `@capacitor/assets`. (App images live in `www/assets/`.) Do NOT go back to art-on-cream with a margin: it looked small with stripes on the Xiaomi tablet.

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

## Grammar teaching (18 Dec 2026, after user feedback "bingung, ini grammar apa")
- Each unit's `tip.f` holds formula rows `[pattern with " + ", meaning (ID), example]` (source: `tools/forms.py` in the original workspace; edit the JSON directly now).
- Level 1 of every unit opens with 3 teaching pages (`{t:'teach',pg:0|1|2}`: when to use, the rule as chips, examples + common mistakes from `U.x`). Every other level, and replays, open with a reminder page (`pg:'r'`).
- Every grammar/correction question shows its topic and a "Lihat rumus" button (sheet with the full rule). Wrong answers show the matching rule and a "Pelajari rumus" button. Guidebook and Grammar book use the same structured layout.
- Mint chips = words written as is; pink chips = slots to fill (matched by the `SLOT` regex).

## Mascots (official assets, 19 Dec 2026)
- `www/assets/mascots/<mochi|mia|dan|sunny>/`: 197 PNG cut from the user's character sheets in `mascot-sheets/` (head-*, body-*, pose-*, turn-*, hero). Only the plain sheet background was removed; the art itself was never redrawn, filtered or resized. Re-run with `cd mascot-sheets/.. && python3 scripts/extract-mascots.py <outdir>` (needs numpy, scipy, Pillow; expects `src/<name>_sheet.png`).
- STRICT: never redraw, regenerate or restyle the mascots, and never fall back to CSS/SVG drawings. If a pose is missing, use the closest existing one and tell the user.
- Code: `MASCOTS` map (who → head/body/pose/turn/hero → [file,w,h]), `Mascot()`, `MascotExpression()`, `MascotInteraction(situation)`. `pal()` is the adapter for old call sites: the user wants mostly full-body expressions and activity poses; faces only for avatars under 56 px.
- Roles: Mochi introduces questions (pose greeting), Mia goes with new words (pose reading), Mia/Dan after a wrong answer (body thinking / body encouraging), Dan explains grammar (pose explaining), Mochi celebrates (pose celebrating) with Sunny (body happy); Sunny's hero is on the certificate. Welcome: the four standing, full body.
- PLACEMENT RULE: Mia's, Dan's and Sunny's `pose-*` pictures are drawn from the waist up. Never let them stand free (they look cut in half). Use them only where they peek out from behind the card right under them (`.gthr` + card, `.vhead` + `.nw`, with an opaque card base). Anywhere a mascot stands on its own (welcome crew, lesson end, sheets, feedback panel) use `body-*`, `hero` or Mochi's poses (Mochi's are full body). Path companions (user asked for one consistent look): every unit uses the same big picture at the same size (`CMPP`: hero for Mochi, Mia, Sunny; `turn-front` for Dan because his hero is cut at the knees), only the current unit's one bobs.
- Sizes: a picture is never drawn larger than its own pixels (`.msc img{width:auto;height:auto;max-width:100%;max-height:100%}` and `Mascot()` caps the box at the source size). Slot tokens `MS={avatar:44,s:72,m:112,l:160,xl:220}`.
- Re-cut 19 Dec: heroes keep their feet and ground shadow; Mia's and Mochi's bodies keep their shoes (the old label cut stopped at the white socks); no label text left under Dan's bodies. The extractor now cuts only above a line of thin letter strokes.
- UI polish 19 Dec: learning path (Start pill 17-18 px on dark teal, circular nodes: done mint + check, active 98-112 px with ring, locked light gray; all companions, the current unit's included, stand in the empty half across from the path's bulge (`.cmp.mir`, `--cx` ±96 px times the zig-zag scale `--k`), never squeezed between nodes; the current unit's one keeps at least half the node + 34 px from the Start node's rings; checked on the user's tablet in landscape), out-of-hearts screen (big Mochi on a soft circle, countdown pill, practice stays the main button), new-word screen (Mia peeks from behind the word card, speech bubble), answer feedback (mascot in its own column inside the panel). CSS is in `<style id="polish">`.
- Known gaps: Sunny's "Membaca (Planning)" slot shows only a map (skipped); Dan has no "Malu"/shy (mapped to nervous). Sheet sprites are small (faces ~75 px, bodies/poses ~100 px, heroes ~280-300 px), so the app shows them at their own size at most. When the user sends high-res transparent PNGs (3x, e.g. ~600 px tall for full body) with the same file names, update `MASCOTS` sizes and they fill their slots automatically.
- Untested on a real phone yet: notification look/timing, saving the picture to the gallery, vibration strength. Check these on the Xiaomi tablet after the first APK build.

## Revision plan (agreed 19 Dec 2026, work stage by stage, app must keep working after each)
Rules: keep the dreamy pastel glass look (refine, don't flatten); NO new placement test, the assigned level and curriculum stay the source of truth; adaptive = extra practice and targeted review inside the current level only; no AI/API (all checking offline, web and APK); never lose progress, XP, hearts, streak, badges, certificates, mistakes, words, settings.
1. Visual polish (Sonnet ok): one color set, one button style, glass quality and readability, spacing, light tap/progress animations, mascot roles (Sunny correct/celebrate, Mia wrong answer, Dan grammar and airport, Mochi new words and encouragement).
2. Skill profile from everyday answers (Opus high): per skill (grammar, vocab, listening, reading, speaking, writing) and per concept, no test. Stored separately from level and XP; migrate old data.
3. Home (Sonnet ok): "learn this now" card, unit progress, daily goal, skill indicators, 1-3 suggested extra practices.
4. Smart review (Opus high): tag mistakes by concept (tense, prepositions, word choice, agreement, sentence building, recall, listening), targeted new questions instead of repeating the same one, simpler explanation when a mistake repeats, spaced review for grammar too; redo Mistakes and Words pages.
5. Mastery marker (Opus high): per unit "sticks or fading" from recall, own sentences and retention over days; suggests review, never locks the next unit; interleaved old+new practice.
6. Production and skills (Opus high): own sentences, typed answers with several accepted answers and a "my answer was right" button, roleplay prompts, listen-first then transcript with speed steps, story comprehension questions, short/normal/long daily sessions.
7. Content check + QA (Sonnet ok): answer keys and unnatural examples across 50 units, Android test, APK update.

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

## Stage 1 (19 Dec 2026): glass refinement
`<style id="refine">` sits after `<style id="dreamy">` (it must win the cascade; the theme blocks live in the body). Source: /home/claude/tools/refine_patch.py (idempotent). Covers palette tokens, one button family (deeper mint so white labels read), press animation, focus ring, full-bleed soft lesson bar, plan card, bottom bar, goal ring track, reduced-motion. No content or logic changes.

## Stage 2 (19 Dec 2026): ability profile
`D.prof={v:1,u:{[unit]:{g|v|w|l|s|r:[tries,right,'last10bits'],d:lastDay}},seed?}`. Separate from level/XP/path; never changes them.
- `profRec(u,skill,ok)` runs on every first try in `result()` (unit from `profU(it)`: gk/ck, w/s.u, pairs, else L.u for lesson/drill/speak) and on the first try at each story question (`stAnswer`, skill `r`, also logged in `D.sk.r`).
- `profInit()` seeds once from old data: each `D.weak` entry = its misses (+2 right if it was fixed), each `D.words` box step = a right vocab answer.
- `prRate`: recency-weighted accuracy of the last 10. Topic status: lowest skill <60% = needs practice; overall <85% or lowest <75% = getting there; else strong (8+ tries).
- Practice page: Reading row in "Your skills", new "Your topics" card (up to 3 weakest with a Practice button = existing topic drill, up to 4 strong chips). Source: /home/claude/tools/stage2_patch.py (reads tools/base_stage2.html). Test: tests/stage2_t.py.

## Stage 3 (19 Dec 2026): Home suggestions
`homeSuggest()` (called in `learn()` right after `lhead()`): "Suggested for you" card, max 3 extra-practice rows (today's plan if not done, fix mistakes, weakest topic drill, review words, speaking or Sound Lab when that is the focus skill) plus six skill mini-bars. Only starts existing modes; path, Continue button and level untouched. Source: tools/stage3_patch.py (reads tools/base_stage3.html). Test: tests/stage3_t.py.

## Stage 4 (19 Dec 2026): smart review
- Mistake types: `errType(m)` classifies each notebook entry from its kind (`m.t`, stored from now on; older ones guessed from the question text) and the word difference between "you said" and "correct": tense/verb forms, agreement, prepositions, articles, word order, word choice, spelling, word meaning, listening, sentence building, sounds. Mistakes page: "Mistake types" grid; tapping one filters the list and offers "Fix these" (fix mode with `o.keys`, via `V.fk`).
- New question, same thing: a wrong gram/corr item is requeued as a different sentence of the same unit rule (`sib()`, marked `nw`, `wk0` = original key); a right answer there also counts for the original mistake (`weakOk(wk0)`). Word items come back in another format (pick→listen/pickEn, pickEn→pick). Second retry is a plain copy as before.
- Short rule: when the same unit's grammar went wrong 2+ times in 14 days, the feedback shows the first sentence of `tip.b` ("Masih bingung? Intinya") and hides the duplicate chips.
- Grammar comes back on a schedule: `D.prof.u[u].gr={b,due,d}`, steps 1-3-7-14-30-60 days, one step per day on the first right answer when due, any wrong answer = tomorrow. `grInit` schedules already-learned units once, spread over 6 days. Due topics go into today's plan (`o.gdue`, 2 items) and the plan/home cards.
- Words page: Due now / Learning / Strong counts, "Often forgotten" (word mistakes counted from the notebook) with "Practice these words" (mode `wrev`, updates their review boxes).
Source: tools/stage4_patch.py (reads tools/base_stage4.html). Test: tests/stage4_t.py.

## Stage 5 (19 Dec 2026): mastery marker
`mastery(u)` for finished units only (D.cur>=u*6+6): score = 50% recency-weighted accuracy (D.prof), 25% word boxes of the unit, 25% grammar review step (`gr.b`, capped at 3). States: sticks (score>=.8, grammar step>=2 or words>=60% if no grammar, own sentences>=70% if known), learning, fading (score>=.55 but last practice 21+ days ago, grammar review 3+ days overdue, or 40%+ of the unit's words 3+ days overdue), new (too little data, no badge). Marker only: never locks or changes anything.
- Path and Guidebook unit headers: badge button -> sheet with the numbers and "Review this unit" (topic drill).
- Home: "Refresh <topic>" for the most overdue fading unit. Me: Mastery counts card.
- Interleaving: lessons at level 2-6 of Unit 2+ get two "Quick review" questions (one grammar, one word) from an older unit, fading ones first, else among the 4 weakest (`mixIn`, items marked `mix`, purple tag).
Source: tools/stage5_patch.py (reads tools/base_stage5.html). Test: tests/stage5_t.py.

## Stage 6 (19 Dec 2026): production and skills (all offline, no AI/API)
- "Jawabanku benar": on a wrong typed answer (type, dict, tap, corr, ans; not jump tests) `result()` keeps a snapshot (`snapFor`); `myOk()` undoes the miss (heart, notebook entry, weak entry, requeue, grammar schedule), counts it as a right first try in `D.sk`/`D.prof`, and saves the answer in `D.acc[refKey]` (max 6), which `show()` adds to `it.acc` so it is accepted next time.
- Own sentences: `ownItem(u)` = an open question from `U.sp`, typed, soft (`sp:1`, no heart), counted as writing (`own` -> skill w). One in each unit review (level 6) and at the end of today's plan (normal/long). Typed even when a mic exists.
- Roleplay: speaking practice questions get the unit's `U.ai` role and scene card.
- Listening speed: `lrate()` from listening accuracy (0.85 / 0.95 / 1.05 natural); used for listen/dict audio and shown under the speaker; `say()` passes the rate through (Claude TTS clamped 0.6-1.2).
- Stories: "Listen first" toggle (`D.stLF`): new lines are blurred until tapped; the speaker still works.
- Today's plan length: `D.sess` s/n/l = 7/12/20 items (about 5/10/20 min); review items come first, the rest shuffled, own sentence last.
Source: tools/stage6_patch.py (reads tools/base_stage6.html). Test: tests/stage6_t.py.

## Stage 7 (content check, QA, new hi-res mascots, 19 Dec 2026)
- Content audit (`tools/audit7.py`): 50 units, 600 words, no structural errors, no duplicate stems, no answer/distractor clashes.
- New mascot sheets (user's 4 sheets: hero + 5 full-body poses + 5 heads each). Cut by pixel label, upscaled 2x (OpenCV ESPCN, alpha cleaned), saved as lossless WebP `assets/mascots/<who>/n-hero|pose1-5|head1-5.webp` (~8 MB). Art was not redrawn or filtered.
- `tools/stage7_patch.py` maps them into `MASCOTS` slots by meaning; slots without new art keep the old sprites. Dan's path companion now uses his new full-body hero.
- Still old art (smaller): sad/angry/shy/worried/nervous/touched faces, sad/angry/confused/shy/sleepy/thinking bodies, and several named poses. Ask the user for more sheets to cover them.
- Sheets are 2172x724 with the same layout; to re-run, put them in /mnt/user-data/uploads and run `up/cut3.py`, `up/upall.py`, then `stage7_patch.py`.

## Stage 8 (question screen like the user's mockup, 19 Dec 2026)
- `tools/stage8_patch.py` (base `base_stage8.html`). Items pick / pickEn / trans get a `.sidem` block (Mochi `pose reading` + speech bubble) and `lb.side` class. Only in landscape >=900 px: 2-column grid (big mascot left; glass word card, 2x2 options with number badges, example card with Sunny peeking right); `#app:has(.lbody.side)` widens to 1180 px. Phone/portrait stay stacked.
- All sizes: pink/yellow accent marks on `.qh` (inline SVG data URIs, no emoji), check/x badge on answered options, example sentence card (`exCard`, word highlighted) appended after answering pick/pickEn (searches current unit first, then all units).
- Not done (no data/assets): IPA pill, postage-stamp picture, painted airport background. Background images come later; drop them in and set on `.les`/body.

## Stage 9 (story scene backgrounds, 19 Dec 2026)
- User's 5 landscape paintings -> `assets/bg/{airport,london,indonesia,japan,australia}.webp` (1672x941, q84). No portrait versions yet: phones use `cover` with per-scene focal x (`SCN`).
- `tools/stage9_patch.py`: fixed `#scn` layer behind `#app`, set in `go()` via `scnSet(scr)`. Lesson -> scene of `L.u`; Learn (home) -> scene of the current unit (`D.cur/6`). Other screens: none.
- Mapping `scnFor(u)`: section 1 units 1-5 airport, 6-10 London; section 2 Indonesia; 3 Japan; 4 Australia; 5 London. Change in one place.
- Look: opacity .4 (.2 in dark), pink wash `#scn::after`, saturate .8, bottom mask fade so cards/buttons sit on a calm area.

## Stage 10 (mockup layout for all question types, 19 Dec 2026)
- `tools/stage10_patch.py` (base `base_stage10.html`). `sideM(tip,pose)` now prefixes intro, listen, gram, corr, fill, tap, type, dict, say, sayw, mp, mps, endq, stress (not match / ans / teach / tip). Poses: reading (default), greeting (Mochi hero), laptop (typing types).
- Intro example card uses `exHtml` (same card as the answer feedback, Sunny peeking). Wide-only CSS for `.nw`, `.fillc`, `.sayc`, `.spkr`, `.ta`, `.sign`, footer Continue.
- Not changed on purpose: match pairs, roleplay (ans), grammar teach pages, tips.

## Stage 11: mascot sizes, background, palette
- Three standard mascot sizes (CSS vars): --m-l 220px (path companions, side mascot), --m-m 80/100px (answer panel, example card), --m-s 56px (small chips).
- Path: active node has two companions (second on the opposite side, hidden under 900px).
- Answer panel on wide screens is centered (max ~940px) so mascot, text and Continue sit together.
- Background: lighter pink wash; on portrait/narrow screens (aspect < 6:5) the whole painting shows as a top banner instead of being cropped.
- Path has a soft shade behind nodes; locked nodes are darker with a shadow.
- Palette: mint main, pink second accent; wrong answers use a deeper rose-red; mint buttons are darker for white text contrast.

### Stage 11b
- Path (>=900px): two big companions (Mochi on the first curve's empty side, second character on the second curve's empty side, lower than the node). Under 900px the single legacy companion at the active node stays.
- Start node face is centred in its rings (bottom edge drawn inside). Bottom tabs: equal columns, icon above label, active tab is a soft light pill (not filled green).
- Companions now appear on every unit's path (pairs rotate by unit), lowered further.

### Stage 11c: new Mia
- Mia was replaced entirely by the user's new sheet (hero + 6 poses + 7 heads, 2x upscaled with ESPCN like the earlier sheets). All old Mia files were removed.
- New heads: 1 laughing, 2 surprised, 3 confused (?), 4 worried (sweat), 5 angry, 6 sulking, 7 sleepy. No plain smiling/neutral head exists: neutral/shy use head 2, happy/excited use head 1. Body expressions without a matching body (sad, angry, confused, ...) use the matching head.
- Poses: 1 standing, 2 waving, 3 camera, 4 walking, 5 suitcase, 6 laptop. Path companions use varied poses per unit (CPOSE/CPAIR).
- Start node: ring shadow made symmetric with !important (the older rule still drew an offset edge).

## Stage 12: soft motion
- Transform/opacity only; the global prefers-reduced-motion rule switches everything off.
- Lesson item fades in (.lbody.enter); screens fade in (#app.scrin); side Mochi breathes and hops (correct) or shakes (wrong); the answer-panel mascot does the same; the active node has a pulsing ring; path nodes pop in one after another; nav tab colours fade. Confetti on the end screen already existed (confetti()), nothing was added.

## Stage 13: bigger mascots + more soft motion
- Mascot sizes up (moderate): tip header 124/118, answer panel 116/136, --m-m 112/132, --m-s 72, celebrating 132, phone path companion 134/166/200.
- Extra CSS motion (tilt, popIn, okPop, noShake, beat, shimmer, drift) in the refine block; all disabled by prefers-reduced-motion.
- Patch: tools/stage13_patch.py (base_stage13.html).

## Stage 14 (20 Dec 2026): no repeats + story scenes (user: "jangan ngulang-ngulang", "alur cerita tidak terasa")
- Rule chosen by the user: a sentence / grammar item / correction is asked at most 2 times in total, the rest must be NEW material.
- Ledger `D.ex[key]` (key = `s:u:i`, `g:u:i`, `x:u:i`), +1 per first-try question in `result()`. Engine: `E.setEx(D.ex,D.cur)` is called before every build; `fairS()` always draws the least-asked item (random tie-break); used in lesson, mixed (reviews), drill, coach and `gpick`. Words keep their own spaced-review boxes.
- Story scenes: `U.sc[l]={t,e:[[who,en,id,(0=do not practice)],...],g:[[q,a,opts,id,fb]],x:[[wrong,right,alts,fb]]}` for level l (0-5). `scMerge()` (UI, runs after loading S1) appends the lines (5-16 words) to `U.s` as `[en,id,[],l]`, scene rule items to `U.g` (6th field = l) and `U.x` (5th field = l), so every old key stays valid. Items of a scene unlock only after that level (`scOK`), and the current level's scene items get a head start (`bias` +.5).
- Each level starts with `{t:'scene'}` (after the teach/reminder pages): chat bubbles with the 4 mascots, tap a line = translation, tap a word = meaning. Source: tools/stage14_patch.py (base_stage14.html), tools/scenes_u1.py (writes `sc` into s1.json unit 0).
- Measured on Unit 1 (6 levels, all correct): before 30 distinct sentence/rule items for 52 questions, 7 shown 3+ times; after 50 distinct, none 3+. Only Unit 1 has scenes so far; other units still use their old pool (but now rotate fairly). Next: write scenes for Units 2-10 (Section 1), then Sections 2-5.

## Stage 14b (20 Dec 2026): story scenes in ALL sections
- All 50 units now have 6 scenes (300 scenes, 1508 lines, 600 new rule items, 300 new corrections). Source text: tools/sc/s1.txt ... s5.txt (compact format: `@U n`, `# title`, `n|m|a|d|s` + `|en|id`, `G|q|a|o1;o2|id|fb`, `X|wrong|right|alts|fb`); build with `python3 tools/sc_build.py --write` (validates blanks, options, 6 scenes per unit).
- Unit 1 of Section 1 keeps the scenes written by tools/scenes_u1.py (not in sc/s1.txt).
- Measured (6 levels, all correct): units 15, 28, 39, 50 went from 32-34 distinct sentence/rule items per 57 questions (5-8 items shown 3+ times) to 54-55 distinct (none shown 3+ times).
- tests/az_test.js expects 12 sentences per unit; run it on merged copies (see tests/ notes) and ignore the 'sents' count error.

## Stage 15 (22 Dec 2026): Section 1 rewritten as one continuous story + rule audit
- User feedback: scene dialogue did not connect, and questions felt different from the unit's formula ("rumus").
- Section 1 scenes rewritten so the 6 scenes lead straight into each unit's end story (same people, places, timeline): Mochi takes a one-month English course in London, stays at Mrs Green's guesthouse, classmate Leo, teacher Ms Lee.
- Side characters use speaker `o:Name` (e.g. `o:Mom`, `o:Mrs Green`): stBub renders a soft initial badge instead of mascot art.
- Every scene G/X item carries a rule tag `R#` (row of tip.f); sc_build.py rejects tags outside the unit's formula. `RG|idx|...` / `RX|idx|...` replace original g/x items that tested things outside the formula (27 replaced in S1: indirect questions in U1, yet/already/just in U4, wish in U7, any in U9, whose in U10, etc.).
- Sections 2-5 still have the first-draft scenes (stage 14b) and are next.

## Stage 16 (23 Dec 2026): the app decides, not the learner
- User: "it asks me whether my answer is right, but I'm still learning, I can't know". The "Jawabanku benar" (myok) button is no longer shown anywhere (myOk() is unreachable dead code now).
- Wrong typed answers (type, dict, tap, corr) show a word-by-word comparison `wdiff()`: wrong/extra words struck in "Jawabanmu", missing/right words highlighted in "Yang benar" (hidden when under 40% of the words match).
- Own sentences (`it.own`) are checked twice offline: the unit's answer templates (matchAns) AND `ownErr()`, which scans for the wrong phrases of the unit's correction exercises (`ownPats`, the differing span plus one word around it). Feedback says plainly "Struktur kalimatmu sudah sesuai rumus unit ini" or names what to fix. It catches the unit's known mistakes, not every possible error.
- tests/stage6_t.py updated for this.

## Stage 15b — Sections 2–5 rewritten like Section 1
- Every unit in S2–S5 now has 6 scenes that form one connected episode leading into that unit's end story (side characters use the `o:Name` speaker).
- Questions outside the unit's formulas were replaced (S2: 38, S3: 41, S4: 77, S5: 67). All new questions are tagged to a formula (R#).
- Source text lives in tools/sc/s2–s5.txt (not in this repo); only the www/s2–s5.json content changed. Engine/UI untouched.
