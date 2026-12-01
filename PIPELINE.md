# EveryStory production pipeline

How a fresh Claude session produces or revises an EveryStory episode from this repo.
Notion page/database IDs and the YouTube channel ID are given in the task prompt
(scheduled task or Jarvis skill), not in this public repo.

## 0. Rules that never change
- **Never publish to YouTube without Ege's explicit "yes" for that episode.** A pipeline run
  stops at "draft ready, waiting for approval". Publishing happens only from the Jarvis app's
  approve button or when Ege says yes in a conversation.
- State credit costs before spending. Voiceover = 28 credits per episode (keep the script under
  1,000 characters). Check `vidiq_balance` first; if fewer than 30 credits, stop and tell Ege.
- Style is fixed: **cinematic 2.5D** (`engine/cine.py`), Poppins word-by-word captions, English,
  narrator voice **Callum** (`N2lVS1w4EtoT3dr4eOWO`) speaking to the viewer as "you".
- Arms rotate from the shoulder: angle 0 = hanging down, +π/2 = forward, +π = up. Interpolate
  numerically, never wrap angles (the old "arm comes from the top" bug).
- Never run two renders that write the same file at the same time.

## 1. Setup (every fresh session)
```bash
git clone --depth 1 https://github.com/egecalim08-cmd/everystory-videos
cd everystory-videos && bash tools/setup.sh
```
`assets.vidiq.com` must be reachable (voiceover download); GitHub push needs the session to have
push access to this repo.

## 2. Read the memory (Notion)
1. Brain page: rules, decision log, open items.
2. Active series page ("Seri: Lockdown"): world rules, characters, season outline, writing rules.
3. Episodes database: the latest episode's summary (what happened, the cliffhanger).
4. Task queue database: the task to do (new episode or revision) and its notes.
5. For a revision: the episode page's "Düzeltme notu" sections.

## 3. Write the episode (new episode only)
- 50–60 s, 12–16 narration lines, hook in the first 3 s, cliffhanger at the end, realistic
  details (official alerts in official wording, texts written like real texts). Don't copy
  sentences or ideas from reference videos Ege sent.
- Add a row to the episodes database: Başlık "Lockdown — Part N", Seri, Bölüm N, Durum
  "Üretiliyor", Özet, and the narration in the page body.

## 4. Voiceover
- `vidiq_voiceover_generate` with `voiceId` Callum and `scriptLines` (one line per caption line;
  `[whispers]` tags allowed). The result lists an `audioUrl` per line.
- Download each line to `episodes/<slug>/vo/lNN.mp3` (curl), then write `durs.json` (ffprobe
  durations, same order).

## 5. Build the episode script
- Copy `episodes/lockdown_01/episode.py` to `episodes/<slug>/episode.py`.
- Replace `TEXT`, `RADIO_LINES` (intercom/phone-speaker lines), the `gaps` (add ~2 s after a line
  that shows something to read), the scene functions, `TIMELINE`, the end card label
  (`PART N+1?`) and `build_sfx()`.
- Reuse sets and cast from `engine/lock_sets.py` (classroom, classroom_door, dark_corner,
  intercom_close, window_pov, phone_alert, phone_chat, cast: you, maya, reyes, ty, STUDENTS) and
  `engine/comic.py: school_hallway`. New reusable sets/cast go into `engine/lock_sets.py`.
- Scenes change every 3–5 s; captions sit at y≈1440 (1650–1800 over phones).

## 6. QA (mandatory before rendering the video)
```bash
python3 episodes/<slug>/episode.py stills            # writes out/stills/*.png
```
Look at the stills: arms, hair/eyes, captions not covering faces, phone text inside the phone,
no missing glyphs (draw icons instead of emoji), lighting consistent. Fix, then:
```bash
python3 episodes/<slug>/episode.py video             # out/final.mp4 (~3–4 min)
ffmpeg -v error -i episodes/<slug>/out/final.mp4 -f null -   # must print nothing
```

## 7. Hand-off for approval
1. Copy `out/final.mp4` to `videos/<slug>.mp4`, commit only the episode folder (without `out/`)
   and the video, push.
2. `vidiq_video_upload` with `url = https://github.com/egecalim08-cmd/everystory-videos/raw/main/videos/<slug>.mp4`.
3. `vidiq_social_post_draft_create`: YouTube destination (channel ID from the prompt),
   title `Lockdown — Part N | <hook> 😨 #shorts`, description with a one-line hook +
   "Part N+1 drops tomorrow. Follow so you don't miss it." + hashtags, tags, `privacyStatus`
   "public" (Ege's choice), `categoryId` 1. **Do not publish.**
4. Update the episode row: Taslak ID (postId), Video (raw URL), YT Başlık, YT Açıklama,
   Durum "Onay bekliyor". Mark the queue task done.
5. End the run with one short line for the phone notification, e.g.
   "Lockdown Part 2 hazır kanka — Jarvis'te izleyip onayla."

## 8. Revisions
Read the "Düzeltme notu" items, change the episode script, re-run QA and render, push the new
video under the same name, import it again, create a new draft (or update the old one with
`vidiq_social_post_draft_update`), update Taslak ID, keep Durum "Onay bekliyor".

## 9. Standalone videos ("Tek video" — creepy facts / what happens if)
Since Dec 2026 the channel's main format is **standalone** videos, not series. The task queue
row has Tür "Tek video"; its Not holds the topic, or "konu havuzundan seç" (pick one from the
format page's topic pool and remove it from the pool). The format page ID is in the task prompt.

**Research first (facts must be true).**
- Use WebSearch/WebFetch to check every factual claim. Prefer encyclopedias, science agencies,
  universities, museums, major news. No claim without a source; drop anything you can't verify.
- Record the sources (title + URL) in the video's Notion page body under "Kaynaklar".
- No real private people, no gore, no medical/self-harm instructions, nothing that reads as a
  real tragedy being exploited. Real places/phenomena are fine.

**Script.**
- 45–60 s, 10–15 lines, < 1,000 characters (one 28-credit voiceover). Narrator Callum, "you".
- Line 1 is the hook (a strange situation or question, first 2–3 s). Escalate: each line
  stranger than the last. End with a question to the viewer that invites comments
  (e.g. "Would you stay?"). No "Part", no cliffhanger to a next episode.
- Title patterns: `What Happens If You <X>? 😨 #shorts`, `The Creepiest Thing About <X> #shorts`,
  `Why You Should Never <X> #shorts`, `This Is What <X> Is Really Like #shorts`. Under 70 chars.

**Build.**
- Folder `episodes/facts_<slug>/` (slug = short kebab of the topic, e.g. `facts_cave_sleep`).
  Copy `episodes/lockdown_01/episode.py` as the template; same cinematic 2.5D style, Poppins
  word captions. New reusable sets go into `engine/fact_sets.py` (create it if missing).
- End card: `end_card(ctx, ep, t, "FOLLOW FOR MORE", "EVERYSTORY")` instead of `PART N+1?`.
- Scenes change every 2–4 s (faster than the series). Show the thing being described; a
  "you" character from `engine/lock_sets.py` can be the viewer stand-in.
- QA and render exactly as in §6.

**Hand-off.** Same as §7, with these differences:
- Episodes database row: Başlık = the YouTube title without hashtags, Seri "Karanlık Bilgiler",
  Bölüm empty, Özet = one line, narration + Kaynaklar in the page body.
- Description: one-line hook, one line of context ("Sources in the comments" is NOT needed),
  "Follow for a new strange fact every day." + 3–5 hashtags (#shorts #creepy #facts …).
- Notification line, e.g. "Yeni karanlık bilgi videosu hazır kanka — Jarvis'te onayla."
