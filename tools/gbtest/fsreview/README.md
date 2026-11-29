# Review of the full screen speed-up (branch ccr-74c3df01-ja55ql, 974bafd..6a3dde8)

Reviewed on 2026-11-28 against `main` (e8b8c4d, the merge base). The branch builds in all 7 variants.

## Speed (10k-frame game runs, `g10k`-style key plan, normal / full screen)

| Game | normal | full, main | full, branch |
|---|---|---|---|
| Moorhuhn 2 - Die Jagd geht weiter (G) | 95.0 % (same) | 74.1 % | 81.7 % |
| Original Moorhuhn Jagd, Die (G) | 85.6 % (same) | 71.7 % | 78.2 % |
| Shantae (USA) | 94.0 % (same) | 67.4 % | 73.6 % |

Normal mode: the 20 checkpoint screens of each game are pixel-identical to `main`.

## Regressions in full screen (Moorhuhn 2, both reproducible, not in `main`)

1. **Intro "A GAME BY" (GB frames ~980-1020):** the word "GAME" is torn horizontally: in each text row the
   lower lines are shifted against the upper ones, in every frame of the sequence. `main` (full screen),
   normal mode and the reference (mGBA) show it clean. Lines that differ only in their horizontal scroll seem
   to be reused (the per-line register cache / "line kept in IWRAM") although the game changed SCX between
   lines.
2. **In the game (GB frames ~2990-3014):** the sprites at the bottom left (a Moorhuhn and the hit effect, red)
   are missing in every frame on the branch; `main` (full screen) and normal mode show them. Moorhuhn 2 loads
   its sprites with several OAM DMAs per frame (bands, see lcd.s "Several OAM DMAs"); the new "nothing
   changed" check or the sprite loop probably misses OAM written by a later DMA in the frame.

Moorhuhn Jagd and Shantae (status screen with the portrait, gameplay checkpoints): no visible difference to
`main` apart from animation phase (full screen runs faster now).

## Reproducing

    # each build in its own directory; ROMs are not in the repository
    python3 tools/gbtest/fsreview/fsseq.py --emu main/satoru.gba   --rom moorhuhn2.gbc --at 980  --full --force --out /tmp/m2_main
    python3 tools/gbtest/fsreview/fsseq.py --emu branch/satoru.gba --rom moorhuhn2.gbc --at 980  --full --force --out /tmp/m2_branch
    python3 tools/gbtest/fsreview/fsseq.py --emu branch/satoru.gba --rom moorhuhn2.gbc --at 980  --out /tmp/m2_normal
    # sprites: --at 2990

Tested with the German Moorhuhn 2 GBC ROM (Moorhuhn 2 - Die Jagd geht weiter (G)); with this key plan the
intro shows at GB frames ~980-1020 and the game at ~3000.

## Re-test of 530dbe3..ec30bec (2026-11-28, evening)

- **Sprites after the third DMA (regression 2): fixed.** Moorhuhn 2 at GB frames 2990-3014 shows the sprites at
  the bottom left in every frame, as `main` does.
- **Intro "A GAME BY" (regression 1): still torn**, at 530dbe3, d164e5f and ec30bec alike, with and without
  FS_FORCE: `fsseq.py --at 980 --full [--force]` shows "GAME" with the lower lines of the letters shifted
  against the upper ones while the word slides in (frames ~983-1016); `main` in full screen and normal mode
  draw it clean.
- Normal mode: 240 checkpoint screens of 12 games pixel-identical to `main`.
- Full screen speed (10k-frame runs, main -> ec30bec): Joe & Mac 86.2 -> 92.2 %, Jungle Strike 97.7 -> 99.4 %,
  Jurassic Park 97.7 -> 98.5 %, King of Fighters '95 96.9 -> 97.5 %, Konami Golf 93.2 -> 97.7 %, Battle Arena
  Toshinden 90.3 -> 95.3 %, Prince Valiant 93.6 -> 96.1 %, KOF Heat of Battle 96.8 -> 97.8 %, Lemmings 86.1 ->
  96.1 %, Tintin Prisoners of the Sun 84.4 -> 86.6 %, Lemmings (Rev 1) 86.1 -> 96.0 %, Lingo 86.7 -> 92.5 %,
  Moorhuhn 2 74.1 -> 80.5 %, Moorhuhn Jagd 71.7 -> 77.3 %, Shantae 67.4 -> 72.9 %. No hangs; the checkpoint
  comparison with the reference (near matches) is unchanged for all 12 GB games.

## Re-test of a1bebc5 (dc9c2b7, b2d5534)

- **Intro "A GAME BY": fixed.** `fsseq.py --at 980 --full --force` shows "GAME" clean in every frame.
- **Sprites in the game: missing again.** At GB frames 2990-3014 (`--at 2990 --full --force`) the Moorhuhn
  and the red hit effect at the bottom left and some of the flying Moorhuhns in the sky are gone in every
  frame; ec30bec drew them, as `main` does. Probably b2d5534 ("sprites come off and onto a line without its
  BG drawn again"): sprites that a later OAM DMA of the frame puts on a line seem not to be drawn there.

## Re-test of a1bebc5 against main (e8b8c4d) and ec30bec, 57 games (2026-11-28, night)

Builds: `make clean && make`, arm-none-eabi-gcc 13.2.1 (Ubuntu 13.2.rel1-2). Same key plan as fsspeed.py.
Load = busy GBA cycles per GB frame / 280,896 (below 100 % is real time; lower is better).

### 1. Moorhuhn 2 intro "A G105.3E BY"

Fixed. `fsseq.py --at 980 --count 12 --step 3 --full [--force]` with a1bebc5: in all 24 frames the left edge
of "G105.3E" (GBA lines 54-70) is shifted by the same amount in every line against a main frame (word whole).
ec30bec: whole with --force; without --force torn in the frames at GB 1013 and 1016 only. My earlier
"torn in every frame" at ec30bec and "sprites missing" at a1bebc5 were wrong: my own script wrote the old
FS_FORCE address in VR105.3 with byte writes. With fsseq.py from the branch both are fine.

### 2. Pictures

- Normal mode, dc9c2b7: 37 of 57 games give the same 20 checkpoint screens as main; in the 20 others the
  game takes another course from some frame on (not a wrong picture). Bisect: ec30bec is identical to main
  in European Super League, Godzilla - The Series and Batman of the Future; dc9c2b7 makes them differ.
  main with nothing but a delay in DoDma makes Batman differ too; main with the 3 instructions of dc9c2b7 in
  vram_W_8/9 but without the early return makes European Super League differ too: these games depend on
  GBA time (probably NR52, read from the GBA's sound hardware), not on what dc9c2b7 changes. Godzilla
  changes with dc9c2b7 only (neither test moved it): not explained. Games that differ: Adventures of the Smurfs The E (1/20), Aladdin E (16/20), Alone in the Dark - The New Nightmare E (13/20), Austin Powers - Oh Behave E (1/20), Batman of the Future - Return of the Joker E (15/20), Das Geheimnis der Happy Hippo-Insel G (6/20), Dinosaur E (1/20), Dinosaurus U (1/20), Diva Starz E (1/20), Dogz - Your Virtual Petz Palz E (1/20), European Super League E (15/20), Evel Knievel E (11/20), Extreme Ghostbusters E (2/20), F-1 World Grand Prix II E (14/20), Freestyle Scooter E (15/20), Godzilla - The Series GB Compatible E (15/20), Grand Theft Auto E (1/20), Pokemon - Blaue Edition G (1/20), Powerpuff Girls The - Paint the Townsville Green E (5/20), Toonsylvania E (4/20).
- Full screen: full screen runs of two builds can't be compared picture by picture in time-dependent games
  (full screen costs differ, so the games diverge; Pokemon Blue with FSRATE 1 differs in all 12 checkpoints,
  from the intro on). Render check instead: play in normal mode (same state in both builds), at each
  checkpoint save the state, switch to full screen with fs_rate 1, draw 3 and 4 GB frames, shoot, restore.
  Pokemon Blue: after the switch the branch is one frame more current than main (logo, name list), no wrong
  picture. Polished Crystal 3.2.3: all 20 checkpoints equal to main (within one frame).
- b2d5534: Moorhuhn 2 (bands of sprites, GB frames 2990-3014) draws its sprites with fsseq.py, with and
  without --force. No stuck or missing sprites seen in the scenes checked. Rugrats in Paris is not in my
  ROM set.
- ec30bec, Donkey Kong Country, moving scene (unpaused at 3010, running right and jumping, render check at
  3150-4150): a1bebc5 is pixel-identical to ec30bec at every checkpoint; against main the scroll phase
  differs by a frame while it scrolls (whole picture shifted, no broken tiles), equal while standing. The 10k
  key plan leaves DKC paused, so its 10k checkpoints only show the PAUSED screen.

### 3. Speed (57 games)

Mean load: normal 68.6 % (main) -> 68.4 % (a1bebc5); full screen Auto 105.3 % (main) / 96.0 % (ec30bec) -> 88.4 %;
full screen FSRATE 2 121.0 % / 108.5 % -> 97.0 %. No hangs. Polished Crystal 3.2.3: normal 49.3 -> 47.5 %, Auto 80.5 /
74.2 -> 61.8 %, FSRATE 2 101.1 / 90.1 -> 68.6 %.

Slower in full screen than main or ec30bec (more than 1 % more load). Nothing is slower than main:

- Atlantis - The Lost Empire EnEsIt E: FSRATE 2 vs ec30bec 122.5 -> 123.8
- Bibi und Tina - Fohlen Felix in Gefahr G: FSRATE 2 vs ec30bec 102.5 -> 104.0
- Croc 2 UE: FSRATE 2 vs ec30bec 55.6 -> 56.3
- Donkey Kong Country UE: FSRATE 2 vs ec30bec 118.8 -> 120.2; Auto vs ec30bec 86.3 -> 87.8
- Godzilla - The Series GB Compatible E: FSRATE 2 vs ec30bec 51.9 -> 52.5 (normal mode differs from main in 15/20 checkpoints: the game took another course, so its full screen numbers compare different scenes)
- Koenig der Loewen Der - Simbas grosses Abenteuer G: FSRATE 2 vs ec30bec 119.1 -> 120.8
- Prince Naseem Boxing E: FSRATE 2 vs ec30bec 108.9 -> 110.7; Auto vs ec30bec 93.2 -> 95.1
- Toonsylvania E: Auto vs ec30bec 83.3 -> 110.7 (normal mode differs from main in 4/20 checkpoints: the game took another course, so its full screen numbers compare different scenes)

Ten largest gaps between full screen (FSRATE 2) and normal mode, a1bebc5:

| Game | normal | full FSRATE 2 | gap | full Auto |
|---|---|---|---|---|
| Donkey Kong Country UE | 54.9 % | 120.2 % | 65.3 | 87.8 % |
| Beachn Ball E | 55.9 % | 112.6 % | 56.7 | 90.3 % |
| Pooh and Tiggers Hunny Safari E | 73.2 % | 125.6 % | 52.4 | 101.7 % |
| Hugo - Black Diamond Fever E M11 | 68.9 % | 120.3 % | 51.4 | 98.6 % |
| Prince Naseem Boxing E | 59.4 % | 110.7 % | 51.3 | 95.1 % |
| Dukes of Hazzard The - Racing for Home EnFrDe E | 74.6 % | 125.7 % | 51.1 | 97.4 % |
| Dougs Big Game G | 53.1 % | 101.1 % | 48.0 | 73.3 % |
| Bibi und Tina - Fohlen Felix in Gefahr G | 57.4 % | 104.0 % | 46.5 | 88.1 % |
| Pokemon Puzzle Challenge E | 73.9 % | 120.3 % | 46.4 | 101.0 % |
| Dinosaurus U | 52.0 % | 98.3 % | 46.3 | 87.1 % |

I haven't profiled these, so whether scrolling (line drawing) or changed tiles is the larger part for them is
open; `profile.py --redraw` on DKC or Beach'n Ball would show it.

## Test of ac52b1b before the merge into main (2026-11-29)

Builds: `make clean && make`, arm-none-eabi-gcc 13.2.1; all 8 variants build.

- Test ROMs: 0 status changes against main apart from gbmicrotest/dma_timing_a (NORESULT -> FAIL, layout);
  busy +0.00 %. Stack: 284 bytes spare (ezode 276). savetest 16 OK (normal and batteryless_carts),
  satorusave_test 4 OK, rtctest 3 OK, mbc30test 4 OK.
- 58 games (the 57 above and Donkey Kong Country), 10k-frame key plan: no hangs. Mean load normal 68.2 % ->
  67.9 %; full screen Auto 104.8 % (main) / 88.1 % (a1bebc5) -> 85.4 %; FSRATE 2 120.6 % / 96.4 % -> 90.8 %.
  No game is slower than main. Polished Crystal 3.2.3: Auto 80 -> 56 %, FSRATE 2 101 -> 58 %. Donkey Kong
  Country: Auto 100 (a1bebc5 88) -> 83 %, FSRATE 2 133 (120) -> 111 %.
- Slower than a1bebc5 by more than 3 points: Pokemon Blue (G) Auto 43.9 -> 54.1 %, Extreme Ghostbusters
  FSRATE 2 106.8 -> 118.7 %, Diva Starz FSRATE 2 129.9 -> 139.1 % (Auto 132.7 -> 115.6 %), Fort Boyard Auto
  34.0 -> 37.1 %, Bionic Commando (E) Auto 64.9 -> 68.0 %, Extreme Ghostbusters Auto 107.7 -> 111.1 %.
- Render check (normal play, switch to full screen at each checkpoint, fs_rate 1, 3 and 4 GB frames): in the
  36 games whose normal runs equal main's, the differences are animation phase only (ac52b1b shows a frame
  or two more current after the switch: Bibi und Tina's password text one letter further, Rayman one step
  further); no missing sprites or broken tiles seen.
- Largest gaps full screen (FSRATE 2) - normal: Donkey Kong Country 55.9, Beach'n Ball 55.4, Pooh's Hunny
  Safari 47.0, Aladdin 46.9, Dukes of Hazzard 45.2, Prince Naseem Boxing 43.9, Pokemon Puzzle Challenge 42.8,
  Hugo - Black Diamond Fever 42.1, Koenig der Loewen 41.4, Atlantis 39.6.
