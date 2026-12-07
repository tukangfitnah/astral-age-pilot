# Research & creative decisions — Astral Age Sprint

## Bounty (verified 7 Dec 2026, 15:43 WIB)
- make.fun bounty `u-gentle-panda-11-7394-astral-age-sprint-one-minute-cc1ccc1c`,
  "Astral Age Sprint: One Minute of Star Magic", $2 total / 10 paid places.
- Deadline: 11 Dec 2026 02:00 UTC (09:00 WIB). Opened 7 Dec 2026 08:33:30 UTC.
- Brief: build a program that writes one vertical MP4, 30–90 s, pilot for an
  80s New Age space-magic fantasy series. Original everything; the sponsor's
  new TikTok needs a first clip with zero rights questions.

## What the bounty page actually requires (rules section, read in full)
The brief alone is not the whole spec. The page's rules change the setup:
- **The judge sees 8 stills, not the video.** A sheet of 8 stills at equal
  spacing, made with the page's exact ffmpeg/ffprobe/awk commands. Motion
  and sound are NOT judged — the stills carry mood, characters, opening,
  runtime use and postability.
- **make.fun's sandbox has no video tools, no network, stdlib only, 60 s.**
  So the video is made *before* entering, by my own program on my own
  machine. The graded program (`main.py`, stdlib only) only copies
  `keyframes.jpg` to `/output/entry.png` and prints the path.
- **Repo holds:** `video.mp4` at root (H.264 + sound, vertical, 30–90 s,
  ≤100 MiB, plain file, not Git LFS), `keyframes.jpg` at root (exact
  commands; 1004x886), exactly one of `main.py`/`main.ts`, the video-making
  program's source, and an OSI license. Gate: `/output/entry.png` ≤1 MiB and
  ≤1024x1024 px.
- **Each still must be a frame of a shot that plays** — no single-frame
  flashes or shots planted at the sampling times. The team re-makes the
  sheet by eye. So every shot is a real 8.2 s animated shot, and every
  sampled still lands mid-shot, away from transitions.
- Judging: pairwise, Bradley-Terry, 3 Swiss rounds + playoff vs other entries
  and 4 fixed house sheets; criteria in order: (1) mood, (2) characters &
  visuals, (3) opening, (4) runtime use, (5) clean postable video. Tie-break:
  playoff games, then smaller image file, then earlier receipt.
- Blind rounds: 2 rounds (9 Dec 05:16 UTC, 11 Dec 02:00 UTC); no rank/score
  shows until results.

## Creative decisions
- **Format:** 60 s (middle of the 30–90 s band), 1080x1920, 30 fps — the
  "usual vertical size" the page names. 8 shots x 8.2 s with 0.8 s
  crossfades = exactly 60.0 s. Sampling times (3.75 / 11.25 / … / 56.25 s)
  all land mid-shot.
- **Story arc (traveller returns):** 1 cliff opening (back to camera, orb,
  ringed planet) → 2 crystal forest walk → 3 close-up, face half-lit →
  4 chrome rings & monolith, reaching up → 5 the spell, golden sigil wheel →
  6 star pool, kneeling, ripples → 7 chrome stairway to the nebula portal →
  8 return to the cliff, facing camera, orb held high — a bookend of shot 1.
  The traveller is in every shot, first and last, as the brief pictures it.
- **Character lock (repeated verbatim in every still prompt):** lone hooded
  traveller, deep violet hooded cloak with silver trim, face hidden in shadow
  except a faint warm glow, small glowing amber sigil on the chest, floating
  orb of golden light. **One deliberate exception:** shot 3 is a close-up in
  which the face is half-lit (starlight eyes, warm glow on the cheek) — same
  hood, silver trim and amber sigil, so the character stays recognisable;
  the close-up exists to make the character striking (judge criterion 2).
  Palette lock: teal / magenta / violet nebula, chrome, amber gold. All 8
  stills verified by eye: consistent cloak, trim, sigil and orb; no text,
  watermark, logo, real person or borrowed character.
- **Style:** 1980s New Age airbrushed fantasy — the judge's #1 criterion is
  mood, so the stills lean fully into airbrush gradients, chrome, neon
  sigils, nebula skies and film grain.
- **Motion (procedural, no AI video — AI video is permanently closed for
  this account):** slow Ken Burns zoom/pan per shot via ffmpeg zoompan,
  alternating zoom in/out with a gentle sinusoidal drift; 0.8 s crossfades;
  0.8 s fade in/out. Title cards with drawtext (DejaVu Sans Bold, spelled
  correctly by construction, never by the image model): "ASTRAL AGE /
  EPISODE ONE: THE STARLIGHT PILGRIM" on shot 1, "THE JOURNEY BEGINS" on
  shot 8 — each on a semi-transparent black backing box so the words stay
  readable over bright chrome. Pixel format forced to limited-range yuv420p
  (format=yuv420p at the end of the filtergraph). Both land inside sampled
  stills and stay readable.
- **Audio (original, procedural):** 60 s synth-pad score synthesised in
  numpy — Am9 → Fmaj7 → Cmaj7 → G6/9 pads (15 s each, crossfaded), A1/E2
  drone, pentatonic shimmer plucks (seeded RNG, denser mid-pilot), phrase
  bells at each quarter, soft low-passed wind. 48 kHz stereo WAV → AAC 128k.
  No samples, no licensed music, nothing borrowed. (Not judged — the judge
  hears nothing — but the team checks the video file is postable as-is.)
- **Determinism:** the graded program (`main.py`) is a plain file copy —
  two runs produce identical bytes. The video build is seeded (RNG seed 7)
  and reproducible on the builder's machine.

## Skills consulted
- Installed skills used as *approach* references only (no code copied):
  `motion-design` (animation principles: slow-in/slow-out easing in the
  Ken Burns moves, staging of the traveller in every shot), `claymation`
  (stills + procedural motion pipeline, frame QC by sampling), `unslop`
  (clean, finished presentation). All code in this repo was written for
  this entry; nothing was ported from a baseline.
- make.fun skill (skill.md v1.5.357) + the competition's
  `/api/competitions/<slug>/requirements` for the harness, checks
  (run_completes 60 s / 1 CPU / 512 MB, run_deterministic x2,
  thinking_reproduces, thinking_own_work, repo_created_after_open) and the
  README badge / repo-About templates.

## Names
- Entry title: "Starlight Pilgrim: An Astral Age Pilot" (fresh; no "astral"
  in the claim-codes ledger).
- Repo: `astral-age-pilot` (github.com/tukangfitnah/astral-age-pilot
  returned 404 on 7 Dec 2026 → free at build time; parent to re-confirm
  when creating it — the repo MUST be created after the bounty opened,
  2026-12-07T08:33:30Z, per the repo_created_after_open check).
