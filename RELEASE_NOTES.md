# Satoru – Release Notes

**English** · [Deutsch](#deutsch) · [Español](#español) · [Français](#français) · [Italiano](#italiano)

---

## English

Satoru builds on Goomba, Goomba Color, Jagoomba Color and MiGoomba; what comes from them is listed in the README under *Where the features come from*. The notes below describe what changed in Satoru.

### Satoru v2.0a (2026-12-30)

This release fixes three bugs of v2.0. Everything else is as it was: the menu, the speed, saves and States.

> [!CAUTION]
> **Satoru-Multi-Patcher v2.0a belongs to Satoru v2.0a.** The translator accepts only the emulator files of this version, so create translated games again if you want to play them with v2.0a. Those you have already made keep working, only without these fixes.
>
> **Back up your GBA save (`.sav`) before the first start.** Saves and States from v2.0 keep working. Your flash cart finds them by the file name, so give the new file the name of the old one.
>
> **Translated games now end with `-tl`** (for *translated*), for example `Game-tl.gba`. So you can tell them from games without a translation, and both can lie side by side. Give their save the new name, too: `Game.sav` becomes `Game-tl.sav`. Otherwise it looks as if the save were gone.
>
> **EverDrive GBA Pro:** switch on Tilt for Satoru in the EverDrive only with `satoru_v2.0a_everdrive_pro_tilt_experimental.gba`. With any other build it would damage saves.
>
> **SuperChis and SuperCard (SuperFW): you replace an older Satoru file by one of the same name?** Open it in SuperFW without starting it, press R twice (*Patching options*) and run *PatchEngine*. Otherwise SuperFW puts the old patches into the new file, and the screen stays white. This also goes for a game that you built again. With a new file name SuperFW asks for patches by itself: answer **Yes**.

**Fixed**
- **Crashes in games that change their colours within the picture:** Sanrio Timenet - Kako Hen and Mirai Hen (Japan, Rev 1 too), Marvin Strikes Back! (USA), WCW Mayhem (USA, Europe) and Nakayoshi Cooking Series 1 (Japan) could crash, and on SuperChis and SuperCard also the first Tamagotchi (all versions) and, with their translations, Puzz Loop (Japan) and Heroic Sword. They run now.
- **Wrong picture after loading a State:** some games copy their graphics bit by bit while the picture is drawn. If you loaded a State at just that moment, parts of the picture were wrong afterwards, for example in A Bug's Life and NHL 2000. This is fixed for all games.
- **Hang when you switch on:** depending on the menu of the flash cart, Satoru could stop at the start as soon as there was a save on the cart. It now starts whatever the menu leaves in memory.

**Good to know**
- **Satoru as a plugin on the EZ-Flash Omega or Omega DE:** does a 4 MB game such as Shantae show a white screen there? Then use `satoru_v2.0a_ezo_plugin.gba` (Omega) or `satoru_v2.0a_ezode_plugin.gba` (Omega DE) as the plugin. Both are only for this, not for the Multi-Patcher. Copy the file to `/SYSTEM/PLUG` on the SD card, as `gbc.gba` for `.gbc` games and once more as `gb.gba` for `.gb` games; this needs the *SimpleLight* kernel. All steps: [guide](docs/EZ-Flash_Plugin.md). Please [tell us](https://github.com/Excalica/Satoru/issues) whether it works for you. Please start Pokémon Crystal (Japan) only as a `.gba`, not as a plugin: with the same save file, the plugin overwrites the save of the `.gba`.
- **Pokémon Red, Green and Blue (Japan) and Pokémon Green (USA):** with SuperChis and SuperCard, too, switch off only once the save message has **disappeared**. With the other Pokémon role-playing games, the save is already on the SD card there when the game says that it has saved. For this, the game has to run as a `.gba` with *DirectSave*.
- All other notes for v2.0 still apply: [Satoru v2.0](https://github.com/Excalica/Satoru/releases/tag/v2.0).

**Also in this release: SuperFW 0.24 Satoru Edition** (`superfw-0.24-satoru-edition-chis.fw`)

An unofficial version of the SuperFW firmware with Satoru v2.0a built in. Choose a `.gb` or `.gbc` file in SuperFW, and it starts in Satoru.
- **Only for the SuperChis (ChisCart).** Do not install it on any other cart, not on a SuperCard SD or Lite either.
- **Only briefly tested on hardware.** Please back up your SD card first, and report how it behaves, good or bad.
- Install it only when your console's battery is full, and do not switch off meanwhile.
- Your saves are in `GAME.satoru.sav` and get to the SD card the next time you switch on. If the power fails while the firmware writes them, they are not lost: the next start finishes writing them. An existing `GAME.sav` is taken over at the first start and stays as it is.
- **If the battery of the cart is empty, the firmware no longer overwrites your save on the SD card with the empty memory.** SuperFW then shows "Battery empty? Kept the SD save". Only what was not on the SD card yet is lost. This goes only for the built-in Satoru.
- **Games now start correctly from the list of recent games** (*Recent ROMs*). Until now, SuperFW loaded the entry above the chosen one for Game Boy games and those of the other emulators, and used the save file of the chosen game for it.
- Source code (GPL): [github.com/Excalica/superfw](https://github.com/Excalica/superfw/tree/satoru), branch `satoru`.

### Satoru v2.0 (2026-12-28)

This release corrects what the XMas Edition still got wrong. Loading a State no longer hangs a game, saves are safer, full screen tears far less, and almost every picture error on the last list of known bugs is gone. The menu has new tiles, and each design has three borders of its own.

▶ **Video:** [Satoru v2.0 on YouTube](https://youtu.be/r56jp-irHPw) (26 minutes)

> [!CAUTION]
> **Satoru-Multi-Patcher v2.0 belongs to Satoru v2.0.** From now on the two always have the same version number, and a correction gets a letter behind it: v2.0a, v2.0b. The translator accepts only the emulator files of this release, so create translated games again.
>
> **Back up your GBA save (`.sav`) before the first start** and keep your previous version.
>
> **EverDrive GBA Pro:** switch on Tilt for Satoru in the EverDrive only with `satoru_v2.0_everdrive_pro_tilt_experimental.gba`. With any other build it would damage saves. This build is experimental. Use it only in the Satoru Multi-Patcher, and only for the games with a tilt sensor: Kirby Tilt 'n' Tumble (USA), Koro Koro Kirby (Japan) and Command Master (Japan).
>
> **SuperChis and SuperCard (SuperFW): this build has only been tested briefly on real hardware (SuperChis Prime).** Please back up your SD card first, and [tell us](https://github.com/Excalica/Satoru/issues) what works well and what does not.
>
> **SuperChis and SuperCard (SuperFW): before you swap the SD card or change files on it on your PC, switch the console on once and wait for SuperFW's list of files.** Without *DirectSave*, your last save is not in its `.sav` until then.
>
> **SuperChis and SuperCard (SuperFW): you replace an older Satoru file by one of the same name?** Open it in SuperFW without starting it, press R twice (*Patching options*) and run *PatchEngine*. Otherwise SuperFW puts the old patches into the new file, and the screen stays white. This also goes for a game that you built again. With a new file name SuperFW asks for patches by itself: answer **Yes**.
>
> **You already played with Satoru, and there is no `.sav` of that name on the SD card yet?** Then your saves are only in the cart's battery memory, and SuperFW clears it at the first normal start. Bring them to the SD card first, with each of your Satoru files, before you start one of them as usual:
> 1. After *PatchEngine* (or **Yes**) set *Save mode* in *Patching options* to *SRAM*. Press L (*Loading options*) and set *Savegame load* to *Manual*. It may show *Clear*, and that deletes your saves. Set *Savegame save* to *On reboot*.
> 2. Press L again, choose *Load GBA game ROM*, and leave Satoru with *Exit*. SuperFW writes the `.sav`.
> 3. From the next start on (*Save mode: DirectSave*) every save goes to the SD card by itself.
>
> **Updating from v1.1 or older:** also read the notes of v1.11 below (new save key).

**New**
- **Satoru asks before a State replaces a save**: if the save on the cart is not the one in the State, it asks before loading it, also at the start with *Autoload state*. It also asks before it deletes or replaces a State. *Ask before loading* under *Options* switches the question off for loading by hand, in the menu and with R+Start. R+Select saves without a question. (Both keys are off until you switch them on in the last line of the *Save* and *Load* menus.)
- **Menu**: new tiles, with a plate of its own for each design, the Christmas design included, and three Satoru borders for each design (*Display*, *Satoru border*).
- **The greeting is gone** that came when you opened the menu for the first time. The Christmas design is still in the list; a new installation starts with the design "Satoru".
- **Game Boy Wars 3** needs 128 KB for its save, and Satoru has 32 KB for it. It warns you at every start.
- **A whole folder at once**: Satoru-Multi-Patcher makes a ROM of its own from every game in a folder and all folders below it, with its translation if there is one. Choose *Whole folder* under *Create ROM*. You can stop it and go on later, and a list tells you what became of each game. Unpack ZIP files first. Its window has the new look of Satoru's menu.
- **SuperChis and SuperCard (SuperFW):** saves go straight to the SD card (*DirectSave*) while you play on. If the console is switched off while one is being written, the old save or the new one is there, never half of each. *Exit* takes the SuperCard's own steps. ChisCart donated cartridges for testing Satoru. Thank you!
- **SuperChis and SuperCard (SuperFW):** with *Yes*, SuperFW also adapted single values inside 18 games, because they look like GBA code. In Shrek - Fairy Tale Freakdown one hit took nearly all the energy, in Zelda - Oracle of Ages and Oracle of Seasons some animations stood still. Satoru puts these values back when the game starts.
- **Save tools:** `tools/satorusave.py` and the Satoru Multi-Patcher now also take the 128 KB `.sav` files that SuperFW makes.

**Saving**
- **Loading a State no longer hangs a game.** Bubsy II, Legend of Prince Valiant, WWF Superstars 2, The Jungle Book, Spirou, Game & Watch Gallery 2, Mogu Mogu Gombo and Nokia 3310 are fixed. In a test with more than 200 games and 200 loads each in the middle of the game, none of them hung.
- Chou Gals! and Mobile Golf keep their saves. GB Harobots and Bouken! Dondoko-tou keep them from the first start on, without opening the menu.
- With a nearly full cart, a State is only made if it can also be loaded later. If not, Satoru says so.
- With a full cart, Satoru could hang while saving by itself, and in full screen the picture was gone after the question for space. Both are fixed.
- The saves of Pokémon hacks are on the cart before the hack says that the game is saved.
- Pokémon Puzzle Challenge and Pokémon de Panepon: a game you break off is on the cart after about a second, even with *Autosave* off.
- Pokémon Crystal (Japan) alone on a 64 KB cart has no States; the menu now says so.
- Wizardry Gaiden 3 clears its save memory on the cart, too, when it starts for the first time.
- *Exit* no longer leads to an empty screen in some games, and "Saving..." no longer stays on the screen.

**Cheats**
- 13 cheats wrote two values to one place, and only one of them worked. They are two entries now, (A) and (B): Pokémon Silver, Final Fantasy Legend II and III, Mega Man Xtreme. If you had one of them switched on, please choose it again. The same goes for "Max Score" in Austin Powers - Welcome to My Underground Lair! and "Infinite Slingshots" in Conker's Pocket Tales.

**Picture**
- **Full screen: far fewer torn frames, and a more even motion in games that used to tear.**
- **Full screen: sprites that blink in every second frame are shown in full,** the title of Choplifter II for example, the ticker of Mario Tennis, your opponent in Top Ranking Tennis or Link in the introduction of Zelda - Oracle of Seasons and Oracle of Ages. In SWIV, Return of the Ninja, Spider-Man 2 and Powerpuff Girls - Paint the Townsville Green, blinking figures no longer disappear for seconds.
- **Full screen: Super Game Boy colours follow the picture line by line,** also while it scrolls: Animaniacs, Dragon Ball Z, Real Bout Special, Battle Arena Toshinden and many others.
- Full screen: when a game fades its colours, the picture no longer stays half in the old and half in the new ones: Driver, Test Drive 2001, Pro Pool, Power Pro Kun Pocket 2.
- Game Boy games that change the colours of their sprites during the picture show the right ones in the normal screen: Taz-Mania, McDonaldland, RoboCop versus The Terminator, Roger Clemens' MVP Baseball. In Test Drive Le Mans, Super Battletank and Medarot 5, colours and sprites are right as well.
- **Missing sprites are back** in European Super League, Mia Hamm Soccer Shootout and more than 35 other games.
- **Satoru border**: the wrong colours in Game Boy Color games are gone (Tom and Jerry, Razor Freestyle Scooter, Dejiko no Mahjong Party and others). Games with a border of their own show the right colours too.
- Sprites are behind a window where they belong: Tetris DX, Pac-Man, Ms. Pac-Man, Sky Ace, Street Rider, World Ice Hockey, Croc, Warau Inu no Bouken, George Foreman's KO Boxing.
- Road Rash: the mirror has the right colours, and the "m" behind the distance is there. Also fixed: ECW Hardcore Revolution, The Lion King, Godzilla - The Series - Monster Wars, Pac-Panic, Moorhuhn 3, Madden '95, Super Chinese Land 1.2.3 Dash, The Wild Thornberrys - Rambler, Gold and Glory, Marie no Atelier GB, Darkman, Titus the Fox, The Grinch, Hoyle Card Games and Spider-Man - The Sinister Six in full screen, The Mummy (the hero was in pieces). Exodus, Joshua and the Bible games of Wisdom Tree show the whole notice under the logo.
- Super Black Bass Pocket and Nettou Garou 2 are white at the start, not cream.
- Game Boy Color games with a translation run without it when *GB mode* is set to *Gameboy Classic* or *Super Game Boy*. Rugrats - Time Travelers had hardly any background there.

**Speed and sound**
- **Translator**: 440 games have a translation, all of them made anew for v2.0. On average they run at 97 % of full speed in full screen (87 % without it) and at 99 % in the normal screen (92 %). SuperChis and SuperCard read a little more slowly: on average, translated games run 1 to 2 percentage points slower there than with the standard build, and 8 games instead of 4 are translated for full screen only. The list with every game is `Translator_Games.txt`. The speeds that Satoru-Multi-Patcher shows for a game were measured at other points in the game and can differ from this list and the homepage, for single games by a lot.
- The games that ran up to 12 % slower than in v1.20 with the frame rate fixed at 60 are back to full pace, for example The Wild Thornberrys - Rambler, Chicken Run and Pocket Bomberman.
- Rugrats - Time Travelers and its French version Les Razmoket show more frames in full screen than in v1.26.
- **Pokémon Prism:** walking hardly stutters any more, doors stay white for half as long, battles begin at full speed on the normal screen, and full screen tears far less often.
- Vegas Stakes no longer crashes shortly after a game is started. Star Wars no longer stops after Select, and FIFA 2000 no longer at the kick-off.
- Pokémon Yellow (Europe): pressing Start in the surfing scene leads to the title within a second.
- Recorded sounds always play at their full volume: Gauntlet II, Ren & Stimpy: Veediots!, Medarot 3 to 5, Yakouchuu, Cardcaptor Sakura, Gensan Quiz.

**Saving: when is your save on the cart?**

> [!IMPORTANT]
> **Satoru saves by itself, you do not need the menu for it.** Save in the game as usual. Where there is room, Satoru writes straight to the cart. Otherwise *Autosave* (*Options*, on by default) does it, in some games with a delay.
>
> **If you want to switch off right away, or if you are not sure, wait until the game has finished saving, then open the Satoru menu (L+R) once.** As soon as you see the tiles, the save is on the cart. If there is not enough room, Satoru asks you.

How soon a save is on the cart depends on the game and on the room:

| Game | 64 KB cart, less than 28 KB in use | 64 KB cart from 28 KB on, and every 32 KB cart, Autosave **on** | the same carts, Autosave **off** |
|---|---|---|---|
| Save of up to 8 KB (most games) | at once | at once | at once |
| Pokémon editions and Trading Card Game | at once | after 0.5 seconds at most | the same |
| 151 late games, at the top of `Save_Times.txt` | at once | mostly after about 5 seconds, **wait 30 seconds** | **only through the menu** |
| All others with a 32 KB save | at once | within a second | **only through the menu** |

- **`Save_Times.txt` lists every game of the tested collection:** with its measured time, as saved at once, or without a save of its own.
- **In use** means all saves and States together. About four States reach the 28 KB. Beyond that there is no room to write 32 KB straight to the cart. Deleting States makes room again.
- **Opened the menu too early?** If the game was still saving, let it finish, then open the menu once more.
- **Do not rely on the message in the game.** Survival Kids and Wario Land 3 say that the game is saved before it is on the cart.
- **EverDrive GBA Pro with the tilt sensor switched on** counts as a 32 KB cart.
- **States** are on the cart as soon as the menu has finished saving them.

**Exceptions**
- **Games that use their save memory all the time:** Arle no Bouken, Bakuten Shoot Beyblade, Data-Navi Pro Yakyuu, Hunter X Hunter - Hunter no Keifu, Power Pro GB (Rev 1), Robot Ponkottsu - Sun Version, Sangokushi 2, Yu-Gi-Oh! Monster Capsule GB and Zhong Zhuan Qi Bing. Here the save can arrive a few seconds later in spite of the menu. Close the menu, play on for ten seconds and open it once more before you switch off.
- Arle no Bouken: without the menu it can take more than a minute. Bakuten Shoot Beyblade and Sangokushi 2 need almost 30 seconds in the worst case.
- Pokémon Red, Green and Blue (Japan) with 32 KB carts, and Pokémon Green (USA) with 32 and 64 KB carts: switch off only once the save message has **disappeared**.
- Pokémon Puzzle Challenge and Pokémon de Panepon: a game you break off is on the cart after about a second, even with Autosave off.
- Pokémon Crystal (Japan) needs a 64 KB cart all to itself and has no States.
- Game Boy Wars 3: the save is lost after the enemy's first turn. The menu does not help either.
- Chou Gals!: a mail saved in the game erases parts of your profile.

**Does your cart need one more step?**
- EZ-Flash Omega DE: wait another ten seconds before you switch off.
- SuperChis and SuperCard (SuperFW): answer SuperFW's question *No patches were found for this ROM, do you want to generate them?* with **Yes**. Satoru then writes every save straight to the SD card (*DirectSave*) while you play on. Before you switch off, open the Satoru menu for a moment: as soon as you see the tiles, the save is on the SD card. Or wait one minute after saving.
  - The Pokémon role-playing games stand still for a moment when they save, usually less than a second. In return, the save is already on the SD card when the game says that it has saved.
  - Some games run a little slower for a few seconds after saving.
  - With **No**, the save reaches the SD card when you leave Satoru with *Exit*, or the next time you switch the console on with the same card.
  - With *DirectSave*, SuperFW's own menu (L+R+Start) does not open in Satoru. Use Satoru's own States.
  - If Satoru says *Not saved!*, do not switch off: choose *Exit* twice, then the `.sav` in SuperFW and *Write SRAM to sav*.
- Repro carts without a battery: Satoru asks whether to save when the menu opens and closes. Answer with A.

**Known bugs**
- *Saving*: with 151 games it takes some seconds until a save is on the cart, as in v1.26. What to do, the exceptions and the time of each game are above under "Saving: when is your save on the cart?" and in `Save_Times.txt`.
- *Full screen*: single games still tear in fast motion, more often with the frame rate fixed at 60 than with the automatic one. In NBA Hoopz, blinking sprites are missing for short moments. In Lucky Luke, the hero is in pieces for a moment after a hit, in Alien vs Predator the Predator when he changes his pose. Dracula Densetsu II and Puyo Wars show parts of the background (the mountains, the blue cards) in every second frame only: they are missing at the automatic frame rate, and there with the rate fixed at 60.
- *Normal screen*: Cross Country Racing and It's a World Rally: the road has stripes (right in full screen). V-Rally: at rare moments the car is torn for a frame or two.
- *Super Game Boy, normal screen*: colour fields can be up to seven pixels off while the picture scrolls (right in full screen). That is most visible in Animaniacs (a green line at the bottom of the level), Captain Tsubasa, Real Bout Special, Nintama Rantarou, Super Chinese Land 1.2.3 Dash, Super Chinese Land 3, Slam Dunk 2 and the logo of FIFA International Soccer.
- *Other colours*: Taz-Mania in full screen: the figure below the water line. Logical: colours that change during the picture.
- *Sound*: Kirby Tilt 'n' Tumble: the voice sounds choppy.
- *Hangs*: Space Invasion (Rocket Games, also in the two double cartridges) stops at "GET READY!" before stage 1, as in v1.20 and v1.26.

### Satoru v1.26 XMas Edition (2026-12-25)

The Christmas release: a translator that makes 445 games faster, built-in cheats, safer saving, and many picture and sound fixes. The first time you open the menu after switching on, it greets you with a tree, snow and Jingle Bells. The menu shows only "Xmas" as the version.

▶ **Video:** [Satoru v1.26 XMas Edition on YouTube](https://www.youtube.com/watch?v=dOjiHWQjnL0) (13 minutes)

> [!CAUTION]
> **Satoru-Multi-Patcher 1.61 works only with Satoru v1.26 XMas or newer.** Do not use it with older versions: for v1.20 and older keep Multi-Patcher 1.51. The translator accepts only the emulator files of this release.
>
> **Back up your GBA save (`.sav`) before the first start** and keep your previous version.
>
> **EverDrive GBA Pro:** switch on Tilt for Satoru in the EverDrive only with `satoru_v1.26XMas_everdrive_pro_tilt_experimental.gba`. With any other build it would damage saves.
>
> **Updating from v1.1 or older:** also read the notes of v1.11 below (new save key).

**New**
- **Translator**: Satoru-Multi-Patcher can turn the parts of a game that run most often into GBA instructions, from your own ROM. **445 games** are supported (442 on the SuperChis), 404 of them get at least 1 percentage point faster. Average speed: full screen 91 → 97 %, normal screen 94 → 99 %. Examples in full screen: Soccer Manager 73 → 99 %, Tony Hawk's Pro Skater 2 79 → 99 %, Return of the Ninja (Europe) 73 → 95 %, Aladdin (Europe) 82 → 97 %, Halloween Racer 75 → 93 %. All games are listed in `Translator_Games.txt`.
  - Choose a single game. If a translation exists, its box is ticked automatically when the game gets faster. It works only with the exact game version that was tested, and with the standard, EverDrive, EZ-Flash Omega, EZ-Flash Omega DE and SuperChis builds. Compilations run without it.
  - Translated games have no cheats. Saves and states work with and without a translation. If a translated game misbehaves, untick the box and create the file again.
- **Cheats**: GameShark and Game Genie codes for 1,430 game versions are built in, on a tile of their own on the second menu page. Up to 16 codes at once; the choice is kept for each game.
- **Christmas**: the greeting, and the Christmas design from the start. You can choose another design at any time.
- **Autosave** switch under *Options*. Pokémon games save at once even when it is off.
- **Unlicensed games**: the Multi-Patcher accepts 42 ROMs that it used to refuse, such as the Sachen and Rocket Games carts.

**Saving**
- "Saved" means saved: if a save no longer fits on the cart, Satoru asks for space and says clearly when the game is not saved.
- If the power fails while saving, either the old or the new save stays whole. Tested at more than 250,000 points without a lost save, on a development build with the same save code.
- About 50 games that only reached a 32 KB cart when the menu was opened are now saved by themselves.
- One cause of a freeze when loading a state in full screen is fixed (a rarer one is listed under Known bugs). States include the volume, and in Super Game Boy games the colours and the border.

**Picture, speed and sound**
- **Missing sprites are back**: Barça Total 2000, O'Leary Manager 2000 and Total Soccer 2000 show all their players again, Quarth its ship. Parts that were missing in Asterix & Obelix, WWF Attitude, The Wild Thornberrys - Rambler, Lunar Lander (Japan), Alleyway, Pac-Man, Ms. Pac-Man, Spot and other games are visible again.
- Pokémon Gold and Silver (Korea) show their Korean text. The title pictures of Puzzle Bobble Millennium, WWF Attitude and Aladdin (Game Boy Color) are correct.
- Yars' Revenge no longer waits a minute at its logo, Cardcaptor Sakura (Japan) no longer stops at its title screen, and Yakouchuu (Japan) no longer stops at the Athena logo.
- Colours, background and sprites of a frame appear together: in a comparison of 470 games in the normal screen the number of wrong frames halved, and 118 instead of 330 games still show any. Fades hardly skip any steps.
- Super Game Boy games that turn the picture black for a moment show white in full screen far less often: 33 instead of 78 games.
- Racing games gain the most speed without a translation, for example Chiki Chiki Machine Mou Race in full screen (64 → 73 %).
- Pocket GT and Pocket Racing play their music, 3D Pocket Pool plays its music cleanly, and games that never set their volume are no longer silent or far too quiet.
- The time and the tiles no longer flicker while you move through the menu.

**Known bugs** (also those found after this version was finished; "new" means not in v1.20)
- *States*: in rare cases a Game Boy game hangs after you load a State, for example Bubsy II, Legend of Prince Valiant (Europe), WWF Superstars 2, The Jungle Book (USA), Spirou (USA), Game & Watch Gallery 2 (Japan), Mogu Mogu Gombo (Japan) and Nokia 3310 (5 of 270 games in one test, the same as in v1.20). The State itself is not damaged, a fix is planned for the next version. Until then, also save inside the game where it offers that.
- *Saving*:
  - With 32 KB carts and Pokémon Red, Green and Blue (Japan), Pokémon Green (USA) and Polished Crystal: switch off only once the save message has disappeared.
  - Chou Gals!, Game Boy Wars 3 and Mobile Golf: saves made inside these games are not kept, and save states do not help. Opening the Satoru menu even undoes them. Fixed in v2.0, except for Game Boy Wars 3. GB Harobots and Bouken! Dondoko-tou (Japan): open it once after their first start, the auto-save misses it when they set up their save memory.
  - With *Autosave* off, games other than Pokémon are saved only when the Satoru menu is opened.
  - Pokémon Crystal (Japan) alone on an empty 64 KB cart has no states, and Satoru does not say so.
  - Before going back to v1.20 with a nearly full cart, free up space first. When updating from v1.1 or older, two sister games such as Pokémon Gold and Silver may have swapped saves: check both before starting a new game.
- *Satoru border*: with it switched on, some Game Boy Color games show wrong colours in the normal screen, and in a few a menu or display cannot be read, for example in Tom and Jerry, Razor Freestyle Scooter and Dejiko no Mahjong Party (the same as in v1.20). Switch the border off, which is the default, or use full screen.
- *Normal screen*:
  - Single wrong colours in games with a border of their own: Tetris DX, Madden NFL 2000, Chase H.Q. - Secret Police, Dear Daniel no Sweet Adventure, Hello Kitty no Sweet Adventure, J.League Big Wave Soccer.
  - Sprites in front of a window instead of behind it: Tetris DX, Pac-Man, Ms. Pac-Man, Sky Ace, Street Rider, World Ice Hockey (Japan), Croc (ModRetro), Warau Inu no Bouken. In George Foreman's KO Boxing your boxer stands behind the opponent.
  - Gold and Glory - The Road to El Dorado (Europe): the figure is in pieces for a single frame when it lands. Marie no Atelier GB: the upper edge of the text box jumps.
  - The Wild Thornberrys - Rambler: a tiny heart above the status bar (new).
- *Normal screen and full screen*:
  - Road Rash: the rear-view mirror has wrong colours in the Game Boy Color version; in the Game Boy version the "m" after the distance is missing. ECW Hardcore Revolution: the left face has dark spots.
  - European Super League: single sprites are missing. Mia Hamm Soccer Shootout: coloured stripes at the edge of the title picture.
  - Super Black Bass Pocket and Nettou Garou 2 (Japan) on the Super Game Boy: the screen is cream instead of white for about a second at the start (new).
  - Pokémon Yellow (Europe, Germany): pressing Start while Pikachu is surfing in the intro can take up to 15 seconds.
  - Boxxle, Double Dragon 3 and Ferrari - Grand Prix Challenge (Japan) run with a slightly different timing than on a Game Boy.
- *Full screen*:
  - The Lion King (Germany, France): coloured dashes above the status bar, less often than in v1.20. Godzilla - The Series - Monster Wars: a yellow line through a leg, more often than in v1.20.
  - With the frame rate fixed at 60, some games run up to 12 % slower than in v1.20 (new), for example The Wild Thornberrys - Rambler, Ren & Stimpy, Chicken Run, Pocket Bomberman, Jeff Gordon XS Racing, Army Men 2, Rocky and Bullwinkle (Game Boy) and Return of the Ninja. The default automatic frame rate is not affected.
  - Torn frames can show for an instant when a game changes tiles and colours at once. They are rarest with the automatic frame rate. Catz (Europe): when the page changes, rarely one frame in the old colours.
  - Pac-Panic (Japan): a short piece of one line at the top of the playfield can flicker (new). Moorhuhn 3: the lowest line is partly black. NASCAR Challenge: single lines of the status bar can be shifted.
  - Madden '95: a half drawn picture for about 0.3 seconds when the menu changes (new). Super Chinese Land 1.2.3 Dash (Japan): the old selection picture stays for up to a second instead of black (new).
  - Full screen draws at most 10 sprites per line, like a real Game Boy: in sports games, players standing side by side can flicker or miss parts. The normal screen shows them all.
- *Sound*: recorded sounds can be almost silent, depending on the moment the game is started, in Gauntlet II (new), Ren & Stimpy: Veediots!, Medarot 3 to 5, Yakouchuu, Cardcaptor Sakura (Japan) and Gensan Quiz. Starting the game again helps. Kirby Tilt 'n' Tumble: the voice sounds choppy.
- *Translated games*: when the scene changes, a wrong picture can flash for a single frame. Overall this is a little rarer than without the translation, but in a few games it is more frequent (new).

### Satoru v1.20 (2026-12-21)

A GB mode page that lets games run as a plain Game Boy (often clearly faster), new key combinations, menus in the colours of the chosen design, game clocks that take the GBA's time, and picture fixes found by comparing the whole collection with mGBA.

> [!CAUTION]
> **The keys have changed.** The menu opens with **L+R** (L+Select can be chosen in the *Keys* menu), the screen mode changes with **R+Right / R+Left** (was L+Left), and quick save / quick load (R+Select / R+Start) are **off** until switched on in the *Save* / *Load* menu. The speed key L+Start is gone: use *VSync* in the *Options* menu.
>
> **Updating from v1.1 or older:** back up your GBA save (.sav) first and read the notes of v1.11 below (new save key, Satoru-Multi-Patcher 1.4 or newer for saves).

**New**
- **GB mode** (a tile of its own on the menu's second page): *Mode: Gameboy Classic / Gameboy Color / Super Game Boy* and *Sign in as GBA: Yes / No*; a line below shows what a game gets ("GBC > SGB > GB"). As *Gameboy Classic* every game runs as a plain Game Boy: games that also run on the original Game Boy use their monochrome code and are often clearly faster. In a measurement of 655 such games 584 ran, half of them at least 3.7 % faster in the normal picture and 2.4 % in full screen, a quarter at least 15 % and 12 %. Color-only games show their notice or nothing; the mode applies from the game's next start.
- **Keys**: the menu with L+R or L+Select; the next and the previous screen mode with R+Right and R+Left; quick save and quick load as switches in the *Save* and *Load* menus. In the tilt games (Kirby Tilt 'n' Tumble, Command Master) and with autofire "with R" there are no screen mode keys.
- **Menus**: every page shows its lines like the game list, in the colours of the chosen design, with the S logo at the top right. The Satoru border is under *Display* and takes the design's colours. Swapping A and B is in *Keys* only.
- **Clock menu**: *Take the GBA clock* gives Pokémon Gold, Silver and Crystal (and hacks of them) and Mary-Kate & Ashley Pocket Planner the GBA's time; games with MBC3 and HuC-3 keep their day counter. It is locked for Harvest Moon GB, Tamagotchi 3 and E.T. - Digital Companion, which cannot cope with it.
- **Pokémon Crystal (Japan)**, the one MBC30 cart: the clock is kept in the save, and with 32 KB of save memory or in a compilation it runs with its save, boxes and player. Satoru-Multi-Patcher 1.51 takes over its saves.
- **Games that start now**: Xin Feng Shen Bang (unlicensed; "TEST SRAM ERROR"), Stone Age (unlicensed) with the ROM as it is, and Pocket Music and Chee-Chai Alien, which refuse to run on a GBA and are no longer told they do. Thunder Blast Man (unlicensed) starts Thunder Blast Man as a Game Boy (it started Rocman X, the colour game on the same cart); this follows mGBA, the cart itself was not at hand.
- Credits have a third page.
- **Experimental build for the EverDrive GBA Pro** (`satoru_v1.20_everdrive_pro_tilt_experimental.gba`): the EverDrive build, and the cart's tilt sensor tilts Kirby Tilt 'n' Tumble and Command Master when it is switched on for the ROM in the EverDrive's menu (Configure); the GBA save memory is 32 KB then. Not tested on hardware.

**Fixed**
- **Sprites that change their colours during the picture** (GBC): Halloween Racer, Le Mans 24 Hours, Test Drive Le Mans, Suzuki Alstare Extreme Racing, Wacky Races and Chiki Chiki Machine Mou Race show them right, in the normal picture and in full screen.
- **Sprite size switched during the picture**: Star Ocean - Blue Sphere showed only the upper half of each sprite of the planet on its title screen. Each sprite now gets the size of the line it starts on; Pocket Family, Heroes of Might and Magic I and II and X-Men - Mutant Academy are right as well, and so is the mouth of the dmg-acid2 and cgb-acid2 test pictures. Of the 443 games of the collection that switch the size, none is worse, 10 are better.
- The Smurfs 2: the sprites no longer tear. Rainbow Islands: the title screen is right. Sei Hai Densetsu: the line of text on the title screen shows. Tales of Phantasia - Narikiri Dungeon (Japan) no longer stops on its intro picture.
- Pokémon Prism: no distorted single frame when a character is spoken to.
- Full screen: NBA Jam 2001 shows the players in every frame; Frommer's Travel Guide has no dashed line and no shifted line of text.
- As *Gameboy Classic*: Gex - Enter the Gecko and Sylvania Family - Otogi no Kuni no Pendant run (they stayed white and black); Babe and Friends and twelve more games no longer have a light blue background instead of white.
- Save states: two errors while a large state was saved or loaded (Test Drive Le Mans' quick load).
- Robopon and Pocket Family GB2 (HuC-3) are saved with 32 KB of GBA save memory too.
- Qix Adventure (Japan) runs at full speed in its levels (was about 78 %).
- On a DS, *EWRAM: Fast* can no longer be switched on (it crashes there).
- The EverDrive GBA build of a development version stayed black on the cart; v1.20 starts (tested on hardware).

**Notes**
- Speed: the sprite colours per line cost Wacky Races and the Le Mans games about 4 to 6.5 % of GBA time; the sprite sizes cost about 1.5 % on Star Ocean's title screen and next to nothing elsewhere. The other changes stay within the measuring accuracy in the 26 games measured with every change. Full screen: a frame that is behind real time and starts far down now waits for the next frame, which removes torn frames (Pokémon Prism, fewer in F-1 World Grand Prix and Rockman X2) and costs speed in a few games that are behind real time (Toki Tori about 4 points, Moorhuhn 2 about 2, Logical about 1).
- As *Gameboy Classic* some games for both systems do not get past their start (49 of 655 in the measurement), among them Klax, Logical, NHL Blades of Steel, Hugo 2.5, Top Gear Pocket, Top Gear Rally, V-Rally and Spy vs. Spy: use *Gameboy Color* for them. Pitfall GB (Japan) stays white as on a real Game Boy.
- Satoru-Multi-Patcher 1.51: saves of Pokémon Crystal (Japan); a game's name can no longer contain an equals sign.

### Satoru v1.13 (2026-12-17)

A fix release: the hero of Lucky Luke and of Bugs Bunny & Lola Bunny no longer tears apart for a frame while running and jumping.

> [!CAUTION]
> **Updating from v1.1 or older:** back up your GBA save (.sav) first and read the notes of v1.11 below (new save key, Satoru-Multi-Patcher 1.4 or newer for saves).

**Fixed**
- Lucky Luke (GB and GBC): while running and jumping, the hero was torn apart for a single frame every now and then, with parts of two poses. Seen on a GBA SP with v1.12. The game writes the hero's new tiles late in the frame and copies the sprite positions for them a little later, at a line that changes with the scene. Satoru already held the tiles back for one such line; now it does so for all of them. In a run-and-jump test of 2400 frames the GB game went from 18 torn frames to 0 and the GBC game from 3 to 0. Confirmed on the hardware.
- Bugs Bunny & Lola Bunny: Operation Carrot Patch / Carrot Crazy (GBC): the same tear, upper and lower body from different poses, is gone. The game runs on the same engine and gets the same treatment.
- The Smurfs' Nightmare (GB and GBC) runs on that engine too and gets the same treatment as a precaution; no tear was seen in it before.

**Notes**
- These three games need about 0.4 % more GBA time in the normal picture; full screen is unchanged. Test ROMs, the picture of the game collection and the speed of all other games are unchanged against v1.12.
- README: the GBC LCD colour setting changes only the sprites in games that change their background colours within the picture (Lucky Luke on the GBC, hi-colour pictures). That is on purpose: converting the colours of every line would cost too much GBA time.

### Satoru v1.12 (2026-12-15)

A fix release: Super Mario Land starts again on every flash cart, and its status bar is clean in full screen.

> [!CAUTION]
> **Updating from v1.1 or older:** back up your GBA save (.sav) first and read the notes of v1.11 below (new save key, Satoru-Multi-Patcher 1.4 or newer for saves).

**Fixed**
- Single-game ROMs (one game, no game list) could crash to a black screen at start with v1.11. Reported on a SuperChis Prime (SuperFW) with Super Mario Land and Super Pika Land; v1.1 was not affected. Before the game was loaded, v1.11 already looked up its save and clock as if the cursor had left an entry of the game list. That now happens only in the game list. The reporter confirmed the fix on the hardware.
- Full screen: in Super Mario Land and its hacks the first text row of the status bar ("MARIO … WORLD TIME") came out garbled in 2 of every 8 frames while scrolling, since at least v1.02. The game sets the bar's horizontal scroll back only at the very start of line 1; the full screen now draws that line with it, as the normal picture already did. In a short test Wario Land II needed 1.5 % more GBA time in full screen.

**Notes**
- Test ROMs, the normal picture of the game collection and the speed in the normal picture are unchanged against v1.11.

### Satoru v1.11 (2026-12-15)

Separate saves for games that share their first 16 KB, game clocks that stay, and a delete menu that works. Some fixes only matter when several games share one save file (multi-ROM compilations and Pogoshell); they are marked *(multi-ROM)*.

> [!CAUTION]
> **Back up your GBA save (.sav) before the first start of v1.11.** Every game's save is now stored under a new key; an existing save is taken over the first time its game starts. If two games with the same first 16 KB shared one save in v1.1, it goes to the game whose title is stored in it and the other game starts without a save. After that, v1.1 or older no longer finds these saves, so don't go back. Use Satoru-Multi-Patcher 1.4 or newer for saves.

**Fixed**
- *(multi-ROM)* Games whose first 16 KB are identical now keep separate saves, for example Pokémon Gold/Silver, Red/Blue and Medarot Kabuto/Kuwagata. Before, a compilation with Pokémon Gold and Silver used one save for both games, so Silver loaded Gold's save. Saves from v1.1 are moved to the matching game automatically.
- Game clocks (RTC) are kept more reliably:
  - *(multi-ROM)* every game's save carries its own clock setting, so a compilation with several clock games (Pokémon Gold, Silver, Crystal, Prism …) keeps every clock;
  - Prism, Crystal Clear and Polished Crystal start like a fresh battery;
  - *(multi-ROM)* Pokémon Gold/Silver no longer lose their clock during the automatic SGB border start;
  - *(multi-ROM)* one game no longer takes or overwrites another game's clock or hand-picked palette, e.g. Pokémon Silver no longer takes Gold's clock.
- The delete menu that appears when the save memory is full now really deletes the selected entry. It shows the right number of bytes to free and never deletes the running game's own save.
- *(multi-ROM)* Moving the cursor through the game list no longer changes any save or game clock, with 32 KB and 64 KB save memory. Before, merely passing over Pokémon Prism or Crystal could change their save or reset their clock.
- Satoru-Multi-Patcher 1.4 reads and writes saves under the new key (1.3 doesn't find v1.11 saves); saves of older Satoru versions are still found.

**New**
- The save menus mark the running game's entries with "*". *(multi-ROM)* They also show the game names from the game list, so Pokémon Crystal US and Kristall DE can be told apart.
- The delete menu shows whether an entry is a save or a savestate, always in English ("Save"/"State").

### Satoru v1.1 (2026-12-14)

Faster in many games that wait in loops, names for the games of a compilation, a cleaner noise channel, and fixes found by testing the whole collection of 3,313 games again.

**Faster**
- **Delay loops** that only count a register down now take a whole line's passes at once, in bank 0 and in the other ROM banks. Short loops, where that would cost more than it saves, stay as they are.
- **More waits recognised**: a wait for a line with `ld a,(c) / cp r`, waits that count their passes in RAM, loops without an end that only stir or count up a byte of RAM while interrupts do the work, more loops that poll an HBlank DMA, loops of up to 32 bytes, and rotates and shifts of A in a wait.
- **Runs of background palette writes** (a line's colours written in one go, as hi-colour pictures do) are done at once, in the normal picture and in full screen.
- Examples (speed, 100 % = real time): Toki Tori in play 58.7 → 100 %, Mary-Kate & Ashley – Crush Course intro 47.5 → 79.4 % and in play 60.2 → 79.7 % (full screen 39 → 80 %), Pro Pool intro 70.2 → 94.0 %, Puzzle Bobble Millennium intro 72.9 → 89.0 % and in play 45.4 → 56.6 %.
- Over the whole collection, against v1.0: 1.6 % less GBA time on average in the normal picture and in full screen; games slower than real time 52 → 39 (normal picture) and 77 → 63 (full screen).

**New**
- **Names in the game list**: with Satoru-Multi-Patcher 1.3 each game of a compilation can get a name of up to 23 characters, which Satoru's selection menu shows instead of the header title (at most 16 capitals, often a code). Each line of the menu also starts with a small coloured chip.
- **Sachen multicarts** (4B-002, 4B-004, 8B-002, the 31-in-1 carts) start the cart's own menu instead of Satoru's selection.
- **Unlicensed carts**: Rocman X Gold + 4 in 1, 31 in 1 (Rocman X) and Final Robot start. The Multi-Patcher converts Zelda Shi Kong Zhi Zhang (GGB-81) and splits Shu Ma Bao Long Zhuan Ji 10 in 1 into its games.
- **Sound**: the GBA samples the Game Boy channels at 262 kHz instead of 32 kHz, so fast noise no longer folds back into a harsh crackle (coin sound of Kaeru no Tame ni Kane wa Naru).

**Fixed**
- Full screen:
  - NBA Jam 2001 (players and ball, when every frame is drawn) and Godzilla – The Series / Monster Wars (Godzilla's legs): sprites that the game writes during the lines were missing. Monster Wars needs about 4.6 % more GBA time for it in full screen.
  - Alone in the Dark – The New Nightmare: after a change of scene a few frames came in the colours of one line.
  - Palette runs done at once and line 0's palettes were left in a wrong state in every frame drawn.
- Moorhuhn 2: black sky and black gaps in the grass during the wipe after a round (window starting inside a line, GBC, LCDC bit 0 clear).
- STAT interrupt: no interrupt at the HBlank of a line where LY=LYC already holds the line high. Mary-Kate & Ashley – Crush Course showed strokes through its texts and wrong shades in every picture.
- Lucky Luke (normal screen): the hero was torn apart for one frame at many pose changes.
- Super Game Boy:
  - Games for several players: the next controller is taken at every rise of P15, as on the SGB. Gamera – Daikai Jukuchuu Kessen counted keys twice and ended up in its pause menu; SameSuite's command_mlt_req_1_incrementing passes now.
  - Colour areas, palettes and borders sent while the picture is scrolled are read from the cell at SCX/SCY (Dragon Ball Z – Gokuu Gekitouden: the faces in the text box were in the base palette).
- Game list: # & and " in a name were drawn as blocks.

**Satoru-Multi-Patcher 1.3**
- Five languages (English, Deutsch, Español, Français, Italiano), chosen with chips beside the designs; without a choice the system's language is used.
- The window is laid out for each language: every text gets the lines it needs, the window is 800 pixels wide instead of 640, the games list shows up to 9 lines instead of 3.
- A name for each game of a compilation (see above); on the command line `--name "Name"` behind a game. `-h`/`--help` prints the usage.

**Known issues**
- Seen in the collection test and open, all as in v1.0: Uchuu Senkan Yamato (scrambled tiles in the cockpit scene), Xin Feng Shen Bang (stops at "TEST SRAM ERROR"), Mary-Kate & Ashley Pocket Planner (a noise line in a hi-colour photo in full screen), Le Mans 24 Hours / Test Drive Le Mans (sprite and HUD colours).

**Notes**
- Test ROMs: 213 of 916 pass (v1.02: 212).
- Every change was compared with the build before it over the test ROMs and over a collection of games, in the normal picture and in full screen, with mGBA's Game Boy core as reference.

### Satoru v1.02 (2026-12-10)

A maintenance release: two fixes from hardware tests, two more kinds of unlicensed carts, and old code taken out.

**Fixed**
- Quick save (hold R, press Select) and quick load (hold R, press Start) in full screen: the picture stayed broken until the menu was opened (reported on GBA and Nintendo DSi with an EverDrive GBA Pro, Pokémon Crystal Clear). Both now leave the full screen first and start it again afterwards, as the menu does.
- Satoru border switched off in the menu while it was shown (for example after a restart with the border on): the menu text was cut off where the game's picture is (found on GBA with The Legend of Zelda: Link's Awakening). Switching it off now blanks the border; it is gone completely from the next restart.

**New**
- Li Cheng mapper: Tezhong Budui 2 – Jidi (Unl) runs (MBC5 that ignores writes to $2101–$2FFF). The Multi-Patcher keeps such a ROM whole instead of cutting it to the 64 KB its header says.
- Multi-Patcher: Sintax values for Kou Dai Yao Guai – Bai Jin Ban, Spider-Man 3 (Movie Version, E) and Jing Ling Wang III. Zhen San Guo Wu Shuang 2 and Shu Ma Bao Long – Shui Jing Ban II were in the table already: patched, all five show the same pictures as mGBA.

**Removed**
- The multiboot code (menu tiles Link and MBoot): it was switched off in every build since the start and could no longer be built.

**Notes**
- Test ROMs: 212/916, unchanged.
- Each change compared with the build before over all games of the collection: speed and pictures unchanged except Tezhong Budui 2, which runs now.

### Satoru v1.01 (2026-12-09)

A maintenance release with fixes found by testing the game collection and the test ROMs.

**Fixed**
- Full screen:
  - NBA Jam 2001 showed no players (sprites the game writes while the picture is drawn); in the game it now also runs a little faster (62.7/63.1 → 64.3/65.1 % of full speed);
  - the window of Game Boy games took the sprite colours instead of the background colours: Top Rank Tennis' court and crowd came out blue and white, Magnetic Soccer's POW/CATCH panel blue;
  - The Legend of Zelda: Link's Awakening: Link came apart for two frames when he turned while walking (raising the shield, drawing the sword); the game loads its sprites at the very end of the VBlank, after Link's new tiles.
- Timer: DIV and TIMA ran 0.65 % fast (SameSuite div_write_trigger now passes; rtc3test measures a second as 992.5 ms instead of 985.3 ms).
- HBlank DMA: a stopped transfer now reads as stopped in FF55.
- Super Game Boy: the screen blanking that shows colour 0 showed black (Harvest Moon GB flashed black between screens).
- Pac-In-Time (E) no longer hangs at the first Start press.
- Loading a state now clears the whole list of pending VRAM transfers (the last entries kept those of the running game).

**Notes**
- Test ROMs: 212/916 (v1.0: 211/916).
- Timer, HBlank DMA and full screen fixes each compared with the build before over all 3,270 games of the collection: speed unchanged within the measuring noise; pictures differ only in timing (the timer fix moves transitions and random values), no display fault.
- Tools (tools/gbtest): `gbtrace` in the harness writes a GB instruction trace of Satoru with frame and line; `poke` in gbref writes a byte of GB memory.

### Satoru v1.0 (2026-12-08)

The first stable release: full screen draws only what changed, a faster CPU core, and fixes found by testing the whole game collection.

**Faster**
- **Full screen** draws again only the lines that changed: when a game writes tiles or maps while the picture is drawn, only the lines that show them; sprites only on the lines of the sprites that moved; a status bar under the window no longer for the scroll behind it; a map sent again by DMA only if a cell changed. Examples (GBA time per Game Boy frame): Harvest Moon 2 −29 %, Cardcaptor Sakura – Tomoeda Shougakkou Daiundoukai −9 %, Kirby Tilt 'n' Tumble −18 % (96.9 → 100 % of full speed), Pokémon Polished Crystal while lines are drawn as they start −40 %. Over 2,945 games in full screen: −4.4 % on average.
- **CPU core**: `LD A,(nnnn)` and `LD (nnnn),A` reach WRAM directly, `JR` no longer checks every jump for leaving the 64 KB address space, a `JR cc` not taken, `RET`/`RETI` and `DEC` take fewer instructions, HBlank STAT and the scanline interrupt check do less work per line.

**Fixed**
- Full screen:
  - line 0 showed an older picture (Robopon, Bear in the Big Blue House, Hamster Paradise 4, SD Gundam Gaiden, Xenon 2, Donkey Kong Country and others);
  - stale lines in Akumajou Special, Razor Freestyle Scooter, Prince of Persia (E) and the status bar of Pokémon Pinball;
  - Hugo – Black Diamond Fever's missing sprites;
  - a stray pixel in line 54 after a battery save (Pokémon Polished Crystal, Fuurai no Shiren GB2);
  - Frogger 2 in wrong colours or white;
  - Beetlejuice staying in the pale colours of a fade.
- Donkey Kong 2001: the place name on the world map was drawn twice over itself (sprite size switched during the picture).
- Shengui Diguo Zhi Emo Cheng (Unl) stayed white after its intro.
- `IF` keeps only its five interrupt bits (blargg's halt_bug).
- GB code that runs past $FFFF goes on at $0000.
- The grey hash marks at the top left on SuperChis Prime and EZ-Flash Omega DE with the DSSMM plugin (Pokémon Trading Card Game), reported by Merkin.

**Known issues**
- In a few games full screen costs more GBA time per frame than in v0.99-rc1 while still running at full speed: Galaga & Galaxian, Choplifter III, Tiger Woods PGA Tour 2000. Antz Racing loses about 1 % of speed.
- Sachen 4 in 1 / 8 in 1 collections in full screen: the clock digits in the status bar can show 1–2 frames late.
- EverDrive GBA Pro: no tilt sensor for Satoru yet (see the README).

**Notes**
- Full screen compared with the build before these changes over 2,945 + 323 games of the collection, as it runs and with the lines drawn as they start forced on: no run failed; speed 99.05 → 99.20 % on average.

### Satoru v0.99-rc1 (2026-12-05)

The last release candidate before 1.0: compatibility and speed, plus a few menu additions.

**New**
- **Clock tile** in the main menu, shown for games with a clock (MBC3 such as Pokémon Gold/Silver/Crystal, HuC-3, TAMA5): shows the game's clock, lets you change it field by field, take the GBA cart's clock, step it by an hour, a day or a week, or reset it, and saves it. Nothing reaches the game before *Save*. A switch *Use the GBA clock* stops the game's clock from following the GBA cart's clock.
- **Display -> Design**: ten colour sets for the menu (Satoru, Berry, Indigo, Glacier, Arctic, Lime, Sunset, Onyx, Gold, Classic). Up/Down show a design at once, A keeps it, B goes back. Kept in the save.
- **Other Settings -> Satoru border**: a border with the Satoru logo around the picture of games without a Super Game Boy border of their own (normal screen; off by default).
- **Game selection** (more than one game on the cart) in the style of the in-game menu, with the Satoru logo.
- **Loading screen** while *Auto SGB border* collects a Game Boy Color game's border: no sound or flicker of the SGB run any more, and it is over sooner.
- **Satoru-Multi-Patcher 1.1**:
  - turns 32 more Sintax carts (pirate carts with an encrypted mapper, such as Donkey Kong 5, Digimon Yellow Jade, Pokémon Sapphire, Super Robot War X, Zhen San Guo Wu Shuang 2) into plain ROMs that Satoru runs;
  - keeps an MBC5 ROM that is larger than its header says whole and gives it the right size (Bokujou Monogatari GB2 (Unl));
  - makes a larger ROM under a "ROM only, 32KB" header an MBC1 game (Captain Knick-Knack (Sachen)).

**Faster**
- Waiting loops of many games end the line instead of running instruction by instruction: LY, STAT and HRAM polling in more forms, delay loops (`dec bc / ld a,b / or c / jr nz`, R-Type DX), the 16-bit multiply loop (Microsoft Puzzle Collection, Puzzled, Logical), joypad polling. Examples (GBA time per Game Boy frame): Ice Age −56 %, Catz/Dogz −42 %, Missile Command (E) (CGB) −42 %, Konami GB Collection Vol.3 −57 to −64 %.
- Game-specific waits: Qix Adventure (E) 73 → 100 % of full speed, The Flintstones – Burgertime in Bedrock 76 → 100 %, Elmo in Grouchland (E) 88 → 100 %, Grand Theft Auto (E) menus 80 → 94 %, Knockout Kings, Bomberman Max, Doki x Doki (also Dondoko-tou, Sylvanian Families 3), Konami Winter Games, Golden Goal; Cruis'n Exotica and David Beckham Soccer divide at once.
- Full screen: hi-colour palette screens take the fast paths (The Fish Files and New Addams Family 49 → 100 %, Alone in the Dark 48–59 → 75–98 %, Tomb Raider's intro 42 → 89 %), and a long frame no longer costs the following ones (RoboCop 84 → 100 %, The Lion King 84 → 98–100 %).
- *Auto SGB border*: 34 GBC games that never send a border start in GBC mode at once, 24 that send it late get more time.

**Fixed**
- Digimon 2 and Digimon 4 (Unl) start (their mapper's 8 KB ROM banks); Chong Wu Xiao Jing Ling (Unl) starts.
- ModRetro's Asteroids and Centipede start: CGB/AGB mode begins with the registers the GBC's boot ROM leaves.
- Densha de Go! 2: ROMs over 4 MB (MBC5 banks 256 and up).
- HBlank DMA copies with the ROM bank and VRAM bank of its start: Soreike! Anpanman, Logical, Dragon Tales, Alfred's Adventure, The Little Mermaid II.
- The Jungle Book's hi-colour film sequences (scrambled colours in two frames).
- Status bars made of sprites loaded in VBlank before a second OAM DMA (Chiki Chiki Machine Mou Race, Le Mans 24 Hours).
- 4x4 World Trophy and Test Drive Off-Road 3: black screen at the race start, missing opponent trucks (sprites written during the lines).
- Shin Nihon Pro Wrestling hung at its logo (serial transfer timing).
- Madden '95 in full screen: the SGB screen freeze now holds the picture.

**Notes**
- Test ROMs: 210/916, as in v0.91-rc1 (no test changed its result).
- Game test: 2,110 games, 20,000 frames each in normal mode and in full screen, compared with the previous test build: the same speed (±0.01 % on average), no picture changed in normal mode, 8 pictures in full screen differ only in timing.

### Satoru v0.91-rc1 (2026-12-03)

**New**
- **Satoru-Multi-Patcher 1.0**: the ROM builder under a new name and with a version number of its own (program for Windows, Linux, macOS; the files are called `satoru-multi-patcher_1.0_...`), now with tabs:
  - *Patch ROM*: applies IPS, EBP, BPS, UPS, xdelta, BDF, APS (GBA and N64), RUP, PPF and Paper Mario Star Rod patches, optionally a second one on top (e.g. the translation of a hack); corrects the Game Boy header checksums afterwards.
  - *Saves*: moves a game's save between Satoru and plain saves (emulators, EverDrive GB, cartridge readers, Goomba), like `tools/satorusave.py`.
  - A size limit per patch format, changeable in an *Advanced mode* with a warning.

**Changed**
- **Game code `SATR` in every build** (before: `GMBC`, Goomba Color's code, and `RTCX` in the EverDrive build). The separate EverDrive test build with `SATR` is gone. Where an emulator or a flash cart is told the save type by game code (mGBA: `[override.GMBC]`), the entry now needs `SATR`. `make GAMECODE=XXXX` still builds with a code of your own.

**Removed**
- The browser page of the ROM builder (`satoru-rom-builder.html`): Satoru-Multi-Patcher does all it did and more.

**Fixed**
- The *Pea Soup* palette fell back to greyscale at the next start of the game (issue #1).
- Illegal opcodes (D3, DB, DD, E3, E4, EB, EC, ED, F4, FC, FD) now hang the CPU, as on hardware.
- Game Boy Color games start with white colour palettes, as after the Game Boy Color's boot ROM.

**Notes**
- Test ROMs: 210/916 (v0.9-rc1: 206): intr_timing (Mooneye and wilbertpol), ei_delay_halt (SameSuite) and ei-halt (AGE) now pass as well.

### v0.9-rc1 (2026-11-29)

The first release candidate on the way to 1.0: from here on the focus is on stability, not on new features. Please report anything that worked in v0.32.0 and doesn't any more.

**New**
- **ROM builder**: makes the playable ROM (Satoru + your games) without a command line. As a page for the browser (`tools/rombuilder/satoru-rom-builder.html`, works offline) and as a program for Windows (with a window), Linux and macOS (see the downloads).

**Faster**
- Austin Powers - Oh Behave!: 83.8 -> 87.8 % speed (full screen 79.0 -> 82.4 %). It reads the LCD status from five places in turn; Satoru now remembers six instead of four.
- Thunderbirds: 80.7 -> 84.0 % (full screen 63.1 -> 65.2 %). Its colour palette writes during the drawing of a line are now handled from fast memory.
- Sabrina - The Animated Series: Zapped!: 96.4 -> 97.8 % (full screen 92.1 -> 93.3 %).

**Fixed**
- Sachen 4B-008: Captain Knick-Knack restarted itself right after its title. When EI is followed by RET, the RET now runs before a pending interrupt, as on hardware.

**Notes**
- Test ROMs: 206/916, as before. Saves of older versions are taken over as they are.
- Version numbers: after v0.32.0 the numbering counts towards 1.0; v0.9-rc1 is newer than v0.32.0.
- The Windows program is not signed yet: Windows shows "unknown publisher" on the first start.

**Downloads**

| File | For |
|---|---|
| `satoru_v0.9-rc1.gba` | all flash carts |
| `satoru_v0.9-rc1_everdrive.gba` | EverDrive GBA (game code RTCX) |
| `satoru_v0.9-rc1_everdrive_SATR.gba` | EverDrive GBA with game code SATR – test build |
| `satoru_v0.9-rc1_ezo.gba` | EZ-Flash Omega |
| `satoru_v0.9-rc1_ezode.gba` | EZ-Flash Omega Definitive Edition |
| `satoru_v0.9-rc1_superchis.gba` | SuperChis / SuperCard (SuperFW) – test build |
| `satoru_v0.9-rc1_rumble.gba` | carts with rumble on GPIO pin 3 |
| `satoru_v0.9-rc1_batteryless_carts.gba` | repro carts with SRAM but no save battery |
| `satoru-rom-builder_v0.9-rc1_windows.zip` | ROM builder for Windows |
| `satoru-rom-builder_v0.9-rc1_linux_x64.tar.gz` | ROM builder for Linux (x64) |
| `satoru-rom-builder_v0.9-rc1_linux_arm64.tar.gz` | ROM builder for Linux (ARM64) |
| `satoru-rom-builder_v0.9-rc1_macos_intel.tar.gz` | ROM builder for macOS (Intel) – not tried yet |
| `satoru-rom-builder_v0.9-rc1_macos_arm.tar.gz` | ROM builder for macOS (Apple Silicon) – not tried yet |

**Known issues**
- In games that scroll a lot, full screen is still slower than normal mode: Normal is the faster choice there.
- European Super League runs at 77 % speed (full screen 69 %).
- Not yet tested on real hardware: multiboot (MBoot) with the new menu, and the batteryless build's flash writes. Feedback welcome (see the README).

### v0.32.0 (2026-11-29)

**New**
- Sachen multicarts: the 4-in-1 carts 4B-001 to 4B-009 and the 8-in-1 are now found and start. Their scrambled header, the bank switching and the boot logo they check are handled.

**Fixed**
- After switching from a full screen mode back to Normal (L+Left), the picture showed wrong tiles (Shantae, Donkey Kong Country, Moorhuhn 2, Alice in Wonderland).
- Autosleep: the saved setting now takes effect at power-on. Before, it always slept after 5 minutes, even with 30min or OFF chosen.
- Autosleep is now OFF unless you switch it on. On some consoles with an IPS screen or LED mod the buttons can't wake the GBA from sleep: there, leave Autosleep OFF and don't use Sleep.

**Notes**
- Test ROMs: 206/916, as before. Saves of older versions are taken over as they are; an autosleep time saved before now really applies.

**Downloads**

| File | For |
|---|---|
| `satoru_v0.32.0.gba` | all flash carts |
| `satoru_v0.32.0_everdrive.gba` | EverDrive GBA (game code RTCX) |
| `satoru_v0.32.0_everdrive_SATR.gba` | EverDrive GBA with game code SATR – test build |
| `satoru_v0.32.0_ezo.gba` | EZ-Flash Omega |
| `satoru_v0.32.0_ezode.gba` | EZ-Flash Omega Definitive Edition |
| `satoru_v0.32.0_superchis.gba` | SuperChis / SuperCard (SuperFW) – test build |
| `satoru_v0.32.0_rumble.gba` | carts with rumble on GPIO pin 3 |
| `satoru_v0.32.0_batteryless_carts.gba` | repro carts with SRAM but no save battery |

**Known issues**
- Sachen 4B-008: Captain Knick-Knack restarts itself; the other three games run.
- In games that scroll a lot, full screen is still slower than normal mode: Normal is the faster choice there.
- Not yet tested on real hardware: the brightness of the menu tiles over the darkened game, the batteryless build's flash writes, the multiboot builds with the new menu.

### v0.31.0 (2026-11-29)

**New main menu**
- The main menu is now two pages of tiles, each a picture with its name: Left/Right go from tile to tile and on to the other page, Up/Down change the row, A opens a tile, B closes the menu. Behind the tiles are the menus you know.
- New menu **Buttons** (autofire A and B, swap A/B); the tiles Palette and Language act at once.
- In all menus Left/Right now step a value back and forward (before: jump 10 entries). In the palette list B goes back to the palette you had, A takes the new one.
- The palette editor sits around the game picture, so the game stays visible while you edit.
- Menu font: i and j have their dot; palette names fit the line. The full screen note when Display opens is gone.

**Faster**
- Full screen: lines without sprites are skipped when only the sprites change, changed tiles in the maps are found faster, the finished picture is copied from fast memory and the per-line registers are no longer written twice. 41 games, every 2nd frame drawn: GBA load -3.7 % in the median, Donkey Kong Country -18 %, Pokémon Pinball -13 %, Super Mario Land -7 %, Zelda Oracle of Ages -7 %, Hugo -6 %, the Pokémon games -4 to -5 %.
- Normal mode: a frame whose line registers are the same as in the frame before is not written again (median -1.4 %, Link's Awakening DX -5 %).
- Wait loops that Satoru now recognises and skips: Tomb Raider (all four versions; 71 -> 89 % speed), Les Visiteurs (86 -> 99 %, full screen 74 -> 97 %), Penta Dragon and Aretha II (full screen).
- Game-specific: Heroes of Might and Magic (79 -> 94 %), Popeye (J) (77 -> 100 %), Dragon Warrior III (GBA load -15 %).
- MBC1: writing the same bank number again no longer rebuilds the memory map; Yu-Gi-Oh! Duel Monsters (J) 87 -> 99 %.
- HDMA status reads run from fast memory: Donkey Kong Country -8 %, A Bug's Life -6 %, Atlantis -5 %, Hugo -4 % GBA load.

**Fixed**
- Full screen: Mario Tennis' scrolling banner was drawn shifted and twice.
- Full 4:3 and Full 10:9 stayed black in a few cases where Full showed the picture.

**Notes**
- Test ROMs: 206/916, as before. Saves of older versions are taken over as they are.
- 47 games ran 10,000 frames each against v0.30.1 (normal and full screen): none slower, none stuck.
- Games that depend on how fast the GBA works (European Super League and others) can take another course with the same buttons. That is not an error.

**Downloads**

| File | For |
|---|---|
| `satoru_v0.31.0.gba` | all flash carts |
| `satoru_v0.31.0_everdrive.gba` | EverDrive GBA (game code RTCX) |
| `satoru_v0.31.0_everdrive_SATR.gba` | EverDrive GBA with game code SATR – test build |
| `satoru_v0.31.0_ezo.gba` | EZ-Flash Omega |
| `satoru_v0.31.0_ezode.gba` | EZ-Flash Omega Definitive Edition |
| `satoru_v0.31.0_superchis.gba` | SuperChis / SuperCard (SuperFW) – test build |
| `satoru_v0.31.0_rumble.gba` | carts with rumble on GPIO pin 3 |
| `satoru_v0.31.0_batteryless_carts.gba` | repro carts with SRAM but no save battery |

**Known issues**
- After switching from a full screen mode back to Normal (L+Left or Display -> Screen), the picture can show wrong tiles (Shantae, Donkey Kong Country, Moorhuhn 2).
- In games that scroll a lot, full screen is still slower than normal mode: Normal is the faster choice there.
- Not yet tested on real hardware: the brightness of the menu tiles over the darkened game, the batteryless build's flash writes, the multiboot builds with the new menu.

### v0.30.1 (2026-11-29)

**Full screen much faster**
- Full screen now draws again only what changed: lines whose registers, tiles, maps and sprites are as before are kept; tiles and maps that a game writes again unchanged, or changes it makes to the palettes alone, no longer redraw the picture; a line is drawn as it starts only where the game writes tiles meanwhile.
- 58 games, 10,000 frames each (Auto): 94.9 % speed on average (v0.30.0: 89.7 %), 41 of them in real time (v0.30.0: 28). GBA load, Auto: Beach'n Ball 185 -> 88 %, The Smurfs 208 -> 124 %, Link's Awakening DX 81 -> 36 %, Pokémon Gold 85 -> 64 %, Polished Crystal 80 -> 56 %, Donkey Kong Country 100 -> 83 %.
- Normal mode: VRAM writes that change nothing no longer mark tiles as changed (Pokémon a little faster).

**ROMs with a copier header**
- A Game Boy ROM with the 512-byte header of a copier in front of it now starts as without it (Battle Arena Toshinden, FIFA Soccer '97, Home Alone 2, Mini 4 Boy in some sets), also when the menu of an EverDrive or EZ-Flash loads it; before, Satoru showed "No ROMs found".

**Notes**
- Test ROMs: 206/916, as before. Saves of older versions are taken over as they are.
- A few games depend on how fast the GBA works (European Super League, Batman of the Future and others): with the faster code they can take another course with the same buttons than in v0.30.0. That is not an error.
- The credits list Lesserkuma's Goomba Color fork as the source of the batteryless saving.

**Downloads**

| File | For |
|---|---|
| `satoru_v0.30.1.gba` | all flash carts |
| `satoru_v0.30.1_everdrive.gba` | EverDrive GBA (game code RTCX) |
| `satoru_v0.30.1_everdrive_SATR.gba` | EverDrive GBA with game code SATR – test build |
| `satoru_v0.30.1_ezo.gba` | EZ-Flash Omega |
| `satoru_v0.30.1_ezode.gba` | EZ-Flash Omega Definitive Edition |
| `satoru_v0.30.1_superchis.gba` | SuperChis / SuperCard (SuperFW) – test build |
| `satoru_v0.30.1_rumble.gba` | carts with rumble on GPIO pin 3 |
| `satoru_v0.30.1_batteryless_carts.gba` | repro carts with SRAM but no save battery |

**Known issues**
- Full screen is still slower than normal mode in games that scroll a lot (Donkey Kong Country, Beach'n Ball, Pooh's Hunny Safari, Dukes of Hazzard): Normal is the faster choice there.
- Batteryless build: writing to a real flash chip has not been tested on hardware yet.

### v0.30.0 (2026-11-28)

**New: three more cartridge types**
- **MBC7** – Kirby Tilt 'n' Tumble and Command Master, with tilt sensor and EEPROM save. The D-pad tilts the Game Boy (gradually, like the sensor), B flicks it (Kirby jumps), and with R held the game gets the D-pad (Kirby's look-around). In Command Master it is the other way round: the D-pad goes to the game, R + D-pad tilts.
- **MBC6** – Net de Get - Minigame @ 100 starts; menus and minigames run, its cart RAM is saved. The flash for minigames downloaded with the Mobile Adapter reads as empty.
- **TAMA5** – Tamagotchi 3 with its clock: the pet is kept in the save, and the clock catches up from the GBA cart's clock if it has one.

**New: build for repro carts without a battery**
- `satoru_v0.30.0_batteryless_carts.gba` keeps the GBA SRAM in the cart's flash ROM as well and copies it back at power-on. It writes when the menu opens or closes (it asks first: A yes, B no), after a quick save and on Sleep, Restart and Exit, each time only if something changed. Select+Up+B at power-on starts without the save.
- Flash detection and writing come from Lesserkuma's Goomba Color fork. The other builds don't contain this code and are unchanged.

**New: screen mode Full 10:9**
- **Display -> Screen -> Full 10:9**: the Game Boy's own shape, 177x160 in the middle, scaled the same both ways.

**Buttons**
- **Select+L** opens the menu (hold L first, then the game doesn't see Select). L+R no longer opens it.
- **L+Left** switches to the next screen mode at once (Normal, Full, Full 4:3, Full 10:9).
- The full screen note now comes once when Display opens, and "Press A" sits lower.

**Faster**
- Satoru recognises more wait loops (polling an HRAM byte, LY, STAT or the joypad) and ends the line at once instead of running them. Normal mode, 10,000 frames each: Babe and Friends 81 -> 100 %, Casper 88 -> 99 %, Rugrats 88 -> 98 %, Die Maus 74 -> 95 %, Doug 88 -> 95 %, F1 Championship Season 2000 85 -> 95 %, Evel Knievel 82 -> 92 %, Toy Story Racer 80 -> 90 %, 3D Pocket Pool 69 -> 82 %.

**Fixes**
- Quick load in Game Boy (non-Color) games switched on double speed and mapped a wrong RAM bank at $D000: Tamagotchi 3 restarted after every quick load, Pokémon Red's sprites came back with wrong colours.
- Spanish full screen note: a comma instead of a semicolon (the font has none).

**Notes**
- Test ROMs: 206/916, as before. Saves of older versions are taken over as they are.

**Downloads**

| File | For |
|---|---|
| `satoru_v0.30.0.gba` | all flash carts |
| `satoru_v0.30.0_everdrive.gba` | EverDrive GBA (game code RTCX) |
| `satoru_v0.30.0_everdrive_SATR.gba` | EverDrive GBA with game code SATR – test build |
| `satoru_v0.30.0_ezo.gba` | EZ-Flash Omega |
| `satoru_v0.30.0_ezode.gba` | EZ-Flash Omega Definitive Edition |
| `satoru_v0.30.0_superchis.gba` | SuperChis / SuperCard (SuperFW) – test build |
| `satoru_v0.30.0_rumble.gba` | carts with rumble on GPIO pin 3 |
| `satoru_v0.30.0_batteryless_carts.gba` | repro carts with SRAM but no save battery – **new** |

**Known issues**
- Batteryless build: writing to a real flash chip has not been tested on hardware yet – please report how it works on your cart.
- MBC7: tilt strength and speed were tuned in an emulator only; the EverDrive GBA Pro's tilt sensor isn't used yet. Where Command Master uses tilt hasn't been checked.

### v0.20.2 (2026-11-28)

Also covers v0.20.1, which came out as a bug fix without notes.

**New: own palettes**
- **Display -> Palette -> Custom 1-3**: three palettes of your own at the end of the palette list. A opens an editor with the colours of the background, sprites 1 and sprites 2 (four each): pick a colour with the pad, A edits it (Left/Right: red, green, blue; Up/Down: 0-31, held repeats). As elsewhere in Display, the background is black and the game fades in for 2 seconds after each change.
- A new palette starts as a copy of the palette shown before; every change is kept in the save.

**Palettes per game** (since v0.20.1)
- A palette chosen by hand is now kept for that game (for the last 8 games), also after Restart and after switching off. Before, every restart brought back the automatic palette, and at power-on the last palette chosen showed in whichever game started. Choosing the automatic palette again removes it.

**Menu** (since v0.20.1)
- German: the entry that leaves Satoru is now called "Beenden" (was "Zurueck", which sounded like "back to the game").

**Notes**
- The settings in the save grow by 112 bytes for this; saves of older versions are taken over automatically.
- Test ROMs: 206/916, as in v0.20.

**Downloads**

| File | For |
|---|---|
| `satoru_v0.20.2.gba` | all flash carts |
| `satoru_v0.20.2_everdrive.gba` | EverDrive GBA (game code RTCX) |
| `satoru_v0.20.2_everdrive_SATR.gba` | EverDrive GBA with game code SATR – test build |
| `satoru_v0.20.2_ezo.gba` | EZ-Flash Omega |
| `satoru_v0.20.2_ezode.gba` | EZ-Flash Omega Definitive Edition |
| `satoru_v0.20.2_superchis.gba` | SuperChis / SuperCard (SuperFW) – test build |
| `satoru_v0.20.2_rumble.gba` | carts with rumble on GPIO pin 3 |

**Known issues**
- Own palettes and palettes per game apply to Game Boy games without their own colours; GBC games and SGB games that send their own colours keep them.
- Hi-colour games (The Fish Files, Deadly Skies, The New Addams Family) run at about 57-60 %.
- Full screen is drawn in software; many games run below full speed with it (81 % on average).
- Rayman 2 runs at about 92 %, LEGO Racers' races at about 85 %.
- In one of 83 test scenarios Polished Crystal showed its error screen (stack) after about 31,000 frames; the cause is still open.
- The menu font has no accents or umlauts, so the translations are written without them.
- For the safest saving, use a cart with 64 KB of SRAM. Please back up important saves.

### v0.20 (2026-11-28)

**Highlights**
- Many games that ran slowly now run at or near full speed: Satoru recognises more of the loops in which games wait for a screen line, a screen mode or an HDMA, and skips the waiting.
- New screen setting **Full 4:3**; **Stretched** is gone.
- Seven games that crashed, froze or showed wrong pictures now work (see Fixed).
- 224 games ran 10,000 frames each in normal mode and in full screen next to mGBA's Game Boy core: none hangs. Average speed 94 % in normal mode, 81 % in full screen.

**Display**
- **Display -> Screen -> Full 4:3**: the full screen picture in 4:3 (213x160), centred with black bars at the sides. Same speed as Full.
- **Stretched** (160x160) was removed; Full and Full 4:3 replace it. A saved Stretched setting starts as Normal.
- Several OAM DMAs in one frame show their sprites in bands, each on the lines it was loaded for.
- The full screen note now has a fully black background and stays at least 2 seconds before A closes it.

**Faster** (normal mode, the same game scenes before and after)
- Bibi Blocksberg 82 -> 100 %, Dracula 83 -> 100 %, Pooh and Tigger's Hunny Safari 77 -> 100 %, Disney's Tarzan 74 -> 100 %, Flipper & Lopaka 81 -> 98 %, Benjamin Blümchen 84 -> 97 %, Gold and Glory 83 -> 97 %, Gremlins 85 -> 97 %, Montezuma's Return 72 -> 97 %.
- Donkey Kong Country 82 -> 96 %, Rugrats: Typisch Angelica 74 -> 96 %, Supreme Snowboarding 68 -> 95 %, Antz World Sportz 71 -> 91 %, Tom and Jerry in Mouse Attacks 65 -> 87 %.
- Casper 43 -> 84 %, Babe and Friends 43 -> 76 %, Pokémon Prism 55 -> 69 %, Ottifanten 54 -> 63 %.
- Hi-colour games: The New Addams Family 42 -> 61 %, The Fish Files 38 -> 56 %, Alone in the Dark: The New Nightmare 51 -> 60 %.
- In full screen, for example: Bibi Blocksberg 68 -> 90 %, Dracula 73 -> 92 %, Donkey Kong Country 64 -> 80 %, Rugrats 60 -> 79 %, Tarzan 60 -> 78 %, Pokémon Silver 81 -> 88 %.
- Slightly slower: LEGO Racers in full screen 85 -> 81 %, A Bug's Life in full screen 87 -> 86 %, Alfred's Adventure 77 -> 76 %.

**Fixed**
- Fort Boyard crashed right at the start.
- Montezuma's Return froze shortly into the first level.
- A Bug's Life stayed white from its first level on.
- Extreme Ghostbusters had wrong colours from level 2 on (green sky, blue bricks).
- Rugrats: Typisch Angelica could stay black for minutes.
- Mortal Kombat 4: the fights showed a white playing field.
- Moorhuhn 2: time, score and shells were missing; short button presses were sometimes not seen.
- Full screen: Shantae's sprites and status screen, Dragon Warrior III's hero, Moorhuhn 2's birds and Mortal Kombat 4's fighters are shown; Pokémon Trading Card Game no longer hangs at start-up; Zelda DX no longer flashes its old picture; while a game has its LCD off the screen is white (Pokémon Pinball while loading).

**Tested**
- 224 Game Boy and Game Boy Color games, 10,000 frames each, normal mode and full screen: none hangs. Slowest are the hi-colour games The Fish Files (57 %), Deadly Skies (57 %) and The New Addams Family (60 %).
- Pokémon Polished Crystal: 83 scenarios of up to 60,000 frames (about 21 hours of play per mode), 98 % on average in normal mode and 89 % in full screen. The saves it wrote load in mGBA.
- Test ROMs: 206/916, as in v0.15a.

**Downloads**

| File | For |
|---|---|
| `satoru_v0.20.gba` | all flash carts |
| `satoru_v0.20_everdrive.gba` | EverDrive GBA (game code RTCX) |
| `satoru_v0.20_everdrive_SATR.gba` | EverDrive GBA with game code SATR – test build |
| `satoru_v0.20_ezo.gba` | EZ-Flash Omega |
| `satoru_v0.20_ezode.gba` | EZ-Flash Omega Definitive Edition |
| `satoru_v0.20_superchis.gba` | SuperChis / SuperCard (SuperFW) – test build |
| `satoru_v0.20_rumble.gba` | carts with rumble on GPIO pin 3 |

**Known issues**
- Hi-colour games such as The Fish Files, Deadly Skies and The New Addams Family run at about 57-60 % in normal mode.
- Full screen is drawn in software: many games run below full speed with it (81 % on average). Per-line sprite effects are not shown in full screen.
- Demanding double-speed GBC games can run slightly below full speed (Rayman 2: about 92 %).
- LEGO Racers' races run at about 85 % speed.
- Polished Crystal: in one of the 83 test scenarios the game showed its own error screen (stack) after about 31,000 frames, while mGBA went on. The cause is not known yet.
- The menu font has no accents or umlauts, so the translations are written without them.
- For the safest saving, use a cart with 64 KB of SRAM. With 32 KB, wait a few seconds after saving in a game before switching off.
- Please back up important saves.

### v0.15a (2026-11-27)

**New: full screen**
- **Display Settings -> Screen -> Full**: the Game Boy picture over the whole GBA screen (240x160). It is drawn in software, double buffered (no tearing). A note when switching it on says that only some games run smoothly with it.
- Speed in full screen (measured in intros and title screens): Tetris, LEGO Racers, Gex, Croc 100%; Rayman 2 about 99%; Mickey's Racing Adventure about 94%; Pokémon Crystal about 87%; Croc 2 about 81%; Pokémon Blue about 80%; Pokémon Gold about 77%; Polished Crystal in the overworld about 70%.
- **Full screen fps: Auto / 60 / 30 / 20 / 15**: how often full screen draws a frame. Auto: every 2nd frame while the game keeps up, every 4th while it is behind. Fewer frames leave more time to the game.
- **Full screen line pal.: ON / OFF** (On by default): colours that change from line to line, as in normal mode. LEGO Racers' logos, Mickey's Racing Adventure's intro and Croc 2's cut scenes now look as on hardware. Off: at most two palette sets a frame.

**Menu**
- New last entry **Credits**: the people and projects Satoru builds on. "by Excalica" moved up beside the logo.

**Fixed**
- `tools/satorusave.py`: importing a save with a clock (Pokémon Gold/Silver/Crystal and hacks) into a GBA save without settings set the game mode to "GB". GBC-only games such as Polished Crystal then crashed to their error screen. New settings now get Satoru's defaults.

**Downloads**

| File | For |
|---|---|
| `satoru_v0.15a.gba` | all flash carts |
| `satoru_v0.15a_everdrive.gba` | EverDrive GBA (game code RTCX) |
| `satoru_v0.15a_everdrive_SATR.gba` | EverDrive GBA with game code SATR – test build |
| `satoru_v0.15a_ezo.gba` | EZ-Flash Omega |
| `satoru_v0.15a_ezode.gba` | EZ-Flash Omega Definitive Edition |
| `satoru_v0.15a_superchis.gba` | SuperChis / SuperCard (SuperFW) – test build |
| `satoru_v0.15a_rumble.gba` | carts with rumble on GPIO pin 3 |

**Known issues**
- Demanding double-speed GBC games can run slightly below full speed (Rayman 2: about 94%).
- Full screen is drawn in software: many games run below full speed with it (see above). Per-line sprite effects are not shown in full screen.
- LEGO Racers' races run at about 85% speed.
- The menu font has no accents or umlauts, so the translations are written without them.
- For the safest saving, use a cart with 64 KB of SRAM. With 32 KB, wait a few seconds after saving in a game before switching off.
- This is an alpha version. Please back up important saves.

### v0.14a (2026-11-27)

**New: automatic colours for Game Boy games**
- Game Boy games now start in colour, chosen by game like on a real Super Game Boy:
  1. the Super Game Boy's own palette for the game (26 titles, e.g. Tetris 3-A, Super Mario Land 1-F, Link's Awakening 1-E, Metroid II 4-G), recognised by the title in the game, so every version and region is covered;
  2. otherwise the palette Nintendo Power recommended for the game (21 titles, e.g. Contra: The Alien Wars, NBA Jam, Mortal Kombat II, Space Invaders);
  3. otherwise the Game Boy Color's palette for the game (Nintendo games only, as on a Game Boy Color);
  4. otherwise the Super Game Boy's standard palette 1-A, as on a real Super Game Boy. No game starts in greyscale any more.
- Games with their own Super Game Boy colours (e.g. Pokémon Red/Blue) still send them themselves. Any palette can still be chosen by hand.

**Menu**
- Menu text has a black background, so it stays readable over the game.
- Display settings: the menu is black; after a change (palette, gamma, colours) the game fades in for 2 seconds to show the result.
- The palette list is split into pages: Left/Right turns the page.

**Fixed**
- With a Super Game Boy border (e.g. Pokémon Blue), parts of the border showed through the black menu.

**Downloads**

| File | For |
|---|---|
| `satoru_v0.14a.gba` | all flash carts |
| `satoru_v0.14a_everdrive.gba` | EverDrive GBA (game code RTCX) |
| `satoru_v0.14a_everdrive_SATR.gba` | EverDrive GBA with game code SATR – test build |
| `satoru_v0.14a_ezo.gba` | EZ-Flash Omega |
| `satoru_v0.14a_ezode.gba` | EZ-Flash Omega Definitive Edition |
| `satoru_v0.14a_superchis.gba` | SuperChis / SuperCard (SuperFW) – test build |
| `satoru_v0.14a_rumble.gba` | carts with rumble on GPIO pin 3 |

**Known issues**
- Demanding double-speed GBC games can run slightly below full speed (Rayman 2: about 94%).
- LEGO Racers' races run at about 85% speed.
- The menu font has no accents or umlauts, so the translations are written without them.
- For the safest saving, use a cart with 64 KB of SRAM. With 32 KB, wait a few seconds after saving in a game before switching off.
- This is an alpha version. Please back up important saves.

### v0.13a (2026-11-27)

**Fixed**
- **LEGO Racers** hung on the logo screen at start-up.
- **LEGO Racers:** in races the sky, clouds, road and status bar had wrong colours. Palette writes while the screen is being drawn are now ignored, as on hardware.

**Faster**
- **LEGO Racers:** races from about 70% to about 85% speed.
- **Mickey's Racing Adventure:** the overworld from 60% to full speed.

**Tested**
- **Gex – Enter the Gecko** runs at full speed. Note: the logos at the start only advance with the **B button**. A and Start do nothing there; the game does the same on hardware.
- **Mickey's Racing Adventure:** intro, menus, cutscenes, overworld and saving work. Races have not been tested yet.
- Test ROMs: 206 of 916 pass, as before.

**Downloads**

| File | For |
|---|---|
| `satoru_v0.13a.gba` | all flash carts |
| `satoru_v0.13a_everdrive.gba` | EverDrive GBA (game code RTCX) |
| `satoru_v0.13a_everdrive_SATR.gba` | EverDrive GBA with game code SATR – test build |
| `satoru_v0.13a_ezo.gba` | EZ-Flash Omega |
| `satoru_v0.13a_ezode.gba` | EZ-Flash Omega Definitive Edition |
| `satoru_v0.13a_superchis.gba` | SuperChis / SuperCard (SuperFW) – test build |
| `satoru_v0.13a_rumble.gba` | carts with rumble on GPIO pin 3 |

**Known issues**
- Demanding double-speed GBC games can run slightly below full speed (Rayman 2: about 94%).
- LEGO Racers' races run at about 85% speed.
- The menu font has no accents or umlauts, so the translations are written without them.
- For the safest saving, use a cart with 64 KB of SRAM. With 32 KB, wait a few seconds after saving in a game before switching off.
- This is an alpha version. Please back up important saves.

### v0.12a (2026-11-27)

**Fixed**
- **Pokémon Crystal** (German *Kristall*, Japanese *Crystal* and other versions) hung on a black screen after the copyright screen. This came with v0.11-alpha's Rayman 2 fix: the VBlank interrupt no longer reached the game.
- **Croc** hung on a black screen after *Start Game* (same cause).
- **Croc 2:** the water's edge at the bottom of the screen was missing or too low.
- **Pokémon Polished Crystal:** on the Pokémon summary pages a window covered the Exp., Ability and Item texts.
- **32 KB GBA SRAM** (mGBA's default, some flash carts): games with 32 KB of cart RAM that switch it on and off very often, such as Polished Crystal's *New Game*, froze on a black screen, because the auto-save packed the whole save each time. It now packs once the game has kept cart RAM off for half a second.

**Changed**
- The HBlank interrupt now comes at the line's HBlank instead of at the start of the next line, as on hardware. This fixes the screen effects above, and Rayman 2's status bar still works. Test ROMs: 206 of 916 pass (205 before); speed is slightly better (−0.14% CPU time).

**Other**
- Satoru is now licensed under the GPL (version 2 or later), see `LICENSE`.
- The README is available in English, German, Spanish, French and Italian.

**Downloads**

| File | For |
|---|---|
| `satoru_v0.12a.gba` | all flash carts |
| `satoru_v0.12a_everdrive.gba` | EverDrive GBA (game code RTCX) |
| `satoru_v0.12a_everdrive_SATR.gba` | EverDrive GBA with game code SATR – test build |
| `satoru_v0.12a_ezo.gba` | EZ-Flash Omega |
| `satoru_v0.12a_ezode.gba` | EZ-Flash Omega Definitive Edition |
| `satoru_v0.12a_superchis.gba` | SuperChis / SuperCard (SuperFW) – test build |
| `satoru_v0.12a_rumble.gba` | carts with rumble on GPIO pin 3 |

**Known issues**
- Demanding double-speed GBC games can run slightly below full speed (Rayman 2: about 94%).
- The menu font has no accents or umlauts, so the translations are written without them.
- For the safest saving, use a cart with 64 KB of SRAM. With 32 KB, wait a few seconds after saving in a game before switching off.
- This is an alpha version. Please back up important saves.

### v0.11-alpha (2026-11-26)

**Fixed**
- **Rayman 2 – The Great Escape:** the status bar was missing at the start of a level, and after losing a life the whole screen was garbled. The game splits the screen with an HBlank interrupt at the last visible line; Satoru delivered that interrupt a frame late, after the VBlank interrupt. It now comes first, as on hardware. Rayman 2 now matches the reference emulator (mGBA) at every checkpoint we tested.

**New**
- **SuperChis / SuperCard build** (`satoru_v0.11-alpha_superchis.gba`) for carts running SuperFW. **Test build:** for now it is the same as the standard build (clock detected, game code GMBC). It has not been tested on the cart yet, so feedback is very welcome. In SuperFW, use *Save to SD* in the in-game menu or *Direct-Save* so that your save reaches the SD card.

**Other**
- The menu shows the new version number (v0.11-alpha).

No changes in the test ROMs (916); speed is unchanged (+0.07%, within noise).

**Downloads**

| File | For |
|---|---|
| `satoru_v0.11-alpha.gba` | all flash carts |
| `satoru_v0.11-alpha_everdrive.gba` | EverDrive GBA (game code RTCX) |
| `satoru_v0.11-alpha_everdrive_SATR.gba` | EverDrive GBA with game code SATR – test build |
| `satoru_v0.11-alpha_ezo.gba` | EZ-Flash Omega |
| `satoru_v0.11-alpha_ezode.gba` | EZ-Flash Omega Definitive Edition |
| `satoru_v0.11-alpha_superchis.gba` | SuperChis / SuperCard (SuperFW) – test build |
| `satoru_v0.11-alpha_rumble.gba` | carts with rumble on GPIO pin 3 |

**Known issues**
- Demanding double-speed GBC games can run slightly below full speed (Rayman 2: about 94%).
- The menu font has no accents or umlauts, so the translations are written without them.
- For the safest saving, use a cart with 64 KB of SRAM. With 32 KB, wait a few seconds after saving in Pokémon before switching off.
- This is an alpha version. Please back up important saves.

### v0.1-alpha

First alpha, on the code of MiGoomba and Jagoomba Color (see *Where the features come from* in the README). From MiGoomba: saving straight into SRAM without the menu and the rumble routine. From Jagoomba Color and MiGoomba: the EZ-Flash builds. Also included: auto-save, the full MBC3 clock, the Japanese Pokémon Crystal save mode, SGB colour areas, GBC LCD colours, stretched mode and the EverDrive build. New in Satoru: the new menu with 5 languages.

---

## Deutsch

Satoru baut auf Goomba, Goomba Color, Jagoomba Color und MiGoomba auf; was von dort stammt, steht in der README unter *Woher die Funktionen stammen*. Die Notizen unten beschreiben, was sich in Satoru geändert hat.

### Satoru v2.0a (30.12.2026)

Diese Version behebt drei Fehler von v2.0. Alles andere bleibt, wie es war: das Menü, das Tempo, Spielstände und States.

> [!CAUTION]
> **Satoru-Multi-Patcher v2.0a gehört zu Satoru v2.0a.** Der Translator nimmt nur die Emulatordateien dieser Version an. Erzeuge übersetzte Spiele also neu, wenn du sie mit v2.0a spielen willst. Schon erzeugte laufen weiter, nur ohne diese Korrekturen.
>
> **Sichere deinen GBA-Spielstand (`.sav`) vor dem ersten Start.** Spielstände und States von v2.0 funktionieren weiter. Dein Flashmodul findet sie über den Dateinamen, gib der neuen Datei also den Namen der alten.
>
> **Übersetzte Spiele enden jetzt auf `-tl`** (für *translated*, übersetzt), zum Beispiel `Spiel-tl.gba`. So unterscheidest du sie von Spielen ohne Übersetzung, und beide können nebeneinander liegen. Gib auch dem Spielstand den neuen Namen: Aus `Spiel.sav` wird `Spiel-tl.sav`. Sonst sieht es so aus, als wäre der Stand weg.
>
> **EverDrive GBA Pro:** Schalte Tilt für Satoru im EverDrive nur mit `satoru_v2.0a_everdrive_pro_tilt_experimental.gba` ein. Mit jeder anderen Datei würde es Spielstände beschädigen.
>
> **SuperChis und SuperCard (SuperFW): Du ersetzt eine ältere Satoru-Datei durch eine mit demselben Namen?** Öffne sie in SuperFW, ohne sie zu starten, drücke zweimal R (*Patch-Optionen*) und führe *PatchEngine* aus. Sonst setzt SuperFW die alten Patches in die neue Datei ein, und der Bildschirm bleibt weiß. Das gilt auch für ein Spiel, das du neu gebaut hast. Bei einem neuen Dateinamen fragt SuperFW von selbst nach Patches: Antworte mit **Ja**.

**Behoben**
- **Abstürze in Spielen, die ihre Farben mitten im Bild wechseln:** Sanrio Timenet - Kako Hen und Mirai Hen (Japan, auch Rev 1), Marvin Strikes Back! (USA), WCW Mayhem (USA, Europa) und Nakayoshi Cooking Series 1 (Japan) konnten abstürzen, auf SuperChis und SuperCard auch das erste Tamagotchi (alle Fassungen) und, mit Übersetzung, Puzz Loop (Japan) und Heroic Sword. Jetzt laufen sie.
- **Falsches Bild nach dem Laden eines States:** Manche Spiele kopieren ihre Grafik Stück für Stück, während das Bild gezeichnet wird. Hast du genau dann einen State geladen, waren danach Teile des Bildes falsch, zum Beispiel in A Bug's Life und NHL 2000. Das ist für alle Spiele behoben.
- **Hänger beim Einschalten:** Je nach Menü des Flashmoduls konnte Satoru beim Start stehen bleiben, sobald ein Spielstand auf dem Modul lag. Jetzt startet es, egal was das Menü im Speicher hinterlässt.

**Gut zu wissen**
- **Satoru als Plugin auf der EZ-Flash Omega oder Omega DE:** Zeigt dort ein Spiel mit 4 MB wie Shantae einen weißen Bildschirm? Dann nimm `satoru_v2.0a_ezo_plugin.gba` (Omega) oder `satoru_v2.0a_ezode_plugin.gba` (Omega DE) als Plugin. Beide sind nur dafür da, nicht für den Multi-Patcher. Kopiere die Datei auf der SD-Karte nach `/SYSTEM/PLUG`, als `gbc.gba` für `.gbc`-Spiele und noch einmal als `gb.gba` für `.gb`-Spiele. Das geht nur mit dem Kernel *SimpleLight*. Alle Schritte: [Anleitung](docs/EZ-Flash_Plugin.de.md). Bitte [melde uns](https://github.com/Excalica/Satoru/issues), ob es bei dir damit klappt. Starte Pokémon Kristall (Japan) bitte nur als `.gba`, nicht als Plugin: Mit derselben Speicherdatei überschreibt das Plugin den Spielstand der `.gba`.
- **Pokémon Rot, Grün und Blau (Japan) und Pokémon Grün (USA):** Schalte auch auf SuperChis und SuperCard erst aus, wenn die Speichermeldung **verschwunden** ist. Bei den anderen Pokémon-Rollenspielen liegt der Stand dort schon auf der SD-Karte, wenn das Spiel ihn als gespeichert meldet. Dafür muss das Spiel als `.gba` mit *Speicher direkt* laufen.
- Alle anderen Hinweise zu v2.0 gelten weiter: [Satoru v2.0](https://github.com/Excalica/Satoru/releases/tag/v2.0).

**Auch in diesem Release: SuperFW 0.24 Satoru Edition** (`superfw-0.24-satoru-edition-chis.fw`)

Eine inoffizielle Fassung der Firmware SuperFW mit eingebautem Satoru v2.0a. Wähle in SuperFW eine `.gb`- oder `.gbc`-Datei, sie startet dann in Satoru.
- **Nur für die SuperChis (ChisCart).** Installiere sie auf keinem anderen Modul, auch nicht auf einer SuperCard SD oder Lite.
- **Nur kurz auf Hardware getestet.** Bitte sichere vorher deine SD-Karte und melde positives wie negatives Verhalten.
- Installiere sie nur, wenn der Akku der Konsole voll ist, und schalte währenddessen nicht aus.
- Deine Spielstände liegen in `SPIEL.satoru.sav` und kommen beim nächsten Einschalten auf die SD-Karte. Fällt der Strom aus, während die Firmware sie schreibt, gehen sie nicht verloren: Der nächste Start schreibt sie fertig. Eine vorhandene `SPIEL.sav` wird beim ersten Start übernommen und bleibt, wie sie ist.
- **Ist die Batterie des Moduls leer, überschreibt die Firmware deinen Stand auf der SD-Karte nicht mehr mit dem leeren Speicher.** SuperFW zeigt dann „Battery empty? Kept the SD save“. Verloren geht nur, was noch nicht auf der SD-Karte war. Das gilt nur für das eingebaute Satoru.
- **Spiele starten aus der Liste der zuletzt gespielten** (*Kürzliche ROMs*) **jetzt richtig.** Bisher lud SuperFW bei Game-Boy-Spielen und denen für die anderen Emulatoren den Eintrag darüber und benutzte dabei die Spielstand-Datei des gewählten Spiels.
- Quelltext (GPL): [github.com/Excalica/superfw](https://github.com/Excalica/superfw/tree/satoru), Branch `satoru`.

### Satoru v2.0 (28.12.2026)

Diese Version behebt, was in der XMas Edition noch falsch war. Beim Laden eines States hängt kein Spiel mehr, Speichern ist sicherer, das Vollbild reißt deutlich seltener, und fast alle Bildfehler aus der letzten Liste der bekannten Fehler sind weg. Das Menü hat neue Kacheln, und jedes Design hat drei eigene Rahmen.

▶ **Video:** [Satoru v2.0 auf YouTube](https://youtu.be/r56jp-irHPw) (26 Minuten, englisch)

> [!CAUTION]
> **Satoru-Multi-Patcher v2.0 gehört zu Satoru v2.0.** Ab jetzt haben beide immer dieselbe Versionsnummer, Korrekturen bekommen einen Buchstaben dahinter: v2.0a, v2.0b. Der Translator nimmt nur die Emulatordateien dieser Version an, erzeuge übersetzte Spiele also neu.
>
> **Sichere deinen GBA-Spielstand (`.sav`) vor dem ersten Start** und behalte deine bisherige Version.
>
> **EverDrive GBA Pro:** Schalte Tilt für Satoru im EverDrive nur mit `satoru_v2.0_everdrive_pro_tilt_experimental.gba` ein. Mit jeder anderen Datei würde es Spielstände beschädigen. Dieser Build ist experimentell. Verwende ihn nur im Satoru Multi-Patcher, und nur für die Spiele mit Neigungssensor: Kirby Tilt 'n' Tumble (USA), Koro Koro Kirby (Japan) und Command Master (Japan).
>
> **SuperChis und SuperCard (SuperFW): Diese Fassung ist erst kurz auf echter Hardware getestet (SuperChis Prime).** Bitte sichere vorher deine SD-Karte und [melde uns](https://github.com/Excalica/Satoru/issues), was gut läuft und was nicht.
>
> **SuperChis und SuperCard (SuperFW): Bevor du die SD-Karte wechselst oder am PC änderst, schalte die Konsole einmal ein und warte auf die Dateiliste von SuperFW.** Ohne *Speicher direkt* ist dein letzter Stand erst dann in der `.sav`.
>
> **SuperChis und SuperCard (SuperFW): Du ersetzt eine ältere Satoru-Datei durch eine mit demselben Namen?** Öffne sie in SuperFW, ohne sie zu starten, drücke zweimal R (*Patch-Optionen*) und führe *PatchEngine* aus. Sonst setzt SuperFW die alten Patches in die neue Datei ein, und der Bildschirm bleibt weiß. Das gilt auch für ein Spiel, das du neu gebaut hast. Bei einem neuen Dateinamen fragt SuperFW von selbst nach Patches: Antworte mit **Ja**.
>
> **Du hast schon mit Satoru gespielt, und auf der SD-Karte liegt noch keine `.sav` mit diesem Namen?** Dann sind deine Stände nur im Batteriespeicher des Moduls, und SuperFW leert ihn beim ersten normalen Start. Bring sie vorher auf die SD-Karte, mit jeder deiner Satoru-Dateien, bevor du eine davon normal startest:
> 1. Stelle nach *PatchEngine* (oder **Ja**) in den *Patch-Optionen* den *Speichermodus* auf *SRAM*. Drücke L (*Ladeoptionen*) und stelle *Spielstand laden* auf *Manuell*. Dort kann *Löschen* stehen, und das löscht deine Stände. Stelle *Save speichern* auf *Bei Neustart*.
> 2. Drücke noch einmal L, wähle *GBA ROM laden* und verlasse Satoru mit *Ende*. SuperFW schreibt die `.sav`.
> 3. Ab dem nächsten Start (*Speichermodus: Speicher direkt*) kommt jeder Stand von selbst auf die SD-Karte.
>
> **Umstieg von v1.1 oder älter:** Lies auch die Hinweise zu v1.11 weiter unten (neuer Schlüssel der Spielstände).

**Neu**
- **Satoru fragt, bevor ein State einen Spielstand ersetzt**: Ist der Spielstand auf der Karte nicht der aus dem State, fragt es vor dem Laden, auch beim Start mit *Zustand autom. laden*. Es fragt auch, bevor es einen State löscht oder ersetzt. Mit *Vor dem Laden fragen* unter *Option* schaltest du die Frage beim Laden von Hand ab, im Menü und mit R+Start. R+Select speichert ohne Frage. (Beide Tasten sind aus, bis du sie in der letzten Zeile der Menüs *Sichern* und *Laden* einschaltest.)
- **Menü**: neue Kacheln, für jedes Design mit eigener Platte, auch für das Weihnachtsdesign, und je Design drei Satoru-Rahmen (*Anzeige*, *Satoru-Rahmen*).
- **Der Weihnachtsgruß ist weg,** der beim ersten Öffnen des Menüs kam. Das Weihnachtsdesign bleibt in der Liste, neu eingerichtet startet v2.0 mit dem Design „Satoru“.
- **Game Boy Wars 3** braucht 128 KB für seinen Spielstand, Satoru hat 32 KB dafür. Es warnt dich bei jedem Start.
- **Ganze Ordner auf einmal**: Der Satoru-Multi-Patcher macht aus jedem Spiel in einem Ordner und allen Unterordnern eine eigene ROM, mit Übersetzung, wenn es eine gibt. Wähle dafür unter *ROM erstellen* den Punkt *Ganzer Ordner*. Du kannst abbrechen und später weitermachen, und eine Liste sagt dir, was aus jedem Spiel geworden ist. ZIP-Dateien musst du vorher entpacken. Sein Fenster sieht jetzt aus wie Satorus neues Menü.
- **SuperChis und SuperCard (SuperFW):** Spielstände gehen direkt auf die SD-Karte, während du weiterspielst (*Speicher direkt*, englisch DirectSave). Wird die Konsole mitten im Schreiben ausgeschaltet, ist der alte oder der neue Stand da, nie halb und halb. *Ende* nimmt die eigenen Schritte der SuperCard. ChisCart hat Flashkarten zum Testen von Satoru gespendet. Danke!
- **SuperChis und SuperCard (SuperFW):** Mit *Ja* passte SuperFW auch einzelne Werte in 18 Spielen an, weil sie wie GBA-Code aussehen. In Shrek - Fairy Tale Freakdown kostete ein Treffer fast die ganze Energie, in Zelda - Oracle of Ages und Oracle of Seasons blieben einzelne Animationen stehen. Satoru setzt diese Werte beim Start des Spiels zurück.
- **Spielstand-Werkzeuge:** `tools/satorusave.py` und der Satoru Multi-Patcher nehmen jetzt auch die 128 KB großen `.sav` an, die SuperFW anlegt.

**Speichern**
- **Beim Laden eines States hängt kein Spiel mehr.** Bubsy II, Legend of Prince Valiant, WWF Superstars 2, The Jungle Book, Spirou, Game & Watch Gallery 2, Mogu Mogu Gombo und Nokia 3310 sind behoben. In einem Test mit mehr als 200 Spielen und je 200 Ladeversuchen mitten im Spiel blieb keines hängen.
- Chou Gals! und Mobile Golf behalten ihre Spielstände. GB Harobots und Bouken! Dondoko-tou behalten sie ab dem ersten Start, ohne dass du das Menü öffnest.
- Bei fast voller Karte entsteht ein State nur noch, wenn er sich später auch laden lässt. Sonst sagt Satoru es.
- Bei voller Karte konnte Satoru beim automatischen Sichern hängen bleiben, und im Vollbild war nach der Frage nach Platz das Bild weg. Beides ist behoben.
- Die Spielstände von Pokémon-Hacks sind auf der Karte, bevor das Spiel meldet, dass gespeichert ist.
- Pokémon Puzzle Challenge und Pokémon de Panepon: Eine unterbrochene Partie ist nach etwa einer Sekunde auf der Karte, auch bei ausgeschaltetem *Autosave*.
- Pokémon Kristall (Japan) allein auf einer 64-KB-Karte hat keine States, das Menü sagt es jetzt.
- Wizardry Gaiden 3 löscht seinen Speicher beim ersten Start jetzt auch auf der Karte.
- *Ende* führt bei einigen Spielen nicht mehr zu einem leeren Bild, und „Speichere...“ bleibt nicht mehr stehen.

**Cheats**
- 13 Cheats schrieben zwei Werte an eine Stelle, nur einer davon wirkte. Es sind jetzt zwei Einträge, (A) und (B): Pokémon Silver, Final Fantasy Legend II und III, Mega Man Xtreme. Hattest du einen davon eingeschaltet, wähle ihn bitte neu. Dasselbe gilt für „Max Score“ in Austin Powers - Welcome to My Underground Lair! und „Infinite Slingshots“ in Conker's Pocket Tales.

**Bild**
- **Im Vollbild deutlich weniger zerrissene Bilder und ein gleichmäßigerer Lauf in Spielen, die bisher gerissen sind.**
- **Im Vollbild sind Figuren, die in jedem zweiten Bild blinken, ganz zu sehen,** zum Beispiel der Titel von Choplifter II, die Laufschrift in Mario Tennis, dein Gegner in Top Ranking Tennis oder Link im Vorspann von Zelda - Oracle of Seasons und Oracle of Ages. In SWIV, Return of the Ninja, Spider-Man 2 und Powerpuff Girls - Paint the Townsville Green verschwinden blinkende Figuren nicht mehr sekundenlang.
- **Im Vollbild folgen die Super-Game-Boy-Farben dem Bild Zeile für Zeile,** auch wenn es rollt: Animaniacs, Dragon Ball Z, Real Bout Special, Battle Arena Toshinden und viele andere.
- Im Vollbild bleibt das Bild beim Auf- und Abblenden nicht mehr halb in den alten und halb in den neuen Farben stehen: Driver, Test Drive 2001, Pro Pool, Power Pro Kun Pocket 2.
- Game-Boy-Spiele, die ihre Figurenfarben im Bild wechseln, zeigen sie im Normalbild jetzt richtig: Taz-Mania, McDonaldland, RoboCop versus The Terminator, Roger Clemens' MVP Baseball. Auch in Test Drive Le Mans, Super Battletank und Medarot 5 stimmen Farben und Figuren.
- **Fehlende Figuren sind zurück** in European Super League, Mia Hamm Soccer Shootout und mehr als 35 weiteren Spielen.
- **Satoru-Rahmen**: Die falschen Farben in Game-Boy-Color-Spielen sind weg (Tom and Jerry, Razor Freestyle Scooter, Dejiko no Mahjong Party und andere). Auch Spiele mit eigenem Rahmen zeigen die richtigen Farben.
- Figuren stehen hinter dem Fenster, wo sie hingehören: Tetris DX, Pac-Man, Ms. Pac-Man, Sky Ace, Street Rider, World Ice Hockey, Croc, Warau Inu no Bouken, George Foreman's KO Boxing.
- Road Rash: Der Rückspiegel hat die richtigen Farben, und das „m“ hinter der Strecke ist da. Ebenfalls behoben: ECW Hardcore Revolution, König der Löwen, Godzilla - Monster Wars, Pac-Panic, Moorhuhn 3, Madden '95, Super Chinese Land 1.2.3 Dash, The Wild Thornberrys - Rambler, Gold and Glory, Marie no Atelier GB, Darkman, Titus the Fox, The Grinch, im Vollbild Hoyle Card Games und Spider-Man - The Sinister Six, The Mummy (der Held war in Stücken). Exodus, Joshua und die Bibelspiele von Wisdom Tree zeigen den ganzen Hinweis unter dem Logo.
- Super Black Bass Pocket und Nettou Garou 2 sind beim Start weiß statt creme.
- Game-Boy-Color-Spiele mit Übersetzung laufen ohne sie, wenn der *GB-Modus* auf *Gameboy Classic* oder *Super Game Boy* steht. Rugrats - Time Travelers hatte dort kaum Hintergrund.

**Tempo und Ton**
- **Translator**: 440 Spiele haben eine Übersetzung, alle sind für v2.0 neu gemacht. Im Mittel laufen sie damit im Vollbild mit 97 % des vollen Tempos (ohne 87 %), im Normalbild mit 99 % (ohne 92 %). SuperChis und SuperCard lesen etwas langsamer: Die übersetzten Spiele laufen dort im Mittel 1 bis 2 Prozentpunkte langsamer als mit der Standardfassung, und 8 statt 4 Spiele sind nur für das Vollbild übersetzt. Alle Spiele stehen in `Uebersetzer_Spiele.txt`. Die Tempoangaben im Multi-Patcher wurden an anderen Stellen im Spiel gemessen und können von dieser Liste und der Homepage abweichen, bei einzelnen Spielen deutlich.
- Die Spiele, die mit fester Bildrate 60 bis zu 12 % langsamer liefen als in v1.20, sind wieder so schnell wie dort, zum Beispiel The Wild Thornberrys - Rambler, Chicken Run und Pocket Bomberman.
- Rugrats - Time Travelers und die französische Fassung Les Razmoket zeigen im Vollbild mehr Bilder als in v1.26.
- **Pokémon Prism:** Beim Laufen ruckelt es kaum noch, an Türen ist das Bild nur noch halb so lang weiß, Kämpfe beginnen im Normalbild mit vollem Tempo, und im Vollbild reißt das Bild viel seltener.
- Vegas Stakes stürzt kurz nach dem Spielstart nicht mehr ab. Star Wars bleibt nach Select nicht mehr stehen, FIFA 2000 nicht mehr beim Anstoß.
- Pokémon Gelb (Europa): Start in der Surfszene führt innerhalb einer Sekunde zum Titelbild.
- Aufgenommene Klänge kommen immer in voller Lautstärke: Gauntlet II, Ren & Stimpy: Veediots!, Medarot 3 bis 5, Yakouchuu, Cardcaptor Sakura, Gensan Quiz.

**Speichern: wann liegt dein Stand auf der Karte?**

> [!IMPORTANT]
> **Satoru sichert von selbst, das Menü brauchst du dafür nicht.** Speichere im Spiel wie gewohnt. Wo Platz ist, schreibt Satoru direkt auf die Karte, sonst übernimmt *Autosave* (*Option*, eingeschaltet ab Werk), bei einigen Spielen mit Verzögerung.
>
> **Willst du gleich ausschalten oder bist du unsicher, warte, bis das Spiel fertig gespeichert hat, und öffne dann einmal das Satoru-Menü (L+R).** Sobald die Kacheln zu sehen sind, liegt der Stand auf der Karte. Reicht der Platz nicht, fragt Satoru nach.

Wie schnell ein Stand auf der Karte liegt, hängt vom Spiel und vom Platz ab:

| Spiel | 64-KB-Karte, unter 28 KB belegt | 64-KB-Karte ab 28 KB und jede 32-KB-Karte, Autosave **an** | dieselben Karten, Autosave **aus** |
|---|---|---|---|
| Spielstand bis 8 KB (die meisten Spiele) | sofort | sofort | sofort |
| Pokémon-Editionen und Trading Card Game | sofort | nach höchstens 0,5 Sekunden | genauso |
| 151 verzögerte Spiele, oben in `Save_Times.txt` | sofort | meist nach etwa 5 Sekunden, **warte 30 Sekunden** | **nur über das Menü** |
| Alle anderen mit 32 KB Spielstand | sofort | innerhalb einer Sekunde | **nur über das Menü** |

- **`Save_Times.txt` führt jedes Spiel der getesteten Sammlung auf:** mit gemessener Zeit, als sofort gesichert oder ohne eigenen Spielstand.
- **Belegt** heißt: alle Spielstände und States zusammen. Die 28 KB sind ab etwa vier States erreicht. Darüber fehlt der Platz, um 32 KB direkt mitzuschreiben. States zu löschen schafft ihn wieder.
- **Menü zu früh geöffnet?** Hat das Spiel da noch gespeichert, lass es fertig speichern und öffne das Menü danach noch einmal.
- **Verlass dich nicht auf die Meldung im Spiel.** Survival Kids und Wario Land 3 melden den Stand als gespeichert, bevor er auf der Karte liegt.
- **EverDrive GBA Pro mit eingeschaltetem Neigungssensor** zählt als 32-KB-Karte.
- **States** liegen auf der Karte, sobald das Menü das Speichern beendet hat.

**Ausnahmen**
- **Spiele, die ihren Speicher ständig benutzen:** Arle no Bouken, Bakuten Shoot Beyblade, Data-Navi Pro Yakyuu, Hunter X Hunter - Hunter no Keifu, Power Pro GB (Rev 1), Robot Ponkottsu - Sun Version, Sangokushi 2, Yu-Gi-Oh! Monster Capsule GB und Zhong Zhuan Qi Bing. Hier kann der Stand trotz Menü einige Sekunden später ankommen. Schließe das Menü, spiele zehn Sekunden weiter und öffne es noch einmal, bevor du ausschaltest.
- Arle no Bouken: Ohne das Menü kann es über eine Minute dauern. Bakuten Shoot Beyblade und Sangokushi 2 brauchen im ungünstigsten Fall fast 30 Sekunden.
- Pokémon Rot, Grün und Blau (Japan) auf 32-KB-Karten und Pokémon Grün (USA) auf 32- und 64-KB-Karten: Schalte erst aus, wenn die Speichermeldung **verschwunden** ist.
- Pokémon Puzzle Challenge und Pokémon de Panepon: Eine unterbrochene Partie ist nach etwa einer Sekunde auf der Karte, auch mit Autosave aus.
- Pokémon Kristall (Japan) braucht eine 64-KB-Karte ganz für sich und hat keine States.
- Game Boy Wars 3: Der Spielstand geht nach dem ersten Zug des Gegners verloren. Dagegen hilft auch das Menü nicht.
- Chou Gals!: Eine gespeicherte Mail löscht Teile des eigenen Profils.

**Deine Karte braucht danach noch einen Schritt?**
- EZ-Flash Omega DE: Warte noch zehn Sekunden, bevor du ausschaltest.
- SuperChis und SuperCard (SuperFW): Beantworte die Frage von SuperFW *Es wurden keine Patches für dieses ROM gefunden, möchtest du sie generieren?* mit **Ja**. Satoru schreibt dann jeden Spielstand direkt auf die SD-Karte (*Speicher direkt*), während du weiterspielst. Öffne vor dem Ausschalten kurz das Satoru-Menü: Sobald du die Kacheln siehst, liegt der Stand auf der SD-Karte. Oder warte nach dem Speichern eine Minute.
  - Die Pokémon-Rollenspiele stehen beim Speichern kurz still, meist weniger als eine Sekunde. Dafür liegt der Stand schon auf der SD-Karte, wenn das Spiel ihn als gespeichert meldet.
  - Einige Spiele laufen nach dem Speichern ein paar Sekunden lang etwas langsamer.
  - Mit **Nein** kommt der Stand auf die SD-Karte, wenn du Satoru mit *Ende* verlässt oder die Konsole das nächste Mal mit derselben Karte einschaltest.
  - Mit *Speicher direkt* öffnet sich das Menü von SuperFW (L+R+Start) in Satoru nicht. Benutze Satorus eigene States.
  - Meldet Satoru *Nicht gespeichert!*, schalte nicht aus: Wähle zweimal *Ende*, dann in SuperFW die `.sav` und *SRAM in .sav schreiben*.
- Repro-Module ohne Batterie: Satoru fragt beim Öffnen und Schließen des Menüs, ob es sichern soll. Antworte mit A.

**Bekannte Fehler**
- *Speichern*: Bei 151 Spielen dauert es einige Sekunden, bis ein Spielstand auf der Karte liegt, wie in v1.26. Was du tun kannst und welche Ausnahmen es gibt, steht oben unter „Speichern: wann liegt dein Stand auf der Karte?“, die Zeit jedes Spiels in `Save_Times.txt`.
- *Vollbild*: Einzelne Spiele reißen bei schneller Bewegung noch, bei fester Bildrate 60 öfter als mit der automatischen. In NBA Hoopz fehlen blinkende Figuren noch für kurze Augenblicke. In Lucky Luke ist der Held nach einem Treffer kurz in Stücken, in Alien vs Predator der Predator, wenn er seine Haltung wechselt. Dracula Densetsu II und Puyo Wars zeigen Teile des Hintergrunds (die Berge, die blauen Karten) nur in jedem zweiten Bild: Mit der automatischen Bildrate fehlen sie, mit fester Bildrate 60 sind sie da.
- *Normalbild*: Cross Country Racing und It's a World Rally: Die Straße hat Streifen (im Vollbild ist sie richtig). V-Rally: Das Auto ist selten für ein, zwei Bilder zerrissen.
- *Super Game Boy im Normalbild*: Farbfelder können um bis zu sieben Punkte versetzt sein, während das Bild rollt (im Vollbild stimmen sie). Am ehesten fällt das auf in Animaniacs (eine grüne Zeile unten im Level), Captain Tsubasa, Real Bout Special, Nintama Rantarou, Super Chinese Land 1.2.3 Dash, Super Chinese Land 3, Slam Dunk 2 und beim Logo von FIFA International Soccer.
- *Andere Farben*: Taz-Mania im Vollbild: die Figur unter der Wasserlinie. Logical: Farben, die sich während des Bildes ändern.
- *Ton*: Kirby Tilt 'n' Tumble: Die Stimme klingt abgehackt.
- *Hänger*: Space Invasion (Rocket Games, auch in den zwei Doppelmodulen) bleibt vor Stage 1 bei „GET READY!“ stehen, wie in v1.20 und v1.26.

### Satoru v1.26 XMas Edition (25.12.2026)

Die Weihnachtsfassung: ein Translator, der 445 Spiele schneller macht, eingebaute Cheats, sichereres Speichern und viele Korrekturen an Bild und Ton. Beim ersten Öffnen des Menüs nach dem Einschalten begrüßt es dich mit Baum, Schnee und Jingle Bells. Als Version steht im Menü nur „Xmas“.

▶ **Video:** [Satoru v1.26 XMas Edition auf YouTube](https://www.youtube.com/watch?v=dOjiHWQjnL0) (13 Minuten, englisch)

> [!CAUTION]
> **Der Satoru-Multi-Patcher 1.61 passt nur zu Satoru v1.26 XMas und neuer.** Nicht mit älteren Fassungen verwenden: Für v1.20 und älter den Multi-Patcher 1.51 behalten. Der Translator nimmt nur die Emulatordateien dieses Releases an.
>
> **Vor dem ersten Start die GBA-Speicherdatei (`.sav`) sichern** und die bisherige Fassung behalten.
>
> **EverDrive GBA Pro:** Tilt für Satoru im EverDrive nur mit `satoru_v1.26XMas_everdrive_pro_tilt_experimental.gba` einschalten. Mit jedem anderen Build würde es Spielstände beschädigen.
>
> **Update von v1.1 oder älter:** zusätzlich die Notizen zu v1.11 unten lesen (neue Spielstand-Kennung).

**Neu**
- **Translator**: Der Satoru-Multi-Patcher kann die Teile eines Spiels, die am häufigsten laufen, in GBA-Befehle übersetzen, aus deiner eigenen ROM. **445 Spiele** werden unterstützt (442 auf der SuperChis), 404 davon werden mindestens 1 Prozentpunkt schneller. Tempo im Mittel: Vollbild 91 → 97 %, normales Bild 94 → 99 %. Beispiele im Vollbild: Soccer Manager 73 → 99 %, Tony Hawk's Pro Skater 2 79 → 99 %, Return of the Ninja (Europa) 73 → 95 %, Aladdin (Europa) 82 → 97 %, Halloween Racer 75 → 93 %. Alle Spiele stehen in `Uebersetzer_Spiele.txt`.
  - Wähle ein einzelnes Spiel. Gibt es eine Übersetzung, ist der Haken von selbst gesetzt, wenn das Spiel dadurch schneller wird. Sie passt nur zur genau geprüften Fassung eines Spiels und nur zu den Builds Standard, EverDrive, EZ-Flash Omega, EZ-Flash Omega DE und SuperChis. Sammlungen laufen ohne sie.
  - Übersetzte Spiele haben keine Cheats. Spielstände und States funktionieren mit und ohne Übersetzung. Macht ein übersetztes Spiel Ärger, den Haken entfernen und die Datei neu erstellen.
- **Cheats**: GameShark- und Game-Genie-Codes für 1.430 Spielfassungen sind eingebaut, auf einer eigenen Kachel der zweiten Menüseite. Bis zu 16 Codes gleichzeitig; die Auswahl bleibt je Spiel erhalten.
- **Weihnachten**: der Gruß, und von Anfang an das Weihnachtsdesign. Du kannst jederzeit ein anderes Design wählen.
- Schalter **Autosave** unter *Option*. Pokémon-Spiele sichern auch dann sofort, wenn er aus ist.
- **Unlizenzierte Spiele**: Der Multi-Patcher nimmt 42 ROMs an, die er bisher ablehnte, zum Beispiel die Module von Sachen und Rocket Games.

**Speichern**
- „Gesichert“ heißt gesichert: Passt ein Spielstand nicht mehr auf die Karte, fragt Satoru nach Platz und sagt deutlich, wenn das Spiel nicht gesichert ist.
- Fällt beim Speichern der Strom aus, bleibt entweder der alte oder der neue Stand ganz. Geprüft an über 250.000 Stellen ohne verlorenen Stand, mit einem Entwicklungsbau mit demselben Speicherteil.
- Rund 50 Spiele, die eine 32-KB-Karte bisher erst beim Öffnen des Menüs erreichten, werden jetzt von selbst gesichert.
- Eine Ursache dafür, dass Satoru beim Laden eines States im Vollbild einfror, ist behoben (eine seltenere steht unter „Bekannte Fehler“). States enthalten die Lautstärke und bei Super-Game-Boy-Spielen die Farben und den Rahmen.

**Bild, Tempo und Ton**
- **Fehlende Figuren sind wieder da**: Barça Total 2000, O'Leary Manager 2000 und Total Soccer 2000 zeigen wieder alle Spieler, Quarth sein Schiff. Auch fehlende Teile in Asterix & Obelix, WWF Attitude, The Wild Thornberrys - Rambler, Lunar Lander (Japan), Alleyway, Pac-Man, Ms. Pac-Man, Spot und anderen Spielen sind wieder zu sehen.
- Pokémon Gold und Silber (Korea) zeigen ihren koreanischen Text. Die Titelbilder von Puzzle Bobble Millennium, WWF Attitude und Aladdin (Game Boy Color) stimmen.
- Yars' Revenge wartet nicht mehr eine Minute bei seinem Logo, Cardcaptor Sakura (Japan) bleibt nicht mehr im Titelbild stehen und Yakouchuu (Japan) nicht mehr beim Athena-Logo.
- Farben, Hintergrund und Figuren eines Bilds erscheinen zusammen: In einem Vergleich von 470 Spielen im normalen Bild hat sich die Zahl falscher Bilder halbiert, und nur noch 118 statt 330 Spiele zeigen welche. Blenden lassen kaum noch Stufen aus.
- Super-Game-Boy-Spiele, die das Bild kurz schwarz schalten, zeigen im Vollbild viel seltener Weiß: 33 statt 78 Spiele.
- Rennspiele gewinnen ohne Übersetzung am meisten Tempo, zum Beispiel Chiki Chiki Machine Mou Race im Vollbild (64 → 73 %).
- Pocket GT und Pocket Racing spielen ihre Musik, 3D Pocket Pool spielt seine Musik sauber, und Spiele, die ihre Lautstärke nie einstellen, sind nicht mehr stumm oder viel zu leise.
- Uhrzeit und Kacheln flackern nicht mehr, während du dich durchs Menü bewegst.

**Bekannte Fehler** (auch die nach der Fertigstellung gefundenen; „neu“ heißt: in v1.20 nicht vorhanden)
- *States*: In seltenen Fällen bleibt ein Game-Boy-Spiel nach dem Laden eines States stehen, zum Beispiel Bubsy II, Legend of Prince Valiant (Europa), WWF Superstars 2, The Jungle Book (USA), Spirou (USA), Game & Watch Gallery 2 (Japan), Mogu Mogu Gombo (Japan) und Nokia 3310 (5 von 270 Spielen in einem Test, wie in v1.20). Der State selbst ist nicht beschädigt, eine Korrektur ist für die nächste Version geplant. Bis dahin bitte zusätzlich im Spiel speichern, wo es das anbietet.
- *Speichern*:
  - Mit 32-KB-Karten und Pokémon Rot, Grün und Blau (Japan), Pokémon Grün (USA) und Polished Crystal: erst ausschalten, wenn die Speichermeldung verschwunden ist.
  - Chou Gals!, Game Boy Wars 3 und Mobile Golf: Im Spiel gespeicherte Stände bleiben nicht erhalten, und auch Savestates helfen nicht. Das Satoru-Menü zu öffnen macht sie sogar rückgängig. In v2.0 behoben, außer bei Game Boy Wars 3. GB Harobots und Bouken! Dondoko-tou (Japan): es nach dem ersten Start einmal öffnen, denn das Einrichten ihres Speichers bemerkt Autosave nicht.
  - Ist *Autosave* aus, werden andere Spiele als Pokémon nur beim Öffnen des Satoru-Menüs gesichert.
  - Pokémon Kristall (Japan) allein auf einer leeren 64-KB-Karte hat keine States, und Satoru sagt das nicht.
  - Vor der Rückkehr zu v1.20 mit einer fast vollen Karte zuerst Platz schaffen. Beim Update von v1.1 oder älter können zwei Schwesterspiele wie Pokémon Gold und Silber ihre Stände vertauscht haben: beide prüfen, bevor du ein neues Spiel beginnst.
- *Satoru-Rahmen*: Ist er eingeschaltet, zeigen einige Game-Boy-Color-Spiele im normalen Bild falsche Farben, und bei wenigen ist ein Menü oder eine Anzeige nicht lesbar, zum Beispiel in Tom and Jerry, Razor Freestyle Scooter und Dejiko no Mahjong Party (wie in v1.20). Den Rahmen ausschalten, das ist die Voreinstellung, oder das Vollbild verwenden.
- *Normales Bild*:
  - Einzelne falsche Farben in Spielen mit eigenem Rahmen: Tetris DX, Madden NFL 2000, Chase H.Q. - Secret Police, Dear Daniel no Sweet Adventure, Hello Kitty no Sweet Adventure, J.League Big Wave Soccer.
  - Figuren vor statt hinter einem Fenster: Tetris DX, Pac-Man, Ms. Pac-Man, Sky Ace, Street Rider, World Ice Hockey (Japan), Croc (ModRetro), Warau Inu no Bouken. In George Foreman's KO Boxing steht dein Boxer hinter dem Gegner.
  - Gold and Glory - The Road to El Dorado (Europa): Die Figur ist beim Landen ein einzelnes Bild lang zerstückelt. Marie no Atelier GB: Die Oberkante des Textkastens springt.
  - The Wild Thornberrys - Rambler: ein winziges Herz über der Statusleiste (neu).
- *Normales Bild und Vollbild*:
  - Road Rash: Der Rückspiegel hat in der Game-Boy-Color-Fassung falsche Farben; in der Game-Boy-Fassung fehlt das „m“ hinter der Strecke. ECW Hardcore Revolution: Das linke Gesicht hat dunkle Stellen.
  - European Super League: Einzelne Figuren fehlen. Mia Hamm Soccer Shootout: farbige Streifen am Rand des Titelbilds.
  - Super Black Bass Pocket und Nettou Garou 2 (Japan) auf dem Super Game Boy: Beim Start ist der Schirm rund eine Sekunde creme statt weiß (neu).
  - Pokémon Gelb (Europa, Deutschland): Start zu drücken, während Pikachu im Vorspann surft, kann bis zu 15 Sekunden dauern.
  - Boxxle, Double Dragon 3 und Ferrari - Grand Prix Challenge (Japan) laufen mit etwas anderem Takt als auf einem Game Boy.
- *Vollbild*:
  - König der Löwen (Deutschland, Frankreich): bunte Striche über der Statusleiste, seltener als in v1.20. Godzilla - The Series - Monster Wars: eine gelbe Linie durch ein Bein, häufiger als in v1.20.
  - Mit fester Bildrate 60 laufen einige Spiele bis zu 12 % langsamer als in v1.20 (neu), zum Beispiel The Wild Thornberrys - Rambler, Ren & Stimpy, Chicken Run, Pocket Bomberman, Jeff Gordon XS Racing, Army Men 2, Rocky and Bullwinkle (Game Boy) und Return of the Ninja. Die voreingestellte automatische Bildrate ist nicht betroffen.
  - Wechselt ein Spiel Kacheln und Farben gleichzeitig, kann für einen Augenblick ein zerrissenes Bild zu sehen sein, am seltensten mit der automatischen Bildrate. Catz (Europa): beim Seitenwechsel selten ein Bild in den alten Farben.
  - Pac-Panic (Japan): Ein kurzes Stück einer Zeile oben im Spielfeld kann flackern (neu). Moorhuhn 3: Die unterste Zeile ist teilweise schwarz. NASCAR Challenge: Einzelne Zeilen der Statusleiste können verschoben sein.
  - Madden '95: beim Wechsel des Menüs rund 0,3 Sekunden ein halb gezeichnetes Bild (neu). Super Chinese Land 1.2.3 Dash (Japan): Das alte Auswahlbild bleibt bis zu einer Sekunde stehen statt Schwarz (neu).
  - Das Vollbild zeichnet wie ein echter Game Boy höchstens 10 Figuren je Zeile: In Sportspielen können nebeneinander stehende Spieler flackern oder Teile verlieren. Das normale Bild zeigt alle.
- *Ton*: Aufgenommene Klänge können fast stumm sein, je nachdem, in welchem Augenblick das Spiel startet: in Gauntlet II (neu), Ren & Stimpy: Veediots!, Medarot 3 bis 5, Yakouchuu, Cardcaptor Sakura (Japan) und Gensan Quiz. Ein neuer Start hilft. Kirby Tilt 'n' Tumble: Die Stimme klingt zerhackt.
- *Übersetzte Spiele*: Beim Wechsel der Szene kann ein einzelnes falsches Bild aufblitzen. Insgesamt etwas seltener als ohne Übersetzung, in einigen Spielen aber häufiger (neu).

### Satoru v1.20 (21.12.2026)

Eine Seite GB-Modus, mit der Spiele als einfacher Game Boy laufen (oft deutlich schneller), neue Tastenkombinationen, Menüs in den Farben des gewählten Designs, Spieluhren, die die Zeit des GBA übernehmen, und Bildkorrekturen aus dem Vergleich der ganzen Sammlung mit mGBA.

> [!CAUTION]
> **Die Tasten haben sich geändert.** Das Menü öffnet mit **L+R** (L+Select lässt sich im Menü *Tasten* wählen), der Bildmodus wechselt mit **R+Rechts / R+Links** (bisher L+Links), und Schnellspeichern / Schnellladen (R+Select / R+Start) sind **aus**, bis sie im Menü *Sichern* / *Laden* eingeschaltet werden. Die Tempo-Taste L+Start gibt es nicht mehr: dafür *VSync* im Menü *Option*.
>
> **Update von v1.1 oder älter:** vorher die GBA-Speicherdatei (.sav) sichern und die Notizen zu v1.11 unten lesen (neue Spielstand-Kennung, Satoru-Multi-Patcher 1.4 oder neuer für Spielstände).

**Neu**
- **GB-Modus** (eigene Kachel auf der zweiten Menüseite): *Modus: Gameboy Classic / Gameboy Color / Super Game Boy* und *Als GBA anmelden: Ja / Nein*; eine Zeile darunter zeigt, was ein Spiel bekommt ("GBC > SGB > GB"). Als *Gameboy Classic* läuft jedes Spiel als einfacher Game Boy: Spiele, die auch auf dem alten Game Boy laufen, führen ihr Schwarzweiss-Programm aus und sind oft deutlich schneller. In einer Messung mit 655 solchen Spielen liefen 584, die Hälfte davon mindestens 3,7 % schneller im normalen Bild und 2,4 % im Vollbild, ein Viertel mindestens 15 % und 12 %. Reine Color-Spiele zeigen ihren Hinweis oder nichts; der Modus gilt ab dem nächsten Start des Spiels.
- **Tasten**: das Menü mit L+R oder L+Select; der nächste und der vorherige Bildmodus mit R+Rechts und R+Links; Schnellspeichern und Schnellladen als Schalter in den Menüs *Sichern* und *Laden*. In den Neigungsspielen (Kirby Tilt 'n' Tumble, Command Master) und bei Autofire "mit R" gibt es keine Bildmodus-Tasten.
- **Menüs**: Jede Seite zeigt ihre Zeilen wie die Spieleliste, in den Farben des gewählten Designs, mit dem S-Logo oben rechts. Der Satoru-Rahmen steht unter *Anzeige* und nimmt die Farben des Designs an. Das Tauschen von A und B steht nur noch unter *Tasten*.
- **Uhrenmenü**: *GBA-Uhr übernehmen* gibt Pokémon Gold, Silber und Kristall (und Hacks davon) sowie Mary-Kate & Ashley Pocket Planner die Zeit des GBA; Spiele mit MBC3 und HuC-3 behalten ihren Tageszähler. Gesperrt ist es für Harvest Moon GB, Tamagotchi 3 und E.T. - Digital Companion, die damit nicht umgehen können.
- **Pokémon Kristall (Japan)**, das einzige MBC30-Modul: Die Uhr bleibt im Spielstand erhalten, und mit 32 KB Speicher oder in einer Sammlung läuft es mit Spielstand, Boxen und Spielfigur. Satoru-Multi-Patcher 1.51 übernimmt seine Spielstände.
- **Spiele, die jetzt starten**: Xin Feng Shen Bang (unlizenziert; "TEST SRAM ERROR"), Stone Age (unlizenziert) mit der ROM, wie sie ist, sowie Pocket Music und Chee-Chai Alien, die sich auf einem GBA sperren und nicht mehr erfahren, dass sie auf einem laufen. Thunder Blast Man (unlizenziert) startet als Game Boy Thunder Blast Man (bisher Rocman X, das Farbspiel auf demselben Modul); das folgt mGBA, das Modul selbst lag nicht vor.
- Die Credits haben eine dritte Seite.
- **Experimenteller Build für das EverDrive GBA Pro** (`satoru_v1.20_everdrive_pro_tilt_experimental.gba`): der EverDrive-Build, und der Neigungssensor des Moduls neigt Kirby Tilt 'n' Tumble und Command Master, wenn er im EverDrive-Menü (Configure) für das ROM eingeschaltet ist; der GBA-Speicher ist dann 32 KB gross. Auf Hardware nicht getestet.

**Behoben**
- **Sprites, die ihre Farben im Bild wechseln** (GBC): Halloween Racer, Le Mans 24 Hours, Test Drive Le Mans, Suzuki Alstare Extreme Racing, Wacky Races und Chiki Chiki Machine Mou Race zeigen sie richtig, im normalen Bild und im Vollbild.
- **Sprite-Grösse im Bild umgeschaltet**: Star Ocean - Blue Sphere zeigte auf dem Titelbild von jedem Sprite des Planeten nur die obere Hälfte. Jedes Sprite bekommt jetzt die Grösse der Zeile, in der es beginnt; auch Pocket Family, Heroes of Might and Magic I und II und X-Men - Mutant Academy stimmen, ebenso der Mund der Testbilder dmg-acid2 und cgb-acid2. Von den 443 Spielen der Sammlung, die die Grösse umschalten, ist keines schlechter, 10 sind besser.
- The Smurfs 2: Die Sprites reissen nicht mehr. Rainbow Islands: Das Titelbild stimmt. Sei Hai Densetsu: Die Schriftzeile auf dem Titelbild erscheint. Tales of Phantasia - Narikiri Dungeon (Japan) bleibt nicht mehr auf dem Introbild stehen.
- Pokémon Prism: kein verzerrtes Einzelbild mehr beim Ansprechen einer Figur.
- Vollbild: NBA Jam 2001 zeigt die Spieler in jedem Bild; Frommer's Travel Guide hat keine gestrichelte Linie und keine verschobene Textzeile mehr.
- Als *Gameboy Classic*: Gex - Enter the Gecko und Sylvania Family - Otogi no Kuni no Pendant laufen (sie blieben weiss bzw. schwarz); Babe and Friends und zwölf weitere Spiele haben keinen hellblauen statt weissen Hintergrund mehr.
- Spielzustände: zwei Fehler beim Sichern und Laden grosser Zustände (Schnellladen in Test Drive Le Mans).
- Robopon und Pocket Family GB2 (HuC-3) werden auch mit 32 KB GBA-Speicher gesichert.
- Qix Adventure (Japan) läuft in den Leveln mit vollem Tempo (bisher etwa 78 %).
- Auf einem DS lässt sich *EWRAM: Schnell* nicht mehr einschalten (es stürzt dort ab).
- Der EverDrive-GBA-Build eines Entwicklungsstands blieb auf dem Modul schwarz; v1.20 startet (auf Hardware getestet).

**Hinweise**
- Tempo: Die Sprite-Farben je Zeile kosten Wacky Races und die Le-Mans-Spiele etwa 4 bis 6,5 % GBA-Rechenzeit; die Sprite-Grössen kosten auf dem Titelbild von Star Ocean etwa 1,5 % und sonst so gut wie nichts. Die übrigen Änderungen bleiben in den 26 Spielen, die bei jeder Änderung gemessen werden, innerhalb der Messgenauigkeit. Vollbild: Ein Bild, das hinter der Echtzeit liegt und weit unten beginnt, wartet jetzt auf das nächste Bild. Das beseitigt gerissene Bilder (Pokémon Prism, weniger in F-1 World Grand Prix und Rockman X2) und kostet Tempo in einigen Spielen, die hinter der Echtzeit liegen (Toki Tori etwa 4 Punkte, Moorhuhn 2 etwa 2, Logical etwa 1).
- Als *Gameboy Classic* kommt ein Teil der Spiele für beide Geräte nicht über den Start hinaus (49 von 655 in der Messung), darunter Klax, Logical, NHL Blades of Steel, Hugo 2.5, Top Gear Pocket, Top Gear Rally, V-Rally und Spy vs. Spy: für sie *Gameboy Color* wählen. Pitfall GB (Japan) bleibt weiss wie auf einem echten Game Boy.
- Satoru-Multi-Patcher 1.51: Spielstände von Pokémon Kristall (Japan); der Name eines Spiels kann kein Gleichheitszeichen mehr enthalten.

### Satoru v1.13 (17.12.2026)

Ein Korrektur-Release: Die Figur in Lucky Luke und in Bugs Bunny & Lola Bunny zerreisst beim Rennen und Springen nicht mehr für ein Bild.

> [!CAUTION]
> **Update von v1.1 oder älter:** vorher die GBA-Speicherdatei (.sav) sichern und die Notizen zu v1.11 unten lesen (neue Spielstand-Kennung, Satoru-Multi-Patcher 1.4 oder neuer für Spielstände).

**Behoben**
- Lucky Luke (GB und GBC): Beim Rennen und Springen war die Figur ab und zu für ein einzelnes Bild zerrissen, mit Teilen aus zwei Posen. Gesehen auf einem GBA SP mit v1.12. Das Spiel schreibt die neuen Kacheln der Figur spät im Bild und kopiert die Sprite-Positionen dazu etwas später, in einer Zeile, die je nach Szene wechselt. Satoru hielt die Kacheln bisher nur für eine dieser Zeilen zurück, jetzt für alle. In einem Renn-und-Sprung-Test über 2400 Bilder ging das GB-Spiel von 18 zerrissenen Bildern auf 0 und das GBC-Spiel von 3 auf 0. Auf der Hardware bestätigt.
- Bugs Bunny & Lola Bunny: Operation Carrot Patch / Carrot Crazy (GBC): Derselbe Riss, Ober- und Unterkörper aus verschiedenen Posen, ist weg. Das Spiel läuft auf derselben Engine und wird gleich behandelt.
- Die Schlümpfe: Smurfs' Nightmare (GB und GBC) läuft ebenfalls auf dieser Engine und wird vorsorglich gleich behandelt; ein Riss war dort vorher nicht zu sehen.

**Hinweise**
- Diese drei Spiele brauchen im normalen Bild etwa 0,4 % mehr GBA-Rechenzeit; das Vollbild ist unverändert. Test-ROMs, das Bild der Spielesammlung und das Tempo aller anderen Spiele sind gegenüber v1.12 unverändert.
- README: Die Farbeinstellung GBC LCD ändert in Spielen, die ihre Hintergrundfarben innerhalb des Bildes wechseln (Lucky Luke auf dem GBC, Hi-Colour-Bilder), nur die Sprites. Das ist Absicht: Die Farben jeder Zeile umzurechnen würde zu viel GBA-Rechenzeit kosten.

### Satoru v1.12 (15.12.2026)

Ein Korrektur-Release: Super Mario Land startet wieder auf jedem Flashmodul, und seine Punkteanzeige ist im Vollbild sauber.

> [!CAUTION]
> **Update von v1.1 oder älter:** vorher die GBA-Speicherdatei (.sav) sichern und die Notizen zu v1.11 unten lesen (neue Spielstand-Kennung, Satoru-Multi-Patcher 1.4 oder neuer für Spielstände).

**Behoben**
- ROMs mit nur einem Spiel (ohne Spieleliste) konnten mit v1.11 beim Start mit schwarzem Bild abstürzen. Gemeldet auf einem SuperChis Prime (SuperFW) mit Super Mario Land und Super Pika Land; v1.1 war nicht betroffen. v1.11 suchte schon vor dem Laden des Spiels nach dessen Spielstand und Uhr, als hätte der Cursor einen Eintrag der Spieleliste verlassen. Das geschieht jetzt nur noch in der Spieleliste. Der Melder hat die Korrektur auf der Hardware bestätigt.
- Vollbild: In Super Mario Land und seinen Hacks war die erste Textzeile der Punkteanzeige („MARIO … WORLD TIME“) beim Scrollen in 2 von 8 Bildern verstümmelt, mindestens seit v1.02. Das Spiel setzt die waagrechte Verschiebung für die Anzeige erst ganz am Anfang von Zeile 1 zurück; das Vollbild zeichnet diese Zeile jetzt damit, wie es das normale Bild schon tat. In einem kurzen Test brauchte Wario Land II im Vollbild 1,5 % mehr GBA-Rechenzeit.

**Hinweise**
- Test-ROMs, das normale Bild der Spielesammlung und das Tempo im normalen Bild sind gegenüber v1.11 unverändert.

### Satoru v1.11 (15.12.2026)

Getrennte Spielstände für Spiele mit gleichen ersten 16 KB, Spieluhren, die erhalten bleiben, und ein Löschmenü, das funktioniert. Einige Korrekturen betreffen nur Module, auf denen sich mehrere Spiele eine Speicherdatei teilen (Multi-ROM-Kompilationen und Pogoshell); sie sind mit *(Multi-ROM)* markiert.

> [!CAUTION]
> **Vor dem ersten Start von v1.11 die GBA-Speicherdatei (.sav) sichern.** Jeder Spielstand liegt jetzt unter einer neuen Kennung; ein vorhandener Spielstand wird beim ersten Start seines Spiels übernommen. Haben sich zwei Spiele mit gleichen ersten 16 KB in v1.1 einen Spielstand geteilt, geht er an das Spiel, dessen Titel darin steht, und das andere Spiel startet ohne Spielstand. Danach findet v1.1 oder älter diese Spielstände nicht mehr, also nicht zurückwechseln. Für Spielstände Satoru-Multi-Patcher 1.4 oder neuer verwenden.

**Behoben**
- *(Multi-ROM)* Spiele mit gleichen ersten 16 KB haben jetzt getrennte Spielstände, zum Beispiel Pokémon Gold/Silber, Rot/Blau und Medarot Kabuto/Kuwagata. Bisher nutzten Pokémon Gold und Silber auf einem Modul denselben Spielstand, Silber lud also den Gold-Spielstand. Spielstände aus v1.1 werden automatisch dem richtigen Spiel zugeordnet.
- Spieluhren (RTC) bleiben zuverlässiger erhalten:
  - *(Multi-ROM)* jeder Spielstand trägt seine eigene Uhr, sodass auf einem Modul mit mehreren Uhr-Spielen (Pokémon Gold, Silber, Kristall, Prism …) jede Uhr erhalten bleibt;
  - Prism, Crystal Clear und Polished Crystal starten wie mit neuer Batterie;
  - *(Multi-ROM)* Pokémon Gold/Silber verlieren ihre Uhr nicht mehr beim automatischen SGB-Rahmen-Start;
  - *(Multi-ROM)* ein Spiel übernimmt oder überschreibt nicht mehr die Uhr oder die von Hand gewählte Palette eines anderen Spiels, z. B. übernimmt Pokémon Silber nicht mehr die Uhr von Gold.
- Das Löschmenü bei vollem Speicher löscht jetzt wirklich den gewählten Eintrag. Es zeigt die richtige Zahl freizumachender Bytes und löscht nie den Spielstand des laufenden Spiels.
- *(Multi-ROM)* Das Bewegen des Cursors in der Spieleliste verändert keinen Spielstand und keine Spieluhr mehr, bei 32 KB und 64 KB Speicher. Bisher konnte schon das Überfahren von Pokémon Prism oder Kristall deren Spielstand verändern oder die Uhr zurücksetzen.
- Satoru-Multi-Patcher 1.4 liest und schreibt Spielstände unter der neuen Kennung (1.3 findet Spielstände von v1.11 nicht); Spielstände älterer Satoru-Versionen werden weiter gefunden.

**Neu**
- Die Speichermenüs markieren die Einträge des laufenden Spiels mit „*“. *(Multi-ROM)* Außerdem zeigen sie die Spielnamen aus der Spieleliste, sodass sich z. B. Pokémon Crystal US und Kristall DE unterscheiden lassen.
- Das Löschmenü zeigt, ob ein Eintrag ein Spielstand oder ein Savestate ist, immer auf Englisch („Save“/„State“).

### Satoru v1.1 (14.12.2026)

Schneller in vielen Spielen, die in Schleifen warten, Namen für die Spiele einer Sammlung, ein saubererer Rauschkanal und Korrekturen aus einem neuen Test der ganzen Sammlung von 3.313 Spielen.

**Schneller**
- **Verzögerungsschleifen**, die nur ein Register herunterzählen, erledigen die Durchläufe einer ganzen Zeile auf einmal, in Bank 0 und in den anderen ROM-Bänken. Kurze Schleifen, bei denen das mehr kosten als bringen würde, bleiben, wie sie sind.
- **Mehr Warteschleifen erkannt**: Warten auf eine Zeile mit `ld a,(c) / cp r`, Wartezeiten, die ihre Durchläufe im RAM zählen, Endlosschleifen, die nur ein RAM-Byte umrühren oder hochzählen, während Interrupts die Arbeit machen, weitere Schleifen, die auf eine HBlank-DMA warten, Schleifen bis 32 Byte und Rotieren und Schieben von A in einer Warteschleife.
- **Folgen von Hintergrund-Palettenschreibzugriffen** (die Farben einer Zeile in einem Zug, wie bei Hi-Colour-Bildern) werden auf einmal erledigt, im Normalbild und im Vollbild.
- Beispiele (Tempo, 100 % = Echtzeit): Toki Tori im Spiel 58,7 → 100 %, Mary-Kate & Ashley – Crush Course Intro 47,5 → 79,4 % und im Spiel 60,2 → 79,7 % (Vollbild 39 → 80 %), Pro Pool Intro 70,2 → 94,0 %, Puzzle Bobble Millennium Intro 72,9 → 89,0 % und im Spiel 45,4 → 56,6 %.
- Über die ganze Sammlung, gegen v1.0: im Mittel 1,6 % weniger GBA-Zeit im Normalbild und im Vollbild; Spiele langsamer als Echtzeit 52 → 39 (Normalbild) und 77 → 63 (Vollbild).

**Neu**
- **Namen in der Spieleliste**: Mit Satoru-Multi-Patcher 1.3 bekommt jedes Spiel einer Sammlung einen Namen mit bis zu 23 Zeichen, den Satorus Auswahlmenü statt des Titels aus dem Kopf zeigt (höchstens 16 Großbuchstaben, oft ein Kürzel). Jede Zeile des Menüs beginnt außerdem mit einem kleinen farbigen Chip.
- **Sachen-Multicarts** (4B-002, 4B-004, 8B-002, die 31-in-1-Module) starten das eigene Menü des Moduls statt Satorus Auswahl.
- **Unlizenzierte Module**: Rocman X Gold + 4 in 1, 31 in 1 (Rocman X) und Final Robot starten. Der Multi-Patcher wandelt Zelda Shi Kong Zhi Zhang (GGB-81) um und teilt Shu Ma Bao Long Zhuan Ji 10 in 1 in seine Spiele.
- **Ton**: Der GBA tastet die Game-Boy-Kanäle mit 262 kHz statt 32 kHz ab, schnelles Rauschen faltet sich nicht mehr in ein hartes Knistern zurück (Münzgeräusch von Kaeru no Tame ni Kane wa Naru).

**Behoben**
- Vollbild:
  - NBA Jam 2001 (Spieler und Ball, wenn jedes Bild gezeichnet wird) und Godzilla – The Series / Monster Wars (Godzillas Beine): Sprites, die das Spiel während der Zeilen schreibt, fehlten. Monster Wars braucht dafür im Vollbild etwa 4,6 % mehr GBA-Zeit.
  - Alone in the Dark – The New Nightmare: Nach einem Szenenwechsel kamen einige Bilder in den Farben einer einzigen Zeile.
  - Die Palettenfolgen auf einmal und die Paletten von Zeile 0 blieben in jedem gezeichneten Bild in einem falschen Zustand.
- Moorhuhn 2: schwarzer Himmel und schwarze Lücken im Gras beim Wischübergang nach einer Runde (Fenster beginnt mitten in der Zeile, GBC, LCDC-Bit 0 gelöscht).
- STAT-Interrupt: kein Interrupt im HBlank einer Zeile, in der LY=LYC die Leitung schon hoch hält. Mary-Kate & Ashley – Crush Course zeigte Striche durch die Texte und falsche Farbtöne in jedem Bild.
- Lucky Luke (Normalbild): Der Held war bei vielen Posenwechseln ein Bild lang zerrissen.
- Super Game Boy:
  - Spiele für mehrere Spieler: Der nächste Controller kommt bei jedem Anstieg von P15, wie beim SGB. Gamera – Daikai Jukuchuu Kessen zählte Tasten doppelt und landete im Pausenmenü; SameSuites command_mlt_req_1_incrementing besteht jetzt.
  - Farbbereiche, Paletten und Rahmen, die bei gescrolltem Bild gesendet werden, werden ab der Zelle bei SCX/SCY gelesen (Dragon Ball Z – Gokuu Gekitouden: Die Gesichter im Textfeld waren in der Grundpalette).
- Spieleliste: # & und " in einem Namen wurden als Blöcke gezeichnet.

**Satoru-Multi-Patcher 1.3**
- Fünf Sprachen (English, Deutsch, Español, Français, Italiano), gewählt mit Chips neben den Designs; ohne Wahl gilt die Sprache des Systems.
- Das Fenster wird für jede Sprache neu angeordnet: Jeder Text bekommt die Zeilen, die er braucht, das Fenster ist 800 statt 640 Pixel breit, die Spieleliste zeigt bis zu 9 statt 3 Zeilen.
- Ein Name für jedes Spiel einer Sammlung (siehe oben); auf der Kommandozeile `--name "Name"` hinter einem Spiel. `-h`/`--help` zeigt die Bedienung.

**Bekannte Probleme**
- Im Sammlungstest gesehen und offen, alle wie in v1.0: Uchuu Senkan Yamato (zerwürfelte Kacheln in der Cockpit-Szene), Xin Feng Shen Bang (bleibt bei „TEST SRAM ERROR“ stehen), Mary-Kate & Ashley Pocket Planner (eine Störzeile in einem Hi-Colour-Foto im Vollbild), Le Mans 24 Hours / Test Drive Le Mans (Sprite- und HUD-Farben).

**Hinweise**
- Test-ROMs: 213 von 916 bestanden (v1.02: 212).
- Jede Änderung wurde mit dem Build davor über die Test-ROMs und eine Spielesammlung verglichen, im Normalbild und im Vollbild, mit mGBAs Game-Boy-Kern als Referenz.

### Satoru v1.02 (10.12.2026)

Eine Wartungsversion: zwei Fehler aus Hardwaretests, zwei weitere Arten unlizenzierter Module und entfernter Altcode.

**Behoben**
- Schnellspeichern (R halten, Select drücken) und Schnellladen (R halten, Start drücken) im Vollbild: Das Bild blieb kaputt, bis das Menü geöffnet wurde (gemeldet auf GBA und Nintendo DSi mit EverDrive GBA Pro, Pokémon Crystal Clear). Beide verlassen jetzt erst das Vollbild und starten es danach wieder, wie das Menü.
- Satoru-Rahmen im Menü ausgeschaltet, während er zu sehen war (etwa nach einem Neustart mit eingeschaltetem Rahmen): Der Menütext war dort abgeschnitten, wo das Spielbild liegt (gefunden auf dem GBA mit The Legend of Zelda: Link's Awakening). Ausschalten macht den Rahmen jetzt schwarz; ab dem nächsten Neustart ist er ganz weg.

**Neu**
- Li-Cheng-Mapper: Tezhong Budui 2 – Jidi (Unl) läuft (MBC5, der Schreibzugriffe auf $2101–$2FFF ignoriert). Der Multi-Patcher lässt ein solches ROM ganz, statt es auf die 64 KB aus seinem Kopf zu kürzen.
- Multi-Patcher: Sintax-Werte für Kou Dai Yao Guai – Bai Jin Ban, Spider-Man 3 (Movie Version, E) und Jing Ling Wang III. Zhen San Guo Wu Shuang 2 und Shu Ma Bao Long – Shui Jing Ban II standen schon in der Tabelle: gepatcht zeigen alle fünf dieselben Bilder wie mGBA.

**Entfernt**
- Der Multiboot-Code (Menükacheln Link und MBoot): Er war seit Beginn in jedem Build abgeschaltet und ließ sich nicht mehr bauen.

**Hinweise**
- Test-ROMs: 212/916, unverändert.
- Jede Änderung über alle Spiele der Sammlung mit dem Build davor verglichen: Tempo und Bilder unverändert außer Tezhong Budui 2, das jetzt läuft.

### Satoru v1.01 (09.12.2026)

Eine Wartungsversion mit Fehlerbehebungen aus dem Test der Spielesammlung und der Test-ROMs.

**Behoben**
- Vollbild:
  - NBA Jam 2001 zeigte keine Spieler (Sprites, die das Spiel schreibt, während das Bild gezeichnet wird); im Spiel läuft es jetzt auch etwas schneller (62,7/63,1 → 64,3/65,1 % der vollen Geschwindigkeit);
  - das Fenster von Game-Boy-Spielen bekam die Sprite-Farben statt der Hintergrundfarben: Platz und Publikum von Top Rank Tennis waren blau und weiß, das POW/CATCH-Feld von Magnetic Soccer blau;
  - The Legend of Zelda: Link's Awakening: Link war zwei Bilder lang zerrissen, wenn er sich beim Laufen drehte (Schild heben, Schwert ziehen); das Spiel lädt seine Sprites erst ganz am Ende der Bildpause, nach Links neuen Bildteilen.
- Timer: DIV und TIMA liefen 0,65 % zu schnell (SameSuite div_write_trigger besteht jetzt; rtc3test misst eine Sekunde als 992,5 ms statt 985,3 ms).
- HBlank-DMA: Eine gestoppte Übertragung liest sich in FF55 jetzt als gestoppt.
- Super Game Boy: Die Bildschirmausblendung, die Farbe 0 zeigt, zeigte Schwarz (Harvest Moon GB blitzte zwischen den Bildschirmen schwarz).
- Pac-In-Time (E) hängt nicht mehr beim ersten Druck auf Start.
- Das Laden eines Spielstands leert jetzt die ganze Liste ausstehender VRAM-Übertragungen (die letzten Einträge behielten die des laufenden Spiels).

**Hinweise**
- Test-ROMs: 212/916 (v1.0: 211/916).
- Timer-, HBlank-DMA- und Vollbild-Fixes jeweils über alle 3.270 Spiele der Sammlung mit dem Build davor verglichen: Geschwindigkeit innerhalb des Messrauschens unverändert; Bilder unterscheiden sich nur im Zeitpunkt (der Timer-Fix verschiebt Übergänge und Zufallswerte), kein Anzeigefehler.
- Werkzeuge (tools/gbtest): `gbtrace` im Harness schreibt eine GB-Befehlsspur von Satoru mit Bild und Zeile; `poke` in gbref schreibt ein Byte des GB-Speichers.

### Satoru v1.0 (08.12.2026)

Die erste stabile Version: Das Vollbild zeichnet nur noch, was sich geändert hat, der CPU-Kern ist schneller, und Fehler aus dem Test der ganzen Spielesammlung sind behoben.

**Schneller**
- **Vollbild** zeichnet nur noch die Zeilen neu, die sich geändert haben: Schreibt ein Spiel Kacheln oder Maps, während das Bild gezeichnet wird, nur die Zeilen, die sie zeigen; Sprites nur in den Zeilen der Sprites, die sich bewegt haben; eine Statusleiste unter dem Fenster nicht mehr wegen des Scrollens dahinter; eine per DMA neu gesendete Map nur, wenn sich eine Zelle geändert hat. Beispiele (GBA-Zeit je Game-Boy-Bild): Harvest Moon 2 −29 %, Cardcaptor Sakura – Tomoeda Shougakkou Daiundoukai −9 %, Kirby Tilt 'n' Tumble −18 % (96,9 → 100 % des vollen Tempos), Pokémon Polished Crystal beim zeilenweisen Zeichnen −40 %. Über 2.945 Spiele im Vollbild: −4,4 % im Mittel.
- **CPU-Kern**: `LD A,(nnnn)` und `LD (nnnn),A` greifen direkt auf das WRAM zu, `JR` prüft nicht mehr bei jedem Sprung, ob er den 64-KB-Adressraum verlässt, ein nicht genommenes `JR cc`, `RET`/`RETI` und `DEC` brauchen weniger Befehle, HBlank-STAT und die Prüfung des Zeilen-Interrupts tun je Zeile weniger.

**Behoben**
- Vollbild:
  - Zeile 0 zeigte ein älteres Bild (Robopon, Bear in the Big Blue House, Hamster Paradise 4, SD Gundam Gaiden, Xenon 2, Donkey Kong Country und weitere);
  - veraltete Zeilen in Akumajou Special, Razor Freestyle Scooter, Prince of Persia (E) und in der Statusleiste von Pokémon Pinball;
  - fehlende Sprites in Hugo – Black Diamond Fever;
  - ein verirrter Bildpunkt in Zeile 54 nach dem Speichern (Pokémon Polished Crystal, Fuurai no Shiren GB2);
  - Frogger 2 in falschen Farben oder weiß;
  - Beetlejuice blieb in den blassen Farben einer Überblendung.
- Donkey Kong 2001: Der Ortsname auf der Weltkarte wurde doppelt übereinander gezeichnet (Spritegröße mitten im Bild umgeschaltet).
- Shengui Diguo Zhi Emo Cheng (Unl) blieb nach dem Intro weiß.
- `IF` behält nur seine fünf Interrupt-Bits (blargg halt_bug).
- GB-Code, der über $FFFF hinausläuft, geht bei $0000 weiter.
- Die grauen Strichmarken oben links auf SuperChis Prime und EZ-Flash Omega DE mit dem DSSMM-Plugin (Pokémon Trading Card Game), gemeldet von Merkin.

**Bekannte Probleme**
- In einigen Spielen kostet das Vollbild je Bild mehr GBA-Zeit als in v0.99-rc1, läuft aber weiter mit vollem Tempo: Galaga & Galaxian, Choplifter III, Tiger Woods PGA Tour 2000. Antz Racing verliert etwa 1 % Tempo.
- Sachen 4 in 1 / 8 in 1 im Vollbild: Die Uhrziffern in der Statusleiste können 1–2 Bilder zu spät erscheinen.
- EverDrive GBA Pro: noch kein Neigungssensor für Satoru (siehe README).

**Hinweise**
- Vollbild mit dem Build vor diesen Änderungen verglichen, über 2.945 + 323 Spiele der Sammlung, im normalen Betrieb und mit erzwungenem zeilenweisem Zeichnen: kein Lauf fehlgeschlagen; Tempo im Mittel 99,05 → 99,20 %.

### Satoru v0.99-rc1 (05.12.2026)

Der letzte Release Candidate vor 1.0: Kompatibilität und Tempo, dazu ein paar Ergänzungen im Menü.

**Neu**
- **Kachel Uhr** im Hauptmenü, sichtbar bei Spielen mit Uhr (MBC3 wie Pokémon Gold/Silber/Kristall, HuC-3, TAMA5): zeigt die Uhr des Spiels, ändert sie Feld für Feld, übernimmt die Uhr des GBA-Moduls, stellt sie um eine Stunde, einen Tag oder eine Woche weiter, setzt sie auf 0 und speichert sie. Vor *Speichern* erreicht nichts das Spiel. Der Schalter *GBA-Uhr nutzen* lässt die Uhr des Spiels nicht mehr der Uhr des GBA-Moduls folgen.
- **Anzeige -> Design**: zehn Farbsätze fürs Menü (Satoru, Berry, Indigo, Glacier, Arctic, Lime, Sunset, Onyx, Gold, Classic). Hoch/Runter zeigt ein Design sofort, A behält es, B geht zurück. Wird im Spielstand gespeichert.
- **Einstellungen -> Satoru-Rahmen**: ein Rahmen mit dem Satoru-Logo um das Bild von Spielen ohne eigenen Super-Game-Boy-Rahmen (Normalbild; ab Werk aus).
- **Spielauswahl** (mehrere Spiele auf dem Modul) im Stil des Spielmenüs, mit dem Satoru-Logo.
- **Ladebild**, während *Auto-SGB-Rahmen* den Rahmen eines Game-Boy-Color-Spiels einsammelt: kein Ton und kein Flackern des SGB-Durchlaufs mehr, und er ist schneller vorbei.
- **Satoru-Multi-Patcher 1.1**:
  - macht aus 32 weiteren Sintax-Modulen (Raubkopie-Module mit verschlüsseltem Mapper, etwa Donkey Kong 5, Digimon Yellow Jade, Pokémon Sapphire, Super Robot War X, Zhen San Guo Wu Shuang 2) normale ROMs, die Satoru ausführt;
  - übernimmt ein MBC5-ROM, das größer ist als sein Header angibt, ganz und mit der richtigen Größe (Bokujou Monogatari GB2 (Unl));
  - macht aus einem größeren ROM unter einem Header „nur ROM, 32 KB“ ein MBC1-Spiel (Captain Knick-Knack (Sachen)).

**Schneller**
- Warteschleifen vieler Spiele beenden die Zeile, statt Befehl für Befehl zu laufen: LY-, STAT- und HRAM-Abfragen in weiteren Formen, Verzögerungsschleifen (`dec bc / ld a,b / or c / jr nz`, R-Type DX), die 16-Bit-Multiplikationsschleife (Microsoft Puzzle Collection, Puzzled, Logical), Joypad-Abfragen. Beispiele (GBA-Zeit je Game-Boy-Bild): Ice Age −56 %, Catz/Dogz −42 %, Missile Command (E) (CGB) −42 %, Konami GB Collection Vol.3 −57 bis −64 %.
- Spielspezifische Warteschleifen: Qix Adventure (E) 73 → 100 % des vollen Tempos, The Flintstones – Burgertime in Bedrock 76 → 100 %, Elmo in Grouchland (E) 88 → 100 %, Grand Theft Auto (E) Menüs 80 → 94 %, Knockout Kings, Bomberman Max, Doki x Doki (auch Dondoko-tou, Sylvanian Families 3), Konami Winter Games, Golden Goal; Cruis'n Exotica und David Beckham Soccer dividieren in einem Schritt.
- Vollbild: Hi-Colour-Palettenbilder nehmen die schnellen Wege (The Fish Files und New Addams Family 49 → 100 %, Alone in the Dark 48–59 → 75–98 %, Intro von Tomb Raider 42 → 89 %), und ein langes Bild kostet die folgenden nichts mehr (RoboCop 84 → 100 %, Der König der Löwen 84 → 98–100 %).
- *Auto-SGB-Rahmen*: 34 GBC-Spiele, die nie einen Rahmen senden, starten sofort im GBC-Modus, 24, die ihn spät senden, bekommen mehr Zeit.

**Behoben**
- Digimon 2 und Digimon 4 (Unl) starten (8-KB-ROM-Bänke ihres Mappers); Chong Wu Xiao Jing Ling (Unl) startet.
- Asteroids und Centipede von ModRetro starten: Der CGB/AGB-Modus beginnt mit den Registern, die das Boot-ROM des GBC hinterlässt.
- Densha de Go! 2: ROMs über 4 MB (MBC5-Bänke ab 256).
- HBlank-DMA kopiert mit der ROM-Bank und VRAM-Bank ihres Starts: Soreike! Anpanman, Logical, Dragon Tales, Alfred's Adventure, The Little Mermaid II.
- Die Hi-Colour-Filmszenen von The Jungle Book (verwürfelte Farben in zwei Bildern).
- Statusleisten aus Sprites, die im VBlank vor einer zweiten OAM-DMA geladen werden (Chiki Chiki Machine Mou Race, Le Mans 24 Hours).
- 4x4 World Trophy und Test Drive Off-Road 3: schwarzes Bild beim Rennstart, fehlende Gegner-Trucks (Sprites, die während der Zeilen geschrieben werden).
- Shin Nihon Pro Wrestling hing am Logo (Zeitverhalten der seriellen Übertragung).
- Madden '95 im Vollbild: Das SGB-Standbild hält jetzt das Bild.

**Hinweise**
- Test-ROMs: 210/916, wie v0.91-rc1 (kein Test hat sein Ergebnis geändert).
- Spieletest: 2.110 Spiele, je 20.000 Bilder im Normalbild und im Vollbild, verglichen mit dem vorigen Test-Build: gleiches Tempo (±0,01 % im Mittel), im Normalbild kein Bild verändert, im Vollbild 8 Bilder nur zeitlich versetzt.

### Satoru v0.91-rc1 (03.12.2026)

**Neu**
- **Satoru-Multi-Patcher 1.0**: der ROM Builder unter neuem Namen und mit eigener Versionsnummer (Programm für Windows, Linux, macOS; die Dateien heißen `satoru-multi-patcher_1.0_...`), jetzt mit Reitern:
  - *ROM patchen*: wendet Patches in IPS, EBP, BPS, UPS, xdelta, BDF, APS (GBA und N64), RUP, PPF und Paper Mario Star Rod an, auf Wunsch einen zweiten obendrauf (etwa die Übersetzung eines Hacks); korrigiert danach die Prüfsummen im Game-Boy-Header.
  - *Spielstände*: bringt den Spielstand eines Spiels zwischen Satoru und normalen Spielständen hin und her (Emulatoren, EverDrive GB, Modul-Lesegeräte, Goomba), wie `tools/satorusave.py`.
  - Eine Größengrenze je Patch-Format, änderbar im *Fortgeschrittenenmodus* mit Warnung.

**Geändert**
- **Spielcode `SATR` in jedem Build** (bisher: `GMBC`, der Code von Goomba Color, und `RTCX` im EverDrive-Build). Den eigenen EverDrive-Testbuild mit `SATR` gibt es nicht mehr. Wo ein Emulator oder eine Flashkarte den Speichertyp über den Spielcode erfährt (mGBA: `[override.GMBC]`), braucht der Eintrag jetzt `SATR`. `make GAMECODE=XXXX` baut weiterhin mit einem eigenen Code.

**Entfernt**
- Die Browser-Seite des ROM Builders (`satoru-rom-builder.html`): Der Satoru-Multi-Patcher kann alles, was sie konnte, und mehr.

**Behoben**
- Die Palette *Pea Soup* fiel beim nächsten Start des Spiels auf Graustufen zurück (Issue #1).
- Ungültige Opcodes (D3, DB, DD, E3, E4, EB, EC, ED, F4, FC, FD) halten die CPU jetzt an, wie auf der Hardware.
- Game-Boy-Color-Spiele starten mit weißen Farbpaletten, wie nach dem Boot-ROM des Game Boy Color.

**Hinweise**
- Test-ROMs: 210/916 (v0.9-rc1: 206): Jetzt bestehen auch intr_timing (Mooneye und wilbertpol), ei_delay_halt (SameSuite) und ei-halt (AGE).

### v0.9-rc1 (29.11.2026)

Der erste Release-Kandidat auf dem Weg zu 1.0: Ab jetzt geht es um Stabilität, nicht um neue Funktionen. Bitte meldet alles, was in v0.32.0 lief und jetzt nicht mehr.

**Neu**
- **ROM Builder**: erstellt das spielbare ROM (Satoru + eure Spiele) ohne Kommandozeile. Als Seite für den Browser (`tools/rombuilder/satoru-rom-builder.html`, läuft auch offline) und als Programm für Windows (mit Fenster), Linux und macOS (siehe Downloads).

**Schneller**
- Austin Powers - Oh Behave!: 83,8 -> 87,8 % Tempo (Vollbild 79,0 -> 82,4 %). Das Spiel liest den LCD-Status abwechselnd an fünf Stellen; Satoru merkt sich jetzt sechs statt vier.
- Thunderbirds: 80,7 -> 84,0 % (Vollbild 63,1 -> 65,2 %). Seine Palettenschreibzugriffe während des Zeilenaufbaus laufen jetzt aus schnellem Speicher.
- Sabrina - The Animated Series: Zapped!: 96,4 -> 97,8 % (Vollbild 92,1 -> 93,3 %).

**Behoben**
- Sachen 4B-008: Captain Knick-Knack startete sich direkt nach dem Titelbild neu. Folgt auf EI ein RET, läuft das RET jetzt wie auf der Hardware vor einem anstehenden Interrupt.

**Hinweise**
- Test-ROMs: 206/916, wie bisher. Spielstände älterer Versionen werden unverändert übernommen.
- Versionsnummern: Nach v0.32.0 zählt die Nummerierung auf 1.0 zu; v0.9-rc1 ist neuer als v0.32.0.
- Das Windows-Programm ist noch nicht signiert: Windows zeigt beim ersten Start „Unbekannter Herausgeber“.

**Downloads**

| Datei | Für |
|---|---|
| `satoru_v0.9-rc1.gba` | alle Flash-Module |
| `satoru_v0.9-rc1_everdrive.gba` | EverDrive GBA (Spielcode RTCX) |
| `satoru_v0.9-rc1_everdrive_SATR.gba` | EverDrive GBA mit Spielcode SATR – Testbuild |
| `satoru_v0.9-rc1_ezo.gba` | EZ-Flash Omega |
| `satoru_v0.9-rc1_ezode.gba` | EZ-Flash Omega Definitive Edition |
| `satoru_v0.9-rc1_superchis.gba` | SuperChis / SuperCard (SuperFW) – Testbuild |
| `satoru_v0.9-rc1_rumble.gba` | Module mit Rumble über GPIO-Pin 3 |
| `satoru_v0.9-rc1_batteryless_carts.gba` | Repro-Module mit SRAM, aber ohne Batterie |
| `satoru-rom-builder_v0.9-rc1_windows.zip` | ROM Builder für Windows |
| `satoru-rom-builder_v0.9-rc1_linux_x64.tar.gz` | ROM Builder für Linux (x64) |
| `satoru-rom-builder_v0.9-rc1_linux_arm64.tar.gz` | ROM Builder für Linux (ARM64) |
| `satoru-rom-builder_v0.9-rc1_macos_intel.tar.gz` | ROM Builder für macOS (Intel) – noch nicht ausprobiert |
| `satoru-rom-builder_v0.9-rc1_macos_arm.tar.gz` | ROM Builder für macOS (Apple Silicon) – noch nicht ausprobiert |

**Bekannte Probleme**
- In Spielen, die viel scrollen, ist das Vollbild weiterhin langsamer als der Normalmodus: Normal ist dort die schnellere Wahl.
- European Super League läuft mit 77 % Tempo (Vollbild 69 %).
- Noch nicht auf echter Hardware getestet: Multiboot (MBoot) mit dem neuen Menü und das Flash-Schreiben des Batteryless-Builds. Rückmeldungen willkommen (siehe README).

### v0.32.0 (29.11.2026)

**Neu**
- Sachen-Multicarts: Die 4-in-1-Module 4B-001 bis 4B-009 und das 8-in-1 werden jetzt gefunden und starten. Ihr verschlüsselter Header, die Bankumschaltung und das Boot-Logo, das sie prüfen, werden behandelt.

**Behoben**
- Nach dem Zurückschalten von einem Vollbildmodus auf Normal (L+Links) zeigte das Bild falsche Kacheln (Shantae, Donkey Kong Country, Moorhuhn 2, Alice im Wunderland).
- Auto-Ruhe: Die gespeicherte Einstellung wirkt jetzt nach dem Einschalten. Vorher schlief die GBA immer nach 5 Minuten, auch wenn 30min oder AUS gewählt war.
- Auto-Ruhe ist jetzt AUS, bis du sie einschaltest. Auf manchen Konsolen mit IPS-Display- oder LED-Umbau können die Tasten die GBA nicht aus dem Ruhemodus wecken: dort Auto-Ruhe auf AUS lassen und Ruhe nicht benutzen.

**Hinweise**
- Test-ROMs: 206/916, wie bisher. Spielstände älterer Versionen werden unverändert übernommen; eine früher gespeicherte Auto-Ruhe-Zeit gilt jetzt wirklich.

**Downloads**

| Datei | Für |
|---|---|
| `satoru_v0.32.0.gba` | alle Flash-Module |
| `satoru_v0.32.0_everdrive.gba` | EverDrive GBA (Spielcode RTCX) |
| `satoru_v0.32.0_everdrive_SATR.gba` | EverDrive GBA mit Spielcode SATR – Testbuild |
| `satoru_v0.32.0_ezo.gba` | EZ-Flash Omega |
| `satoru_v0.32.0_ezode.gba` | EZ-Flash Omega Definitive Edition |
| `satoru_v0.32.0_superchis.gba` | SuperChis / SuperCard (SuperFW) – Testbuild |
| `satoru_v0.32.0_rumble.gba` | Module mit Rumble über GPIO-Pin 3 |
| `satoru_v0.32.0_batteryless_carts.gba` | Repro-Module mit SRAM, aber ohne Batterie |

**Bekannte Probleme**
- Sachen 4B-008: Captain Knick-Knack startet sich immer wieder neu; die anderen drei Spiele laufen.
- In Spielen, die viel scrollen, ist das Vollbild weiterhin langsamer als der Normalmodus: Normal ist dort die schnellere Wahl.
- Noch nicht auf echter Hardware getestet: die Helligkeit der Menükacheln über dem abgedunkelten Spiel, das Flash-Schreiben des Batteryless-Builds, die Multiboot-Builds mit dem neuen Menü.

### v0.31.0 (29.11.2026)

**Neues Hauptmenü**
- Das Hauptmenü besteht jetzt aus zwei Seiten mit Kacheln, jede mit Bild und Namen: Links/Rechts gehen von Kachel zu Kachel und auf die andere Seite, Hoch/Runter wechseln die Reihe, A öffnet eine Kachel, B schließt das Menü. Hinter den Kacheln liegen die bekannten Menüs.
- Neues Menü **Tasten** (Dauerfeuer A und B, A/B tauschen); die Kacheln Palette und Sprache wirken sofort.
- In allen Menüs stellen Links/Rechts einen Wert jetzt zurück und vor (vorher: 10 Einträge springen). In der Palettenliste kehrt B zur bisherigen Palette zurück, A übernimmt die neue.
- Der Paletteneditor liegt um das Spielbild herum, das Spiel bleibt beim Bearbeiten sichtbar.
- Menüschrift: i und j haben ihren Punkt; Palettennamen passen in die Zeile. Der Vollbild-Hinweis beim Öffnen von Anzeige entfällt.

**Schneller**
- Vollbild: Zeilen ohne Sprites werden übersprungen, wenn sich nur die Sprites ändern, geänderte Kacheln in den Maps werden schneller gefunden, das fertige Bild wird aus schnellem Speicher kopiert und die Zeilenregister werden nicht mehr doppelt geschrieben. 41 Spiele, jedes 2. Bild gezeichnet: GBA-Auslastung im Median -3,7 %, Donkey Kong Country -18 %, Pokémon Pinball -13 %, Super Mario Land -7 %, Zelda Oracle of Ages -7 %, Hugo -6 %, die Pokémon-Spiele -4 bis -5 %.
- Normalmodus: Ein Bild, dessen Zeilenregister denen des vorigen gleichen, wird nicht noch einmal geschrieben (Median -1,4 %, Link's Awakening DX -5 %).
- Warteschleifen, die Satoru jetzt erkennt und überspringt: Tomb Raider (alle vier Fassungen; 71 -> 89 % Tempo), Les Visiteurs (86 -> 99 %, Vollbild 74 -> 97 %), Penta Dragon und Aretha II (Vollbild).
- Spielspezifisch: Heroes of Might and Magic (79 -> 94 %), Popeye (J) (77 -> 100 %), Dragon Warrior III (GBA-Auslastung -15 %).
- MBC1: Dieselbe Banknummer erneut zu schreiben baut die Speicherzuordnung nicht mehr neu auf; Yu-Gi-Oh! Duel Monsters (J) 87 -> 99 %.
- HDMA-Statusabfragen laufen aus schnellem Speicher: Donkey Kong Country -8 %, Das große Krabbeln -6 %, Atlantis -5 %, Hugo -4 % GBA-Auslastung.

**Behoben**
- Vollbild: Das Laufband von Mario Tennis wurde verschoben und doppelt gezeichnet.
- Vollbild 4:3 und 10:9 blieben in einigen Fällen schwarz, in denen Vollbild das Bild zeigte.

**Hinweise**
- Test-ROMs: 206/916, wie bisher. Spielstände älterer Versionen werden unverändert übernommen.
- 47 Spiele liefen je 10.000 Bilder gegen v0.30.1 (normal und Vollbild): keines langsamer, keines hängt.
- Spiele, die davon abhängen, wie schnell die GBA arbeitet (European Super League u. a.), können bei gleichen Tasten einen anderen Verlauf nehmen. Das ist kein Fehler.

**Downloads**

| Datei | Für |
|---|---|
| `satoru_v0.31.0.gba` | alle Flash-Module |
| `satoru_v0.31.0_everdrive.gba` | EverDrive GBA (Spielcode RTCX) |
| `satoru_v0.31.0_everdrive_SATR.gba` | EverDrive GBA mit Spielcode SATR – Testbuild |
| `satoru_v0.31.0_ezo.gba` | EZ-Flash Omega |
| `satoru_v0.31.0_ezode.gba` | EZ-Flash Omega Definitive Edition |
| `satoru_v0.31.0_superchis.gba` | SuperChis / SuperCard (SuperFW) – Testbuild |
| `satoru_v0.31.0_rumble.gba` | Module mit Rumble über GPIO-Pin 3 |
| `satoru_v0.31.0_batteryless_carts.gba` | Repro-Module mit SRAM, aber ohne Batterie |

**Bekannte Probleme**
- Nach dem Zurückschalten von einem Vollbildmodus auf Normal (L+Links oder Anzeige -> Bild) kann das Bild falsche Kacheln zeigen (Shantae, Donkey Kong Country, Moorhuhn 2).
- In Spielen, die viel scrollen, ist das Vollbild weiterhin langsamer als der Normalmodus: Normal ist dort die schnellere Wahl.
- Noch nicht auf echter Hardware getestet: die Helligkeit der Menükacheln über dem abgedunkelten Spiel, das Flash-Schreiben des Batteryless-Builds, die Multiboot-Builds mit dem neuen Menü.

### v0.30.1 (29.11.2026)

**Vollbild deutlich schneller**
- Das Vollbild zeichnet jetzt nur noch neu, was sich geändert hat: Zeilen mit unveränderten Registern, Kacheln, Maps und Sprites bleiben stehen; Kacheln und Maps, die ein Spiel unverändert erneut schreibt, oder eine reine Palettenänderung zeichnen das Bild nicht mehr neu; eine Zeile wird nur noch sofort gezeichnet, wo das Spiel währenddessen Kacheln schreibt.
- 58 Spiele, je 10.000 Bilder (Auto): im Mittel 94,9 % Tempo (v0.30.0: 89,7 %), 41 davon in Echtzeit (v0.30.0: 28). Auslastung der GBA, Auto: Beach'n Ball 185 -> 88 %, Die Schlümpfe 208 -> 124 %, Link's Awakening DX 81 -> 36 %, Pokémon Gold 85 -> 64 %, Polished Crystal 80 -> 56 %, Donkey Kong Country 100 -> 83 %.
- Normalmodus: VRAM-Schreibzugriffe, die nichts ändern, markieren keine Kacheln mehr als geändert (Pokémon etwas schneller).

**ROMs mit Kopierer-Header**
- Ein Game-Boy-ROM mit dem 512-Byte-Header eines Kopierers davor startet jetzt wie ohne ihn (Battle Arena Toshinden, FIFA Soccer '97, Home Alone 2, Mini 4 Boy in manchen Sammlungen), auch wenn das Menü eines EverDrive oder EZ-Flash es lädt; vorher zeigte Satoru „No ROMs found“.

**Hinweise**
- Test-ROMs: 206/916, wie bisher. Spielstände älterer Versionen werden unverändert übernommen.
- Einige Spiele hängen davon ab, wie schnell die GBA arbeitet (European Super League, Batman of the Future u. a.): Mit dem schnelleren Code können sie bei gleichen Tasten einen anderen Verlauf nehmen als in v0.30.0. Das ist kein Fehler.
- Die Credits nennen Lesserkumas Goomba-Color-Fork als Quelle des batterielosen Speicherns.

**Downloads**

| Datei | Für |
|---|---|
| `satoru_v0.30.1.gba` | alle Flash-Module |
| `satoru_v0.30.1_everdrive.gba` | EverDrive GBA (Spielcode RTCX) |
| `satoru_v0.30.1_everdrive_SATR.gba` | EverDrive GBA mit Spielcode SATR – Testbuild |
| `satoru_v0.30.1_ezo.gba` | EZ-Flash Omega |
| `satoru_v0.30.1_ezode.gba` | EZ-Flash Omega Definitive Edition |
| `satoru_v0.30.1_superchis.gba` | SuperChis / SuperCard (SuperFW) – Testbuild |
| `satoru_v0.30.1_rumble.gba` | Module mit Rumble über GPIO-Pin 3 |
| `satoru_v0.30.1_batteryless_carts.gba` | Repro-Module mit SRAM, aber ohne Batterie |

**Bekannte Probleme**
- In Spielen, die viel scrollen, ist das Vollbild weiterhin langsamer als der Normalmodus (Donkey Kong Country, Beach'n Ball, Pooh's Hunny Safari, Dukes of Hazzard): Normal ist dort die schnellere Wahl.
- Batteryless-Build: Das Schreiben auf einen echten Flash-Chip ist auf Hardware noch nicht getestet.

### v0.30.0 (28.11.2026)

**Neu: drei weitere Modultypen**
- **MBC7** – Kirby Tilt 'n' Tumble und Command Master, mit Neigungssensor und EEPROM-Spielstand. Das Steuerkreuz neigt den Game Boy (allmählich, wie der Sensor), B gibt einen Stoß (Kirby springt), und mit gehaltenem R bekommt das Spiel das Steuerkreuz (Kirby schaut sich um). In Command Master umgekehrt: das Steuerkreuz geht ans Spiel, R + Steuerkreuz neigt.
- **MBC6** – Net de Get - Minigame @ 100 startet; Menüs und Minispiele laufen, das Cart-RAM wird gespeichert. Der Flash für über den Mobile Adapter geladene Minispiele liest sich leer.
- **TAMA5** – Tamagotchi 3 mit Uhr: das Tamagotchi bleibt im Spielstand erhalten, und die Uhr holt beim Einschalten anhand der Uhr des GBA-Moduls nach, falls es eine hat.

**Neu: Build für Repro-Module ohne Batterie**
- `satoru_v0.30.0_batteryless_carts.gba` legt das GBA-SRAM zusätzlich im Flash-ROM des Moduls ab und kopiert es beim Einschalten zurück. Er schreibt beim Öffnen und Schließen des Menüs (mit Nachfrage: A ja, B nein), nach einem Quicksave sowie bei Ruhemodus, Neustart und Beenden, jeweils nur wenn sich etwas geändert hat. Select+Hoch+B beim Einschalten startet ohne den Spielstand.
- Flash-Erkennung und -Schreiben stammen aus Lesserkumas Goomba-Color-Fork. Die anderen Builds enthalten diesen Code nicht und sind unverändert.

**Neu: Bildmodus Vollbild 10:9**
- **Anzeige -> Bild -> Vollbild 10:9**: die eigene Form des Game Boy, 177x160 in der Mitte, in beide Richtungen gleich skaliert.

**Tasten**
- **Select+L** öffnet das Menü (zuerst L halten, dann sieht das Spiel kein Select). L+R öffnet es nicht mehr.
- **L+Links** schaltet sofort zum nächsten Bildmodus (Normal, Vollbild, Vollbild 4:3, Vollbild 10:9).
- Der Vollbild-Hinweis erscheint jetzt einmal beim Öffnen der Anzeige, „Weiter mit A“ steht weiter unten.

**Schneller**
- Satoru erkennt mehr Warteschleifen (Abfrage eines HRAM-Bytes, von LY, STAT oder dem Joypad) und beendet die Zeile sofort, statt sie durchlaufen zu lassen. Normalmodus, je 10.000 Bilder: Babe and Friends 81 -> 100 %, Casper 88 -> 99 %, Rugrats 88 -> 98 %, Die Maus 74 -> 95 %, Doug 88 -> 95 %, F1 Championship Season 2000 85 -> 95 %, Evel Knievel 82 -> 92 %, Toy Story Racer 80 -> 90 %, 3D Pocket Pool 69 -> 82 %.

**Fehlerbehebungen**
- Quickload in Game-Boy-Spielen (ohne Color) schaltete doppeltes Tempo ein und blendete bei $D000 eine falsche RAM-Bank ein: Tamagotchi 3 startete nach jedem Quickload neu, in Pokémon Rot kamen die Figuren mit falschen Farben zurück.
- Spanischer Vollbild-Hinweis: Komma statt Semikolon (die Schrift hat keines).

**Hinweise**
- Test-ROMs: 206/916, wie bisher. Spielstände älterer Versionen werden unverändert übernommen.

**Downloads**

| Datei | Für |
|---|---|
| `satoru_v0.30.0.gba` | alle Flash-Module |
| `satoru_v0.30.0_everdrive.gba` | EverDrive GBA (Spielcode RTCX) |
| `satoru_v0.30.0_everdrive_SATR.gba` | EverDrive GBA mit Spielcode SATR – Testbuild |
| `satoru_v0.30.0_ezo.gba` | EZ-Flash Omega |
| `satoru_v0.30.0_ezode.gba` | EZ-Flash Omega Definitive Edition |
| `satoru_v0.30.0_superchis.gba` | SuperChis / SuperCard (SuperFW) – Testbuild |
| `satoru_v0.30.0_rumble.gba` | Module mit Rumble über GPIO-Pin 3 |
| `satoru_v0.30.0_batteryless_carts.gba` | Repro-Module mit SRAM, aber ohne Batterie – **neu** |

**Bekannte Probleme**
- Batteryless-Build: Das Schreiben auf einen echten Flash-Chip ist auf Hardware noch nicht getestet – bitte melden, wie es auf eurem Modul läuft.
- MBC7: Stärke und Tempo der Neigung wurden nur im Emulator abgestimmt; der Neigungssensor des EverDrive GBA Pro wird noch nicht genutzt. Wo Command Master die Neigung nutzt, ist nicht geprüft.

### v0.20.2 (28.11.2026)

Enthält auch v0.20.1, das als Bugfix ohne Release-Notes erschienen ist.

**Neu: eigene Paletten**
- **Anzeige -> Palette -> Eigene 1-3**: drei eigene Paletten am Ende der Palettenliste. A öffnet einen Editor mit den Farben für Hintergrund, Sprites 1 und Sprites 2 (je vier): Mit dem Steuerkreuz eine Farbe wählen, A ändert sie (Links/Rechts: Rot, Grün, Blau; Hoch/Runter: 0-31, gehalten wiederholt). Wie sonst in der Anzeige ist der Hintergrund schwarz, und das Spiel blendet nach jeder Änderung 2 Sekunden lang ein.
- Eine neue Palette beginnt als Kopie der vorher gezeigten; jede Änderung wird im Spielstand gespeichert.

**Paletten pro Spiel** (seit v0.20.1)
- Eine von Hand gewählte Palette bleibt jetzt für dieses Spiel erhalten (für die letzten 8 Spiele), auch nach Neustart und nach dem Ausschalten. Vorher brachte jeder Neustart die automatische Palette zurück, und nach dem Einschalten galt die zuletzt gewählte Palette für das Spiel, das gerade startete. Wer wieder die automatische Palette wählt, entfernt den Eintrag.

**Menü** (seit v0.20.1)
- Der Menüpunkt, der Satoru verlässt, heißt jetzt „Beenden“ (vorher „Zurueck“, was nach „zurück ins Spiel“ klang).

**Hinweise**
- Die Einstellungen im Spielstand werden dafür 112 Bytes größer; Spielstände älterer Versionen werden automatisch übernommen.
- Test-ROMs: 206/916, wie in v0.20.

**Downloads**

| Datei | Für |
|---|---|
| `satoru_v0.20.2.gba` | alle Flashmodule |
| `satoru_v0.20.2_everdrive.gba` | EverDrive GBA (Spielcode RTCX) |
| `satoru_v0.20.2_everdrive_SATR.gba` | EverDrive GBA mit Spielcode SATR – Testbuild |
| `satoru_v0.20.2_ezo.gba` | EZ-Flash Omega |
| `satoru_v0.20.2_ezode.gba` | EZ-Flash Omega Definitive Edition |
| `satoru_v0.20.2_superchis.gba` | SuperChis / SuperCard (SuperFW) – Testbuild |
| `satoru_v0.20.2_rumble.gba` | Module mit Rumble über GPIO-Pin 3 |

**Bekannte Einschränkungen**
- Eigene Paletten und Paletten pro Spiel gelten für Game-Boy-Spiele ohne eigene Farben; GBC-Spiele und SGB-Spiele, die ihre Farben selbst senden, behalten diese.
- Hi-Colour-Spiele (The Fish Files, Deadly Skies, The New Addams Family) laufen mit etwa 57-60 %.
- Das Vollbild wird per Software gezeichnet; viele Spiele laufen damit unter voller Geschwindigkeit (im Mittel 81 %).
- Rayman 2 läuft mit etwa 92 %, die Rennen von LEGO Racers mit etwa 85 %.
- Polished Crystal zeigte in einem von 83 Testszenarien nach etwa 31.000 Bildern seinen Fehlerbildschirm (Stack); die Ursache ist noch offen.
- Die Menüschrift hat keine Umlaute und Akzente, daher sind die Übersetzungen ohne sie geschrieben.
- Für größtmögliche Datensicherheit ein Modul mit 64 KB SRAM verwenden. Bitte wichtige Spielstände sichern.

### v0.20 (28.11.2026)

**Das Wichtigste**
- Viele Spiele, die bisher langsam liefen, laufen jetzt mit voller oder fast voller Geschwindigkeit: Satoru erkennt mehr der Schleifen, in denen Spiele auf eine Bildzeile, einen Bildmodus oder ein HDMA warten, und überspringt das Warten.
- Neue Bildeinstellung **Vollbild 4:3**; **Gestreckt** entfällt.
- Sieben Spiele, die abstürzten, hängen blieben oder falsche Bilder zeigten, laufen jetzt (siehe Behoben).
- 224 Spiele liefen je 10.000 Bilder im Normalmodus und im Vollbild neben mGBAs Game-Boy-Kern: Keines hängt. Mittleres Tempo 94 % im Normalmodus, 81 % im Vollbild.

**Bild**
- **Anzeige -> Bild -> Vollbild 4:3**: das Vollbild im Format 4:3 (213x160), mittig mit schwarzen Rändern an den Seiten. Gleiches Tempo wie Vollbild.
- **Gestreckt** (160x160) wurde entfernt; Vollbild und Vollbild 4:3 ersetzen es. Eine gespeicherte Einstellung „Gestreckt“ startet als Normal.
- Mehrere OAM-DMAs in einem Bild zeigen ihre Sprites in Bändern, jeweils auf den Zeilen, für die sie geladen wurden.
- Der Vollbild-Hinweis hat jetzt einen ganz schwarzen Hintergrund und bleibt mindestens 2 Sekunden stehen, bevor A ihn schließt.

**Schneller** (Normalmodus, dieselben Spielszenen vorher und nachher)
- Bibi Blocksberg 82 -> 100 %, Dracula 83 -> 100 %, Pooh and Tigger's Hunny Safari 77 -> 100 %, Disneys Tarzan 74 -> 100 %, Flipper & Lopaka 81 -> 98 %, Benjamin Blümchen 84 -> 97 %, Gold and Glory 83 -> 97 %, Gremlins 85 -> 97 %, Montezuma's Return 72 -> 97 %.
- Donkey Kong Country 82 -> 96 %, Rugrats: Typisch Angelica 74 -> 96 %, Supreme Snowboarding 68 -> 95 %, Antz World Sportz 71 -> 91 %, Tom and Jerry in Mouse Attacks 65 -> 87 %.
- Casper 43 -> 84 %, Babe and Friends 43 -> 76 %, Pokémon Prism 55 -> 69 %, Ottifanten 54 -> 63 %.
- Hi-Colour-Spiele: The New Addams Family 42 -> 61 %, The Fish Files 38 -> 56 %, Alone in the Dark: The New Nightmare 51 -> 60 %.
- Im Vollbild zum Beispiel: Bibi Blocksberg 68 -> 90 %, Dracula 73 -> 92 %, Donkey Kong Country 64 -> 80 %, Rugrats 60 -> 79 %, Tarzan 60 -> 78 %, Pokémon Silber 81 -> 88 %.
- Etwas langsamer: LEGO Racers im Vollbild 85 -> 81 %, Das große Krabbeln (A Bug's Life) im Vollbild 87 -> 86 %, Alfred's Adventure 77 -> 76 %.

**Behoben**
- Fort Boyard stürzte gleich beim Start ab.
- Montezuma's Return blieb kurz nach Beginn des ersten Levels hängen.
- A Bug's Life blieb ab dem ersten Level weiß.
- Extreme Ghostbusters hatte ab Level 2 falsche Farben (grüner Himmel, blaue Ziegel).
- Rugrats: Typisch Angelica konnte minutenlang schwarz bleiben.
- Mortal Kombat 4: Die Kämpfe zeigten ein weißes Spielfeld.
- Moorhuhn 2: Zeit, Punkte und Patronen fehlten; kurze Tastendrücke wurden manchmal nicht erkannt.
- Vollbild: Die Sprites und der Statusbildschirm von Shantae, der Held von Dragon Warrior III, die Moorhühner in Moorhuhn 2 und die Kämpfer in Mortal Kombat 4 werden angezeigt; Pokémon Trading Card Game hängt nicht mehr beim Start; Zelda DX blitzt nicht mehr mit dem alten Bild auf; solange ein Spiel sein LCD ausgeschaltet hat, ist das Bild weiß (Pokémon Pinball beim Laden).

**Getestet**
- 224 Game-Boy- und Game-Boy-Color-Spiele, je 10.000 Bilder, Normalmodus und Vollbild: Keines hängt. Am langsamsten sind die Hi-Colour-Spiele The Fish Files (57 %), Deadly Skies (57 %) und The New Addams Family (60 %).
- Pokémon Polished Crystal: 83 Szenarien mit bis zu 60.000 Bildern (etwa 21 Stunden Spielzeit je Modus), im Mittel 98 % im Normalmodus und 89 % im Vollbild. Die dabei geschriebenen Spielstände laden in mGBA.
- Test-ROMs: 206/916, wie in v0.15a.

**Downloads**

| Datei | Für |
|---|---|
| `satoru_v0.20.gba` | alle Flashmodule |
| `satoru_v0.20_everdrive.gba` | EverDrive GBA (Spielcode RTCX) |
| `satoru_v0.20_everdrive_SATR.gba` | EverDrive GBA mit Spielcode SATR – Testbuild |
| `satoru_v0.20_ezo.gba` | EZ-Flash Omega |
| `satoru_v0.20_ezode.gba` | EZ-Flash Omega Definitive Edition |
| `satoru_v0.20_superchis.gba` | SuperChis / SuperCard (SuperFW) – Testbuild |
| `satoru_v0.20_rumble.gba` | Module mit Rumble über GPIO-Pin 3 |

**Bekannte Einschränkungen**
- Hi-Colour-Spiele wie The Fish Files, Deadly Skies und The New Addams Family laufen im Normalmodus mit etwa 57-60 %.
- Das Vollbild wird per Software gezeichnet: Viele Spiele laufen damit unter voller Geschwindigkeit (im Mittel 81 %). Sprite-Effekte pro Zeile werden im Vollbild nicht dargestellt.
- Anspruchsvolle GBC-Spiele mit doppeltem CPU-Takt laufen teils etwas unter voller Geschwindigkeit (Rayman 2: etwa 92 %).
- Die Rennen von LEGO Racers laufen mit etwa 85 % Geschwindigkeit.
- Polished Crystal: In einem der 83 Testszenarien zeigte das Spiel nach etwa 31.000 Bildern seinen eigenen Fehlerbildschirm (Stack), während mGBA weiterlief. Die Ursache ist noch nicht bekannt.
- Die Menüschrift hat keine Umlaute und Akzente, daher sind die Übersetzungen ohne sie geschrieben.
- Für größtmögliche Datensicherheit ein Modul mit 64 KB SRAM verwenden. Bei 32 KB nach dem Speichern im Spiel einige Sekunden warten, bevor ausgeschaltet wird.
- Bitte wichtige Spielstände sichern.

### v0.15a (27.11.2026)

**Neu: Vollbild**
- **Anzeige -> Bild -> Vollbild**: das Game-Boy-Bild über den ganzen GBA-Bildschirm (240x160). Es wird per Software gezeichnet und doppelt gepuffert (kein Bildreißen). Beim Einschalten weist ein Hinweis darauf hin, dass nur einige Spiele damit flüssig laufen.
- Geschwindigkeit im Vollbild (gemessen in Intros und Titelbildern): Tetris, LEGO Racers, Gex, Croc 100 %; Rayman 2 etwa 99 %; Mickey's Racing Adventure etwa 94 %; Pokémon Kristall etwa 87 %; Croc 2 etwa 81 %; Pokémon Blau etwa 80 %; Pokémon Gold etwa 77 %; Polished Crystal in der Oberwelt etwa 70 %.
- **Vollbild, Bilder/s: Auto / 60 / 30 / 20 / 15**: wie oft das Vollbild ein Bild zeichnet. Auto: jedes 2. Bild, solange das Spiel mithält, jedes 4., wenn es zurückliegt. Weniger Bilder lassen dem Spiel mehr Zeit.
- **Vollbild, Zeilenpal.: AN / AUS** (standardmäßig an): Farben, die sich von Zeile zu Zeile ändern, wie im Normalmodus. Die Logos von LEGO Racers, das Intro von Mickey's Racing Adventure und die Zwischensequenzen von Croc 2 sehen jetzt aus wie auf echter Hardware. Aus: höchstens zwei Farbsätze pro Bild.

**Menü**
- Neuer letzter Punkt **Credits**: die Personen und Projekte, auf denen Satoru aufbaut. „von Excalica“ steht jetzt oben neben dem Logo.

**Behoben**
- `tools/satorusave.py`: Wurde ein Spielstand mit Uhr (Pokémon Gold/Silber/Kristall und Hacks) in eine GBA-Speicherdatei ohne Einstellungen importiert, stand der Spielmodus auf „GB“. Reine GBC-Spiele wie Polished Crystal stürzten dann auf ihren Fehlerbildschirm ab. Neue Einstellungen bekommen jetzt Satorus Standardwerte.

**Downloads**

| Datei | Für |
|---|---|
| `satoru_v0.15a.gba` | alle Flashmodule |
| `satoru_v0.15a_everdrive.gba` | EverDrive GBA (Spielcode RTCX) |
| `satoru_v0.15a_everdrive_SATR.gba` | EverDrive GBA mit Spielcode SATR – Testbuild |
| `satoru_v0.15a_ezo.gba` | EZ-Flash Omega |
| `satoru_v0.15a_ezode.gba` | EZ-Flash Omega Definitive Edition |
| `satoru_v0.15a_superchis.gba` | SuperChis / SuperCard (SuperFW) – Testbuild |
| `satoru_v0.15a_rumble.gba` | Module mit Rumble über GPIO-Pin 3 |

**Bekannte Einschränkungen**
- Anspruchsvolle GBC-Spiele mit doppeltem CPU-Takt laufen teils etwas unter voller Geschwindigkeit (Rayman 2: etwa 94 %).
- Das Vollbild wird per Software gezeichnet: Viele Spiele laufen damit unter voller Geschwindigkeit (siehe oben). Sprite-Effekte pro Zeile werden im Vollbild nicht dargestellt.
- Die Rennen von LEGO Racers laufen mit etwa 85 % Geschwindigkeit.
- Die Menüschrift hat keine Umlaute und Akzente, daher sind die Übersetzungen ohne sie geschrieben.
- Für größtmögliche Datensicherheit ein Modul mit 64 KB SRAM verwenden. Bei 32 KB nach dem Speichern im Spiel einige Sekunden warten, bevor ausgeschaltet wird.
- Alpha-Version: Bitte wichtige Spielstände sichern.

### v0.14a (27.11.2026)

**Neu: automatische Farben für Game-Boy-Spiele**
- Game-Boy-Spiele starten jetzt in Farbe, passend zum Spiel wie auf einem echten Super Game Boy:
  1. die eigene Super-Game-Boy-Palette des Spiels (26 Titel, z. B. Tetris 3-A, Super Mario Land 1-F, Link's Awakening 1-E, Metroid II 4-G), erkannt am Titel im Spiel, damit sind alle Versionen und Regionen abgedeckt;
  2. sonst die Palette, die Nintendo Power für das Spiel empfohlen hat (21 Titel, z. B. Contra: The Alien Wars, NBA Jam, Mortal Kombat II, Space Invaders);
  3. sonst die Game-Boy-Color-Palette des Spiels (nur Nintendo-Spiele, wie auf dem Game Boy Color);
  4. sonst die Super-Game-Boy-Standardpalette 1-A, wie auf einem echten Super Game Boy. Kein Spiel startet mehr in Graustufen.
- Spiele mit eigenen Super-Game-Boy-Farben (z. B. Pokémon Rot/Blau) senden diese weiterhin selbst. Jede Palette lässt sich weiterhin von Hand wählen.

**Menü**
- Die Menüschrift hat einen schwarzen Hintergrund und bleibt über dem Spiel lesbar.
- Anzeige-Einstellungen: Das Menü ist schwarz; nach einer Änderung (Palette, Gamma, Farben) blendet das Spiel 2 Sekunden lang ein und zeigt das Ergebnis.
- Die Palettenliste ist in Seiten aufgeteilt: Links/Rechts blättert um.

**Behoben**
- Mit Super-Game-Boy-Rahmen (z. B. Pokémon Blau) schienen Teile des Rahmens durch das schwarze Menü.

**Downloads**

| Datei | Für |
|---|---|
| `satoru_v0.14a.gba` | alle Flashmodule |
| `satoru_v0.14a_everdrive.gba` | EverDrive GBA (Spielcode RTCX) |
| `satoru_v0.14a_everdrive_SATR.gba` | EverDrive GBA mit Spielcode SATR – Testbuild |
| `satoru_v0.14a_ezo.gba` | EZ-Flash Omega |
| `satoru_v0.14a_ezode.gba` | EZ-Flash Omega Definitive Edition |
| `satoru_v0.14a_superchis.gba` | SuperChis / SuperCard (SuperFW) – Testbuild |
| `satoru_v0.14a_rumble.gba` | Module mit Rumble über GPIO-Pin 3 |

**Bekannte Einschränkungen**
- Anspruchsvolle GBC-Spiele mit doppeltem CPU-Takt laufen teils etwas unter voller Geschwindigkeit (Rayman 2: etwa 94 %).
- Die Rennen von LEGO Racers laufen mit etwa 85 % Geschwindigkeit.
- Die Menüschrift hat keine Umlaute und Akzente, daher sind die Übersetzungen ohne sie geschrieben.
- Für größtmögliche Datensicherheit ein Modul mit 64 KB SRAM verwenden. Bei 32 KB nach dem Speichern im Spiel einige Sekunden warten, bevor ausgeschaltet wird.
- Alpha-Version: Bitte wichtige Spielstände sichern.

### v0.13a (27.11.2026)

**Behoben**
- **LEGO Racers** blieb beim Start auf dem Logo hängen.
- **LEGO Racers:** Im Rennen hatten Himmel, Wolken, Straße und Statusleiste falsche Farben. Palettenschreibzugriffe, während das Bild gezeichnet wird, werden jetzt wie auf echter Hardware ignoriert.

**Schneller**
- **LEGO Racers:** Rennen von etwa 70 % auf etwa 85 % Geschwindigkeit.
- **Mickey's Racing Adventure:** Die Oberwelt von 60 % auf volle Geschwindigkeit.

**Getestet**
- **Gex – Enter the Gecko** läuft mit voller Geschwindigkeit. Hinweis: Die Logos am Anfang lassen sich nur mit der **B-Taste** weiterschalten. A und Start reagieren dort nicht; das Spiel verhält sich auf echter Hardware genauso.
- **Mickey's Racing Adventure:** Intro, Menüs, Zwischensequenzen, Oberwelt und Speichern funktionieren. Rennen sind noch nicht getestet.
- Test-ROMs: 206 von 916 bestanden, wie bisher.

**Downloads**

| Datei | Für |
|---|---|
| `satoru_v0.13a.gba` | alle Flashmodule |
| `satoru_v0.13a_everdrive.gba` | EverDrive GBA (Spielcode RTCX) |
| `satoru_v0.13a_everdrive_SATR.gba` | EverDrive GBA mit Spielcode SATR – Testbuild |
| `satoru_v0.13a_ezo.gba` | EZ-Flash Omega |
| `satoru_v0.13a_ezode.gba` | EZ-Flash Omega Definitive Edition |
| `satoru_v0.13a_superchis.gba` | SuperChis / SuperCard (SuperFW) – Testbuild |
| `satoru_v0.13a_rumble.gba` | Module mit Rumble über GPIO-Pin 3 |

**Bekannte Einschränkungen**
- Anspruchsvolle GBC-Spiele mit doppeltem CPU-Takt laufen teils etwas unter voller Geschwindigkeit (Rayman 2: etwa 94 %).
- Die Rennen von LEGO Racers laufen mit etwa 85 % Geschwindigkeit.
- Die Menüschrift hat keine Umlaute und Akzente, daher sind die Übersetzungen ohne sie geschrieben.
- Für größtmögliche Datensicherheit ein Modul mit 64 KB SRAM verwenden. Bei 32 KB nach dem Speichern im Spiel einige Sekunden warten, bevor ausgeschaltet wird.
- Alpha-Version: Bitte wichtige Spielstände sichern.

### v0.12a (27.11.2026)

**Behoben**
- **Pokémon Kristall** (deutsch, japanisch *Crystal* und weitere Versionen) blieb nach dem Copyright-Bild schwarz hängen. Das kam mit dem Rayman-2-Fix aus v0.11-alpha: Der VBlank-Interrupt erreichte das Spiel nicht mehr.
- **Croc** blieb nach *Start Game* schwarz hängen (gleiche Ursache).
- **Croc 2:** Die Wasserkante am unteren Bildrand fehlte oder saß zu tief.
- **Pokémon Polished Crystal:** Auf den Statusseiten der Pokémon verdeckte ein Fenster die Texte zu Erfahrung, Fähigkeit und Item.
- **32 KB GBA-SRAM** (Standard in mGBA, manche Flashmodule): Spiele mit 32 KB Cart-RAM, die es sehr oft ein- und ausschalten, etwa Polished Crystal bei *New Game*, blieben schwarz stehen, weil der Auto-Save jedes Mal den ganzen Spielstand packte. Jetzt wird gepackt, sobald das Spiel das Cart-RAM eine halbe Sekunde ausgeschaltet lässt.

**Geändert**
- Der HBlank-Interrupt kommt jetzt im HBlank der Zeile statt am Anfang der nächsten Zeile, wie auf echter Hardware. Das behebt die Bildeffekte oben, und die Statusleiste von Rayman 2 funktioniert weiter. Test-ROMs: 206 von 916 bestanden (vorher 205); etwas schneller (−0,14 % Rechenzeit).

**Sonstiges**
- Satoru steht jetzt unter der GPL (Version 2 oder später), siehe `LICENSE`.
- Die README gibt es auf Englisch, Deutsch, Spanisch, Französisch und Italienisch.

**Downloads**

| Datei | Für |
|---|---|
| `satoru_v0.12a.gba` | alle Flashmodule |
| `satoru_v0.12a_everdrive.gba` | EverDrive GBA (Spielcode RTCX) |
| `satoru_v0.12a_everdrive_SATR.gba` | EverDrive GBA mit Spielcode SATR – Testbuild |
| `satoru_v0.12a_ezo.gba` | EZ-Flash Omega |
| `satoru_v0.12a_ezode.gba` | EZ-Flash Omega Definitive Edition |
| `satoru_v0.12a_superchis.gba` | SuperChis / SuperCard (SuperFW) – Testbuild |
| `satoru_v0.12a_rumble.gba` | Module mit Rumble über GPIO-Pin 3 |

**Bekannte Einschränkungen**
- Anspruchsvolle GBC-Spiele mit doppeltem CPU-Takt laufen teils etwas unter voller Geschwindigkeit (Rayman 2: etwa 94 %).
- Die Menüschrift hat keine Umlaute und Akzente, daher sind die Übersetzungen ohne sie geschrieben.
- Für größtmögliche Datensicherheit ein Modul mit 64 KB SRAM verwenden. Bei 32 KB nach dem Speichern im Spiel einige Sekunden warten, bevor ausgeschaltet wird.
- Alpha-Version: Bitte wichtige Spielstände sichern.

### v0.11-alpha (26.11.2026)

**Behoben**
- **Rayman 2 – The Great Escape:** Am Levelanfang fehlte die Statusleiste, und nach dem Verlust eines Lebens war das ganze Bild zerstört. Das Spiel teilt das Bild mit einem HBlank-Interrupt in der letzten sichtbaren Zeile; Satoru hat diesen Interrupt einen Frame zu spät ausgelöst, nach dem VBlank-Interrupt. Jetzt kommt er zuerst, wie auf echter Hardware. Rayman 2 stimmt jetzt an allen getesteten Prüfpunkten mit dem Referenz-Emulator (mGBA) überein.

**Neu**
- **Build für SuperChis / SuperCard** (`satoru_v0.11-alpha_superchis.gba`) für Module mit SuperFW. **Testbuild:** vorerst identisch mit dem Standard-Build (Uhr wird erkannt, Spielcode GMBC). Auf dem Modul ist er noch nicht getestet, Rückmeldungen sind sehr willkommen. In SuperFW *Save to SD* im Ingame-Menü oder *Direct-Save* verwenden, damit der Spielstand auf die SD-Karte kommt.

**Sonstiges**
- Das Menü zeigt die neue Versionsnummer (v0.11-alpha).

Keine Änderung bei den Test-ROMs (916), Geschwindigkeit unverändert (+0,07 %, im Rauschen).

**Downloads**

| Datei | Für |
|---|---|
| `satoru_v0.11-alpha.gba` | alle Flashmodule |
| `satoru_v0.11-alpha_everdrive.gba` | EverDrive GBA (Spielcode RTCX) |
| `satoru_v0.11-alpha_everdrive_SATR.gba` | EverDrive GBA mit Spielcode SATR – Testbuild |
| `satoru_v0.11-alpha_ezo.gba` | EZ-Flash Omega |
| `satoru_v0.11-alpha_ezode.gba` | EZ-Flash Omega Definitive Edition |
| `satoru_v0.11-alpha_superchis.gba` | SuperChis / SuperCard (SuperFW) – Testbuild |
| `satoru_v0.11-alpha_rumble.gba` | Module mit Rumble über GPIO-Pin 3 |

**Bekannte Einschränkungen**
- Anspruchsvolle GBC-Spiele mit doppeltem CPU-Takt laufen teils etwas unter voller Geschwindigkeit (Rayman 2: etwa 94 %).
- Die Menüschrift hat keine Umlaute und Akzente, daher sind die Übersetzungen ohne sie geschrieben.
- Für größtmögliche Datensicherheit ein Modul mit 64 KB SRAM verwenden. Bei 32 KB nach dem Speichern in Pokémon einige Sekunden warten, bevor ausgeschaltet wird.
- Alpha-Version: Bitte wichtige Spielstände sichern.

### v0.1-alpha

Erste Alpha, auf dem Code von MiGoomba und Jagoomba Color (siehe *Woher die Funktionen stammen* in der README). Aus MiGoomba: Speichern direkt ins SRAM ohne Menü und die Rumble-Routine. Aus Jagoomba Color und MiGoomba: die EZ-Flash-Builds. Außerdem enthalten: Auto-Save, vollständige MBC3-Uhr, Speichermodus für das japanische Pokémon Kristall, SGB-Farbbereiche, GBC-LCD-Farben, gestrecktes Bild und der EverDrive-Build. Neu in Satoru: das neue Menü mit 5 Sprachen.

---

## Español

Satoru se basa en Goomba, Goomba Color, Jagoomba Color y MiGoomba; lo que viene de ellos figura en el README en *De dónde vienen las funciones*. Las notas de abajo describen lo que cambió en Satoru.

### Satoru v2.0a (2026-12-30)

Esta versión corrige tres fallos de v2.0. Todo lo demás sigue como estaba: el menú, la velocidad, las partidas y los estados.

> [!CAUTION]
> **Satoru-Multi-Patcher v2.0a va con Satoru v2.0a.** El traductor solo acepta los archivos del emulador de esta versión, así que crea de nuevo los juegos traducidos si quieres jugarlos con v2.0a. Los que ya hayas creado siguen funcionando, solo que sin estas correcciones.
>
> **Haz una copia de tu partida del GBA (`.sav`) antes del primer arranque.** Las partidas y los estados de v2.0 siguen funcionando. Tu flashcart los encuentra por el nombre del archivo, así que ponle al archivo nuevo el nombre del anterior.
>
> **Los juegos traducidos terminan ahora en `-tl`** (de *translated*, traducido), por ejemplo `Juego-tl.gba`. Así los distingues de los juegos sin traducción, y los dos pueden estar juntos. Ponle el nombre nuevo también a la partida: `Juego.sav` pasa a ser `Juego-tl.sav`. Si no, parecerá que la partida ha desaparecido.
>
> **EverDrive GBA Pro:** activa Tilt para Satoru en el EverDrive solo con `satoru_v2.0a_everdrive_pro_tilt_experimental.gba`. Con cualquier otro build dañaría las partidas guardadas.
>
> **SuperChis y SuperCard (SuperFW): ¿sustituyes un archivo anterior de Satoru por uno con el mismo nombre?** Ábrelo en SuperFW sin iniciarlo, pulsa R dos veces (*Opciones de parcheo*) y ejecuta *Patch-Engine*. Si no, SuperFW mete los parches antiguos en el archivo nuevo y la pantalla se queda en blanco. Vale también para un juego que hayas creado de nuevo. Con un nombre de archivo nuevo, SuperFW pregunta por sí mismo por los parches: responde **Sí**.

**Corregido**
- **Cuelgues en juegos que cambian sus colores en mitad de la imagen:** Sanrio Timenet - Kako Hen y Mirai Hen (Japón, también Rev 1), Marvin Strikes Back! (EE. UU.), WCW Mayhem (EE. UU., Europa) y Nakayoshi Cooking Series 1 (Japón) podían colgarse, y en SuperChis y SuperCard también el primer Tamagotchi (todas las versiones) y, con su traducción, Puzz Loop (Japón) y Heroic Sword. Ahora funcionan.
- **Imagen incorrecta después de cargar un estado:** algunos juegos copian sus gráficos poco a poco mientras se dibuja la imagen. Si cargabas un estado justo en ese momento, después quedaban mal partes de la imagen, por ejemplo en A Bug's Life y NHL 2000. Está corregido para todos los juegos.
- **Bloqueo al encender:** según el menú del flashcart, Satoru podía quedarse parado al arrancar en cuanto había una partida en el cartucho. Ahora arranca sin importar lo que el menú deje en la memoria.

**Conviene saber**
- **Satoru como plugin en la EZ-Flash Omega o la Omega DE:** ¿un juego de 4 MB como Shantae muestra allí una pantalla en blanco? Entonces usa como plugin `satoru_v2.0a_ezo_plugin.gba` (Omega) o `satoru_v2.0a_ezode_plugin.gba` (Omega DE). Los dos son solo para eso, no para el Multi-Patcher. Copia el archivo en `/SYSTEM/PLUG` de la tarjeta SD, como `gbc.gba` para los juegos `.gbc` y otra vez como `gb.gba` para los `.gb`. Solo funciona con el kernel *SimpleLight*. Todos los pasos: [guía (en inglés)](docs/EZ-Flash_Plugin.md). [Cuéntanos](https://github.com/Excalica/Satoru/issues), por favor, si te funciona. Inicia Pokémon Cristal (Japón) solo como `.gba`, no como plugin: con el mismo archivo de guardado, el plugin sobrescribe la partida de la `.gba`.
- **Pokémon Rojo, Verde y Azul (Japón) y Pokémon Verde (EE. UU.):** también en SuperChis y SuperCard, apaga solo cuando el mensaje de guardado haya **desaparecido**. En los demás juegos de rol de Pokémon, la partida ya está allí en la tarjeta SD cuando el juego dice que ha guardado. Para eso, el juego tiene que ejecutarse como `.gba` con *Guardado-Directo*.
- Todas las demás notas de v2.0 siguen siendo válidas: [Satoru v2.0](https://github.com/Excalica/Satoru/releases/tag/v2.0).

**También en esta versión: SuperFW 0.24 Satoru Edition** (`superfw-0.24-satoru-edition-chis.fw`)

Una versión no oficial del firmware SuperFW con Satoru v2.0a incluido. Elige en SuperFW un archivo `.gb` o `.gbc` y se inicia en Satoru.
- **Solo para la SuperChis (ChisCart).** No la instales en ningún otro cartucho, tampoco en una SuperCard SD o Lite.
- **Probada solo brevemente en hardware real.** Haz antes una copia de tu tarjeta SD y cuéntanos cómo se comporta, tanto lo bueno como lo malo.
- Instálala solo con la batería de la consola llena y no apagues mientras tanto.
- Tus partidas están en `JUEGO.satoru.sav` y pasan a la tarjeta SD la próxima vez que enciendas. Si se corta la corriente mientras el firmware las escribe, no se pierden: el siguiente arranque termina de escribirlas. Un `JUEGO.sav` que ya exista se importa en el primer arranque y se queda como está.
- **Si la pila del cartucho está agotada, el firmware ya no sobrescribe tu partida de la tarjeta SD con la memoria vacía.** SuperFW muestra entonces «Battery empty? Kept the SD save». Solo se pierde lo que aún no estaba en la tarjeta SD. Esto vale solo para el Satoru integrado.
- **Los juegos se inician ahora correctamente desde la lista de juegos recientes** (*ROMs recientes*). Hasta ahora, con los juegos de Game Boy y los de los demás emuladores, SuperFW cargaba la entrada de encima y usaba para ella el archivo de guardado del juego elegido.
- Código fuente (GPL): [github.com/Excalica/superfw](https://github.com/Excalica/superfw/tree/satoru), rama `satoru`.

### Satoru v2.0 (2026-12-28)

Esta versión corrige lo que aún fallaba en la XMas Edition. Cargar un estado ya no cuelga ningún juego, el guardado es más seguro, la pantalla completa muestra muchas menos imágenes partidas y casi todos los fallos de imagen de la última lista de fallos conocidos han desaparecido. El menú tiene casillas nuevas y cada diseño tiene tres bordes propios.

▶ **Vídeo:** [Satoru v2.0 en YouTube](https://youtu.be/r56jp-irHPw) (26 minutos, en inglés)

> [!CAUTION]
> **Satoru-Multi-Patcher v2.0 va con Satoru v2.0.** Desde ahora los dos tienen siempre el mismo número de versión, y una corrección lleva una letra detrás: v2.0a, v2.0b. El traductor solo acepta los archivos del emulador de esta versión, así que crea de nuevo los juegos traducidos.
>
> **Haz una copia de tu partida del GBA (`.sav`) antes del primer arranque** y conserva la versión anterior.
>
> **EverDrive GBA Pro:** activa Tilt para Satoru en el EverDrive solo con `satoru_v2.0_everdrive_pro_tilt_experimental.gba`. Con cualquier otro build dañaría las partidas guardadas. Este build es experimental. Úsalo solo en el Satoru Multi-Patcher, y solo para los juegos con sensor de inclinación: Kirby Tilt 'n' Tumble (USA), Koro Koro Kirby (Japón) y Command Master (Japón).
>
> **SuperChis y SuperCard (SuperFW): esta versión solo se ha probado brevemente en hardware real (SuperChis Prime).** Haz antes una copia de tu tarjeta SD, por favor, y [cuéntanos](https://github.com/Excalica/Satoru/issues) qué funciona bien y qué no.
>
> **SuperChis y SuperCard (SuperFW): antes de cambiar de tarjeta SD o de modificar sus archivos en el PC, enciende la consola una vez y espera a que aparezca la lista de archivos de SuperFW.** Sin *Guardado-Directo*, tu última partida no está en el `.sav` hasta entonces.
>
> **SuperChis y SuperCard (SuperFW): ¿sustituyes un archivo anterior de Satoru por uno con el mismo nombre?** Ábrelo en SuperFW sin iniciarlo, pulsa R dos veces (*Opciones de parcheo*) y ejecuta *Patch-Engine*. Si no, SuperFW mete los parches antiguos en el archivo nuevo y la pantalla se queda en blanco. Vale también para un juego que hayas creado de nuevo. Con un nombre de archivo nuevo, SuperFW pregunta por sí mismo por los parches: responde **Sí**.
>
> **¿Ya jugabas con Satoru y en la tarjeta SD aún no hay un `.sav` con ese nombre?** Entonces tus partidas solo están en la memoria con pila del cartucho, y SuperFW la borra en el primer arranque normal. Pásalas antes a la tarjeta SD, con cada uno de tus archivos de Satoru, antes de iniciar uno de ellos como siempre:
> 1. Después de *Patch-Engine* (o de **Sí**), pon en *Opciones de parcheo* el *Tipo guardado* en *SRAM*. Pulsa L (*Opciones de carga*) y pon *Carga partida* en *Manual*. Puede que ahí ponga *Reset*, y eso borra tus partidas. Pon *Guardar partida* en *Al reiniciar*.
> 2. Pulsa L otra vez, elige *Cargar ROM de GBA* y sal de Satoru con *Salir*. SuperFW escribe el `.sav`.
> 3. Desde el siguiente arranque (*Tipo guardado: Guardado-Directo*) cada partida va sola a la tarjeta SD.
>
> **Si actualizas desde v1.1 o anterior:** lee también las notas de v1.11 más abajo (nueva clave de las partidas).

**Nuevo**
- **Satoru pregunta antes de que un estado sustituya una partida**: si la partida del cartucho no es la del estado, pregunta antes de cargarlo, también al arrancar con *Cargar estado auto*. También pregunta antes de borrar o sustituir un estado. *Preguntar al cargar*, en *Opción*, desactiva la pregunta al cargar a mano, en el menú y con R+Start. R+Select guarda sin preguntar. (Las dos combinaciones están desactivadas hasta que las actives en la última línea de los menús *Guardar* y *Cargar*.)
- **Menú**: casillas nuevas, con una placa propia para cada diseño, también para el navideño, y tres bordes Satoru por diseño (*Imagen*, *Borde Satoru*).
- **Ya no aparece el saludo** que salía al abrir el menú por primera vez. El diseño navideño sigue en la lista; una instalación nueva empieza con el diseño «Satoru».
- **Game Boy Wars 3** necesita 128 KB para su partida y Satoru tiene 32 KB para ella. Te avisa en cada arranque.
- **Una carpeta entera de una vez**: Satoru-Multi-Patcher hace una ROM propia de cada juego de una carpeta y de todas sus subcarpetas, con su traducción si la hay. Elige *Carpeta entera* en *Crear ROM*. Puedes pararlo y seguir más tarde, y una lista te dice qué ha sido de cada juego. Descomprime antes los archivos ZIP. Su ventana tiene el nuevo aspecto del menú de Satoru.
- **SuperChis y SuperCard (SuperFW):** las partidas van directamente a la tarjeta SD (*Guardado-Directo*) mientras sigues jugando. Si la consola se apaga mientras se escribe una, queda la partida anterior o la nueva, nunca una mezcla. *Salir* usa los pasos propios de la SuperCard. ChisCart ha donado cartuchos para probar Satoru. ¡Gracias!
- **SuperChis y SuperCard (SuperFW):** con *Sí*, SuperFW adaptaba también algunos valores dentro de 18 juegos, porque parecen código de GBA. En Shrek - Fairy Tale Freakdown un solo golpe quitaba casi toda la energía, y en Zelda - Oracle of Ages y Oracle of Seasons algunas animaciones se quedaban quietas. Satoru restaura esos valores al iniciar el juego.
- **Herramientas de guardado:** `tools/satorusave.py` y el Satoru Multi-Patcher aceptan ahora también los archivos `.sav` de 128 KB que crea SuperFW.

**Guardado**
- **Cargar un estado ya no cuelga ningún juego.** Están corregidos Bubsy II, Legend of Prince Valiant, WWF Superstars 2, The Jungle Book, Spirou, Game & Watch Gallery 2, Mogu Mogu Gombo y Nokia 3310. En una prueba con más de 200 juegos y 200 cargas en cada uno en plena partida no se colgó ninguno.
- Chou Gals! y Mobile Golf conservan sus partidas. GB Harobots y Bouken! Dondoko-tou las conservan desde el primer arranque, sin abrir el menú.
- Con el cartucho casi lleno, un estado solo se crea si después también se puede cargar. Si no, Satoru lo dice.
- Con el cartucho lleno, Satoru podía colgarse al guardar por sí solo, y en pantalla completa la imagen desaparecía después de la pregunta por el espacio. Las dos cosas están corregidas.
- Las partidas de los hacks de Pokémon están en el cartucho antes de que el juego diga que ha guardado.
- Pokémon Puzzle Challenge y Pokémon de Panepon: una partida interrumpida está en el cartucho tras un segundo más o menos, también con el *Autoguardado* desactivado.
- Pokémon Cristal (Japón), solo en un cartucho de 64 KB, no tiene estados; ahora el menú lo dice.
- Wizardry Gaiden 3 borra ahora su memoria también en el cartucho cuando arranca por primera vez.
- *Salir* ya no lleva a una pantalla vacía en algunos juegos, y «Guardando...» ya no se queda en pantalla.

**Trucos**
- 13 trucos escribían dos valores en un mismo sitio, y solo funcionaba uno de ellos. Ahora son dos entradas, (A) y (B): Pokémon Silver, Final Fantasy Legend II y III, Mega Man Xtreme. Si tenías activado alguno de ellos, elígelo otra vez. Lo mismo vale para «Max Score» en Austin Powers - Welcome to My Underground Lair! y para «Infinite Slingshots» en Conker's Pocket Tales.

**Imagen**
- **Pantalla completa: muchas menos imágenes partidas y un movimiento más uniforme en los juegos en los que antes se partían.**
- **Pantalla completa: los sprites que parpadean en uno de cada dos fotogramas se ven enteros,** por ejemplo el título de Choplifter II, el texto que corre en Mario Tennis, tu rival en Top Ranking Tennis o Link en la introducción de Zelda - Oracle of Seasons y Oracle of Ages. En SWIV, Return of the Ninja, Spider-Man 2 y Powerpuff Girls - Paint the Townsville Green, las figuras que parpadean ya no desaparecen durante segundos.
- **Pantalla completa: los colores de Super Game Boy siguen la imagen línea por línea,** también cuando se desplaza: Animaniacs, Dragon Ball Z, Real Bout Special, Battle Arena Toshinden y muchos más.
- Pantalla completa: cuando un juego hace un fundido, la imagen ya no se queda a medias entre los colores viejos y los nuevos: Driver, Test Drive 2001, Pro Pool, Power Pro Kun Pocket 2.
- Los juegos de Game Boy que cambian los colores de sus sprites dentro de la imagen los muestran bien en la imagen normal: Taz-Mania, McDonaldland, RoboCop versus The Terminator, Roger Clemens' MVP Baseball. También en Test Drive Le Mans, Super Battletank y Medarot 5 son correctos los colores y los sprites.
- **Vuelven los sprites que faltaban** en European Super League, Mia Hamm Soccer Shootout y más de otros 35 juegos.
- **Borde Satoru**: han desaparecido los colores erróneos en los juegos de Game Boy Color (Tom and Jerry, Razor Freestyle Scooter, Dejiko no Mahjong Party y otros). Los juegos con borde propio también muestran los colores correctos.
- Los sprites están detrás de una ventana donde deben: Tetris DX, Pac-Man, Ms. Pac-Man, Sky Ace, Street Rider, World Ice Hockey, Croc, Warau Inu no Bouken, George Foreman's KO Boxing.
- Road Rash: el retrovisor tiene los colores correctos, y la «m» detrás de la distancia está. También corregidos: ECW Hardcore Revolution, El Rey León, Godzilla - The Series - Monster Wars, Pac-Panic, Moorhuhn 3, Madden '95, Super Chinese Land 1.2.3 Dash, The Wild Thornberrys - Rambler, Gold and Glory, Marie no Atelier GB, Darkman, Titus the Fox, The Grinch, en pantalla completa Hoyle Card Games y Spider-Man - The Sinister Six, y The Mummy (el héroe salía en pedazos). Exodus, Joshua y los juegos bíblicos de Wisdom Tree muestran entero el aviso bajo el logotipo.
- Super Black Bass Pocket y Nettou Garou 2 empiezan en blanco, no en crema.
- Los juegos de Game Boy Color con traducción funcionan sin ella cuando *Modo GB* está en *Gameboy Classic* o *Super Game Boy*. Rugrats - Time Travelers apenas tenía fondo ahí.

**Velocidad y sonido**
- **Traductor (Translator)**: 440 juegos tienen traducción, todas hechas de nuevo para v2.0. De media van al 97 % de la velocidad completa en pantalla completa (sin ella, al 87 %) y al 99 % en imagen normal (92 %). SuperChis y SuperCard leen un poco más despacio: de media, los juegos traducidos van allí entre 1 y 2 puntos porcentuales más lentos que con la versión estándar, y 8 juegos en vez de 4 están traducidos solo para pantalla completa. Todos los juegos están en `Translator_Games.txt`. Las velocidades que Satoru-Multi-Patcher muestra de un juego se midieron en otros puntos del juego y pueden diferir de esta lista y de la página web, en algunos juegos bastante.
- Los juegos que con la frecuencia fija en 60 iban hasta un 12 % más lentos que en v1.20 vuelven a ir igual de rápido que allí, por ejemplo The Wild Thornberrys - Rambler, Chicken Run y Pocket Bomberman.
- Rugrats - Time Travelers y su versión francesa Les Razmoket muestran en pantalla completa más fotogramas que en v1.26.
- **Pokémon Prism:** al caminar ya casi no hay tirones, en las puertas la imagen solo se queda en blanco la mitad de tiempo, los combates empiezan a velocidad completa en la imagen normal y, en pantalla completa, la imagen se parte con mucha menos frecuencia.
- Vegas Stakes ya no se cuelga poco después de empezar a jugar. Star Wars ya no se queda parado después de Select, ni FIFA 2000 en el saque inicial.
- Pokémon Amarillo (Europa): pulsar Start en la escena de surf lleva al título en menos de un segundo.
- Los sonidos grabados suenan siempre a todo su volumen: Gauntlet II, Ren & Stimpy: Veediots!, Medarot 3 a 5, Yakouchuu, Cardcaptor Sakura, Gensan Quiz.

**Guardado: ¿cuándo está tu partida en el cartucho?**

> [!IMPORTANT]
> **Satoru guarda por sí solo, para eso no necesitas el menú.** Guarda en el juego como siempre. Donde hay sitio, Satoru escribe directamente en el cartucho. Si no, lo hace el *Autoguardado* (*Opción*, activado de fábrica), en algunos juegos con retraso.
>
> **Si quieres apagar enseguida o no estás seguro, espera a que el juego haya terminado de guardar y abre entonces una vez el menú de Satoru (L+R).** En cuanto se ven las casillas, la partida está en el cartucho. Si no hay sitio suficiente, Satoru te pregunta.

Cuánto tarda una partida en estar en el cartucho depende del juego y del sitio:

| Juego | Cartucho de 64 KB, menos de 28 KB ocupados | Cartucho de 64 KB a partir de 28 KB y cualquier cartucho de 32 KB, Autoguardado **activado** | los mismos cartuchos, Autoguardado **desactivado** |
|---|---|---|---|
| Partida de hasta 8 KB (la mayoría de los juegos) | al instante | al instante | al instante |
| Ediciones de Pokémon y Trading Card Game | al instante | en 0,5 segundos como máximo | igual |
| 151 juegos con retraso, al principio de `Save_Times.txt` | al instante | casi siempre tras unos 5 segundos, **espera 30 segundos** | **solo con el menú** |
| Todos los demás con partida de 32 KB | al instante | en menos de un segundo | **solo con el menú** |

- **`Save_Times.txt` recoge todos los juegos de la colección probada:** con su tiempo medido, como guardados al instante o sin partida propia.
- **Ocupado** significa: todas las partidas y todos los estados juntos. Con unos cuatro estados se llega a los 28 KB. A partir de ahí falta sitio para escribir 32 KB directamente. Si borras estados, vuelve a haber sitio.
- **¿Has abierto el menú demasiado pronto?** Si el juego aún estaba guardando, deja que termine y abre el menú otra vez.
- **No te fíes del mensaje del juego.** Survival Kids y Wario Land 3 dicen que la partida está guardada antes de que esté en el cartucho.
- **EverDrive GBA Pro con el sensor de inclinación activado** cuenta como cartucho de 32 KB.
- **Los estados** están en el cartucho en cuanto el menú ha terminado de guardarlos.

**Excepciones**
- **Juegos que usan su memoria todo el tiempo:** Arle no Bouken, Bakuten Shoot Beyblade, Data-Navi Pro Yakyuu, Hunter X Hunter - Hunter no Keifu, Power Pro GB (Rev 1), Robot Ponkottsu - Sun Version, Sangokushi 2, Yu-Gi-Oh! Monster Capsule GB y Zhong Zhuan Qi Bing. Aquí la partida puede llegar unos segundos más tarde a pesar del menú. Cierra el menú, juega diez segundos más y ábrelo otra vez antes de apagar.
- Arle no Bouken: sin el menú puede tardar más de un minuto. Bakuten Shoot Beyblade y Sangokushi 2 necesitan casi 30 segundos en el peor de los casos.
- Pokémon Rojo, Verde y Azul (Japón) en cartuchos de 32 KB, y Pokémon Verde (EE. UU.) en cartuchos de 32 y 64 KB: apaga solo cuando el mensaje de guardado haya **desaparecido**.
- Pokémon Puzzle Challenge y Pokémon de Panepon: una partida interrumpida está en el cartucho tras un segundo más o menos, también con el Autoguardado desactivado.
- Pokémon Cristal (Japón) necesita un cartucho de 64 KB para él solo y no tiene estados.
- Game Boy Wars 3: la partida guardada se pierde tras el primer turno del enemigo. El menú tampoco lo evita.
- Chou Gals!: un correo guardado en el juego borra partes de tu perfil.

**¿Tu cartucho necesita un paso más?**
- EZ-Flash Omega DE: espera otros diez segundos antes de apagar.
- SuperChis y SuperCard (SuperFW): responde **Sí** a la pregunta de SuperFW *No se han encontrado parches para este ROM, ¿quieres generarlos?* Satoru escribe entonces cada partida directamente en la tarjeta SD (*Guardado-Directo*) mientras sigues jugando. Antes de apagar, abre un momento el menú de Satoru: en cuanto ves las casillas, la partida está en la tarjeta SD. O espera un minuto después de guardar.
  - Los juegos de rol de Pokémon se detienen un momento al guardar, casi siempre menos de un segundo. A cambio, la partida ya está en la tarjeta SD cuando el juego dice que ha guardado.
  - Algunos juegos van un poco más lentos durante unos segundos después de guardar.
  - Con **No**, la partida llega a la tarjeta SD al salir de Satoru con *Salir*, o la próxima vez que enciendas la consola con la misma tarjeta.
  - Con *Guardado-Directo*, el menú de SuperFW (L+R+Start) no se abre en Satoru. Usa los estados guardados de Satoru.
  - Si Satoru dice *No guardado!*, no apagues la consola: elige *Salir* dos veces y después, en SuperFW, el archivo `.sav` y *Escribir SRAM a sav*.
- Cartuchos repro sin pila: Satoru pregunta si debe guardar al abrir y al cerrar el menú. Responde con A.

**Fallos conocidos**
- *Guardado*: en 151 juegos pasan unos segundos hasta que la partida está en el cartucho, igual que en v1.26. Qué puedes hacer y qué excepciones hay está más arriba, en «Guardado: ¿cuándo está tu partida en el cartucho?», y el tiempo de cada juego en `Save_Times.txt`.
- *Pantalla completa*: algunos juegos todavía muestran imágenes partidas en movimientos rápidos, más a menudo con la frecuencia fija en 60 que con la automática. En NBA Hoopz faltan por momentos los sprites que parpadean. En Lucky Luke el héroe sale en pedazos un instante después de un golpe, y en Alien vs Predator el Predator cuando cambia de postura. Dracula Densetsu II y Puyo Wars muestran partes del fondo (las montañas, las cartas azules) solo en uno de cada dos fotogramas: con la frecuencia automática faltan, con la frecuencia fija en 60 están.
- *Imagen normal*: Cross Country Racing e It's a World Rally: la carretera tiene franjas (en pantalla completa es correcta). V-Rally: rara vez el coche sale partido durante uno o dos fotogramas.
- *Super Game Boy en imagen normal*: las zonas de color pueden estar desplazadas hasta siete píxeles mientras la imagen se desplaza (en pantalla completa son correctas). Donde más se nota es en Animaniacs (una línea verde en la parte baja del nivel), Captain Tsubasa, Real Bout Special, Nintama Rantarou, Super Chinese Land 1.2.3 Dash, Super Chinese Land 3, Slam Dunk 2 y el logotipo de FIFA International Soccer.
- *Otros colores*: Taz-Mania en pantalla completa: la figura por debajo de la línea del agua. Logical: colores que cambian durante la imagen.
- *Sonido*: Kirby Tilt 'n' Tumble: la voz suena entrecortada.
- *Cuelgues*: Space Invasion (Rocket Games, también en los dos cartuchos dobles) se queda parado en «GET READY!» antes de la fase 1, igual que en v1.20 y v1.26.

### Satoru v1.26 XMas Edition (25/12/2026)

La edición navideña: un traductor que hace más rápidos 445 juegos, trucos integrados, guardado más seguro y muchas correcciones de imagen y sonido. La primera vez que abres el menú después de encender, te saluda con un árbol, nieve y Jingle Bells. Como versión, el menú muestra solo «Xmas».

▶ **Vídeo:** [Satoru v1.26 XMas Edition en YouTube](https://www.youtube.com/watch?v=dOjiHWQjnL0) (13 minutos, en inglés)

> [!CAUTION]
> **Satoru-Multi-Patcher 1.61 solo es compatible con Satoru v1.26 XMas o posterior.** No lo uses con versiones anteriores: para v1.20 y anteriores conserva Multi-Patcher 1.51. El traductor solo acepta los archivos del emulador de esta versión.
>
> **Haz una copia de tu partida del GBA (`.sav`) antes del primer arranque** y conserva la versión anterior.
>
> **EverDrive GBA Pro:** activa Tilt para Satoru en el EverDrive solo con `satoru_v1.26XMas_everdrive_pro_tilt_experimental.gba`. Con cualquier otro build dañaría las partidas guardadas.
>
> **Si actualizas desde v1.1 o anterior:** lee también las notas de v1.11 más abajo (nueva clave de las partidas).

**Nuevo**
- **Traductor (Translator)**: Satoru-Multi-Patcher puede convertir en instrucciones de GBA las partes de un juego que más se ejecutan, a partir de tu propia ROM. Admite **445 juegos** (442 en la SuperChis); 404 de ellos ganan al menos 1 punto porcentual. Velocidad media: pantalla completa 91 → 97 %, imagen normal 94 → 99 %. Ejemplos en pantalla completa: Soccer Manager 73 → 99 %, Tony Hawk's Pro Skater 2 79 → 99 %, Return of the Ninja (Europa) 73 → 95 %, Aladdin (Europa) 82 → 97 %, Halloween Racer 75 → 93 %. Todos los juegos están en `Translator_Games.txt`.
  - Elige un solo juego. Si existe una traducción, la casilla se marca sola cuando el juego gana velocidad. Solo funciona con la versión exacta del juego que se probó y con los builds estándar, EverDrive, EZ-Flash Omega, EZ-Flash Omega DE y SuperChis. Las compilaciones funcionan sin ella.
  - Los juegos traducidos no tienen trucos. Las partidas y los estados funcionan con y sin traducción. Si un juego traducido da problemas, desmarca la casilla y crea el archivo otra vez.
- **Trucos**: códigos GameShark y Game Genie integrados para 1430 versiones de juegos, en una casilla propia de la segunda página del menú. Hasta 16 códigos a la vez; la selección se conserva para cada juego.
- **Navidad**: el saludo, y el diseño navideño desde el principio. Puedes elegir otro diseño cuando quieras.
- Interruptor **Autoguardado** en *Opcion*. Los juegos de Pokémon se guardan al momento aunque esté apagado.
- **Juegos sin licencia**: el Multi-Patcher acepta 42 ROMs que antes rechazaba, por ejemplo los cartuchos de Sachen y Rocket Games.

**Guardado**
- «Guardado» significa guardado: si una partida ya no cabe en el cartucho, Satoru pide espacio y dice claramente cuando el juego no está guardado.
- Si se va la corriente mientras guarda, queda entera la partida antigua o la nueva. Probado en más de 250 000 puntos sin perder ninguna, con un build de desarrollo con el mismo código de guardado.
- Unos 50 juegos que en un cartucho de 32 KB solo se guardaban al abrir el menú se guardan ahora por sí solos.
- Corregida una causa de los cuelgues al cargar un estado en pantalla completa (otra menos frecuente está en «Fallos conocidos»). Los estados incluyen el volumen y, en los juegos de Super Game Boy, los colores y el borde.

**Imagen, velocidad y sonido**
- **Vuelven los sprites que faltaban**: Barça Total 2000, O'Leary Manager 2000 y Total Soccer 2000 muestran otra vez a todos sus jugadores, y Quarth su nave. También se ven de nuevo partes que faltaban en Asterix & Obelix, WWF Attitude, The Wild Thornberrys - Rambler, Lunar Lander (Japón), Alleyway, Pac-Man, Ms. Pac-Man, Spot y otros juegos.
- Pokémon Oro y Plata (Corea) muestran su texto coreano. Las imágenes del título de Puzzle Bobble Millennium, WWF Attitude y Aladdin (Game Boy Color) son correctas.
- Yars' Revenge ya no espera un minuto en su logotipo, Cardcaptor Sakura (Japón) ya no se queda parado en el título ni Yakouchuu (Japón) en el logotipo de Athena.
- Los colores, el fondo y los sprites de un fotograma aparecen juntos: en una comparación de 470 juegos en imagen normal, el número de imágenes erróneas se redujo a la mitad, y solo 118 juegos en vez de 330 muestran alguna. Los fundidos casi no se saltan pasos.
- Los juegos de Super Game Boy que ponen la imagen en negro un momento muestran blanco en pantalla completa mucho menos: 33 juegos en vez de 78.
- Los juegos de carreras son los que más velocidad ganan sin traducción, por ejemplo Chiki Chiki Machine Mou Race en pantalla completa (64 → 73 %).
- Pocket GT y Pocket Racing tocan su música, 3D Pocket Pool toca la suya limpia, y los juegos que nunca ajustan el volumen ya no quedan mudos ni demasiado bajos.
- La hora y las casillas ya no parpadean al moverte por el menú.

**Fallos conocidos** (también los hallados después de terminar esta versión; «nuevo» significa que no está en v1.20)
- *Estados*: en casos raros un juego de Game Boy se cuelga después de cargar un estado, por ejemplo Bubsy II, Legend of Prince Valiant (Europa), WWF Superstars 2, The Jungle Book (EE. UU.), Spirou (EE. UU.), Game & Watch Gallery 2 (Japón), Mogu Mogu Gombo (Japón) y Nokia 3310 (5 de 270 juegos en una prueba, igual que en v1.20). El estado en sí no está dañado; la corrección está prevista para la próxima versión. Hasta entonces, guarda también dentro del juego si lo permite.
- *Guardado*:
  - Con cartuchos de 32 KB y Pokémon Rojo, Verde y Azul (Japón), Pokémon Verde (EE. UU.) y Polished Crystal: apaga solo cuando haya desaparecido el mensaje de guardado.
  - Chou Gals!, Game Boy Wars 3 y Mobile Golf: las partidas guardadas dentro de estos juegos no se conservan, y los estados guardados tampoco ayudan. Abrir el menú de Satoru incluso las deshace. Corregido en v2.0, salvo en Game Boy Wars 3. GB Harobots y Bouken! Dondoko-tou (Japón): ábrelo una vez después del primer arranque, porque el guardado automático no nota que preparan su memoria.
  - Con *Autoguardado* apagado, los juegos que no son de Pokémon solo se guardan al abrir el menú de Satoru.
  - Pokémon Cristal (Japón) solo en un cartucho vacío de 64 KB no tiene estados, y Satoru no lo dice.
  - Antes de volver a v1.20 con un cartucho casi lleno, libera espacio. Al actualizar desde v1.1 o anterior, dos juegos hermanos como Pokémon Oro y Plata pueden tener las partidas cambiadas: comprueba ambos antes de empezar una partida nueva.
- *Borde de Satoru*: encendido, algunos juegos de Game Boy Color muestran colores erróneos en imagen normal, y en unos pocos no se puede leer un menú o un indicador, por ejemplo en Tom and Jerry, Razor Freestyle Scooter y Dejiko no Mahjong Party (igual que en v1.20). Apaga el borde, que es lo predeterminado, o usa la pantalla completa.
- *Imagen normal*:
  - Algunos colores erróneos en juegos con borde propio: Tetris DX, Madden NFL 2000, Chase H.Q. - Secret Police, Dear Daniel no Sweet Adventure, Hello Kitty no Sweet Adventure, J.League Big Wave Soccer.
  - Sprites delante de una ventana en vez de detrás: Tetris DX, Pac-Man, Ms. Pac-Man, Sky Ace, Street Rider, World Ice Hockey (Japón), Croc (ModRetro), Warau Inu no Bouken. En George Foreman's KO Boxing tu boxeador está detrás del rival.
  - Gold and Glory - The Road to El Dorado (Europa): la figura aparece en pedazos durante un solo fotograma al caer. Marie no Atelier GB: salta el borde superior del cuadro de texto.
  - The Wild Thornberrys - Rambler: un corazón diminuto encima de la barra de estado (nuevo).
- *Imagen normal y pantalla completa*:
  - Road Rash: el retrovisor tiene colores erróneos en la versión de Game Boy Color; en la de Game Boy falta la «m» detrás de la distancia. ECW Hardcore Revolution: la cara izquierda tiene manchas oscuras.
  - European Super League: faltan algunos sprites. Mia Hamm Soccer Shootout: franjas de colores en el borde de la imagen del título.
  - Super Black Bass Pocket y Nettou Garou 2 (Japón) en Super Game Boy: al empezar, la pantalla es crema en vez de blanca durante cerca de un segundo (nuevo).
  - Pokémon Amarillo (Europa, Alemania): pulsar Start mientras Pikachu surfea en la introducción puede tardar hasta 15 segundos.
  - Boxxle, Double Dragon 3 y Ferrari - Grand Prix Challenge (Japón) funcionan con un ritmo algo distinto al de una Game Boy.
- *Pantalla completa*:
  - El Rey León (Alemania, Francia): trazos de colores encima de la barra de estado, menos a menudo que en v1.20. Godzilla - The Series - Monster Wars: una línea amarilla cruza una pierna, más a menudo que en v1.20.
  - Con la frecuencia fija en 60, algunos juegos van hasta un 12 % más lentos que en v1.20 (nuevo), por ejemplo The Wild Thornberrys - Rambler, Ren & Stimpy, Chicken Run, Pocket Bomberman, Jeff Gordon XS Racing, Army Men 2, Rocky and Bullwinkle (Game Boy) y Return of the Ninja. La frecuencia automática, la predeterminada, no está afectada.
  - Cuando un juego cambia tiles y colores a la vez, puede verse un instante una imagen partida; es más raro con la frecuencia automática. Catz (Europa): al cambiar de página, rara vez un fotograma con los colores antiguos.
  - Pac-Panic (Japón): un trozo corto de una línea en la parte alta del campo puede parpadear (nuevo). Moorhuhn 3: la línea inferior está en parte negra. NASCAR Challenge: alguna línea de la barra de estado puede estar desplazada.
  - Madden '95: una imagen a medio dibujar durante unos 0,3 segundos al cambiar de menú (nuevo). Super Chinese Land 1.2.3 Dash (Japón): la imagen de selección antigua se queda hasta un segundo en vez de negro (nuevo).
  - La pantalla completa dibuja como máximo 10 sprites por línea, como una Game Boy real: en juegos deportivos, los jugadores que están uno al lado del otro pueden parpadear o perder partes. La imagen normal los muestra todos.
- *Sonido*: los sonidos grabados pueden quedar casi mudos, según el momento en que arranca el juego, en Gauntlet II (nuevo), Ren & Stimpy: Veediots!, Medarot 3 a 5, Yakouchuu, Cardcaptor Sakura (Japón) y Gensan Quiz. Volver a arrancar el juego ayuda. Kirby Tilt 'n' Tumble: la voz suena entrecortada.
- *Juegos traducidos*: al cambiar de escena puede aparecer una imagen errónea durante un solo fotograma. En conjunto es algo más raro que sin traducción, pero en algunos juegos es más frecuente (nuevo).

### Satoru v1.20 (21/12/2026)

Una página Modo GB con la que los juegos funcionan como una Game Boy sencilla (a menudo claramente más rápido), nuevas combinaciones de botones, menús con los colores del diseño elegido, relojes de juego que toman la hora de la GBA y correcciones de imagen halladas al comparar toda la colección con mGBA.

> [!CAUTION]
> **Los botones han cambiado.** El menú se abre con **L+R** (L+Select se puede elegir en el menú *Botones*), el modo de pantalla cambia con **R+Derecha / R+Izquierda** (antes L+Izquierda), y el guardado rápido / la carga rápida (R+Select / R+Start) están **desactivados** hasta activarlos en el menú *Guardar* / *Cargar*. El botón de velocidad L+Start ya no existe: usa *VSync* en el menú *Opcion*.
>
> **Si actualizas desde la v1.1 o anterior:** haz antes una copia de tu partida de GBA (.sav) y lee las notas de la v1.11 más abajo (nueva clave de guardado, Satoru-Multi-Patcher 1.4 o posterior para las partidas).

**Nuevo**
- **Modo GB** (una casilla propia en la segunda página del menú): *Modo: Gameboy Classic / Gameboy Color / Super Game Boy* e *Identificar como GBA: Si / No*; una línea debajo muestra lo que recibe un juego ("GBC > SGB > GB"). Como *Gameboy Classic* todos los juegos funcionan como una Game Boy sencilla: los juegos que también funcionan en la Game Boy original usan su código monocromo y suelen ir claramente más rápido. En una medición con 655 de esos juegos funcionaron 584, la mitad al menos un 3,7 % más rápido en la imagen normal y un 2,4 % en pantalla completa, una cuarta parte al menos un 15 % y un 12 %. Los juegos solo para Color muestran su aviso o nada; el modo vale desde el siguiente inicio del juego.
- **Botones**: el menú con L+R o L+Select; el modo de pantalla siguiente y el anterior con R+Derecha y R+Izquierda; guardado rápido y carga rápida como interruptores en los menús *Guardar* y *Cargar*. En los juegos de inclinación (Kirby Tilt 'n' Tumble, Command Master) y con el disparo automático "con R" no hay botones de modo de pantalla.
- **Menús**: cada página muestra sus líneas como la lista de juegos, con los colores del diseño elegido y el logotipo S arriba a la derecha. El borde Satoru está en *Imagen* y toma los colores del diseño. El intercambio de A y B está solo en *Botones*.
- **Menú del reloj**: *Tomar el reloj del GBA* da a Pokémon Oro, Plata y Cristal (y a sus hacks) y a Mary-Kate & Ashley Pocket Planner la hora de la GBA; los juegos con MBC3 y HuC-3 conservan su contador de días. Está bloqueado para Harvest Moon GB, Tamagotchi 3 y E.T. - Digital Companion, que no lo soportan.
- **Pokémon Cristal (Japón)**, el único cartucho MBC30: el reloj se conserva en la partida, y con 32 KB de memoria de guardado o en una compilación funciona con su partida, sus cajas y su personaje. Satoru-Multi-Patcher 1.51 traslada sus partidas.
- **Juegos que ahora arrancan**: Xin Feng Shen Bang (sin licencia; "TEST SRAM ERROR"), Stone Age (sin licencia) con la ROM tal cual, y Pocket Music y Chee-Chai Alien, que se niegan a funcionar en una GBA y ya no se enteran de que lo hacen. Thunder Blast Man (sin licencia) arranca Thunder Blast Man como Game Boy (antes Rocman X, el juego en color del mismo cartucho); esto sigue a mGBA, no se disponía del cartucho.
- Los créditos tienen una tercera página.
- **Compilación experimental para el EverDrive GBA Pro** (`satoru_v1.20_everdrive_pro_tilt_experimental.gba`): la compilación para EverDrive, y el sensor de inclinación del cartucho inclina Kirby Tilt 'n' Tumble y Command Master cuando está activado para la ROM en el menú del EverDrive (Configure); la memoria de guardado de la GBA es entonces de 32 KB. No probada en hardware.

**Corregido**
- **Sprites que cambian de color durante la imagen** (GBC): Halloween Racer, Le Mans 24 Hours, Test Drive Le Mans, Suzuki Alstare Extreme Racing, Wacky Races y Chiki Chiki Machine Mou Race los muestran bien, en la imagen normal y en pantalla completa.
- **Tamaño de sprite cambiado durante la imagen**: Star Ocean - Blue Sphere mostraba en su pantalla de título solo la mitad superior de cada sprite del planeta. Cada sprite recibe ahora el tamaño de la línea en la que empieza; también son correctos Pocket Family, Heroes of Might and Magic I y II y X-Men - Mutant Academy, y la boca de las imágenes de prueba dmg-acid2 y cgb-acid2. De los 443 juegos de la colección que cambian el tamaño, ninguno empeora y 10 mejoran.
- The Smurfs 2: los sprites ya no se rompen. Rainbow Islands: la pantalla de título es correcta. Sei Hai Densetsu: aparece la línea de texto de la pantalla de título. Tales of Phantasia - Narikiri Dungeon (Japón) ya no se detiene en su imagen de introducción.
- Pokémon Prism: ya no hay un fotograma deformado al hablar con un personaje.
- Pantalla completa: NBA Jam 2001 muestra a los jugadores en cada fotograma; Frommer's Travel Guide ya no tiene una línea discontinua ni una línea de texto desplazada.
- Como *Gameboy Classic*: Gex - Enter the Gecko y Sylvania Family - Otogi no Kuni no Pendant funcionan (se quedaban en blanco y en negro); Babe and Friends y otros doce juegos ya no tienen un fondo azul claro en lugar de blanco.
- Estados guardados: dos errores al guardar o cargar un estado grande (carga rápida de Test Drive Le Mans).
- Robopon y Pocket Family GB2 (HuC-3) se guardan también con 32 KB de memoria de guardado de GBA.
- Qix Adventure (Japón) va a velocidad completa en sus niveles (antes alrededor del 78 %).
- En una DS ya no se puede activar *EWRAM: Rapida* (allí se cuelga).
- La compilación para EverDrive GBA de una versión de desarrollo se quedaba en negro en el cartucho; la v1.20 arranca (probado en hardware).

**Notas**
- Velocidad: los colores de sprite por línea cuestan a Wacky Races y a los juegos de Le Mans entre un 4 y un 6,5 % de tiempo de GBA; los tamaños de sprite cuestan alrededor de un 1,5 % en la pantalla de título de Star Ocean y casi nada en el resto. Los demás cambios quedan dentro de la precisión de medida en los 26 juegos medidos con cada cambio. Pantalla completa: un fotograma que va por detrás del tiempo real y empieza muy abajo espera ahora al siguiente, lo que elimina fotogramas rotos (Pokémon Prism, menos en F-1 World Grand Prix y Rockman X2) y cuesta velocidad en algunos juegos que van por detrás del tiempo real (Toki Tori unos 4 puntos, Moorhuhn 2 unos 2, Logical alrededor de 1).
- Como *Gameboy Classic* algunos juegos para ambos sistemas no pasan del inicio (49 de 655 en la medición), entre ellos Klax, Logical, NHL Blades of Steel, Hugo 2.5, Top Gear Pocket, Top Gear Rally, V-Rally y Spy vs. Spy: usa *Gameboy Color* para ellos. Pitfall GB (Japón) se queda en blanco como en una Game Boy real.
- Satoru-Multi-Patcher 1.51: partidas de Pokémon Cristal (Japón); el nombre de un juego ya no puede contener un signo igual.

### Satoru v1.13 (17/12/2026)

Una versión de correcciones: el protagonista de Lucky Luke y de Bugs Bunny & Lola Bunny ya no se rompe durante una imagen al correr y saltar.

> [!CAUTION]
> **Si actualizas desde v1.1 o anterior:** haz antes una copia de tu partida del GBA (.sav) y lee las notas de v1.11 más abajo (nueva clave de partidas, Satoru-Multi-Patcher 1.4 o posterior para las partidas).

**Corregido**
- Lucky Luke (GB y GBC): al correr y saltar, el protagonista aparecía de vez en cuando roto durante una sola imagen, con partes de dos poses. Visto en un GBA SP con v1.12. El juego escribe los nuevos tiles del protagonista al final de la imagen y copia las posiciones de los sprites un poco después, en una línea que cambia según la escena. Satoru ya retenía los tiles para una de esas líneas; ahora lo hace para todas. En una prueba de correr y saltar de 2400 imágenes, el juego de GB pasó de 18 imágenes rotas a 0 y el de GBC de 3 a 0. Confirmado en el hardware.
- Bugs Bunny & Lola Bunny: Operation Carrot Patch / Carrot Crazy (GBC): el mismo fallo, con el cuerpo superior e inferior de poses distintas, ha desaparecido. El juego usa el mismo motor y recibe el mismo tratamiento.
- Los Pitufos: Smurfs' Nightmare (GB y GBC) también usa ese motor y recibe el mismo tratamiento por precaución; antes no se había visto el fallo en él.

**Notas**
- Estos tres juegos necesitan alrededor de un 0,4 % más de tiempo del GBA en la imagen normal; la pantalla completa no cambia. Las ROM de prueba, la imagen de la colección de juegos y la velocidad de los demás juegos no cambian respecto a v1.12.
- README: el ajuste de color GBC LCD solo cambia los sprites en los juegos que cambian los colores del fondo dentro de la imagen (Lucky Luke en GBC, imágenes hi-colour). Es intencionado: convertir los colores de cada línea costaría demasiado tiempo del GBA.

### Satoru v1.12 (15/12/2026)

Una versión de correcciones: Super Mario Land vuelve a arrancar en cualquier flashcart y su barra de estado se ve limpia en pantalla completa.

> [!CAUTION]
> **Si actualizas desde v1.1 o anterior:** haz antes una copia de tu partida del GBA (.sav) y lee las notas de v1.11 más abajo (nueva clave de partidas, Satoru-Multi-Patcher 1.4 o posterior para las partidas).

**Corregido**
- Las ROM con un solo juego (sin lista de juegos) podían colgarse con la pantalla en negro al arrancar con v1.11. Se informó en un SuperChis Prime (SuperFW) con Super Mario Land y Super Pika Land; v1.1 no estaba afectada. Antes de cargar el juego, v1.11 ya buscaba su partida y su reloj como si el cursor hubiera dejado una entrada de la lista de juegos. Ahora eso solo ocurre en la lista de juegos. Quien lo informó confirmó la corrección en el hardware.
- Pantalla completa: en Super Mario Land y sus hacks, la primera línea de texto de la barra de estado («MARIO … WORLD TIME») salía deformada en 2 de cada 8 imágenes al desplazarse, al menos desde v1.02. El juego devuelve el desplazamiento horizontal de la barra a su sitio justo al principio de la línea 1; la pantalla completa dibuja ahora esa línea con él, como ya hacía la imagen normal. En una prueba corta, Wario Land II necesitó un 1,5 % más de tiempo del GBA en pantalla completa.

**Notas**
- Las ROM de prueba, la imagen normal de la colección de juegos y la velocidad en la imagen normal no cambian respecto a v1.11.

### Satoru v1.11 (15/12/2026)

Partidas separadas para juegos con los mismos primeros 16 KB, relojes de juego que se conservan y un menú de borrado que funciona. Algunas correcciones solo importan cuando varios juegos comparten un archivo de guardado (compilaciones multi-ROM y Pogoshell); van marcadas con *(multi-ROM)*.

> [!CAUTION]
> **Haz una copia de tu partida del GBA (.sav) antes del primer arranque de v1.11.** La partida de cada juego se guarda ahora con una clave nueva; una partida existente se adopta la primera vez que arranca su juego. Si dos juegos con los mismos primeros 16 KB compartían una partida en v1.1, pasa al juego cuyo título está guardado en ella y el otro empieza sin partida. Después, v1.1 o anterior ya no encuentra estas partidas, así que no vuelvas atrás. Usa Satoru-Multi-Patcher 1.4 o posterior para las partidas.

**Corregido**
- *(multi-ROM)* Los juegos con los mismos primeros 16 KB tienen ahora partidas separadas, por ejemplo Pokémon Oro/Plata, Rojo/Azul y Medarot Kabuto/Kuwagata. Antes, una compilación con Pokémon Oro y Plata usaba una sola partida para los dos, y Plata cargaba la partida de Oro. Las partidas de v1.1 pasan solas al juego correcto.
- Los relojes de juego (RTC) se conservan mejor:
  - *(multi-ROM)* la partida de cada juego lleva su propio reloj, así una compilación con varios juegos con reloj (Pokémon Oro, Plata, Cristal, Prism …) conserva todos los relojes;
  - Prism, Crystal Clear y Polished Crystal arrancan como con una pila nueva;
  - *(multi-ROM)* Pokémon Oro/Plata ya no pierden el reloj durante el arranque automático con marco de SGB;
  - *(multi-ROM)* un juego ya no toma ni sobrescribe el reloj o la paleta elegida a mano de otro juego, p. ej. Pokémon Plata ya no toma el reloj de Oro.
- El menú de borrado que aparece cuando la memoria de guardado está llena ahora borra de verdad la entrada elegida. Muestra la cantidad correcta de bytes que hay que liberar y nunca borra la partida del juego en marcha.
- *(multi-ROM)* Mover el cursor por la lista de juegos ya no cambia ninguna partida ni reloj, con 32 KB y 64 KB de memoria de guardado. Antes, con solo pasar por Pokémon Prism o Cristal podía cambiar su partida o reiniciarse su reloj.
- Satoru-Multi-Patcher 1.4 lee y escribe las partidas con la clave nueva (1.3 no encuentra las partidas de v1.11); las partidas de versiones anteriores de Satoru se siguen encontrando.

**Nuevo**
- Los menús de guardado marcan con "*" las entradas del juego en marcha. *(multi-ROM)* Además muestran los nombres de la lista de juegos, para distinguir p. ej. Pokémon Crystal US y Kristall DE.
- El menú de borrado indica si una entrada es una partida o un estado guardado, siempre en inglés ("Save"/"State").

### Satoru v1.1 (14/12/2026)

Más rápido en muchos juegos que esperan en bucles, nombres para los juegos de una compilación, un canal de ruido más limpio y correcciones encontradas al probar de nuevo toda la colección de 3.313 juegos.

**Más rápido**
- Los **bucles de retardo** que solo cuentan un registro hacia abajo hacen ahora de una vez las pasadas de toda una línea, en el banco 0 y en los demás bancos de la ROM. Los bucles cortos, donde costaría más de lo que ahorra, quedan como están.
- **Más esperas reconocidas**: esperar una línea con `ld a,(c) / cp r`, esperas que cuentan sus pasadas en la RAM, bucles sin fin que solo remueven o incrementan un byte de RAM mientras las interrupciones hacen el trabajo, más bucles que sondean un DMA de HBlank, bucles de hasta 32 bytes, y rotaciones y desplazamientos de A en una espera.
- Las **series de escrituras de paleta de fondo** (los colores de una línea escritos de una vez, como en las imágenes hi-colour) se hacen de una vez, en la imagen normal y en pantalla completa.
- Ejemplos (velocidad, 100 % = tiempo real): Toki Tori jugando 58,7 → 100 %, Mary-Kate & Ashley – Crush Course intro 47,5 → 79,4 % y jugando 60,2 → 79,7 % (pantalla completa 39 → 80 %), Pro Pool intro 70,2 → 94,0 %, Puzzle Bobble Millennium intro 72,9 → 89,0 % y jugando 45,4 → 56,6 %.
- En toda la colección, frente a v1.0: un 1,6 % menos de tiempo de GBA de media en la imagen normal y en pantalla completa; juegos más lentos que el tiempo real 52 → 39 (imagen normal) y 77 → 63 (pantalla completa).

**Nuevo**
- **Nombres en la lista de juegos**: con Satoru-Multi-Patcher 1.3 cada juego de una compilación puede llevar un nombre de hasta 23 caracteres, que el menú de selección de Satoru muestra en lugar del título de la cabecera (como mucho 16 mayúsculas, a menudo un código). Cada línea del menú empieza además con una pequeña ficha de color.
- Los **multicartuchos Sachen** (4B-002, 4B-004, 8B-002, los cartuchos 31 en 1) inician el menú propio del cartucho en lugar de la selección de Satoru.
- **Cartuchos sin licencia**: Rocman X Gold + 4 in 1, 31 in 1 (Rocman X) y Final Robot arrancan. El Multi-Patcher convierte Zelda Shi Kong Zhi Zhang (GGB-81) y divide Shu Ma Bao Long Zhuan Ji 10 in 1 en sus juegos.
- **Sonido**: la GBA muestrea los canales de Game Boy a 262 kHz en lugar de 32 kHz, así el ruido rápido ya no se pliega en un chisporroteo áspero (sonido de las monedas de Kaeru no Tame ni Kane wa Naru).

**Corregido**
- Pantalla completa:
  - NBA Jam 2001 (jugadores y balón, cuando se dibuja cada imagen) y Godzilla – The Series / Monster Wars (las piernas de Godzilla): faltaban los sprites que el juego escribe durante las líneas. Monster Wars necesita por ello un 4,6 % más de tiempo de GBA en pantalla completa.
  - Alone in the Dark – The New Nightmare: tras un cambio de escena, algunas imágenes salían con los colores de una sola línea.
  - Las series de paleta hechas de una vez y las paletas de la línea 0 quedaban en un estado erróneo en cada imagen dibujada.
- Moorhuhn 2: cielo negro y huecos negros en la hierba durante la transición tras una ronda (ventana que empieza dentro de una línea, GBC, bit 0 de LCDC a cero).
- Interrupción STAT: ninguna interrupción en el HBlank de una línea en la que LY=LYC ya mantiene la señal alta. Mary-Kate & Ashley – Crush Course mostraba rayas en sus textos y tonos erróneos en cada imagen.
- Lucky Luke (imagen normal): el héroe salía roto durante una imagen en muchos cambios de pose.
- Super Game Boy:
  - Juegos para varios jugadores: el siguiente mando se toma en cada subida de P15, como en el SGB. Gamera – Daikai Jukuchuu Kessen contaba las teclas dos veces y acababa en su menú de pausa; command_mlt_req_1_incrementing de SameSuite pasa ahora.
  - Las áreas de color, paletas y bordes enviados con la imagen desplazada se leen desde la celda en SCX/SCY (Dragon Ball Z – Gokuu Gekitouden: las caras del cuadro de texto estaban en la paleta base).
- Lista de juegos: # & y " en un nombre se dibujaban como bloques.

**Satoru-Multi-Patcher 1.3**
- Cinco idiomas (English, Deutsch, Español, Français, Italiano), elegidos con fichas junto a los diseños; sin elección se usa el idioma del sistema.
- La ventana se dispone para cada idioma: cada texto recibe las líneas que necesita, la ventana mide 800 píxeles de ancho en lugar de 640 y la lista de juegos muestra hasta 9 líneas en lugar de 3.
- Un nombre para cada juego de una compilación (ver arriba); en la línea de comandos `--name "Nombre"` detrás de un juego. `-h`/`--help` muestra el uso.

**Problemas conocidos**
- Vistos en la prueba de la colección y abiertos, todos como en v1.0: Uchuu Senkan Yamato (tiles revueltos en la escena de la cabina), Xin Feng Shen Bang (se detiene en «TEST SRAM ERROR»), Mary-Kate & Ashley Pocket Planner (una línea de ruido en una foto hi-colour en pantalla completa), Le Mans 24 Hours / Test Drive Le Mans (colores de sprites y del HUD).

**Notas**
- ROMs de prueba: 213 de 916 superadas (v1.02: 212).
- Cada cambio se comparó con la compilación anterior en las ROMs de prueba y en una colección de juegos, en la imagen normal y en pantalla completa, con el núcleo de Game Boy de mGBA como referencia.

### Satoru v1.02 (10/12/2026)

Una versión de mantenimiento: dos correcciones de pruebas en hardware, dos tipos más de cartuchos sin licencia y código antiguo retirado.

**Corregido**
- Guardado rápido (mantener R, pulsar Select) y carga rápida (mantener R, pulsar Start) en pantalla completa: la imagen quedaba rota hasta abrir el menú (informado en GBA y Nintendo DSi con EverDrive GBA Pro, Pokémon Crystal Clear). Ahora ambos salen antes de la pantalla completa y la vuelven a iniciar después, como el menú.
- Borde Satoru desactivado en el menú mientras se veía (por ejemplo tras reiniciar con el borde activado): el texto del menú quedaba cortado donde está la imagen del juego (encontrado en GBA con The Legend of Zelda: Link's Awakening). Ahora desactivarlo pone el borde en negro; desde el siguiente reinicio desaparece del todo.

**Nuevo**
- Mapper Li Cheng: Tezhong Budui 2 – Jidi (Unl) funciona (un MBC5 que ignora las escrituras en $2101–$2FFF). El Multi-Patcher deja esa ROM entera en lugar de cortarla a los 64 KB que dice su cabecera.
- Multi-Patcher: valores Sintax para Kou Dai Yao Guai – Bai Jin Ban, Spider-Man 3 (Movie Version, E) y Jing Ling Wang III. Zhen San Guo Wu Shuang 2 y Shu Ma Bao Long – Shui Jing Ban II ya estaban en la tabla: parcheados, los cinco muestran las mismas imágenes que mGBA.

**Retirado**
- El código de multiboot (mosaicos Link y MBoot del menú): estaba desactivado en todas las versiones desde el principio y ya no se podía compilar.

**Notas**
- ROMs de prueba: 212/916, sin cambios.
- Cada cambio comparado con la versión anterior en todos los juegos de la colección: velocidad e imágenes sin cambios salvo Tezhong Budui 2, que ahora funciona.

### Satoru v1.01 (09/12/2026)

Una versión de mantenimiento con correcciones encontradas al probar la colección de juegos y las ROMs de prueba.

**Corregido**
- Pantalla completa:
  - NBA Jam 2001 no mostraba a los jugadores (sprites que el juego escribe mientras se dibuja la imagen); en el juego ahora también va algo más rápido (62,7/63,1 → 64,3/65,1 % de la velocidad completa);
  - la ventana de los juegos de Game Boy tomaba los colores de los sprites en lugar de los del fondo: la pista y el público de Top Rank Tennis salían azules y blancos, el panel POW/CATCH de Magnetic Soccer azul;
  - The Legend of Zelda: Link's Awakening: Link se partía en dos durante dos fotogramas al girarse mientras caminaba (levantar el escudo, sacar la espada); el juego carga sus sprites al final del VBlank, después de los nuevos tiles de Link.
- Temporizador: DIV y TIMA iban un 0,65 % demasiado rápido (SameSuite div_write_trigger ahora pasa; rtc3test mide un segundo como 992,5 ms en lugar de 985,3 ms).
- DMA en HBlank: una transferencia detenida ahora se lee como detenida en FF55.
- Super Game Boy: el borrado de pantalla que muestra el color 0 mostraba negro (Harvest Moon GB parpadeaba en negro entre pantallas).
- Pac-In-Time (E) ya no se cuelga al pulsar Start por primera vez.
- Cargar un estado ahora vacía toda la lista de transferencias de VRAM pendientes (las últimas entradas conservaban las del juego en curso).

**Notas**
- ROMs de prueba: 212/916 (v1.0: 211/916).
- Las correcciones del temporizador, del DMA en HBlank y de la pantalla completa, comparadas cada una con la compilación anterior en los 3.270 juegos de la colección: velocidad sin cambios dentro del ruido de medición; las imágenes solo difieren en el momento (la corrección del temporizador desplaza transiciones y valores aleatorios), ningún fallo de imagen.
- Herramientas (tools/gbtest): `gbtrace` en el harness escribe una traza de instrucciones GB de Satoru con fotograma y línea; `poke` en gbref escribe un byte de la memoria GB.

### Satoru v1.0 (08/12/2026)

La primera versión estable: la pantalla completa solo dibuja lo que ha cambiado, el núcleo de la CPU es más rápido y se corrigen fallos encontrados al probar toda la colección de juegos.

**Más rápido**
- **Pantalla completa** vuelve a dibujar solo las líneas que han cambiado: si un juego escribe tiles o mapas mientras se dibuja la imagen, solo las líneas que los muestran; los sprites solo en las líneas de los sprites que se han movido; una barra de estado bajo la ventana ya no por el desplazamiento del fondo; un mapa enviado de nuevo por DMA solo si ha cambiado una celda. Ejemplos (tiempo de GBA por fotograma de Game Boy): Harvest Moon 2 −29 %, Cardcaptor Sakura – Tomoeda Shougakkou Daiundoukai −9 %, Kirby Tilt 'n' Tumble −18 % (96,9 → 100 % de la velocidad completa), Pokémon Polished Crystal con dibujo línea a línea −40 %. En 2.945 juegos en pantalla completa: −4,4 % de media.
- **Núcleo de la CPU**: `LD A,(nnnn)` y `LD (nnnn),A` acceden directamente a la WRAM, `JR` ya no comprueba en cada salto si sale del espacio de 64 KB, un `JR cc` no tomado, `RET`/`RETI` y `DEC` necesitan menos instrucciones, HBlank STAT y la comprobación de la interrupción de línea trabajan menos por línea.

**Corregido**
- Pantalla completa:
  - la línea 0 mostraba una imagen anterior (Robopon, Bear in the Big Blue House, Hamster Paradise 4, SD Gundam Gaiden, Xenon 2, Donkey Kong Country y otros);
  - líneas desfasadas en Akumajou Special, Razor Freestyle Scooter, Prince of Persia (E) y en la barra de estado de Pokémon Pinball;
  - sprites que faltaban en Hugo – Black Diamond Fever;
  - un píxel suelto en la línea 54 tras guardar (Pokémon Polished Crystal, Fuurai no Shiren GB2);
  - Frogger 2 con colores erróneos o en blanco;
  - Beetlejuice se quedaba con los colores pálidos de un fundido.
- Donkey Kong 2001: el nombre del lugar en el mapa del mundo se dibujaba dos veces superpuesto (tamaño de sprite cambiado en mitad de la imagen).
- Shengui Diguo Zhi Emo Cheng (Unl) se quedaba en blanco tras la introducción.
- `IF` conserva solo sus cinco bits de interrupción (halt_bug de blargg).
- El código de GB que pasa de $FFFF continúa en $0000.
- Las marcas grises arriba a la izquierda en SuperChis Prime y EZ-Flash Omega DE con el plugin DSSMM (Pokémon Trading Card Game), informado por Merkin.

**Problemas conocidos**
- En algunos juegos la pantalla completa cuesta más tiempo de GBA por fotograma que en v0.99-rc1, aunque sigue a velocidad completa: Galaga & Galaxian, Choplifter III, Tiger Woods PGA Tour 2000. Antz Racing pierde alrededor de un 1 % de velocidad.
- Recopilatorios Sachen 4 in 1 / 8 in 1 en pantalla completa: los dígitos del reloj en la barra de estado pueden aparecer 1–2 fotogramas tarde.
- EverDrive GBA Pro: todavía sin sensor de inclinación para Satoru (ver el README).

**Notas**
- Pantalla completa comparada con la versión anterior a estos cambios en 2.945 + 323 juegos de la colección, en funcionamiento normal y con el dibujo línea a línea forzado: ninguna ejecución falló; velocidad media 99,05 → 99,20 %.

### Satoru v0.99-rc1 (05/12/2026)

La última versión candidata antes de la 1.0: compatibilidad y velocidad, y algunas novedades en el menú.

**Nuevo**
- **Icono Reloj** en el menú principal, visible en juegos con reloj (MBC3 como Pokémon Oro/Plata/Cristal, HuC-3, TAMA5): muestra el reloj del juego, lo cambia campo a campo, toma el reloj del cartucho GBA, lo adelanta una hora, un día o una semana, lo pone a 0 y lo guarda. Nada llega al juego antes de *Guardar*. El interruptor *Usar reloj del GBA* hace que el reloj del juego deje de seguir al del cartucho GBA.
- **Pantalla -> Diseño**: diez juegos de colores para el menú (Satoru, Berry, Indigo, Glacier, Arctic, Lime, Sunset, Onyx, Gold, Classic). Arriba/Abajo muestran un diseño al instante, A lo conserva, B vuelve atrás. Se guarda.
- **Opciones -> Borde Satoru**: un borde con el logotipo de Satoru alrededor de la imagen de los juegos sin borde propio de Super Game Boy (pantalla normal; desactivado de fábrica).
- **Selección de juego** (varios juegos en el cartucho) con el estilo del menú del juego y el logotipo de Satoru.
- **Pantalla de carga** mientras *Borde SGB auto* recoge el borde de un juego de Game Boy Color: ya no se oye ni parpadea la pasada en modo SGB, y termina antes.
- **Satoru-Multi-Patcher 1.1**:
  - convierte 32 cartuchos Sintax más (cartuchos piratas con mapper cifrado, como Donkey Kong 5, Digimon Yellow Jade, Pokémon Sapphire, Super Robot War X, Zhen San Guo Wu Shuang 2) en ROMs normales que Satoru ejecuta;
  - conserva entera una ROM MBC5 mayor de lo que dice su cabecera y le da el tamaño correcto (Bokujou Monogatari GB2 (Unl));
  - convierte una ROM mayor bajo una cabecera «solo ROM, 32 KB» en un juego MBC1 (Captain Knick-Knack (Sachen)).

**Más rápido**
- Los bucles de espera de muchos juegos terminan la línea en lugar de ejecutarse instrucción a instrucción: consultas de LY, STAT y HRAM en más formas, bucles de retardo (`dec bc / ld a,b / or c / jr nz`, R-Type DX), el bucle de multiplicación de 16 bits (Microsoft Puzzle Collection, Puzzled, Logical), consultas del mando. Ejemplos (tiempo de GBA por fotograma de Game Boy): Ice Age −56 %, Catz/Dogz −42 %, Missile Command (E) (CGB) −42 %, Konami GB Collection Vol.3 −57 a −64 %.
- Esperas propias de cada juego: Qix Adventure (E) 73 → 100 % de la velocidad completa, The Flintstones – Burgertime in Bedrock 76 → 100 %, Elmo in Grouchland (E) 88 → 100 %, menús de Grand Theft Auto (E) 80 → 94 %, Knockout Kings, Bomberman Max, Doki x Doki (también Dondoko-tou, Sylvanian Families 3), Konami Winter Games, Golden Goal; Cruis'n Exotica y David Beckham Soccer dividen de una vez.
- Pantalla completa: las pantallas hi-colour toman los caminos rápidos (The Fish Files y New Addams Family 49 → 100 %, Alone in the Dark 48–59 → 75–98 %, intro de Tomb Raider 42 → 89 %), y un fotograma largo ya no penaliza a los siguientes (RoboCop 84 → 100 %, El Rey León 84 → 98–100 %).
- *Borde SGB auto*: 34 juegos de GBC que nunca envían borde arrancan al instante en modo GBC; 24 que lo envían tarde reciben más tiempo.

**Corregido**
- Digimon 2 y Digimon 4 (Unl) arrancan (bancos de ROM de 8 KB de su mapper); Chong Wu Xiao Jing Ling (Unl) arranca.
- Asteroids y Centipede de ModRetro arrancan: el modo CGB/AGB empieza con los registros que deja la ROM de arranque de la GBC.
- Densha de Go! 2: ROMs de más de 4 MB (bancos MBC5 desde el 256).
- El DMA de HBlank copia con el banco de ROM y de VRAM de su inicio: Soreike! Anpanman, Logical, Dragon Tales, Alfred's Adventure, The Little Mermaid II.
- Las secuencias de película hi-colour de The Jungle Book (colores revueltos en dos fotogramas).
- Barras de estado hechas de sprites cargados en VBlank antes de un segundo DMA de OAM (Chiki Chiki Machine Mou Race, Le Mans 24 Hours).
- 4x4 World Trophy y Test Drive Off-Road 3: pantalla negra al empezar la carrera, camiones rivales que faltaban (sprites escritos durante las líneas).
- Shin Nihon Pro Wrestling se colgaba en su logotipo (tiempos de la transferencia serie).
- Madden '95 en pantalla completa: la congelación de pantalla del SGB ahora mantiene la imagen.

**Notas**
- ROMs de prueba: 210/916, como en v0.91-rc1 (ninguna prueba cambió de resultado).
- Prueba de juegos: 2.110 juegos, 20.000 fotogramas cada uno en pantalla normal y completa, comparados con el build de prueba anterior: la misma velocidad (±0,01 % de media), ninguna imagen cambiada en pantalla normal, 8 imágenes en pantalla completa solo desplazadas en el tiempo.

### Satoru v0.91-rc1 (03/12/2026)

**Novedades**
- **Satoru-Multi-Patcher 1.0**: el ROM builder con nuevo nombre y número de versión propio (programa para Windows, Linux, macOS; los archivos se llaman `satoru-multi-patcher_1.0_...`), ahora con pestañas:
  - *Patch ROM*: aplica parches IPS, EBP, BPS, UPS, xdelta, BDF, APS (GBA y N64), RUP, PPF y Paper Mario Star Rod, si se quiere un segundo encima (p. ej. la traducción de un hack); después corrige las sumas de comprobación de la cabecera de Game Boy.
  - *Saves*: lleva la partida de un juego entre Satoru y partidas normales (emuladores, EverDrive GB, lectores de cartuchos, Goomba), como `tools/satorusave.py`.
  - Un límite de tamaño por formato de parche, modificable en el *Advanced mode* con aviso.

**Cambiado**
- **Código de juego `SATR` en todos los builds** (antes: `GMBC`, el código de Goomba Color, y `RTCX` en el build EverDrive). El build de prueba EverDrive aparte con `SATR` ya no existe. Donde un emulador o un cartucho flash recibe el tipo de guardado por el código de juego (mGBA: `[override.GMBC]`), la entrada necesita ahora `SATR`. `make GAMECODE=XXXX` sigue compilando con un código propio.

**Eliminado**
- La página para el navegador del ROM builder (`satoru-rom-builder.html`): Satoru-Multi-Patcher hace todo lo que hacía y más.

**Corregido**
- La paleta *Pea Soup* volvía a escala de grises al siguiente inicio del juego (issue #1).
- Los opcodes ilegales (D3, DB, DD, E3, E4, EB, EC, ED, F4, FC, FD) ahora detienen la CPU, como en el hardware.
- Los juegos de Game Boy Color empiezan con paletas de color blancas, como tras la ROM de arranque de la Game Boy Color.

**Notas**
- ROM de prueba: 210/916 (v0.9-rc1: 206): ahora también pasan intr_timing (Mooneye y wilbertpol), ei_delay_halt (SameSuite) y ei-halt (AGE).

### v0.9-rc1 (29/11/2026)

El primer candidato a versión en el camino hacia 1.0: a partir de ahora se trata de estabilidad, no de funciones nuevas. Por favor, informad de todo lo que funcionaba en v0.32.0 y ya no funciona.

**Nuevo**
- **ROM Builder**: crea la ROM jugable (Satoru + vuestros juegos) sin línea de comandos. Como página para el navegador (`tools/rombuilder/satoru-rom-builder.html`, funciona sin conexión) y como programa para Windows (con ventana), Linux y macOS (ver descargas).

**Más rápido**
- Austin Powers - Oh Behave!: 83,8 -> 87,8 % de velocidad (pantalla completa 79,0 -> 82,4 %). Lee el estado del LCD desde cinco sitios por turnos; Satoru recuerda ahora seis en lugar de cuatro.
- Thunderbirds: 80,7 -> 84,0 % (pantalla completa 63,1 -> 65,2 %). Sus escrituras de paleta durante el dibujo de una línea se tratan ahora desde memoria rápida.
- Sabrina - The Animated Series: Zapped!: 96,4 -> 97,8 % (pantalla completa 92,1 -> 93,3 %).

**Corregido**
- Sachen 4B-008: Captain Knick-Knack se reiniciaba justo después del título. Cuando a EI le sigue RET, el RET se ejecuta ahora antes de una interrupción pendiente, como en el hardware.

**Notas**
- ROM de prueba: 206/916, como antes. Las partidas guardadas de versiones anteriores se conservan tal cual.
- Números de versión: tras v0.32.0 la numeración cuenta hacia 1.0; v0.9-rc1 es más nueva que v0.32.0.
- El programa de Windows aún no está firmado: Windows muestra "editor desconocido" en el primer arranque.

**Descargas**

| Archivo | Para |
|---|---|
| `satoru_v0.9-rc1.gba` | todos los cartuchos flash |
| `satoru_v0.9-rc1_everdrive.gba` | EverDrive GBA (código de juego RTCX) |
| `satoru_v0.9-rc1_everdrive_SATR.gba` | EverDrive GBA con código de juego SATR – build de prueba |
| `satoru_v0.9-rc1_ezo.gba` | EZ-Flash Omega |
| `satoru_v0.9-rc1_ezode.gba` | EZ-Flash Omega Definitive Edition |
| `satoru_v0.9-rc1_superchis.gba` | SuperChis / SuperCard (SuperFW) – build de prueba |
| `satoru_v0.9-rc1_rumble.gba` | cartuchos con vibración en el pin GPIO 3 |
| `satoru_v0.9-rc1_batteryless_carts.gba` | cartuchos repro con SRAM pero sin pila |
| `satoru-rom-builder_v0.9-rc1_windows.zip` | ROM Builder para Windows |
| `satoru-rom-builder_v0.9-rc1_linux_x64.tar.gz` | ROM Builder para Linux (x64) |
| `satoru-rom-builder_v0.9-rc1_linux_arm64.tar.gz` | ROM Builder para Linux (ARM64) |
| `satoru-rom-builder_v0.9-rc1_macos_intel.tar.gz` | ROM Builder para macOS (Intel) – aún sin probar |
| `satoru-rom-builder_v0.9-rc1_macos_arm.tar.gz` | ROM Builder para macOS (Apple Silicon) – aún sin probar |

**Problemas conocidos**
- En juegos con mucho desplazamiento, la pantalla completa sigue siendo más lenta que el modo normal: allí Normal es la opción más rápida.
- European Super League va al 77 % de velocidad (pantalla completa 69 %).
- Aún sin probar en hardware real: el multiboot (MBoot) con el nuevo menú y la escritura en flash de la versión batteryless. Se agradecen comentarios (ver el README).

### v0.32.0 (29/11/2026)

**Nuevo**
- Multicartuchos de Sachen: los 4-in-1 4B-001 a 4B-009 y el 8-in-1 ahora se encuentran y arrancan. Se tratan su cabecera cifrada, el cambio de bancos y el logo de arranque que comprueban.

**Corregido**
- Tras volver de un modo de pantalla completa a Normal (L+Izquierda), la imagen mostraba mosaicos incorrectos (Shantae, Donkey Kong Country, Moorhuhn 2, Alicia en el país de las maravillas).
- Autosuspension: el ajuste guardado ahora se aplica al encender. Antes la GBA siempre se dormía a los 5 minutos, aunque se hubiera elegido 30min o NO.
- Autosuspension está ahora en NO hasta que la actives. En algunas consolas con pantalla IPS o modificación de LED los botones no pueden despertar a la GBA: ahí deja Autosuspension en NO y no uses Dormir.

**Notas**
- ROM de prueba: 206/916, como antes. Las partidas guardadas de versiones anteriores se conservan tal cual; un tiempo de autosuspensión guardado antes ahora se aplica de verdad.

**Descargas**

| Archivo | Para |
|---|---|
| `satoru_v0.32.0.gba` | todos los cartuchos flash |
| `satoru_v0.32.0_everdrive.gba` | EverDrive GBA (código de juego RTCX) |
| `satoru_v0.32.0_everdrive_SATR.gba` | EverDrive GBA con código de juego SATR – build de prueba |
| `satoru_v0.32.0_ezo.gba` | EZ-Flash Omega |
| `satoru_v0.32.0_ezode.gba` | EZ-Flash Omega Definitive Edition |
| `satoru_v0.32.0_superchis.gba` | SuperChis / SuperCard (SuperFW) – build de prueba |
| `satoru_v0.32.0_rumble.gba` | cartuchos con vibración en el pin GPIO 3 |
| `satoru_v0.32.0_batteryless_carts.gba` | cartuchos repro con SRAM pero sin pila |

**Problemas conocidos**
- Sachen 4B-008: Captain Knick-Knack se reinicia solo; los otros tres juegos funcionan.
- En juegos con mucho desplazamiento, la pantalla completa sigue siendo más lenta que el modo normal: allí Normal es la opción más rápida.
- Aún sin probar en hardware real: el brillo de los mosaicos del menú sobre el juego oscurecido, la escritura en flash de la versión batteryless, las versiones multiboot con el nuevo menú.

### v0.31.0 (29/11/2026)

**Nuevo menú principal**
- El menú principal son ahora dos páginas de mosaicos, cada uno con imagen y nombre: Izquierda/Derecha pasan de mosaico en mosaico y a la otra página, Arriba/Abajo cambian de fila, A abre un mosaico, B cierra el menú. Detrás de los mosaicos están los menús de siempre.
- Nuevo menú **Botones** (autodisparo A y B, intercambiar A/B); los mosaicos Paleta e Idioma actúan al momento.
- En todos los menús Izquierda/Derecha cambian ahora un valor hacia atrás y hacia delante (antes: saltar 10 entradas). En la lista de paletas B vuelve a la paleta anterior y A toma la nueva.
- El editor de paletas rodea la imagen del juego, que sigue visible mientras editas.
- Fuente del menú: la i y la j tienen su punto; los nombres de paleta caben en la línea. Desaparece el aviso de pantalla completa al abrir Imagen.

**Más rápido**
- Pantalla completa: las líneas sin sprites se saltan cuando solo cambian los sprites, los mosaicos cambiados de los mapas se encuentran antes, la imagen terminada se copia desde memoria rápida y los registros por línea ya no se escriben dos veces. 41 juegos, dibujando 1 de cada 2 fotogramas: carga de la GBA -3,7 % de mediana, Donkey Kong Country -18 %, Pokémon Pinball -13 %, Super Mario Land -7 %, Zelda Oracle of Ages -7 %, Hugo -6 %, los juegos de Pokémon -4 a -5 %.
- Modo normal: un fotograma cuyos registros por línea son iguales a los del anterior no se vuelve a escribir (mediana -1,4 %, Link's Awakening DX -5 %).
- Bucles de espera que Satoru reconoce ahora y salta: Tomb Raider (las cuatro versiones; 71 -> 89 % de velocidad), Les Visiteurs (86 -> 99 %, pantalla completa 74 -> 97 %), Penta Dragon y Aretha II (pantalla completa).
- Específico de juegos: Heroes of Might and Magic (79 -> 94 %), Popeye (J) (77 -> 100 %), Dragon Warrior III (carga de la GBA -15 %).
- MBC1: volver a escribir el mismo número de banco ya no reconstruye el mapa de memoria; Yu-Gi-Oh! Duel Monsters (J) 87 -> 99 %.
- Las lecturas del estado de HDMA corren desde memoria rápida: Donkey Kong Country -8 %, Bichos -6 %, Atlantis -5 %, Hugo -4 % de carga de la GBA.

**Corregido**
- Pantalla completa: el rótulo deslizante de Mario Tennis se dibujaba desplazado y doble.
- Completa 4:3 y 10:9 se quedaban en negro en algunos casos en que Completa mostraba la imagen.

**Notas**
- ROM de prueba: 206/916, como antes. Las partidas guardadas de versiones anteriores se conservan tal cual.
- 47 juegos se ejecutaron 10.000 fotogramas cada uno frente a v0.30.1 (normal y pantalla completa): ninguno más lento, ninguno colgado.
- Los juegos que dependen de la velocidad de la GBA (European Super League y otros) pueden tomar otro curso con los mismos botones. No es un error.

**Descargas**

| Archivo | Para |
|---|---|
| `satoru_v0.31.0.gba` | todos los cartuchos flash |
| `satoru_v0.31.0_everdrive.gba` | EverDrive GBA (código de juego RTCX) |
| `satoru_v0.31.0_everdrive_SATR.gba` | EverDrive GBA con código de juego SATR – build de prueba |
| `satoru_v0.31.0_ezo.gba` | EZ-Flash Omega |
| `satoru_v0.31.0_ezode.gba` | EZ-Flash Omega Definitive Edition |
| `satoru_v0.31.0_superchis.gba` | SuperChis / SuperCard (SuperFW) – build de prueba |
| `satoru_v0.31.0_rumble.gba` | cartuchos con vibración en el pin GPIO 3 |
| `satoru_v0.31.0_batteryless_carts.gba` | cartuchos repro con SRAM pero sin pila |

**Problemas conocidos**
- Tras volver de un modo de pantalla completa a Normal (L+Izquierda o Imagen -> Imagen), la imagen puede mostrar mosaicos incorrectos (Shantae, Donkey Kong Country, Moorhuhn 2).
- En juegos con mucho desplazamiento, la pantalla completa sigue siendo más lenta que el modo normal: allí Normal es la opción más rápida.
- Aún sin probar en hardware real: el brillo de los mosaicos del menú sobre el juego oscurecido, la escritura en flash de la versión batteryless, las versiones multiboot con el nuevo menú.

### v0.30.1 (29/11/2026)

**Pantalla completa mucho más rápida**
- La pantalla completa solo vuelve a dibujar lo que ha cambiado: las líneas con registros, tiles, mapas y sprites iguales se conservan; los tiles y mapas que un juego vuelve a escribir sin cambios, o un cambio solo de paletas, ya no redibujan la imagen; una línea se dibuja al empezar solo donde el juego escribe tiles mientras tanto.
- 58 juegos, 10.000 fotogramas cada uno (Auto): 94,9 % de velocidad media (v0.30.0: 89,7 %), 41 de ellos en tiempo real (v0.30.0: 28). Carga de la GBA, Auto: Beach'n Ball 185 -> 88 %, Los Pitufos 208 -> 124 %, Link's Awakening DX 81 -> 36 %, Pokémon Oro 85 -> 64 %, Polished Crystal 80 -> 56 %, Donkey Kong Country 100 -> 83 %.
- Modo normal: las escrituras en VRAM que no cambian nada ya no marcan tiles como cambiados (Pokémon algo más rápido).

**ROMs con cabecera de copiadora**
- Una ROM de Game Boy con la cabecera de 512 bytes de una copiadora delante arranca ahora como sin ella (Battle Arena Toshinden, FIFA Soccer '97, Home Alone 2, Mini 4 Boy en algunas colecciones), también cuando la carga el menú de un EverDrive o EZ-Flash; antes Satoru mostraba "No ROMs found".

**Notas**
- ROMs de prueba: 206/916, como antes. Las partidas de versiones anteriores se mantienen tal cual.
- Algunos juegos dependen de lo rápido que trabaja la GBA (European Super League, Batman of the Future y otros): con el código más rápido pueden tomar otro rumbo con los mismos botones que en v0.30.0. No es un error.
- Los créditos citan el fork de Goomba Color de Lesserkuma como fuente del guardado sin pila.

**Descargas**

| Archivo | Para |
|---|---|
| `satoru_v0.30.1.gba` | todos los cartuchos flash |
| `satoru_v0.30.1_everdrive.gba` | EverDrive GBA (código de juego RTCX) |
| `satoru_v0.30.1_everdrive_SATR.gba` | EverDrive GBA con código de juego SATR – build de prueba |
| `satoru_v0.30.1_ezo.gba` | EZ-Flash Omega |
| `satoru_v0.30.1_ezode.gba` | EZ-Flash Omega Definitive Edition |
| `satoru_v0.30.1_superchis.gba` | SuperChis / SuperCard (SuperFW) – build de prueba |
| `satoru_v0.30.1_rumble.gba` | cartuchos con vibración en el pin GPIO 3 |
| `satoru_v0.30.1_batteryless_carts.gba` | cartuchos repro con SRAM pero sin pila |

**Problemas conocidos**
- En juegos con mucho scroll la pantalla completa sigue siendo más lenta que el modo normal (Donkey Kong Country, Beach'n Ball, Pooh's Hunny Safari, Dukes of Hazzard): allí Normal es la opción más rápida.
- Build sin pila: la escritura en un chip flash real aún no se ha probado en hardware.

### v0.30.0 (28/11/2026)

**Nuevo: tres tipos de cartucho más**
- **MBC7** – Kirby Tilt 'n' Tumble y Command Master, con sensor de inclinación y guardado en EEPROM. La cruceta inclina la Game Boy (poco a poco, como el sensor), B da un golpe (Kirby salta) y, manteniendo R, el juego recibe la cruceta (Kirby mira alrededor). En Command Master es al revés: la cruceta va al juego y R + cruceta inclina.
- **MBC6** – Net de Get - Minigame @ 100 arranca; los menús y los minijuegos funcionan y la RAM del cartucho se guarda. La flash para minijuegos descargados con el Mobile Adapter se lee vacía.
- **TAMA5** – Tamagotchi 3 con su reloj: la mascota se conserva en la partida y el reloj se pone al día con el reloj del cartucho GBA, si lo tiene.

**Nuevo: build para cartuchos repro sin pila**
- `satoru_v0.30.0_batteryless_carts.gba` guarda la SRAM de la GBA también en la flash ROM del cartucho y la copia de vuelta al encender. Escribe al abrir y cerrar el menú (pregunta antes: A sí, B no), tras un guardado rápido y en Suspender, Reiniciar y Salir, cada vez solo si algo cambió. Select+Arriba+B al encender arranca sin la partida.
- La detección y escritura de la flash proceden del fork de Goomba Color de Lesserkuma. Los demás builds no contienen este código y no cambian.

**Nuevo: modo de pantalla Completa 10:9**
- **Pantalla -> Imagen -> Completa 10:9**: la forma propia de la Game Boy, 177x160 en el centro, escalada igual en ambas direcciones.

**Botones**
- **Select+L** abre el menú (mantén L primero, así el juego no ve Select). L+R ya no lo abre.
- **L+Izquierda** pasa al instante al siguiente modo de pantalla (Normal, Completa, Completa 4:3, Completa 10:9).
- El aviso de pantalla completa aparece ahora una vez al abrir Pantalla, y "Pulsa A" está más abajo.

**Más rápido**
- Satoru reconoce más bucles de espera (consulta de un byte de HRAM, de LY, de STAT o del mando) y termina la línea al momento en lugar de ejecutarlos. Modo normal, 10.000 fotogramas cada uno: Babe and Friends 81 -> 100 %, Casper 88 -> 99 %, Rugrats 88 -> 98 %, Die Maus 74 -> 95 %, Doug 88 -> 95 %, F1 Championship Season 2000 85 -> 95 %, Evel Knievel 82 -> 92 %, Toy Story Racer 80 -> 90 %, 3D Pocket Pool 69 -> 82 %.

**Correcciones**
- La carga rápida en juegos de Game Boy (sin Color) activaba la doble velocidad y mapeaba un banco de RAM equivocado en $D000: Tamagotchi 3 se reiniciaba tras cada carga rápida y en Pokémon Rojo los sprites volvían con colores erróneos.
- Aviso de pantalla completa en español: coma en lugar de punto y coma (la fuente no lo tiene).

**Notas**
- ROMs de prueba: 206/916, como antes. Las partidas de versiones anteriores se mantienen tal cual.

**Descargas**

| Archivo | Para |
|---|---|
| `satoru_v0.30.0.gba` | todos los cartuchos flash |
| `satoru_v0.30.0_everdrive.gba` | EverDrive GBA (código de juego RTCX) |
| `satoru_v0.30.0_everdrive_SATR.gba` | EverDrive GBA con código de juego SATR – build de prueba |
| `satoru_v0.30.0_ezo.gba` | EZ-Flash Omega |
| `satoru_v0.30.0_ezode.gba` | EZ-Flash Omega Definitive Edition |
| `satoru_v0.30.0_superchis.gba` | SuperChis / SuperCard (SuperFW) – build de prueba |
| `satoru_v0.30.0_rumble.gba` | cartuchos con vibración en el pin GPIO 3 |
| `satoru_v0.30.0_batteryless_carts.gba` | cartuchos repro con SRAM pero sin pila – **nuevo** |

**Problemas conocidos**
- Build sin pila: la escritura en un chip flash real aún no se ha probado en hardware; contad cómo funciona en vuestro cartucho.
- MBC7: la fuerza y la velocidad de la inclinación solo se ajustaron en un emulador; el sensor de inclinación del EverDrive GBA Pro aún no se usa. No se ha comprobado dónde usa Command Master la inclinación.

### v0.20.2 (28/11/2026)

Incluye también v0.20.1, que salió como corrección sin notas.

**Nuevo: paletas propias**
- **Pantalla -> Paleta -> Propia 1-3**: tres paletas propias al final de la lista. A abre un editor con los colores del fondo, los sprites 1 y los sprites 2 (cuatro de cada): elige un color con la cruceta, A lo edita (Izquierda/Derecha: rojo, verde, azul; Arriba/Abajo: 0-31, se repite al mantener). Como en el resto de Pantalla, el fondo es negro y el juego aparece durante 2 segundos tras cada cambio.
- Una paleta nueva empieza como copia de la mostrada antes; cada cambio se guarda en la partida.

**Paletas por juego** (desde v0.20.1)
- Una paleta elegida a mano se mantiene ahora para ese juego (para los últimos 8 juegos), también tras Reiniciar y tras apagar. Antes, cada reinicio volvía a la paleta automática, y al encender la última paleta elegida se aplicaba al juego que arrancara. Elegir de nuevo la paleta automática la elimina.

**Menú** (desde v0.20.1)
- Alemán: la entrada que sale de Satoru se llama ahora "Beenden" (antes "Zurueck", que sonaba a "volver al juego").

**Notas**
- Los ajustes de la partida crecen 112 bytes por esto; las partidas de versiones anteriores se adoptan automáticamente.
- ROMs de prueba: 206/916, como en v0.20.

**Descargas**

| Archivo | Para |
|---|---|
| `satoru_v0.20.2.gba` | todos los flashcarts |
| `satoru_v0.20.2_everdrive.gba` | EverDrive GBA (código de juego RTCX) |
| `satoru_v0.20.2_everdrive_SATR.gba` | EverDrive GBA con código SATR – versión de prueba |
| `satoru_v0.20.2_ezo.gba` | EZ-Flash Omega |
| `satoru_v0.20.2_ezode.gba` | EZ-Flash Omega Definitive Edition |
| `satoru_v0.20.2_superchis.gba` | SuperChis / SuperCard (SuperFW) – versión de prueba |
| `satoru_v0.20.2_rumble.gba` | cartuchos con vibración por el pin GPIO 3 |

**Problemas conocidos**
- Las paletas propias y por juego valen para juegos de Game Boy sin colores propios; los juegos de GBC y los de SGB que envían sus colores los conservan.
- Los juegos hi-colour (The Fish Files, Deadly Skies, The New Addams Family) van a un 57-60 % aprox.
- La pantalla completa se dibuja por software; muchos juegos van con ella por debajo de la velocidad completa (81 % de media).
- Rayman 2 va a un 92 % aprox., las carreras de LEGO Racers a un 85 % aprox.
- En uno de los 83 escenarios de prueba, Polished Crystal mostró su pantalla de error (pila) tras unos 31.000 fotogramas; la causa sigue sin conocerse.
- La fuente del menú no tiene acentos ni diéresis, por eso las traducciones están escritas sin ellos.
- Para guardar con la mayor seguridad, usa un cartucho con 64 KB de SRAM. Haz copia de seguridad de las partidas importantes.

### v0.20 (28/11/2026)

**Lo más importante**
- Muchos juegos que iban lentos ahora van a velocidad completa o casi: Satoru reconoce más bucles en los que los juegos esperan una línea de pantalla, un modo de pantalla o un HDMA, y se salta la espera.
- Nuevo ajuste de imagen **Completa 4:3**; **Estirada** desaparece.
- Siete juegos que se colgaban, se quedaban parados o mostraban imágenes erróneas ahora funcionan (ver Corregido).
- 224 juegos se ejecutaron 10.000 fotogramas cada uno en modo normal y en pantalla completa junto al núcleo de Game Boy de mGBA: ninguno se cuelga. Velocidad media del 94 % en modo normal y del 81 % en pantalla completa.

**Imagen**
- **Pantalla -> Imagen -> Completa 4:3**: la imagen de pantalla completa en 4:3 (213x160), centrada con franjas negras a los lados. La misma velocidad que Completa.
- Se ha eliminado **Estirada** (160x160); Completa y Completa 4:3 la sustituyen. Un ajuste Estirada guardado arranca como Normal.
- Varias DMA de OAM en un mismo fotograma muestran sus sprites por franjas, cada una en las líneas para las que se cargó.
- El aviso de la pantalla completa tiene ahora un fondo totalmente negro y se queda al menos 2 segundos antes de que A lo cierre.

**Más rápido** (modo normal, las mismas escenas antes y después)
- Bibi Blocksberg 82 -> 100 %, Dracula 83 -> 100 %, Pooh and Tigger's Hunny Safari 77 -> 100 %, Tarzan de Disney 74 -> 100 %, Flipper & Lopaka 81 -> 98 %, Benjamin Blümchen 84 -> 97 %, Gold and Glory 83 -> 97 %, Gremlins 85 -> 97 %, Montezuma's Return 72 -> 97 %.
- Donkey Kong Country 82 -> 96 %, Rugrats: Typisch Angelica 74 -> 96 %, Supreme Snowboarding 68 -> 95 %, Antz World Sportz 71 -> 91 %, Tom and Jerry in Mouse Attacks 65 -> 87 %.
- Casper 43 -> 84 %, Babe and Friends 43 -> 76 %, Pokémon Prism 55 -> 69 %, Ottifanten 54 -> 63 %.
- Juegos hi-colour: The New Addams Family 42 -> 61 %, The Fish Files 38 -> 56 %, Alone in the Dark: The New Nightmare 51 -> 60 %.
- En pantalla completa, por ejemplo: Bibi Blocksberg 68 -> 90 %, Dracula 73 -> 92 %, Donkey Kong Country 64 -> 80 %, Rugrats 60 -> 79 %, Tarzan 60 -> 78 %, Pokémon Plata 81 -> 88 %.
- Algo más lentos: LEGO Racers en pantalla completa 85 -> 81 %, A Bug's Life en pantalla completa 87 -> 86 %, Alfred's Adventure 77 -> 76 %.

**Corregido**
- Fort Boyard se colgaba nada más arrancar.
- Montezuma's Return se quedaba parado poco después de empezar el primer nivel.
- A Bug's Life se quedaba en blanco desde el primer nivel.
- Extreme Ghostbusters tenía colores erróneos desde el nivel 2 (cielo verde, ladrillos azules).
- Rugrats: Typisch Angelica podía quedarse en negro durante minutos.
- Mortal Kombat 4: los combates mostraban un campo de juego blanco.
- Moorhuhn 2: faltaban el tiempo, los puntos y los cartuchos; a veces no se detectaban pulsaciones cortas.
- Pantalla completa: se ven los sprites y la pantalla de estado de Shantae, el héroe de Dragon Warrior III, los pájaros de Moorhuhn 2 y los luchadores de Mortal Kombat 4; Pokémon Trading Card Game ya no se queda parado al arrancar; Zelda DX ya no muestra un destello de la imagen anterior; mientras un juego tiene su LCD apagado la pantalla es blanca (Pokémon Pinball al cargar).

**Probado**
- 224 juegos de Game Boy y Game Boy Color, 10.000 fotogramas cada uno, modo normal y pantalla completa: ninguno se cuelga. Los más lentos son los juegos hi-colour The Fish Files (57 %), Deadly Skies (57 %) y The New Addams Family (60 %).
- Pokémon Polished Crystal: 83 escenarios de hasta 60.000 fotogramas (unas 21 horas de juego por modo), 98 % de media en modo normal y 89 % en pantalla completa. Las partidas que guardó cargan en mGBA.
- ROMs de prueba: 206/916, como en v0.15a.

**Descargas**

| Archivo | Para |
|---|---|
| `satoru_v0.20.gba` | todos los flashcarts |
| `satoru_v0.20_everdrive.gba` | EverDrive GBA (código de juego RTCX) |
| `satoru_v0.20_everdrive_SATR.gba` | EverDrive GBA con código SATR – versión de prueba |
| `satoru_v0.20_ezo.gba` | EZ-Flash Omega |
| `satoru_v0.20_ezode.gba` | EZ-Flash Omega Definitive Edition |
| `satoru_v0.20_superchis.gba` | SuperChis / SuperCard (SuperFW) – versión de prueba |
| `satoru_v0.20_rumble.gba` | cartuchos con vibración por el pin GPIO 3 |

**Problemas conocidos**
- Los juegos hi-colour como The Fish Files, Deadly Skies y The New Addams Family van a un 57-60 % aprox. en modo normal.
- La pantalla completa se dibuja por software: muchos juegos van por debajo de la velocidad completa con ella (81 % de media). Los efectos de sprites por línea no se muestran en pantalla completa.
- Los juegos GBC exigentes a doble velocidad pueden ir algo por debajo de la velocidad completa (Rayman 2: aprox. 92 %).
- Las carreras de LEGO Racers van a aprox. un 85 % de velocidad.
- Polished Crystal: en uno de los 83 escenarios de prueba el juego mostró su propia pantalla de error (pila) tras unos 31.000 fotogramas, mientras mGBA seguía. La causa aún no se conoce.
- La fuente del menú no tiene acentos ni diéresis, por eso las traducciones están escritas sin ellos.
- Para guardar con la mayor seguridad, usa un cartucho con 64 KB de SRAM. Con 32 KB, espera unos segundos tras guardar en el juego antes de apagar.
- Haz copia de seguridad de las partidas importantes.

### v0.15a (27/11/2026)

**Nuevo: pantalla completa**
- **Pantalla -> Imagen -> Completa**: la imagen de Game Boy en toda la pantalla de la GBA (240x160). Se dibuja por software, con doble búfer (sin desgarro). Al activarla, un aviso indica que solo algunos juegos van fluidos con ella.
- Velocidad en pantalla completa (medida en intros y pantallas de título): Tetris, LEGO Racers, Gex, Croc 100 %; Rayman 2 aprox. 99 %; Mickey's Racing Adventure aprox. 94 %; Pokémon Cristal aprox. 87 %; Croc 2 aprox. 81 %; Pokémon Azul aprox. 80 %; Pokémon Oro aprox. 77 %; Polished Crystal en el mapa aprox. 70 %.
- **Completa, fps: Auto / 60 / 30 / 20 / 15**: cada cuánto dibuja un fotograma la pantalla completa. Auto: uno de cada 2 mientras el juego va a tiempo, uno de cada 4 cuando se retrasa. Menos fotogramas dejan más tiempo al juego.
- **Completa, pal./linea: SI / NO** (activado por defecto): colores que cambian de una línea a otra, como en el modo normal. Los logos de LEGO Racers, la intro de Mickey's Racing Adventure y las escenas de Croc 2 se ven ahora como en el hardware. Desactivado: como mucho dos juegos de paletas por imagen.

**Menú**
- Nueva última entrada **Creditos**: las personas y proyectos en los que se basa Satoru. "por Excalica" pasa arriba, junto al logo.

**Corregido**
- `tools/satorusave.py`: al importar una partida con reloj (Pokémon Oro/Plata/Cristal y hacks) en un archivo de guardado de GBA sin ajustes, el modo de juego quedaba en "GB". Los juegos solo para GBC como Polished Crystal fallaban entonces con su pantalla de error. Los ajustes nuevos reciben ahora los valores por defecto de Satoru.

**Descargas**

| Archivo | Para |
|---|---|
| `satoru_v0.15a.gba` | todos los flashcarts |
| `satoru_v0.15a_everdrive.gba` | EverDrive GBA (código de juego RTCX) |
| `satoru_v0.15a_everdrive_SATR.gba` | EverDrive GBA con código SATR – versión de prueba |
| `satoru_v0.15a_ezo.gba` | EZ-Flash Omega |
| `satoru_v0.15a_ezode.gba` | EZ-Flash Omega Definitive Edition |
| `satoru_v0.15a_superchis.gba` | SuperChis / SuperCard (SuperFW) – versión de prueba |
| `satoru_v0.15a_rumble.gba` | cartuchos con vibración por el pin GPIO 3 |

**Problemas conocidos**
- Algunos juegos de GBC exigentes a doble velocidad pueden ir algo por debajo de la velocidad completa (Rayman 2: alrededor del 94 %).
- La pantalla completa se dibuja por software: muchos juegos van por debajo de la velocidad completa con ella (ver arriba). Los efectos de sprites por línea no se muestran en pantalla completa.
- Las carreras de LEGO Racers funcionan a aproximadamente el 85 % de velocidad.
- La fuente del menú no tiene tildes ni eñes, así que las traducciones se escriben sin ellas.
- Para guardar con la máxima seguridad, usa un cartucho con 64 KB de SRAM. Con 32 KB, espera unos segundos tras guardar en el juego antes de apagar.
- Es una versión alpha. Haz copia de seguridad de tus partidas importantes.

### v0.14a (27/11/2026)

**Nuevo: colores automáticos para juegos de Game Boy**
- Los juegos de Game Boy ahora arrancan en color, elegido según el juego como en un Super Game Boy real:
  1. la paleta propia del Super Game Boy para el juego (26 títulos, p. ej. Tetris 3-A, Super Mario Land 1-F, Link's Awakening 1-E, Metroid II 4-G), reconocida por el título del juego, así que cubre todas las versiones y regiones;
  2. si no, la paleta que recomendó Nintendo Power para el juego (21 títulos, p. ej. Contra: The Alien Wars, NBA Jam, Mortal Kombat II, Space Invaders);
  3. si no, la paleta de Game Boy Color del juego (solo juegos de Nintendo, como en una Game Boy Color);
  4. si no, la paleta estándar 1-A del Super Game Boy, como en un Super Game Boy real. Ningún juego arranca ya en escala de grises.
- Los juegos con colores propios de Super Game Boy (p. ej. Pokémon Rojo/Azul) los siguen enviando ellos mismos. Cualquier paleta se puede seguir eligiendo a mano.

**Menú**
- El texto del menú tiene fondo negro, así que se lee bien sobre el juego.
- Ajustes de pantalla: el menú es negro; tras un cambio (paleta, gamma, colores) el juego aparece durante 2 segundos para mostrar el resultado.
- La lista de paletas está dividida en páginas: Izquierda/Derecha pasa de página.

**Corregido**
- Con un marco de Super Game Boy (p. ej. Pokémon Azul), partes del marco se veían a través del menú negro.

**Descargas**

| Archivo | Para |
|---|---|
| `satoru_v0.14a.gba` | todos los flashcarts |
| `satoru_v0.14a_everdrive.gba` | EverDrive GBA (código de juego RTCX) |
| `satoru_v0.14a_everdrive_SATR.gba` | EverDrive GBA con código SATR – versión de prueba |
| `satoru_v0.14a_ezo.gba` | EZ-Flash Omega |
| `satoru_v0.14a_ezode.gba` | EZ-Flash Omega Definitive Edition |
| `satoru_v0.14a_superchis.gba` | SuperChis / SuperCard (SuperFW) – versión de prueba |
| `satoru_v0.14a_rumble.gba` | cartuchos con vibración por el pin GPIO 3 |

**Problemas conocidos**
- Algunos juegos de GBC exigentes a doble velocidad pueden ir algo por debajo de la velocidad completa (Rayman 2: alrededor del 94 %).
- Las carreras de LEGO Racers funcionan a aproximadamente el 85 % de velocidad.
- La fuente del menú no tiene tildes ni eñes, así que las traducciones se escriben sin ellas.
- Para guardar con la máxima seguridad, usa un cartucho con 64 KB de SRAM. Con 32 KB, espera unos segundos tras guardar en el juego antes de apagar.
- Es una versión alpha. Haz copia de seguridad de tus partidas importantes.

### v0.13a (27/11/2026)

**Corregido**
- **LEGO Racers** se quedaba colgado en la pantalla del logo al arrancar.
- **LEGO Racers:** en las carreras el cielo, las nubes, la carretera y la barra de estado tenían colores incorrectos. Las escrituras de paleta mientras se dibuja la pantalla ahora se ignoran, como en el hardware.

**Más rápido**
- **LEGO Racers:** carreras de aproximadamente el 70 % al 85 % de velocidad.
- **Mickey's Racing Adventure:** el mapa del mundo del 60 % a velocidad completa.

**Probado**
- **Gex – Enter the Gecko** funciona a velocidad completa. Nota: los logos del principio solo avanzan con el **botón B**. A y Start no hacen nada ahí; el juego se comporta igual en el hardware.
- **Mickey's Racing Adventure:** la intro, los menús, las escenas, el mapa del mundo y el guardado funcionan. Las carreras aún no se han probado.
- ROMs de prueba: 206 de 916 superadas, como antes.

**Descargas**

| Archivo | Para |
|---|---|
| `satoru_v0.13a.gba` | todos los flashcarts |
| `satoru_v0.13a_everdrive.gba` | EverDrive GBA (código de juego RTCX) |
| `satoru_v0.13a_everdrive_SATR.gba` | EverDrive GBA con código SATR – versión de prueba |
| `satoru_v0.13a_ezo.gba` | EZ-Flash Omega |
| `satoru_v0.13a_ezode.gba` | EZ-Flash Omega Definitive Edition |
| `satoru_v0.13a_superchis.gba` | SuperChis / SuperCard (SuperFW) – versión de prueba |
| `satoru_v0.13a_rumble.gba` | cartuchos con vibración por el pin GPIO 3 |

**Problemas conocidos**
- Algunos juegos de GBC exigentes a doble velocidad pueden ir algo por debajo de la velocidad completa (Rayman 2: alrededor del 94 %).
- Las carreras de LEGO Racers funcionan a aproximadamente el 85 % de velocidad.
- La fuente del menú no tiene tildes ni eñes, así que las traducciones se escriben sin ellas.
- Para guardar con la máxima seguridad, usa un cartucho con 64 KB de SRAM. Con 32 KB, espera unos segundos tras guardar en el juego antes de apagar.
- Es una versión alpha. Haz copia de seguridad de tus partidas importantes.

### v0.12a (27/11/2026)

**Corregido**
- **Pokémon Cristal** (alemán *Kristall*, japonés *Crystal* y otras versiones) se quedaba en una pantalla negra tras la pantalla de copyright. Llegó con la corrección de Rayman 2 de la v0.11-alpha: la interrupción VBlank ya no llegaba al juego.
- **Croc** se quedaba en una pantalla negra tras *Start Game* (misma causa).
- **Croc 2:** el borde del agua en la parte inferior de la pantalla faltaba o salía demasiado bajo.
- **Pokémon Polished Crystal:** en las páginas de datos de los Pokémon, una ventana tapaba los textos de experiencia, habilidad y objeto.
- **SRAM de GBA de 32 KB** (por defecto en mGBA y en algunos flashcarts): los juegos con 32 KB de RAM de cartucho que la activan y desactivan muy a menudo, como Polished Crystal al empezar *New Game*, se quedaban en negro, porque el autoguardado empaquetaba toda la partida cada vez. Ahora empaqueta cuando el juego deja la RAM del cartucho desactivada medio segundo.

**Cambiado**
- La interrupción HBlank llega ahora en el HBlank de la línea en vez de al comienzo de la siguiente, como en el hardware real. Esto corrige los efectos de pantalla anteriores, y la barra de estado de Rayman 2 sigue funcionando. ROMs de prueba: 206 de 916 superadas (antes 205); algo más rápido (−0,14 % de tiempo de CPU).

**Otros**
- Satoru tiene ahora licencia GPL (versión 2 o posterior), ver `LICENSE`.
- El README está disponible en inglés, alemán, español, francés e italiano.

**Descargas**

| Archivo | Para |
|---|---|
| `satoru_v0.12a.gba` | todos los flashcarts |
| `satoru_v0.12a_everdrive.gba` | EverDrive GBA (código de juego RTCX) |
| `satoru_v0.12a_everdrive_SATR.gba` | EverDrive GBA con código SATR – versión de prueba |
| `satoru_v0.12a_ezo.gba` | EZ-Flash Omega |
| `satoru_v0.12a_ezode.gba` | EZ-Flash Omega Definitive Edition |
| `satoru_v0.12a_superchis.gba` | SuperChis / SuperCard (SuperFW) – versión de prueba |
| `satoru_v0.12a_rumble.gba` | cartuchos con vibración por el pin GPIO 3 |

**Problemas conocidos**
- Algunos juegos de GBC exigentes a doble velocidad pueden ir algo por debajo de la velocidad completa (Rayman 2: alrededor del 94 %).
- La fuente del menú no tiene tildes ni eñes, así que las traducciones se escriben sin ellas.
- Para guardar con la máxima seguridad, usa un cartucho con 64 KB de SRAM. Con 32 KB, espera unos segundos tras guardar en el juego antes de apagar.
- Es una versión alpha. Haz copia de seguridad de tus partidas importantes.

### v0.11-alpha (26/11/2026)

**Corregido**
- **Rayman 2 – The Great Escape:** al empezar un nivel faltaba la barra de estado y, al perder una vida, toda la pantalla salía corrupta. El juego divide la pantalla con una interrupción HBlank en la última línea visible; Satoru la lanzaba un fotograma tarde, después de la interrupción VBlank. Ahora llega primero, como en el hardware real. Rayman 2 coincide ahora con el emulador de referencia (mGBA) en todos los puntos que probamos.

**Nuevo**
- **Versión para SuperChis / SuperCard** (`satoru_v0.11-alpha_superchis.gba`) para cartuchos con SuperFW. **Versión de prueba:** por ahora es igual que la versión estándar (reloj detectado, código de juego GMBC). Aún no se ha probado en el cartucho, así que agradecemos mucho los comentarios. En SuperFW, usa *Save to SD* en el menú del juego o *Direct-Save* para que la partida llegue a la tarjeta SD.

**Otros**
- El menú muestra el nuevo número de versión (v0.11-alpha).

Sin cambios en las ROMs de prueba (916); la velocidad no cambia (+0,07 %, dentro del margen de ruido).

**Descargas**

| Archivo | Para |
|---|---|
| `satoru_v0.11-alpha.gba` | todos los flashcarts |
| `satoru_v0.11-alpha_everdrive.gba` | EverDrive GBA (código de juego RTCX) |
| `satoru_v0.11-alpha_everdrive_SATR.gba` | EverDrive GBA con código SATR – versión de prueba |
| `satoru_v0.11-alpha_ezo.gba` | EZ-Flash Omega |
| `satoru_v0.11-alpha_ezode.gba` | EZ-Flash Omega Definitive Edition |
| `satoru_v0.11-alpha_superchis.gba` | SuperChis / SuperCard (SuperFW) – versión de prueba |
| `satoru_v0.11-alpha_rumble.gba` | cartuchos con vibración por el pin GPIO 3 |

**Problemas conocidos**
- Algunos juegos de GBC exigentes a doble velocidad pueden ir algo por debajo de la velocidad completa (Rayman 2: alrededor del 94 %).
- La fuente del menú no tiene tildes ni eñes, así que las traducciones se escriben sin ellas.
- Para guardar con la máxima seguridad, usa un cartucho con 64 KB de SRAM. Con 32 KB, espera unos segundos tras guardar en Pokémon antes de apagar.
- Es una versión alpha. Haz copia de seguridad de tus partidas importantes.

### v0.1-alpha

Primera alpha, sobre el código de MiGoomba y Jagoomba Color (ver *De dónde vienen las funciones* en el README). De MiGoomba: guardado directo en la SRAM sin el menú y la rutina de vibración. De Jagoomba Color y MiGoomba: las versiones para EZ-Flash. También incluidos: autoguardado, reloj MBC3 completo, modo de guardado para Pokémon Cristal japonés, áreas de color SGB, colores de la pantalla LCD de GBC, modo estirado y la versión para EverDrive. Nuevo en Satoru: el nuevo menú con 5 idiomas.

---

## Français

Satoru s'appuie sur Goomba, Goomba Color, Jagoomba Color et MiGoomba ; ce qui en vient est listé dans le README sous *D'où viennent les fonctions*. Les notes ci-dessous décrivent ce qui a changé dans Satoru.

### Satoru v2.0a (2026-12-30)

Cette version corrige trois défauts de la v2.0. Tout le reste est comme avant : le menu, la vitesse, les sauvegardes et les états.

> [!CAUTION]
> **Satoru-Multi-Patcher v2.0a va avec Satoru v2.0a.** Le traducteur n'accepte que les fichiers de l'émulateur de cette version, créez donc de nouveau vos jeux traduits si vous voulez y jouer avec la v2.0a. Ceux que vous avez déjà créés continuent de fonctionner, mais sans ces corrections.
>
> **Sauvegardez votre fichier de sauvegarde GBA (`.sav`) avant le premier démarrage.** Les sauvegardes et les états de la v2.0 restent utilisables. Votre linker les retrouve par le nom du fichier, donnez donc au nouveau fichier le nom de l'ancien.
>
> **Les jeux traduits se terminent maintenant par `-tl`** (pour *translated*, traduit), par exemple `Jeu-tl.gba`. Vous les distinguez ainsi des jeux sans traduction, et les deux peuvent se trouver côte à côte. Donnez aussi le nouveau nom à la sauvegarde : `Jeu.sav` devient `Jeu-tl.sav`. Sinon, elle semblera avoir disparu.
>
> **EverDrive GBA Pro :** n'activez Tilt pour Satoru dans l'EverDrive qu'avec `satoru_v2.0a_everdrive_pro_tilt_experimental.gba`. Avec tout autre build, cela endommagerait les sauvegardes.
>
> **SuperChis et SuperCard (SuperFW) : vous remplacez un ancien fichier Satoru par un fichier du même nom ?** Ouvrez-le dans SuperFW sans le lancer, appuyez deux fois sur R (*Options de correctifs*) et lancez *PatchEngine*. Sinon, SuperFW met les anciens correctifs dans le nouveau fichier et l'écran reste blanc. Cela vaut aussi pour un jeu que vous avez recréé. Avec un nouveau nom de fichier, SuperFW pose lui-même la question des correctifs : répondez **Oui**.

**Corrigé**
- **Plantages dans les jeux qui changent de couleurs au milieu de l'image :** Sanrio Timenet - Kako Hen et Mirai Hen (Japon, Rev 1 comprise), Marvin Strikes Back! (États-Unis), WCW Mayhem (États-Unis, Europe) et Nakayoshi Cooking Series 1 (Japon) pouvaient planter, et sur SuperChis et SuperCard aussi le premier Tamagotchi (toutes les versions) et, avec leur traduction, Puzz Loop (Japon) et Heroic Sword. Ils fonctionnent maintenant.
- **Image fausse après le chargement d'un état :** certains jeux copient leurs graphismes petit à petit pendant que l'image se dessine. Si vous chargiez un état juste à ce moment-là, des parties de l'image étaient ensuite fausses, par exemple dans A Bug's Life et NHL 2000. C'est corrigé pour tous les jeux.
- **Blocage à l'allumage :** selon le menu du linker, Satoru pouvait rester bloqué au démarrage dès qu'il y avait une sauvegarde sur la cartouche. Il démarre maintenant, quoi que le menu laisse en mémoire.

**Bon à savoir**
- **Satoru comme plugin sur l'EZ-Flash Omega ou l'Omega DE :** un jeu de 4 Mo comme Shantae y affiche un écran blanc ? Utilisez alors comme plugin `satoru_v2.0a_ezo_plugin.gba` (Omega) ou `satoru_v2.0a_ezode_plugin.gba` (Omega DE). Les deux ne servent qu'à cela, pas au Multi-Patcher. Copiez le fichier dans `/SYSTEM/PLUG` sur la carte SD, sous le nom `gbc.gba` pour les jeux `.gbc` et une seconde fois sous le nom `gb.gba` pour les jeux `.gb`. Cela ne marche qu'avec le kernel *SimpleLight*. Toutes les étapes : [guide (en anglais)](docs/EZ-Flash_Plugin.md). [Dites-nous](https://github.com/Excalica/Satoru/issues), s'il vous plaît, si cela marche chez vous. Ne lancez Pokémon Cristal (Japon) qu'en `.gba`, pas comme plugin : avec le même fichier de sauvegarde, le plugin écrase la sauvegarde de la `.gba`.
- **Pokémon Rouge, Vert et Bleu (Japon) et Pokémon Vert (États-Unis) :** sur SuperChis et SuperCard aussi, n'éteignez que lorsque le message de sauvegarde a **disparu**. Avec les autres jeux de rôle Pokémon, la sauvegarde y est déjà sur la carte SD quand le jeu dit qu'il a sauvegardé. Pour cela, le jeu doit être lancé en `.gba` avec *DirectSave*.
- Toutes les autres remarques sur la v2.0 restent valables : [Satoru v2.0](https://github.com/Excalica/Satoru/releases/tag/v2.0).

**Aussi dans cette version : SuperFW 0.24 Satoru Edition** (`superfw-0.24-satoru-edition-chis.fw`)

Une version non officielle du firmware SuperFW avec Satoru v2.0a intégré. Choisissez dans SuperFW un fichier `.gb` ou `.gbc`, il démarre alors dans Satoru.
- **Uniquement pour la SuperChis (ChisCart).** Ne l'installez sur aucune autre cartouche, pas non plus sur une SuperCard SD ou Lite.
- **Testée seulement brièvement sur du vrai matériel.** Faites d'abord une copie de votre carte SD et signalez son comportement, en bien comme en mal.
- Ne l'installez que si la batterie de la console est pleine et n'éteignez pas pendant ce temps.
- Vos sauvegardes sont dans `JEU.satoru.sav` et arrivent sur la carte SD au prochain allumage. Si le courant est coupé pendant que le firmware les écrit, elles ne sont pas perdues : le démarrage suivant termine de les écrire. Un `JEU.sav` déjà présent est repris au premier démarrage et reste tel quel.
- **Si la pile de la cartouche est vide, le firmware n'écrase plus votre sauvegarde sur la carte SD avec la mémoire vide.** SuperFW affiche alors « Battery empty? Kept the SD save ». Seul ce qui n'était pas encore sur la carte SD est perdu. Cela ne vaut que pour le Satoru intégré.
- **Les jeux se lancent maintenant correctement depuis la liste des jeux récents** (*ROMs récentes*). Jusqu'ici, pour les jeux Game Boy et ceux des autres émulateurs, SuperFW chargeait l'entrée du dessus et utilisait pour elle le fichier de sauvegarde du jeu choisi.
- Code source (GPL) : [github.com/Excalica/superfw](https://github.com/Excalica/superfw/tree/satoru), branche `satoru`.

### Satoru v2.0 (2026-12-28)

Cette version corrige ce qui n'allait pas encore dans la XMas Edition. Charger un état ne bloque plus aucun jeu, les sauvegardes sont plus sûres, le plein écran montre bien moins d'images déchirées, et presque tous les défauts d'image de la dernière liste des défauts connus ont disparu. Le menu a de nouvelles tuiles, et chaque design a trois bordures à lui.

▶ **Vidéo :** [Satoru v2.0 sur YouTube](https://youtu.be/r56jp-irHPw) (26 minutes, en anglais)

> [!CAUTION]
> **Satoru-Multi-Patcher v2.0 va avec Satoru v2.0.** Désormais, les deux ont toujours le même numéro de version, et une correction porte une lettre en plus : v2.0a, v2.0b. Le traducteur n'accepte que les fichiers de l'émulateur de cette version, créez donc de nouveau vos jeux traduits.
>
> **Sauvegardez votre fichier de sauvegarde GBA (`.sav`) avant le premier démarrage** et gardez votre version précédente.
>
> **EverDrive GBA Pro :** n'activez Tilt pour Satoru dans l'EverDrive qu'avec `satoru_v2.0_everdrive_pro_tilt_experimental.gba`. Avec tout autre build, cela endommagerait les sauvegardes. Ce build est expérimental. À n'utiliser que dans le Satoru Multi-Patcher, et seulement pour les jeux avec capteur d'inclinaison : Kirby Tilt 'n' Tumble (USA), Koro Koro Kirby (Japon) et Command Master (Japon).
>
> **SuperChis et SuperCard (SuperFW) : cette version n'a été testée que brièvement sur du vrai matériel (SuperChis Prime).** Faites d'abord une copie de votre carte SD, s'il vous plaît, et [dites-nous](https://github.com/Excalica/Satoru/issues) ce qui marche bien et ce qui ne marche pas.
>
> **SuperChis et SuperCard (SuperFW) : avant de changer de carte SD ou d'en modifier les fichiers sur le PC, allumez la console une fois et attendez que la liste des fichiers de SuperFW s'affiche.** Sans *DirectSave*, votre dernière sauvegarde n'est dans le `.sav` qu'à ce moment-là.
>
> **SuperChis et SuperCard (SuperFW) : vous remplacez un ancien fichier Satoru par un fichier du même nom ?** Ouvrez-le dans SuperFW sans le lancer, appuyez deux fois sur R (*Options de correctifs*) et lancez *PatchEngine*. Sinon, SuperFW met les anciens correctifs dans le nouveau fichier et l'écran reste blanc. Cela vaut aussi pour un jeu que vous avez recréé. Avec un nouveau nom de fichier, SuperFW pose lui-même la question des correctifs : répondez **Oui**.
>
> **Vous jouiez déjà avec Satoru, et il n'y a pas encore de `.sav` de ce nom sur la carte SD ?** Alors vos sauvegardes ne sont que dans la mémoire à pile de la cartouche, et SuperFW l'efface au premier démarrage normal. Mettez-les d'abord sur la carte SD, avec chacun de vos fichiers Satoru, avant d'en lancer un comme d'habitude :
> 1. Après *PatchEngine* (ou **Oui**), mettez dans *Options de correctifs* le *Mode Sauvegarde* sur *SRAM*. Appuyez sur L (*Options de chargement*) et mettez *Chargement sauv.* sur *Manuel*. Il peut y être écrit *Effacer*, et cela efface vos sauvegardes. Mettez *Écriture sauv.* sur *Démarrage*.
> 2. Appuyez encore sur L, choisissez *Charger la ROM pour GBA*, puis quittez Satoru avec *Quitter*. SuperFW écrit le `.sav`.
> 3. Dès le démarrage suivant (*Mode Sauvegarde : DirectSave*), chaque sauvegarde va d'elle-même sur la carte SD.
>
> **Mise à jour depuis v1.1 ou antérieure :** lisez aussi les notes de la v1.11 plus bas (nouvelle clé des sauvegardes).

**Nouveau**
- **Satoru demande avant qu'un état remplace une sauvegarde** : si la sauvegarde de la cartouche n'est pas celle de l'état, il demande avant de le charger, aussi au démarrage avec *Charger état auto*. Il demande aussi avant de supprimer ou de remplacer un état. *Demander au chargement*, dans *Config*, désactive la question quand vous chargez vous-même, dans le menu et avec R+Start. R+Select sauvegarde sans question. (Les deux raccourcis sont désactivés tant que vous ne les activez pas à la dernière ligne des menus *Sauver* et *Charger*.)
- **Menu** : de nouvelles tuiles, avec une plaque propre à chaque design, celui de Noël compris, et trois bordures Satoru par design (*Écran*, *Bordure Satoru*).
- **L'accueil a disparu,** celui qui venait à la première ouverture du menu. Le design de Noël reste dans la liste ; une nouvelle installation commence avec le design « Satoru ».
- **Game Boy Wars 3** a besoin de 128 Ko pour sa sauvegarde, et Satoru a 32 Ko pour elle. Il vous avertit à chaque démarrage.
- **Un dossier entier d'un coup** : Satoru-Multi-Patcher fait une ROM à part de chaque jeu d'un dossier et de tous ses sous-dossiers, avec sa traduction s'il y en a une. Choisissez *Dossier entier* dans *Créer la ROM*. Vous pouvez arrêter et reprendre plus tard, et une liste vous dit ce qu'est devenu chaque jeu. Décompressez d'abord les fichiers ZIP. Sa fenêtre a le nouvel aspect du menu de Satoru.
- **SuperChis et SuperCard (SuperFW) :** les sauvegardes vont directement sur la carte SD (*DirectSave*) pendant que vous continuez à jouer. Si la console est éteinte pendant l'écriture, il reste l'ancienne sauvegarde ou la nouvelle, jamais un mélange. *Quitter* suit les étapes propres à la SuperCard. ChisCart a offert des cartouches pour tester Satoru. Merci !
- **SuperChis et SuperCard (SuperFW) :** avec *Oui*, SuperFW adaptait aussi quelques valeurs dans 18 jeux, parce qu'elles ressemblent à du code GBA. Dans Shrek - Fairy Tale Freakdown, un seul coup enlevait presque toute l'énergie ; dans Zelda - Oracle of Ages et Oracle of Seasons, certaines animations restaient figées. Satoru rétablit ces valeurs au démarrage du jeu.
- **Outils de sauvegarde :** `tools/satorusave.py` et le Satoru Multi-Patcher acceptent maintenant aussi les fichiers `.sav` de 128 Ko que crée SuperFW.

**Sauvegarde**
- **Charger un état ne bloque plus aucun jeu.** Bubsy II, Legend of Prince Valiant, WWF Superstars 2, The Jungle Book, Spirou, Game & Watch Gallery 2, Mogu Mogu Gombo et Nokia 3310 sont corrigés. Dans un test avec plus de 200 jeux et 200 chargements pour chacun en pleine partie, aucun ne s'est bloqué.
- Chou Gals! et Mobile Golf gardent leurs sauvegardes. GB Harobots et Bouken! Dondoko-tou les gardent dès le premier démarrage, sans ouvrir le menu.
- Avec une cartouche presque pleine, un état n'est créé que s'il peut aussi être chargé plus tard. Sinon, Satoru le dit.
- Avec une cartouche pleine, Satoru pouvait se bloquer en sauvegardant de lui-même, et en plein écran l'image disparaissait après la question sur la place. Les deux sont corrigés.
- Les sauvegardes des hacks de Pokémon sont sur la cartouche avant que le jeu dise que la partie est sauvegardée.
- Pokémon Puzzle Challenge et Pokémon de Panepon : une partie interrompue est sur la cartouche après une seconde environ, même avec la *Sauvegarde auto* désactivée.
- Pokémon Cristal (Japon), seul sur une cartouche de 64 Ko, n'a pas d'états ; le menu le dit maintenant.
- Wizardry Gaiden 3 efface maintenant sa mémoire aussi sur la cartouche à son premier démarrage.
- *Quitter* ne mène plus à un écran vide dans certains jeux, et « Sauvegarde... » ne reste plus à l'écran.

**Codes de triche**
- 13 codes écrivaient deux valeurs au même endroit, et un seul des deux agissait. Ce sont maintenant deux entrées, (A) et (B) : Pokémon Silver, Final Fantasy Legend II et III, Mega Man Xtreme. Si vous en aviez activé un, choisissez-le de nouveau. Il en va de même pour « Max Score » dans Austin Powers - Welcome to My Underground Lair! et « Infinite Slingshots » dans Conker's Pocket Tales.

**Image**
- **Plein écran : bien moins d'images déchirées et un mouvement plus régulier dans les jeux où cela arrivait.**
- **Plein écran : les sprites qui clignotent une image sur deux sont montrés en entier,** par exemple le titre de Choplifter II, le texte défilant de Mario Tennis, votre adversaire dans Top Ranking Tennis ou Link dans l'introduction de Zelda - Oracle of Seasons et Oracle of Ages. Dans SWIV, Return of the Ninja, Spider-Man 2 et Powerpuff Girls - Paint the Townsville Green, les personnages qui clignotent ne disparaissent plus pendant des secondes.
- **Plein écran : les couleurs Super Game Boy suivent l'image ligne par ligne,** même quand elle défile : Animaniacs, Dragon Ball Z, Real Bout Special, Battle Arena Toshinden et beaucoup d'autres.
- Plein écran : lors d'un fondu, l'image ne reste plus à moitié dans les anciennes couleurs et à moitié dans les nouvelles : Driver, Test Drive 2001, Pro Pool, Power Pro Kun Pocket 2.
- Les jeux Game Boy qui changent les couleurs de leurs sprites au cours de l'image montrent les bonnes en image normale : Taz-Mania, McDonaldland, RoboCop versus The Terminator, Roger Clemens' MVP Baseball. Dans Test Drive Le Mans, Super Battletank et Medarot 5 aussi, les couleurs et les sprites sont justes.
- **Les sprites manquants sont de retour** dans European Super League, Mia Hamm Soccer Shootout et plus de 35 autres jeux.
- **Bordure Satoru** : les fausses couleurs dans les jeux Game Boy Color ont disparu (Tom and Jerry, Razor Freestyle Scooter, Dejiko no Mahjong Party et d'autres). Les jeux qui ont leur propre bordure montrent aussi les bonnes couleurs.
- Les sprites sont derrière une fenêtre là où il le faut : Tetris DX, Pac-Man, Ms. Pac-Man, Sky Ace, Street Rider, World Ice Hockey, Croc, Warau Inu no Bouken, George Foreman's KO Boxing.
- Road Rash : le rétroviseur a les bonnes couleurs, et le « m » après la distance est là. Également corrigés : ECW Hardcore Revolution, Le Roi Lion, Godzilla - The Series - Monster Wars, Pac-Panic, Moorhuhn 3, Madden '95, Super Chinese Land 1.2.3 Dash, The Wild Thornberrys - Rambler, Gold and Glory, Marie no Atelier GB, Darkman, Titus the Fox, The Grinch, en plein écran Hoyle Card Games et Spider-Man - The Sinister Six, et The Mummy (le héros était en morceaux). Exodus, Joshua et les jeux bibliques de Wisdom Tree montrent en entier l'avis sous le logo.
- Super Black Bass Pocket et Nettou Garou 2 démarrent en blanc, et non en crème.
- Les jeux Game Boy Color avec une traduction tournent sans elle quand *Mode GB* est réglé sur *Gameboy Classic* ou *Super Game Boy*. Rugrats - Time Travelers n'y avait presque pas de fond.

**Vitesse et son**
- **Traducteur (Translator)** : 440 jeux ont une traduction, toutes refaites pour la v2.0. En moyenne, ils tournent à 97 % de la pleine vitesse en plein écran (87 % sans elle) et à 99 % en image normale (92 %). SuperChis et SuperCard lisent un peu plus lentement : en moyenne, les jeux traduits y tournent 1 à 2 points de pourcentage moins vite qu'avec la version standard, et 8 jeux au lieu de 4 ne sont traduits que pour le plein écran. Tous les jeux sont dans `Translator_Games.txt`. Les vitesses que Satoru-Multi-Patcher affiche pour un jeu ont été mesurées à d'autres endroits du jeu et peuvent différer de cette liste et du site, nettement pour certains jeux.
- Les jeux qui, avec la fréquence fixée à 60, étaient jusqu'à 12 % plus lents qu'en v1.20 sont de nouveau aussi rapides qu'elle, par exemple The Wild Thornberrys - Rambler, Chicken Run et Pocket Bomberman.
- Rugrats - Time Travelers et sa version française Les Razmoket montrent plus d'images en plein écran qu'en v1.26.
- **Pokémon Prism :** la marche ne saccade presque plus, aux portes l'image reste blanche deux fois moins longtemps, les combats commencent à pleine vitesse en image normale, et en plein écran l'image est bien moins souvent déchirée.
- Vegas Stakes ne plante plus peu après le début d'une partie. Star Wars ne reste plus bloqué après Select, ni FIFA 2000 au coup d'envoi.
- Pokémon Jaune (Europe) : appuyer sur Start dans la scène de surf mène au titre en moins d'une seconde.
- Les sons enregistrés sont toujours joués à plein volume : Gauntlet II, Ren & Stimpy: Veediots!, Medarot 3 à 5, Yakouchuu, Cardcaptor Sakura, Gensan Quiz.

**Sauvegarde : quand votre partie est-elle sur la cartouche ?**

> [!IMPORTANT]
> **Satoru sauvegarde tout seul, vous n'avez pas besoin du menu pour cela.** Sauvegardez dans le jeu comme d'habitude. Là où il y a de la place, Satoru écrit directement sur la cartouche. Sinon, c'est la *Sauvegarde auto* (*Config*, activée par défaut) qui s'en charge, avec un délai dans certains jeux.
>
> **Si vous voulez éteindre tout de suite ou si vous n'êtes pas sûr, attendez que le jeu ait fini de sauvegarder, puis ouvrez une fois le menu de Satoru (L+R).** Dès que vous voyez les tuiles, la sauvegarde est sur la cartouche. S'il n'y a pas assez de place, Satoru vous pose la question.

Le temps qu'il faut pour qu'une sauvegarde soit sur la cartouche dépend du jeu et de la place :

| Jeu | Cartouche de 64 Ko, moins de 28 Ko occupés | Cartouche de 64 Ko à partir de 28 Ko et toute cartouche de 32 Ko, Sauvegarde auto **activée** | les mêmes cartouches, Sauvegarde auto **désactivée** |
|---|---|---|---|
| Sauvegarde jusqu'à 8 Ko (la plupart des jeux) | aussitôt | aussitôt | aussitôt |
| Versions de Pokémon et Trading Card Game | aussitôt | après 0,5 seconde au plus | pareil |
| 151 jeux avec un délai, en haut de `Save_Times.txt` | aussitôt | le plus souvent après 5 secondes environ, **attendez 30 secondes** | **seulement par le menu** |
| Tous les autres avec une sauvegarde de 32 Ko | aussitôt | en moins d'une seconde | **seulement par le menu** |

- **`Save_Times.txt` répertorie chaque jeu de la collection testée :** avec son temps mesuré, comme sauvegardé aussitôt ou sans sauvegarde propre.
- **Occupé** veut dire : toutes les sauvegardes et tous les états ensemble. On atteint les 28 Ko avec quatre états environ. Au-delà, il manque la place pour écrire 32 Ko directement. Supprimer des états en libère.
- **Menu ouvert trop tôt ?** Si le jeu était encore en train de sauvegarder, laissez-le finir et ouvrez le menu encore une fois.
- **Ne vous fiez pas au message du jeu.** Survival Kids et Wario Land 3 annoncent que la partie est sauvegardée avant qu'elle soit sur la cartouche.
- **L'EverDrive GBA Pro avec le capteur d'inclinaison activé** compte comme une cartouche de 32 Ko.
- **Les états** sont sur la cartouche dès que le menu a fini de les enregistrer.

**Exceptions**
- **Jeux qui utilisent leur mémoire en permanence :** Arle no Bouken, Bakuten Shoot Beyblade, Data-Navi Pro Yakyuu, Hunter X Hunter - Hunter no Keifu, Power Pro GB (Rev 1), Robot Ponkottsu - Sun Version, Sangokushi 2, Yu-Gi-Oh! Monster Capsule GB et Zhong Zhuan Qi Bing. Ici, la sauvegarde peut arriver quelques secondes plus tard malgré le menu. Fermez le menu, jouez encore dix secondes et rouvrez-le avant d'éteindre.
- Arle no Bouken : sans le menu, cela peut prendre plus d'une minute. Bakuten Shoot Beyblade et Sangokushi 2 ont besoin de presque 30 secondes dans le pire des cas.
- Pokémon Rouge, Vert et Bleu (Japon) sur cartouches de 32 Ko, et Pokémon Vert (États-Unis) sur cartouches de 32 et 64 Ko : n'éteignez que lorsque le message de sauvegarde a **disparu**.
- Pokémon Puzzle Challenge et Pokémon de Panepon : une partie interrompue est sur la cartouche après une seconde environ, même avec la Sauvegarde auto désactivée.
- Pokémon Cristal (Japon) a besoin d'une cartouche de 64 Ko pour lui tout seul et n'a pas d'états.
- Game Boy Wars 3 : la sauvegarde est perdue après le premier tour de l'ennemi. Le menu n'y change rien.
- Chou Gals! : un message enregistré dans le jeu efface des parties de votre profil.

**Votre cartouche demande encore une étape ?**
- EZ-Flash Omega DE : attendez encore dix secondes avant d'éteindre.
- SuperChis et SuperCard (SuperFW) : répondez **Oui** à la question de SuperFW *Aucun correctif n'a été trouvé pour cette ROM, voulez-vous les générer ?* Satoru écrit alors chaque sauvegarde directement sur la carte SD (*DirectSave*) pendant que vous continuez à jouer. Avant d'éteindre, ouvrez un instant le menu de Satoru : dès que vous voyez les tuiles, la sauvegarde est sur la carte SD. Ou attendez une minute après avoir sauvegardé.
  - Les jeux de rôle Pokémon s'arrêtent un instant quand ils sauvegardent, le plus souvent moins d'une seconde. En contrepartie, la sauvegarde est déjà sur la carte SD quand le jeu dit qu'il a sauvegardé.
  - Certains jeux tournent un peu moins vite pendant quelques secondes après la sauvegarde.
  - Avec **Non**, la sauvegarde arrive sur la carte SD quand vous quittez Satoru avec *Quitter*, ou la prochaine fois que vous allumez la console avec la même carte.
  - Avec *DirectSave*, le menu de SuperFW (L+R+Start) ne s'ouvre pas dans Satoru. Utilisez les états de Satoru.
  - Si Satoru affiche *Non sauvegarde !*, n'éteignez pas la console : choisissez deux fois *Quitter*, puis le fichier `.sav` dans SuperFW et *Écrire SRAM dans sav*.
- Cartouches repro sans pile : Satoru demande s'il doit sauvegarder à l'ouverture et à la fermeture du menu. Répondez avec A.

**Défauts connus**
- *Sauvegarde* : dans 151 jeux, il faut quelques secondes pour qu'une sauvegarde soit sur la cartouche, comme en v1.26. Ce que vous pouvez faire et les exceptions se trouvent plus haut, sous « Sauvegarde : quand votre partie est-elle sur la cartouche ? », et le temps de chaque jeu dans `Save_Times.txt`.
- *Plein écran* : certains jeux montrent encore des images déchirées dans les mouvements rapides, plus souvent avec la fréquence fixée à 60 qu'avec la fréquence automatique. Dans NBA Hoopz, des sprites qui clignotent manquent encore par moments. Dans Lucky Luke, le héros est en morceaux un instant après un coup, et dans Alien vs Predator le Predator quand il change de posture. Dracula Densetsu II et Puyo Wars ne montrent certaines parties du fond (les montagnes, les cartes bleues) qu'une image sur deux : avec la fréquence automatique elles manquent, avec la fréquence fixée à 60 elles sont là.
- *Image normale* : Cross Country Racing et It's a World Rally : la route a des bandes (en plein écran, elle est juste). V-Rally : la voiture est rarement déchirée pendant une ou deux images.
- *Super Game Boy en image normale* : les zones de couleur peuvent être décalées de sept pixels au plus pendant que l'image défile (en plein écran, elles sont justes). Cela se voit surtout dans Animaniacs (une ligne verte en bas du niveau), Captain Tsubasa, Real Bout Special, Nintama Rantarou, Super Chinese Land 1.2.3 Dash, Super Chinese Land 3, Slam Dunk 2 et sur le logo de FIFA International Soccer.
- *Autres couleurs* : Taz-Mania en plein écran : le personnage sous la ligne d'eau. Logical : des couleurs qui changent au cours de l'image.
- *Son* : Kirby Tilt 'n' Tumble : la voix est hachée.
- *Blocages* : Space Invasion (Rocket Games, aussi dans les deux cartouches doubles) s'arrête sur « GET READY! » avant le niveau 1, comme en v1.20 et v1.26.

### Satoru v1.26 XMas Edition (25/12/2026)

L'édition de Noël : un traducteur qui accélère 445 jeux, des codes de triche intégrés, des sauvegardes plus sûres et de nombreuses corrections d'image et de son. La première fois que vous ouvrez le menu après l'allumage, il vous accueille avec un sapin, de la neige et Jingle Bells. Comme version, le menu n'affiche que « Xmas ».

▶ **Vidéo :** [Satoru v1.26 XMas Edition sur YouTube](https://www.youtube.com/watch?v=dOjiHWQjnL0) (13 minutes, en anglais)

> [!CAUTION]
> **Satoru-Multi-Patcher 1.61 n'est compatible qu'avec Satoru v1.26 XMas ou plus récent.** Ne l'utilisez pas avec des versions plus anciennes : pour v1.20 et avant, gardez Multi-Patcher 1.51. Le traducteur n'accepte que les fichiers de l'émulateur de cette version.
>
> **Sauvegardez votre fichier de sauvegarde GBA (`.sav`) avant le premier démarrage** et gardez votre version précédente.
>
> **EverDrive GBA Pro :** n'activez Tilt pour Satoru dans l'EverDrive qu'avec `satoru_v1.26XMas_everdrive_pro_tilt_experimental.gba`. Avec tout autre build, cela endommagerait les sauvegardes.
>
> **Mise à jour depuis v1.1 ou antérieure :** lisez aussi les notes de la v1.11 plus bas (nouvelle clé des sauvegardes).

**Nouveau**
- **Traducteur (Translator)** : Satoru-Multi-Patcher peut convertir en instructions GBA les parties d'un jeu qui s'exécutent le plus souvent, à partir de votre propre ROM. **445 jeux** sont pris en charge (442 sur la SuperChis), 404 d'entre eux gagnent au moins 1 point de pourcentage. Vitesse moyenne : plein écran 91 → 97 %, image normale 94 → 99 %. Exemples en plein écran : Soccer Manager 73 → 99 %, Tony Hawk's Pro Skater 2 79 → 99 %, Return of the Ninja (Europe) 73 → 95 %, Aladdin (Europe) 82 → 97 %, Halloween Racer 75 → 93 %. Tous les jeux sont dans `Translator_Games.txt`.
  - Choisissez un seul jeu. S'il existe une traduction, la case est cochée d'elle-même quand le jeu y gagne en vitesse. Elle ne fonctionne qu'avec la version exacte du jeu qui a été testée, et avec les builds standard, EverDrive, EZ-Flash Omega, EZ-Flash Omega DE et SuperChis. Les compilations tournent sans elle.
  - Les jeux traduits n'ont pas de codes de triche. Les sauvegardes et les états fonctionnent avec et sans traduction. Si un jeu traduit pose problème, décochez la case et créez de nouveau le fichier.
- **Codes de triche** : des codes GameShark et Game Genie pour 1 430 versions de jeux sont intégrés, sur une tuile à part de la deuxième page du menu. Jusqu'à 16 codes à la fois ; le choix est gardé pour chaque jeu.
- **Noël** : l'accueil, et le design de Noël dès le départ. Vous pouvez choisir un autre design à tout moment.
- Réglage **Sauvegarde auto** dans *Options*. Les jeux Pokémon sont sauvegardés aussitôt même si elle est désactivée.
- **Jeux sans licence** : le Multi-Patcher accepte 42 ROM qu'il refusait auparavant, par exemple les cartouches de Sachen et de Rocket Games.

**Sauvegarde**
- « Sauvegardé » veut dire sauvegardé : si une sauvegarde ne tient plus sur la cartouche, Satoru demande de la place et dit clairement quand le jeu n'est pas sauvegardé.
- Si le courant est coupé pendant la sauvegarde, l'ancienne ou la nouvelle reste entière. Testé à plus de 250 000 endroits sans aucune perte, avec un build de développement au même code de sauvegarde.
- Une cinquantaine de jeux qui n'arrivaient sur une cartouche de 32 Ko qu'à l'ouverture du menu sont maintenant sauvegardés d'eux-mêmes.
- Une cause de blocage au chargement d'un état en plein écran est corrigée (une autre, plus rare, figure dans « Défauts connus »). Les états contiennent le volume et, pour les jeux Super Game Boy, les couleurs et la bordure.

**Image, vitesse et son**
- **Les sprites manquants sont de retour** : Barça Total 2000, O'Leary Manager 2000 et Total Soccer 2000 montrent de nouveau tous leurs joueurs, Quarth son vaisseau. Des parties qui manquaient dans Asterix & Obelix, WWF Attitude, The Wild Thornberrys - Rambler, Lunar Lander (Japon), Alleyway, Pac-Man, Ms. Pac-Man, Spot et d'autres jeux sont de nouveau visibles.
- Pokémon Or et Argent (Corée) affichent leur texte coréen. Les images de titre de Puzzle Bobble Millennium, WWF Attitude et Aladdin (Game Boy Color) sont correctes.
- Yars' Revenge n'attend plus une minute sur son logo, Cardcaptor Sakura (Japon) ne reste plus bloqué sur son titre, ni Yakouchuu (Japon) sur le logo Athena.
- Les couleurs, le fond et les sprites d'une image apparaissent ensemble : dans une comparaison de 470 jeux en image normale, le nombre d'images fausses a été divisé par deux, et 118 jeux au lieu de 330 en montrent encore. Les fondus ne sautent presque plus d'étapes.
- Les jeux Super Game Boy qui mettent l'image au noir un instant affichent bien plus rarement du blanc en plein écran : 33 jeux au lieu de 78.
- Les jeux de course gagnent le plus de vitesse sans traduction, par exemple Chiki Chiki Machine Mou Race en plein écran (64 → 73 %).
- Pocket GT et Pocket Racing jouent leur musique, 3D Pocket Pool joue la sienne proprement, et les jeux qui ne règlent jamais leur volume ne sont plus muets ni beaucoup trop faibles.
- L'heure et les tuiles ne clignotent plus quand vous vous déplacez dans le menu.

**Défauts connus** (y compris ceux trouvés après la fin de cette version ; « nouveau » veut dire absent de la v1.20)
- *États* : dans de rares cas, un jeu Game Boy se bloque après le chargement d'un état, par exemple Bubsy II, Legend of Prince Valiant (Europe), WWF Superstars 2, The Jungle Book (USA), Spirou (USA), Game & Watch Gallery 2 (Japon), Mogu Mogu Gombo (Japon) et Nokia 3310 (5 jeux sur 270 dans un test, comme en v1.20). L'état lui-même n'est pas endommagé, une correction est prévue pour la prochaine version. D'ici là, sauvegardez aussi dans le jeu quand il le permet.
- *Sauvegarde* :
  - Avec des cartouches de 32 Ko et Pokémon Rouge, Vert et Bleu (Japon), Pokémon Vert (USA) et Polished Crystal : n'éteignez que lorsque le message de sauvegarde a disparu.
  - Chou Gals!, Game Boy Wars 3 et Mobile Golf : les sauvegardes faites dans ces jeux ne sont pas conservées, et les états de sauvegarde n'y changent rien. Ouvrir le menu de Satoru les annule même. Corrigé en v2.0, sauf pour Game Boy Wars 3. GB Harobots et Bouken! Dondoko-tou (Japon) : ouvrez-le une fois après leur premier démarrage, car la sauvegarde automatique ne remarque pas qu'ils préparent leur mémoire.
  - Avec *Sauvegarde auto* désactivée, les jeux autres que Pokémon ne sont sauvegardés qu'à l'ouverture du menu de Satoru.
  - Pokémon Cristal (Japon) seul sur une cartouche vide de 64 Ko n'a pas d'états, et Satoru ne le dit pas.
  - Avant de revenir à la v1.20 avec une cartouche presque pleine, libérez d'abord de la place. Lors d'une mise à jour depuis v1.1 ou antérieure, deux jeux jumeaux comme Pokémon Or et Argent peuvent avoir échangé leurs sauvegardes : vérifiez les deux avant de commencer une nouvelle partie.
- *Bordure Satoru* : activée, certains jeux Game Boy Color montrent de fausses couleurs en image normale, et dans quelques-uns un menu ou un affichage est illisible, par exemple dans Tom and Jerry, Razor Freestyle Scooter et Dejiko no Mahjong Party (comme en v1.20). Désactivez la bordure, c'est le réglage par défaut, ou utilisez le plein écran.
- *Image normale* :
  - Quelques fausses couleurs dans des jeux qui ont leur propre bordure : Tetris DX, Madden NFL 2000, Chase H.Q. - Secret Police, Dear Daniel no Sweet Adventure, Hello Kitty no Sweet Adventure, J.League Big Wave Soccer.
  - Des sprites devant une fenêtre au lieu d'être derrière : Tetris DX, Pac-Man, Ms. Pac-Man, Sky Ace, Street Rider, World Ice Hockey (Japon), Croc (ModRetro), Warau Inu no Bouken. Dans George Foreman's KO Boxing, votre boxeur est derrière l'adversaire.
  - Gold and Glory - The Road to El Dorado (Europe) : le personnage est en morceaux pendant une seule image quand il retombe. Marie no Atelier GB : le bord supérieur de la zone de texte saute.
  - The Wild Thornberrys - Rambler : un minuscule cœur au-dessus de la barre d'état (nouveau).
- *Image normale et plein écran* :
  - Road Rash : le rétroviseur a de fausses couleurs dans la version Game Boy Color ; dans la version Game Boy, il manque le « m » après la distance. ECW Hardcore Revolution : le visage de gauche a des taches sombres.
  - European Super League : quelques sprites manquent. Mia Hamm Soccer Shootout : des bandes de couleur au bord de l'image de titre.
  - Super Black Bass Pocket et Nettou Garou 2 (Japon) sur Super Game Boy : au démarrage, l'écran est crème au lieu de blanc pendant environ une seconde (nouveau).
  - Pokémon Jaune (Europe, Allemagne) : appuyer sur Start pendant que Pikachu surfe dans l'introduction peut prendre jusqu'à 15 secondes.
  - Boxxle, Double Dragon 3 et Ferrari - Grand Prix Challenge (Japon) tournent avec un rythme légèrement différent de celui d'une Game Boy.
- *Plein écran* :
  - Le Roi Lion (Allemagne, France) : des traits colorés au-dessus de la barre d'état, moins souvent qu'en v1.20. Godzilla - The Series - Monster Wars : une ligne jaune à travers une jambe, plus souvent qu'en v1.20.
  - Avec la fréquence fixée à 60, certains jeux sont jusqu'à 12 % plus lents qu'en v1.20 (nouveau), par exemple The Wild Thornberrys - Rambler, Ren & Stimpy, Chicken Run, Pocket Bomberman, Jeff Gordon XS Racing, Army Men 2, Rocky and Bullwinkle (Game Boy) et Return of the Ninja. La fréquence automatique, réglée par défaut, n'est pas concernée.
  - Quand un jeu change en même temps ses tuiles et ses couleurs, une image déchirée peut se voir un instant, le plus rarement avec la fréquence automatique. Catz (Europe) : au changement de page, rarement une image dans les anciennes couleurs.
  - Pac-Panic (Japon) : un petit morceau d'une ligne en haut du terrain peut clignoter (nouveau). Moorhuhn 3 : la ligne du bas est en partie noire. NASCAR Challenge : certaines lignes de la barre d'état peuvent être décalées.
  - Madden '95 : une image à moitié dessinée pendant environ 0,3 seconde au changement de menu (nouveau). Super Chinese Land 1.2.3 Dash (Japon) : l'ancienne image de sélection reste jusqu'à une seconde au lieu du noir (nouveau).
  - Le plein écran dessine au plus 10 sprites par ligne, comme une vraie Game Boy : dans les jeux de sport, des joueurs côte à côte peuvent clignoter ou perdre des morceaux. L'image normale les montre tous.
- *Son* : les sons enregistrés peuvent être presque muets, selon l'instant où le jeu démarre, dans Gauntlet II (nouveau), Ren & Stimpy: Veediots!, Medarot 3 à 5, Yakouchuu, Cardcaptor Sakura (Japon) et Gensan Quiz. Relancer le jeu aide. Kirby Tilt 'n' Tumble : la voix est hachée.
- *Jeux traduits* : au changement de scène, une fausse image peut apparaître le temps d'une seule image. Dans l'ensemble, c'est un peu plus rare que sans traduction, mais plus fréquent dans quelques jeux (nouveau).

### Satoru v1.20 (21/12/2026)

Une page Mode GB qui fait tourner les jeux comme une simple Game Boy (souvent nettement plus vite), de nouvelles combinaisons de boutons, des menus aux couleurs du design choisi, des horloges de jeu qui prennent l'heure de la GBA et des corrections d'image trouvées en comparant toute la collection avec mGBA.

> [!CAUTION]
> **Les boutons ont changé.** Le menu s'ouvre avec **L+R** (L+Select peut être choisi dans le menu *Boutons*), le mode d'écran change avec **R+Droite / R+Gauche** (avant : L+Gauche), et la sauvegarde rapide / le chargement rapide (R+Select / R+Start) sont **désactivés** tant qu'ils ne sont pas activés dans le menu *Sauver* / *Charger*. Le bouton de vitesse L+Start n'existe plus : utilisez *VSync* dans le menu *Config*.
>
> **Mise à jour depuis la v1.1 ou plus ancienne :** sauvegardez d'abord votre fichier GBA (.sav) et lisez les notes de la v1.11 ci-dessous (nouvelle clé de sauvegarde, Satoru-Multi-Patcher 1.4 ou plus récent pour les sauvegardes).

**Nouveau**
- **Mode GB** (une tuile à part sur la deuxième page du menu) : *Mode : Gameboy Classic / Gameboy Color / Super Game Boy* et *Se dire GBA : Oui / Non* ; une ligne en dessous montre ce qu'un jeu reçoit (« GBC > SGB > GB »). En *Gameboy Classic*, chaque jeu tourne comme une simple Game Boy : les jeux qui tournent aussi sur la Game Boy d'origine utilisent leur code monochrome et sont souvent nettement plus rapides. Dans une mesure sur 655 de ces jeux, 584 ont tourné, la moitié au moins 3,7 % plus vite en image normale et 2,4 % en plein écran, un quart au moins 15 % et 12 %. Les jeux Color seulement affichent leur avis ou rien ; le mode vaut à partir du prochain démarrage du jeu.
- **Boutons** : le menu avec L+R ou L+Select ; le mode d'écran suivant et précédent avec R+Droite et R+Gauche ; sauvegarde rapide et chargement rapide comme interrupteurs dans les menus *Sauver* et *Charger*. Dans les jeux à inclinaison (Kirby Tilt 'n' Tumble, Command Master) et avec le tir automatique « avec R », il n'y a pas de boutons de mode d'écran.
- **Menus** : chaque page affiche ses lignes comme la liste des jeux, aux couleurs du design choisi, avec le logo S en haut à droite. La bordure Satoru se trouve sous *Ecran* et prend les couleurs du design. L'échange de A et B ne se trouve plus que sous *Boutons*.
- **Menu de l'horloge** : *Prendre l'horloge GBA* donne à Pokémon Or, Argent et Cristal (et à leurs hacks) ainsi qu'à Mary-Kate & Ashley Pocket Planner l'heure de la GBA ; les jeux MBC3 et HuC-3 gardent leur compteur de jours. C'est verrouillé pour Harvest Moon GB, Tamagotchi 3 et E.T. - Digital Companion, qui ne le supportent pas.
- **Pokémon Cristal (Japon)**, la seule cartouche MBC30 : l'horloge est conservée dans la sauvegarde, et avec 32 Ko de mémoire de sauvegarde ou dans une compilation il tourne avec sa sauvegarde, ses boîtes et son personnage. Satoru-Multi-Patcher 1.51 reprend ses sauvegardes.
- **Jeux qui démarrent désormais** : Xin Feng Shen Bang (sans licence ; « TEST SRAM ERROR »), Stone Age (sans licence) avec la ROM telle quelle, et Pocket Music et Chee-Chai Alien, qui refusent de tourner sur une GBA et n'apprennent plus qu'ils le font. Thunder Blast Man (sans licence) lance Thunder Blast Man en Game Boy (avant : Rocman X, le jeu en couleur de la même cartouche) ; cela suit mGBA, la cartouche elle-même n'était pas disponible.
- Les crédits ont une troisième page.
- **Version expérimentale pour l'EverDrive GBA Pro** (`satoru_v1.20_everdrive_pro_tilt_experimental.gba`) : la version EverDrive, et le capteur d'inclinaison de la cartouche incline Kirby Tilt 'n' Tumble et Command Master quand il est activé pour la ROM dans le menu de l'EverDrive (Configure) ; la mémoire de sauvegarde GBA fait alors 32 Ko. Non testée sur le matériel.

**Corrigé**
- **Sprites qui changent de couleurs pendant l'image** (GBC) : Halloween Racer, Le Mans 24 Hours, Test Drive Le Mans, Suzuki Alstare Extreme Racing, Wacky Races et Chiki Chiki Machine Mou Race les affichent correctement, en image normale et en plein écran.
- **Taille des sprites changée pendant l'image** : Star Ocean - Blue Sphere n'affichait sur son écran-titre que la moitié supérieure de chaque sprite de la planète. Chaque sprite reçoit maintenant la taille de la ligne où il commence ; Pocket Family, Heroes of Might and Magic I et II et X-Men - Mutant Academy sont corrects aussi, de même que la bouche des images de test dmg-acid2 et cgb-acid2. Sur les 443 jeux de la collection qui changent la taille, aucun n'est moins bon, 10 sont meilleurs.
- The Smurfs 2 : les sprites ne se déchirent plus. Rainbow Islands : l'écran-titre est correct. Sei Hai Densetsu : la ligne de texte de l'écran-titre apparaît. Tales of Phantasia - Narikiri Dungeon (Japon) ne s'arrête plus sur son image d'introduction.
- Pokémon Prism : plus d'image déformée quand on parle à un personnage.
- Plein écran : NBA Jam 2001 affiche les joueurs à chaque image ; Frommer's Travel Guide n'a plus de ligne en pointillés ni de ligne de texte décalée.
- En *Gameboy Classic* : Gex - Enter the Gecko et Sylvania Family - Otogi no Kuni no Pendant tournent (ils restaient blanc et noir) ; Babe and Friends et douze autres jeux n'ont plus un fond bleu clair au lieu de blanc.
- États de sauvegarde : deux erreurs lors de la sauvegarde ou du chargement d'un grand état (chargement rapide de Test Drive Le Mans).
- Robopon et Pocket Family GB2 (HuC-3) sont sauvegardés aussi avec 32 Ko de mémoire de sauvegarde GBA.
- Qix Adventure (Japon) tourne à pleine vitesse dans ses niveaux (environ 78 % avant).
- Sur une DS, *EWRAM : Rapide* ne peut plus être activé (cela plante).
- La version EverDrive GBA d'un état de développement restait noire sur la cartouche ; la v1.20 démarre (testé sur le matériel).

**Notes**
- Vitesse : les couleurs de sprites par ligne coûtent à Wacky Races et aux jeux Le Mans environ 4 à 6,5 % de temps GBA ; les tailles de sprites coûtent environ 1,5 % sur l'écran-titre de Star Ocean et presque rien ailleurs. Les autres changements restent dans la précision de mesure pour les 26 jeux mesurés à chaque changement. Plein écran : une image en retard sur le temps réel et qui commence très bas attend maintenant l'image suivante, ce qui supprime des images déchirées (Pokémon Prism, moins dans F-1 World Grand Prix et Rockman X2) et coûte de la vitesse dans quelques jeux en retard sur le temps réel (Toki Tori environ 4 points, Moorhuhn 2 environ 2, Logical environ 1).
- En *Gameboy Classic*, certains jeux pour les deux consoles ne dépassent pas leur démarrage (49 sur 655 dans la mesure), dont Klax, Logical, NHL Blades of Steel, Hugo 2.5, Top Gear Pocket, Top Gear Rally, V-Rally et Spy vs. Spy : utilisez *Gameboy Color* pour eux. Pitfall GB (Japon) reste blanc comme sur une vraie Game Boy.
- Satoru-Multi-Patcher 1.51 : sauvegardes de Pokémon Cristal (Japon) ; le nom d'un jeu ne peut plus contenir de signe égal.

### Satoru v1.13 (17/12/2026)

Une version de corrections : le héros de Lucky Luke et de Bugs Bunny & Lola Bunny ne se déchire plus le temps d'une image en courant et en sautant.

> [!CAUTION]
> **Mise à jour depuis v1.1 ou antérieure :** sauvegardez d'abord votre fichier de sauvegarde GBA (.sav) et lisez les notes de v1.11 ci-dessous (nouvelle clé de sauvegarde, Satoru-Multi-Patcher 1.4 ou plus récent pour les sauvegardes).

**Corrigé**
- Lucky Luke (GB et GBC) : en courant et en sautant, le héros apparaissait de temps en temps déchiré pendant une seule image, avec des morceaux de deux poses. Vu sur un GBA SP avec v1.12. Le jeu écrit les nouvelles tuiles du héros tard dans l'image et copie les positions des sprites un peu après, à une ligne qui change selon la scène. Satoru retenait déjà les tuiles pour l'une de ces lignes ; il le fait maintenant pour toutes. Dans un test de course et de saut de 2400 images, le jeu GB est passé de 18 images déchirées à 0 et le jeu GBC de 3 à 0. Confirmé sur le matériel.
- Bugs Bunny & Lola Bunny : Operation Carrot Patch / Carrot Crazy (GBC) : le même défaut, haut et bas du corps issus de poses différentes, a disparu. Le jeu utilise le même moteur et reçoit le même traitement.
- Les Schtroumpfs : Smurfs' Nightmare (GB et GBC) utilise aussi ce moteur et reçoit le même traitement par précaution ; aucun défaut n'y avait été vu auparavant.

**Remarques**
- Ces trois jeux demandent environ 0,4 % de temps GBA en plus en image normale ; le plein écran est inchangé. ROM de test, image de la collection de jeux et vitesse de tous les autres jeux inchangées par rapport à v1.12.
- README : le réglage de couleurs GBC LCD ne modifie que les sprites dans les jeux qui changent les couleurs du fond à l'intérieur de l'image (Lucky Luke sur GBC, images hi-colour). C'est voulu : convertir les couleurs de chaque ligne coûterait trop de temps GBA.

### Satoru v1.12 (15/12/2026)

Une version de corrections : Super Mario Land démarre de nouveau sur tous les linkers, et sa barre d'état est propre en plein écran.

> [!CAUTION]
> **Mise à jour depuis v1.1 ou antérieure :** sauvegardez d'abord votre fichier de sauvegarde GBA (.sav) et lisez les notes de v1.11 ci-dessous (nouvelle clé de sauvegarde, Satoru-Multi-Patcher 1.4 ou plus récent pour les sauvegardes).

**Corrigé**
- Les ROM à un seul jeu (sans liste de jeux) pouvaient planter sur un écran noir au démarrage avec v1.11. Signalé sur un SuperChis Prime (SuperFW) avec Super Mario Land et Super Pika Land ; v1.1 n'était pas concernée. Avant même de charger le jeu, v1.11 cherchait sa sauvegarde et son horloge comme si le curseur avait quitté une entrée de la liste de jeux. Cela ne se fait plus que dans la liste de jeux. La personne qui l'a signalé a confirmé la correction sur le matériel.
- Plein écran : dans Super Mario Land et ses hacks, la première ligne de texte de la barre d'état (« MARIO … WORLD TIME ») était déformée dans 2 images sur 8 pendant le défilement, au moins depuis v1.02. Le jeu ne remet le défilement horizontal de la barre à zéro qu'au tout début de la ligne 1 ; le plein écran dessine désormais cette ligne avec cette valeur, comme le faisait déjà l'image normale. Dans un court test, Wario Land II a demandé 1,5 % de temps GBA en plus en plein écran.

**Remarques**
- ROM de test, image normale de la collection de jeux et vitesse en image normale inchangées par rapport à v1.11.

### Satoru v1.11 (15/12/2026)

Des sauvegardes séparées pour les jeux aux 16 premiers Ko identiques, des horloges de jeu qui tiennent, et un menu de suppression qui fonctionne. Certaines corrections ne concernent que les cas où plusieurs jeux partagent un fichier de sauvegarde (compilations multi-ROM et Pogoshell) ; elles sont marquées *(multi-ROM)*.

> [!CAUTION]
> **Sauvegardez votre fichier de sauvegarde GBA (.sav) avant le premier lancement de v1.11.** La sauvegarde de chaque jeu est désormais rangée sous une nouvelle clé ; une sauvegarde existante est reprise au premier lancement de son jeu. Si deux jeux aux 16 premiers Ko identiques partageaient une sauvegarde en v1.1, elle va au jeu dont le titre y est enregistré et l'autre démarre sans sauvegarde. Ensuite, v1.1 ou antérieure ne retrouve plus ces sauvegardes : ne revenez pas en arrière. Utilisez Satoru-Multi-Patcher 1.4 ou plus récent pour les sauvegardes.

**Corrigé**
- *(multi-ROM)* Les jeux aux 16 premiers Ko identiques ont désormais des sauvegardes séparées, par exemple Pokémon Or/Argent, Rouge/Bleu et Medarot Kabuto/Kuwagata. Avant, une compilation avec Pokémon Or et Argent utilisait une seule sauvegarde pour les deux : Argent chargeait la sauvegarde d'Or. Les sauvegardes de v1.1 sont attribuées automatiquement au bon jeu.
- Les horloges de jeu (RTC) sont mieux conservées :
  - *(multi-ROM)* la sauvegarde de chaque jeu garde sa propre horloge, donc une compilation avec plusieurs jeux à horloge (Pokémon Or, Argent, Cristal, Prism …) garde toutes les horloges ;
  - Prism, Crystal Clear et Polished Crystal démarrent comme avec une pile neuve ;
  - *(multi-ROM)* Pokémon Or/Argent ne perdent plus leur horloge lors du démarrage automatique avec bordure SGB ;
  - *(multi-ROM)* un jeu ne prend plus ni n'écrase l'horloge ou la palette choisie à la main d'un autre jeu, p. ex. Pokémon Argent ne prend plus l'horloge d'Or.
- Le menu de suppression qui apparaît quand la mémoire de sauvegarde est pleine supprime maintenant vraiment l'entrée choisie. Il indique le bon nombre d'octets à libérer et ne supprime jamais la sauvegarde du jeu en cours.
- *(multi-ROM)* Déplacer le curseur dans la liste des jeux ne modifie plus aucune sauvegarde ni horloge, avec 32 Ko et 64 Ko de mémoire de sauvegarde. Avant, le simple passage sur Pokémon Prism ou Cristal pouvait modifier leur sauvegarde ou remettre leur horloge à zéro.
- Satoru-Multi-Patcher 1.4 lit et écrit les sauvegardes sous la nouvelle clé (1.3 ne trouve pas les sauvegardes de v1.11) ; les sauvegardes des anciennes versions de Satoru sont toujours trouvées.

**Nouveau**
- Les menus de sauvegarde marquent d'un « * » les entrées du jeu en cours. *(multi-ROM)* Ils affichent aussi les noms de la liste des jeux, pour distinguer p. ex. Pokémon Crystal US et Kristall DE.
- Le menu de suppression indique si une entrée est une sauvegarde ou un état sauvegardé, toujours en anglais (« Save »/« State »).

### Satoru v1.1 (14/12/2026)

Plus rapide dans beaucoup de jeux qui attendent dans des boucles, des noms pour les jeux d'une compilation, un canal de bruit plus propre et des corrections trouvées en testant à nouveau toute la collection de 3 313 jeux.

**Plus rapide**
- Les **boucles de temporisation** qui ne font que décompter un registre font maintenant d'un coup les passages de toute une ligne, dans la banque 0 et dans les autres banques de la ROM. Les boucles courtes, où cela coûterait plus que cela ne rapporte, restent telles quelles.
- **Plus d'attentes reconnues** : attente d'une ligne avec `ld a,(c) / cp r`, attentes qui comptent leurs passages en RAM, boucles sans fin qui ne font que remuer ou incrémenter un octet de RAM pendant que les interruptions font le travail, d'autres boucles qui interrogent un DMA HBlank, boucles jusqu'à 32 octets, et rotations et décalages de A dans une attente.
- Les **suites d'écritures de palette de fond** (les couleurs d'une ligne écrites d'un trait, comme dans les images hi-colour) sont faites d'un coup, en image normale et en plein écran.
- Exemples (vitesse, 100 % = temps réel) : Toki Tori en jeu 58,7 → 100 %, Mary-Kate & Ashley – Crush Course intro 47,5 → 79,4 % et en jeu 60,2 → 79,7 % (plein écran 39 → 80 %), Pro Pool intro 70,2 → 94,0 %, Puzzle Bobble Millennium intro 72,9 → 89,0 % et en jeu 45,4 → 56,6 %.
- Sur toute la collection, par rapport à v1.0 : 1,6 % de temps GBA en moins en moyenne, en image normale et en plein écran ; jeux plus lents que le temps réel 52 → 39 (image normale) et 77 → 63 (plein écran).

**Nouveau**
- **Noms dans la liste des jeux** : avec Satoru-Multi-Patcher 1.3, chaque jeu d'une compilation peut recevoir un nom de 23 caractères au plus, que le menu de sélection de Satoru affiche à la place du titre de l'en-tête (16 majuscules au plus, souvent un code). Chaque ligne du menu commence aussi par une petite pastille de couleur.
- Les **multicartouches Sachen** (4B-002, 4B-004, 8B-002, les cartouches 31 en 1) lancent le menu propre de la cartouche au lieu de la sélection de Satoru.
- **Cartouches sans licence** : Rocman X Gold + 4 in 1, 31 in 1 (Rocman X) et Final Robot démarrent. Le Multi-Patcher convertit Zelda Shi Kong Zhi Zhang (GGB-81) et découpe Shu Ma Bao Long Zhuan Ji 10 in 1 en ses jeux.
- **Son** : la GBA échantillonne les canaux du Game Boy à 262 kHz au lieu de 32 kHz ; le bruit rapide ne se replie plus en un grésillement dur (bruit des pièces de Kaeru no Tame ni Kane wa Naru).

**Corrigé**
- Plein écran :
  - NBA Jam 2001 (joueurs et ballon, quand chaque image est dessinée) et Godzilla – The Series / Monster Wars (les jambes de Godzilla) : les sprites que le jeu écrit pendant les lignes manquaient. Monster Wars demande pour cela environ 4,6 % de temps GBA en plus en plein écran.
  - Alone in the Dark – The New Nightmare : après un changement de scène, quelques images venaient dans les couleurs d'une seule ligne.
  - Les suites de palette faites d'un coup et les palettes de la ligne 0 restaient dans un mauvais état à chaque image dessinée.
- Moorhuhn 2 : ciel noir et trous noirs dans l'herbe pendant la transition après une manche (fenêtre qui commence au milieu d'une ligne, GBC, bit 0 de LCDC à zéro).
- Interruption STAT : plus d'interruption au HBlank d'une ligne où LY=LYC maintient déjà le signal haut. Mary-Kate & Ashley – Crush Course montrait des traits à travers ses textes et des teintes fausses dans chaque image.
- Lucky Luke (image normale) : le héros était déchiré pendant une image à beaucoup de changements de pose.
- Super Game Boy :
  - Jeux à plusieurs joueurs : la manette suivante est prise à chaque montée de P15, comme sur le SGB. Gamera – Daikai Jukuchuu Kessen comptait les touches deux fois et finissait dans son menu de pause ; command_mlt_req_1_incrementing de SameSuite passe maintenant.
  - Les zones de couleur, palettes et bordures envoyées pendant que l'image défile sont lues à partir de la case en SCX/SCY (Dragon Ball Z – Gokuu Gekitouden : les visages de la boîte de texte étaient dans la palette de base).
- Liste des jeux : # & et " dans un nom étaient dessinés comme des blocs.

**Satoru-Multi-Patcher 1.3**
- Cinq langues (English, Deutsch, Español, Français, Italiano), choisies avec des pastilles à côté des thèmes ; sans choix, la langue du système est utilisée.
- La fenêtre est disposée pour chaque langue : chaque texte reçoit les lignes dont il a besoin, la fenêtre fait 800 pixels de large au lieu de 640 et la liste des jeux montre jusqu'à 9 lignes au lieu de 3.
- Un nom pour chaque jeu d'une compilation (voir plus haut) ; en ligne de commande `--name "Nom"` derrière un jeu. `-h`/`--help` affiche l'utilisation.

**Problèmes connus**
- Vus dans le test de la collection et ouverts, tous comme en v1.0 : Uchuu Senkan Yamato (tuiles brouillées dans la scène du cockpit), Xin Feng Shen Bang (s'arrête sur « TEST SRAM ERROR »), Mary-Kate & Ashley Pocket Planner (une ligne parasite dans une photo hi-colour en plein écran), Le Mans 24 Hours / Test Drive Le Mans (couleurs des sprites et du HUD).

**Remarques**
- ROMs de test : 213 sur 916 réussies (v1.02 : 212).
- Chaque changement a été comparé avec la version précédente sur les ROMs de test et sur une collection de jeux, en image normale et en plein écran, avec le cœur Game Boy de mGBA comme référence.

### Satoru v1.02 (10/12/2026)

Une version de maintenance : deux corrections issues de tests sur matériel, deux types de cartouches sans licence en plus et du code ancien retiré.

**Corrigé**
- Sauvegarde rapide (maintenir R, appuyer sur Select) et chargement rapide (maintenir R, appuyer sur Start) en plein écran : l'image restait cassée jusqu'à l'ouverture du menu (signalé sur GBA et Nintendo DSi avec une EverDrive GBA Pro, Pokémon Crystal Clear). Les deux quittent maintenant d'abord le plein écran et le relancent ensuite, comme le menu.
- Bordure Satoru désactivée dans le menu alors qu'elle était affichée (par exemple après un redémarrage avec la bordure activée) : le texte du menu était coupé là où se trouve l'image du jeu (constaté sur GBA avec The Legend of Zelda: Link's Awakening). La désactiver rend maintenant la bordure noire ; elle disparaît entièrement au redémarrage suivant.

**Nouveau**
- Mapper Li Cheng : Tezhong Budui 2 – Jidi (Unl) fonctionne (un MBC5 qui ignore les écritures en $2101–$2FFF). Le Multi-Patcher garde une telle ROM entière au lieu de la couper aux 64 Ko qu'indique son en-tête.
- Multi-Patcher : valeurs Sintax pour Kou Dai Yao Guai – Bai Jin Ban, Spider-Man 3 (Movie Version, E) et Jing Ling Wang III. Zhen San Guo Wu Shuang 2 et Shu Ma Bao Long – Shui Jing Ban II étaient déjà dans la table : patchés, les cinq affichent les mêmes images que mGBA.

**Retiré**
- Le code multiboot (tuiles Link et MBoot du menu) : il était désactivé dans toutes les versions depuis le début et ne pouvait plus être compilé.

**Remarques**
- ROM de test : 212/916, inchangé.
- Chaque changement comparé à la version précédente sur tous les jeux de la collection : vitesse et images inchangées sauf Tezhong Budui 2, qui fonctionne maintenant.

### Satoru v1.01 (09/12/2026)

Une version de maintenance avec des corrections trouvées en testant la collection de jeux et les ROM de test.

**Corrigé**
- Plein écran :
  - NBA Jam 2001 n'affichait pas les joueurs (sprites que le jeu écrit pendant que l'image est dessinée) ; en jeu, il tourne aussi un peu plus vite (62,7/63,1 → 64,3/65,1 % de la pleine vitesse) ;
  - la fenêtre des jeux Game Boy prenait les couleurs des sprites au lieu de celles du fond : le court et le public de Top Rank Tennis sortaient bleus et blancs, le panneau POW/CATCH de Magnetic Soccer bleu ;
  - The Legend of Zelda: Link's Awakening : Link se coupait en deux pendant deux images quand il se tournait en marchant (lever le bouclier, sortir l'épée) ; le jeu charge ses sprites tout à la fin du VBlank, après les nouvelles tuiles de Link.
- Timer : DIV et TIMA allaient 0,65 % trop vite (SameSuite div_write_trigger réussit désormais ; rtc3test mesure une seconde à 992,5 ms au lieu de 985,3 ms).
- DMA HBlank : un transfert arrêté se lit désormais comme arrêté dans FF55.
- Super Game Boy : l'effacement d'écran qui montre la couleur 0 montrait du noir (Harvest Moon GB clignotait en noir entre les écrans).
- Pac-In-Time (E) ne se bloque plus au premier appui sur Start.
- Charger un état vide désormais toute la liste des transferts VRAM en attente (les dernières entrées gardaient celles du jeu en cours).

**Remarques**
- ROM de test : 212/916 (v1.0 : 211/916).
- Les corrections du timer, du DMA HBlank et du plein écran, comparées chacune avec la version précédente sur les 3 270 jeux de la collection : vitesse inchangée dans le bruit de mesure ; les images ne diffèrent que par le moment (la correction du timer décale transitions et valeurs aléatoires), aucun défaut d'affichage.
- Outils (tools/gbtest) : `gbtrace` dans le harness écrit une trace des instructions GB de Satoru avec image et ligne ; `poke` dans gbref écrit un octet de la mémoire GB.

### Satoru v1.0 (08/12/2026)

La première version stable : le plein écran ne redessine que ce qui a changé, le cœur du CPU est plus rapide, et des erreurs trouvées en testant toute la collection de jeux sont corrigées.

**Plus rapide**
- **Plein écran** ne redessine que les lignes qui ont changé : si un jeu écrit des tuiles ou des cartes pendant que l'image est dessinée, seulement les lignes qui les montrent ; les sprites seulement sur les lignes des sprites qui ont bougé ; une barre d'état sous la fenêtre plus pour le défilement derrière elle ; une carte renvoyée par DMA seulement si une case a changé. Exemples (temps GBA par image Game Boy) : Harvest Moon 2 −29 %, Cardcaptor Sakura – Tomoeda Shougakkou Daiundoukai −9 %, Kirby Tilt 'n' Tumble −18 % (96,9 → 100 % de la vitesse normale), Pokémon Polished Crystal en dessin ligne par ligne −40 %. Sur 2 945 jeux en plein écran : −4,4 % en moyenne.
- **Cœur du CPU** : `LD A,(nnnn)` et `LD (nnnn),A` accèdent directement à la WRAM, `JR` ne vérifie plus à chaque saut s'il sort de l'espace de 64 Ko, un `JR cc` non pris, `RET`/`RETI` et `DEC` demandent moins d'instructions, le STAT HBlank et le contrôle de l'interruption de ligne travaillent moins par ligne.

**Corrigé**
- Plein écran :
  - la ligne 0 montrait une image plus ancienne (Robopon, Bear in the Big Blue House, Hamster Paradise 4, SD Gundam Gaiden, Xenon 2, Donkey Kong Country et d'autres) ;
  - lignes périmées dans Akumajou Special, Razor Freestyle Scooter, Prince of Persia (E) et dans la barre d'état de Pokémon Pinball ;
  - sprites manquants dans Hugo – Black Diamond Fever ;
  - un pixel égaré à la ligne 54 après une sauvegarde (Pokémon Polished Crystal, Fuurai no Shiren GB2) ;
  - Frogger 2 avec de mauvaises couleurs ou en blanc ;
  - Beetlejuice restait dans les couleurs pâles d'un fondu.
- Donkey Kong 2001 : le nom du lieu sur la carte du monde était dessiné deux fois l'un sur l'autre (taille des sprites changée pendant l'image).
- Shengui Diguo Zhi Emo Cheng (Unl) restait blanc après son intro.
- `IF` ne garde que ses cinq bits d'interruption (halt_bug de blargg).
- Le code GB qui dépasse $FFFF continue à $0000.
- Les traits gris en haut à gauche sur SuperChis Prime et EZ-Flash Omega DE avec le plugin DSSMM (Pokémon Trading Card Game), signalés par Merkin.

**Problèmes connus**
- Dans quelques jeux le plein écran coûte plus de temps GBA par image qu'en v0.99-rc1, tout en restant à pleine vitesse : Galaga & Galaxian, Choplifter III, Tiger Woods PGA Tour 2000. Antz Racing perd environ 1 % de vitesse.
- Compilations Sachen 4 in 1 / 8 in 1 en plein écran : les chiffres de l'horloge dans la barre d'état peuvent apparaître avec 1–2 images de retard.
- EverDrive GBA Pro : pas encore de capteur d'inclinaison pour Satoru (voir le README).

**Remarques**
- Plein écran comparé à la version précédant ces changements sur 2 945 + 323 jeux de la collection, en fonctionnement normal et avec le dessin ligne par ligne forcé : aucun échec ; vitesse moyenne 99,05 → 99,20 %.

### Satoru v0.99-rc1 (05/12/2026)

La dernière version candidate avant la 1.0 : compatibilité et vitesse, plus quelques ajouts au menu.

**Nouveau**
- **Tuile Horloge** dans le menu principal, visible pour les jeux avec horloge (MBC3 comme Pokémon Or/Argent/Cristal, HuC-3, TAMA5) : affiche l'horloge du jeu, la modifie champ par champ, reprend l'horloge de la cartouche GBA, l'avance d'une heure, d'un jour ou d'une semaine, la remet à 0 et l'enregistre. Rien n'atteint le jeu avant *Enregistrer*. L'interrupteur *Utiliser horloge GBA* empêche l'horloge du jeu de suivre celle de la cartouche GBA.
- **Affichage -> Design** : dix jeux de couleurs pour le menu (Satoru, Berry, Indigo, Glacier, Arctic, Lime, Sunset, Onyx, Gold, Classic). Haut/Bas montrent un design aussitôt, A le garde, B revient en arrière. Enregistré dans la sauvegarde.
- **Paramètres -> Bordure Satoru** : une bordure avec le logo Satoru autour de l'image des jeux sans bordure Super Game Boy propre (écran normal ; désactivée par défaut).
- **Choix du jeu** (plusieurs jeux sur la cartouche) dans le style du menu en jeu, avec le logo Satoru.
- **Écran de chargement** pendant que *Bordure SGB auto* récupère la bordure d'un jeu Game Boy Color : plus de son ni de scintillement du passage en mode SGB, et il se termine plus vite.
- **Satoru-Multi-Patcher 1.1** :
  - transforme 32 cartouches Sintax de plus (cartouches pirates à mapper chiffré, comme Donkey Kong 5, Digimon Yellow Jade, Pokémon Sapphire, Super Robot War X, Zhen San Guo Wu Shuang 2) en ROM normales que Satoru exécute ;
  - garde entière une ROM MBC5 plus grande que ce qu'indique son en-tête et lui donne la bonne taille (Bokujou Monogatari GB2 (Unl)) ;
  - fait d'une ROM plus grande sous un en-tête « ROM seule, 32 Ko » un jeu MBC1 (Captain Knick-Knack (Sachen)).

**Plus rapide**
- Les boucles d'attente de nombreux jeux terminent la ligne au lieu de s'exécuter instruction par instruction : lectures de LY, STAT et HRAM sous plus de formes, boucles de temporisation (`dec bc / ld a,b / or c / jr nz`, R-Type DX), la boucle de multiplication 16 bits (Microsoft Puzzle Collection, Puzzled, Logical), lectures de la manette. Exemples (temps GBA par image Game Boy) : Ice Age −56 %, Catz/Dogz −42 %, Missile Command (E) (CGB) −42 %, Konami GB Collection Vol.3 −57 à −64 %.
- Attentes propres à certains jeux : Qix Adventure (E) 73 → 100 % de la pleine vitesse, The Flintstones – Burgertime in Bedrock 76 → 100 %, Elmo in Grouchland (E) 88 → 100 %, menus de Grand Theft Auto (E) 80 → 94 %, Knockout Kings, Bomberman Max, Doki x Doki (aussi Dondoko-tou, Sylvanian Families 3), Konami Winter Games, Golden Goal ; Cruis'n Exotica et David Beckham Soccer divisent d'un coup.
- Plein écran : les écrans hi-colour prennent les chemins rapides (The Fish Files et New Addams Family 49 → 100 %, Alone in the Dark 48–59 → 75–98 %, intro de Tomb Raider 42 → 89 %), et une image longue ne pénalise plus les suivantes (RoboCop 84 → 100 %, Le Roi Lion 84 → 98–100 %).
- *Bordure SGB auto* : 34 jeux GBC qui n'envoient jamais de bordure démarrent aussitôt en mode GBC ; 24 qui l'envoient tard ont plus de temps.

**Corrigé**
- Digimon 2 et Digimon 4 (Unl) démarrent (banques ROM de 8 Ko de leur mapper) ; Chong Wu Xiao Jing Ling (Unl) démarre.
- Asteroids et Centipede de ModRetro démarrent : le mode CGB/AGB commence avec les registres que laisse la ROM de démarrage de la GBC.
- Densha de Go! 2 : ROM de plus de 4 Mo (banques MBC5 à partir de 256).
- Le DMA HBlank copie avec la banque ROM et la banque VRAM de son début : Soreike! Anpanman, Logical, Dragon Tales, Alfred's Adventure, The Little Mermaid II.
- Les séquences filmées hi-colour de The Jungle Book (couleurs mélangées sur deux images).
- Barres d'état faites de sprites chargés en VBlank avant un second DMA OAM (Chiki Chiki Machine Mou Race, Le Mans 24 Hours).
- 4x4 World Trophy et Test Drive Off-Road 3 : écran noir au départ de la course, camions adverses absents (sprites écrits pendant les lignes).
- Shin Nihon Pro Wrestling se bloquait sur son logo (timing du transfert série).
- Madden '95 en plein écran : le gel d'écran du SGB garde maintenant l'image.

**Notes**
- ROM de test : 210/916, comme en v0.91-rc1 (aucun test n'a changé de résultat).
- Test des jeux : 2 110 jeux, 20 000 images chacun en écran normal et en plein écran, comparés au build de test précédent : même vitesse (±0,01 % en moyenne), aucune image modifiée en écran normal, 8 images en plein écran seulement décalées dans le temps.

### Satoru v0.91-rc1 (03/12/2026)

**Nouveau**
- **Satoru-Multi-Patcher 1.0** : le ROM builder sous un nouveau nom et avec son propre numéro de version (programme pour Windows, Linux, macOS ; les fichiers s'appellent `satoru-multi-patcher_1.0_...`), désormais avec des onglets :
  - *Patch ROM* : applique les patchs IPS, EBP, BPS, UPS, xdelta, BDF, APS (GBA et N64), RUP, PPF et Paper Mario Star Rod, au besoin un second par-dessus (p. ex. la traduction d'un hack) ; corrige ensuite les sommes de contrôle de l'en-tête Game Boy.
  - *Saves* : transfère la sauvegarde d'un jeu entre Satoru et des sauvegardes ordinaires (émulateurs, EverDrive GB, lecteurs de cartouches, Goomba), comme `tools/satorusave.py`.
  - Une taille maximale par format de patch, modifiable dans l'*Advanced mode* avec avertissement.

**Modifié**
- **Code de jeu `SATR` dans tous les builds** (avant : `GMBC`, le code de Goomba Color, et `RTCX` dans le build EverDrive). Le build de test EverDrive séparé avec `SATR` n'existe plus. Là où un émulateur ou une cartouche flash reçoit le type de sauvegarde par le code de jeu (mGBA : `[override.GMBC]`), l'entrée a maintenant besoin de `SATR`. `make GAMECODE=XXXX` compile toujours avec un code à soi.

**Supprimé**
- La page pour navigateur du ROM builder (`satoru-rom-builder.html`) : Satoru-Multi-Patcher fait tout ce qu'elle faisait, et plus.

**Corrigé**
- La palette *Pea Soup* revenait aux niveaux de gris au démarrage suivant du jeu (issue #1).
- Les opcodes illégaux (D3, DB, DD, E3, E4, EB, EC, ED, F4, FC, FD) bloquent maintenant le CPU, comme sur le matériel.
- Les jeux Game Boy Color démarrent avec des palettes de couleurs blanches, comme après la ROM de démarrage de la Game Boy Color.

**Remarques**
- ROM de test : 210/916 (v0.9-rc1 : 206) : intr_timing (Mooneye et wilbertpol), ei_delay_halt (SameSuite) et ei-halt (AGE) passent maintenant aussi.

### v0.9-rc1 (29/11/2026)

Le premier candidat à la version 1.0 : désormais l'accent est mis sur la stabilité, pas sur de nouvelles fonctions. Merci de signaler tout ce qui marchait en v0.32.0 et ne marche plus.

**Nouveau**
- **ROM Builder** : crée la ROM jouable (Satoru + vos jeux) sans ligne de commande. Sous forme de page pour le navigateur (`tools/rombuilder/satoru-rom-builder.html`, fonctionne hors ligne) et de programme pour Windows (avec fenêtre), Linux et macOS (voir les téléchargements).

**Plus rapide**
- Austin Powers - Oh Behave! : 83,8 -> 87,8 % de vitesse (plein écran 79,0 -> 82,4 %). Il lit l'état du LCD à cinq endroits tour à tour ; Satoru en retient maintenant six au lieu de quatre.
- Thunderbirds : 80,7 -> 84,0 % (plein écran 63,1 -> 65,2 %). Ses écritures de palette pendant le dessin d'une ligne sont maintenant traitées depuis la mémoire rapide.
- Sabrina - The Animated Series: Zapped! : 96,4 -> 97,8 % (plein écran 92,1 -> 93,3 %).

**Corrigé**
- Sachen 4B-008 : Captain Knick-Knack redémarrait juste après son titre. Quand EI est suivi de RET, le RET s'exécute maintenant avant une interruption en attente, comme sur le matériel.

**Remarques**
- ROM de test : 206/916, comme avant. Les sauvegardes des versions précédentes sont reprises telles quelles.
- Numéros de version : après v0.32.0 la numérotation compte vers 1.0 ; v0.9-rc1 est plus récente que v0.32.0.
- Le programme Windows n'est pas encore signé : Windows affiche « éditeur inconnu » au premier lancement.

**Téléchargements**

| Fichier | Pour |
|---|---|
| `satoru_v0.9-rc1.gba` | toutes les cartouches flash |
| `satoru_v0.9-rc1_everdrive.gba` | EverDrive GBA (code de jeu RTCX) |
| `satoru_v0.9-rc1_everdrive_SATR.gba` | EverDrive GBA avec le code de jeu SATR – build de test |
| `satoru_v0.9-rc1_ezo.gba` | EZ-Flash Omega |
| `satoru_v0.9-rc1_ezode.gba` | EZ-Flash Omega Definitive Edition |
| `satoru_v0.9-rc1_superchis.gba` | SuperChis / SuperCard (SuperFW) – build de test |
| `satoru_v0.9-rc1_rumble.gba` | cartouches avec vibration sur la broche GPIO 3 |
| `satoru_v0.9-rc1_batteryless_carts.gba` | cartouches repro avec SRAM mais sans pile |
| `satoru-rom-builder_v0.9-rc1_windows.zip` | ROM Builder pour Windows |
| `satoru-rom-builder_v0.9-rc1_linux_x64.tar.gz` | ROM Builder pour Linux (x64) |
| `satoru-rom-builder_v0.9-rc1_linux_arm64.tar.gz` | ROM Builder pour Linux (ARM64) |
| `satoru-rom-builder_v0.9-rc1_macos_intel.tar.gz` | ROM Builder pour macOS (Intel) – pas encore essayé |
| `satoru-rom-builder_v0.9-rc1_macos_arm.tar.gz` | ROM Builder pour macOS (Apple Silicon) – pas encore essayé |

**Problèmes connus**
- Dans les jeux qui défilent beaucoup, le plein écran reste plus lent que le mode normal : Normal est alors le choix le plus rapide.
- European Super League tourne à 77 % de vitesse (plein écran 69 %).
- Pas encore testé sur du vrai matériel : le multiboot (MBoot) avec le nouveau menu et l'écriture en flash de la version batteryless. Vos retours sont les bienvenus (voir le README).

### v0.32.0 (29/11/2026)

**Nouveau**
- Multicartouches Sachen : les 4-in-1 4B-001 à 4B-009 et le 8-in-1 sont maintenant trouvés et démarrent. Leur en-tête brouillé, le changement de banques et le logo de démarrage qu'ils vérifient sont gérés.

**Corrigé**
- Après le retour d'un mode plein écran à Normal (L+Gauche), l'image montrait des tuiles erronées (Shantae, Donkey Kong Country, Moorhuhn 2, Alice au pays des merveilles).
- Veille auto : le réglage enregistré s'applique maintenant au démarrage. Avant, la GBA se mettait toujours en veille après 5 minutes, même avec 30min ou NON.
- Veille auto est maintenant sur NON tant que vous ne l'activez pas. Sur certaines consoles avec écran IPS ou modification LED, les touches ne peuvent pas réveiller la GBA : laissez alors Veille auto sur NON et n'utilisez pas Veille.

**Remarques**
- ROM de test : 206/916, comme avant. Les sauvegardes des versions précédentes sont reprises telles quelles ; un délai de veille enregistré avant s'applique maintenant vraiment.

**Téléchargements**

| Fichier | Pour |
|---|---|
| `satoru_v0.32.0.gba` | toutes les cartouches flash |
| `satoru_v0.32.0_everdrive.gba` | EverDrive GBA (code de jeu RTCX) |
| `satoru_v0.32.0_everdrive_SATR.gba` | EverDrive GBA avec le code de jeu SATR – build de test |
| `satoru_v0.32.0_ezo.gba` | EZ-Flash Omega |
| `satoru_v0.32.0_ezode.gba` | EZ-Flash Omega Definitive Edition |
| `satoru_v0.32.0_superchis.gba` | SuperChis / SuperCard (SuperFW) – build de test |
| `satoru_v0.32.0_rumble.gba` | cartouches avec vibration sur la broche GPIO 3 |
| `satoru_v0.32.0_batteryless_carts.gba` | cartouches repro avec SRAM mais sans pile |

**Problèmes connus**
- Sachen 4B-008 : Captain Knick-Knack redémarre tout seul ; les trois autres jeux fonctionnent.
- Dans les jeux qui défilent beaucoup, le plein écran reste plus lent que le mode normal : Normal est alors le choix le plus rapide.
- Pas encore testé sur du vrai matériel : la luminosité des tuiles du menu sur le jeu assombri, l'écriture en flash de la version batteryless, les versions multiboot avec le nouveau menu.

### v0.31.0 (29/11/2026)

**Nouveau menu principal**
- Le menu principal est désormais composé de deux pages de tuiles, chacune avec une image et son nom : Gauche/Droite passent de tuile en tuile et à l'autre page, Haut/Bas changent de rangée, A ouvre une tuile, B ferme le menu. Derrière les tuiles se trouvent les menus habituels.
- Nouveau menu **Boutons** (tir automatique A et B, inverser A/B) ; les tuiles Palette et Langue agissent aussitôt.
- Dans tous les menus, Gauche/Droite font maintenant reculer et avancer une valeur (avant : saut de 10 entrées). Dans la liste des palettes, B revient à la palette d'avant, A prend la nouvelle.
- L'éditeur de palette entoure l'image du jeu, qui reste visible pendant la modification.
- Police du menu : le i et le j ont leur point ; les noms de palette tiennent sur la ligne. L'avertissement plein écran à l'ouverture d'Écran disparaît.

**Plus rapide**
- Plein écran : les lignes sans sprites sont sautées quand seuls les sprites changent, les tuiles modifiées des cartes sont trouvées plus vite, l'image terminée est copiée depuis la mémoire rapide et les registres par ligne ne sont plus écrits deux fois. 41 jeux, une image sur deux dessinée : charge de la GBA -3,7 % en médiane, Donkey Kong Country -18 %, Pokémon Pinball -13 %, Super Mario Land -7 %, Zelda Oracle of Ages -7 %, Hugo -6 %, les jeux Pokémon -4 à -5 %.
- Mode normal : une image dont les registres par ligne sont les mêmes que dans la précédente n'est pas réécrite (médiane -1,4 %, Link's Awakening DX -5 %).
- Boucles d'attente que Satoru reconnaît et saute désormais : Tomb Raider (les quatre versions ; 71 -> 89 % de vitesse), Les Visiteurs (86 -> 99 %, plein écran 74 -> 97 %), Penta Dragon et Aretha II (plein écran).
- Propre à certains jeux : Heroes of Might and Magic (79 -> 94 %), Popeye (J) (77 -> 100 %), Dragon Warrior III (charge de la GBA -15 %).
- MBC1 : réécrire le même numéro de banque ne reconstruit plus la carte mémoire ; Yu-Gi-Oh! Duel Monsters (J) 87 -> 99 %.
- Les lectures d'état HDMA s'exécutent depuis la mémoire rapide : Donkey Kong Country -8 %, 1001 pattes -6 %, Atlantide -5 %, Hugo -4 % de charge de la GBA.

**Corrigé**
- Plein écran : le bandeau défilant de Mario Tennis était dessiné décalé et en double.
- Plein écran 4:3 et 10:9 restaient noirs dans quelques cas où Plein écran montrait l'image.

**Remarques**
- ROM de test : 206/916, comme avant. Les sauvegardes des versions précédentes sont reprises telles quelles.
- 47 jeux ont tourné 10 000 images chacun face à v0.30.1 (normal et plein écran) : aucun plus lent, aucun bloqué.
- Les jeux qui dépendent de la vitesse de la GBA (European Super League et d'autres) peuvent suivre un autre déroulement avec les mêmes touches. Ce n'est pas une erreur.

**Téléchargements**

| Fichier | Pour |
|---|---|
| `satoru_v0.31.0.gba` | toutes les cartouches flash |
| `satoru_v0.31.0_everdrive.gba` | EverDrive GBA (code de jeu RTCX) |
| `satoru_v0.31.0_everdrive_SATR.gba` | EverDrive GBA avec le code de jeu SATR – build de test |
| `satoru_v0.31.0_ezo.gba` | EZ-Flash Omega |
| `satoru_v0.31.0_ezode.gba` | EZ-Flash Omega Definitive Edition |
| `satoru_v0.31.0_superchis.gba` | SuperChis / SuperCard (SuperFW) – build de test |
| `satoru_v0.31.0_rumble.gba` | cartouches avec vibration sur la broche GPIO 3 |
| `satoru_v0.31.0_batteryless_carts.gba` | cartouches repro avec SRAM mais sans pile |

**Problèmes connus**
- Après le retour d'un mode plein écran à Normal (L+Gauche ou Écran -> Écran), l'image peut montrer des tuiles erronées (Shantae, Donkey Kong Country, Moorhuhn 2).
- Dans les jeux qui défilent beaucoup, le plein écran reste plus lent que le mode normal : Normal est alors le choix le plus rapide.
- Pas encore testé sur du vrai matériel : la luminosité des tuiles du menu sur le jeu assombri, l'écriture en flash de la version batteryless, les versions multiboot avec le nouveau menu.

### v0.30.1 (29/11/2026)

**Plein écran bien plus rapide**
- Le plein écran ne redessine plus que ce qui a changé : les lignes dont les registres, tuiles, maps et sprites sont inchangés sont gardées ; les tuiles et maps qu'un jeu réécrit à l'identique, ou un simple changement de palettes, ne redessinent plus l'image ; une ligne n'est dessinée dès son début que là où le jeu écrit des tuiles entre-temps.
- 58 jeux, 10 000 images chacun (Auto) : 94,9 % de vitesse en moyenne (v0.30.0 : 89,7 %), 41 d'entre eux en temps réel (v0.30.0 : 28). Charge de la GBA, Auto : Beach'n Ball 185 -> 88 %, Les Schtroumpfs 208 -> 124 %, Link's Awakening DX 81 -> 36 %, Pokémon Or 85 -> 64 %, Polished Crystal 80 -> 56 %, Donkey Kong Country 100 -> 83 %.
- Mode normal : les écritures en VRAM qui ne changent rien ne marquent plus les tuiles comme modifiées (Pokémon un peu plus rapide).

**ROM avec en-tête de copieur**
- Une ROM Game Boy précédée de l'en-tête de 512 octets d'un copieur démarre maintenant comme sans lui (Battle Arena Toshinden, FIFA Soccer '97, Home Alone 2, Mini 4 Boy dans certaines collections), aussi quand le menu d'un EverDrive ou d'un EZ-Flash la charge ; avant, Satoru affichait « No ROMs found ».

**Remarques**
- ROM de test : 206/916, comme avant. Les sauvegardes des versions précédentes sont reprises telles quelles.
- Quelques jeux dépendent de la vitesse de travail de la GBA (European Super League, Batman of the Future, etc.) : avec le code plus rapide, ils peuvent prendre un autre cours qu'en v0.30.0 avec les mêmes touches. Ce n'est pas une erreur.
- Les crédits citent le fork de Goomba Color de Lesserkuma comme source de la sauvegarde sans pile.

**Téléchargements**

| Fichier | Pour |
|---|---|
| `satoru_v0.30.1.gba` | toutes les cartouches flash |
| `satoru_v0.30.1_everdrive.gba` | EverDrive GBA (code de jeu RTCX) |
| `satoru_v0.30.1_everdrive_SATR.gba` | EverDrive GBA avec le code de jeu SATR – build de test |
| `satoru_v0.30.1_ezo.gba` | EZ-Flash Omega |
| `satoru_v0.30.1_ezode.gba` | EZ-Flash Omega Definitive Edition |
| `satoru_v0.30.1_superchis.gba` | SuperChis / SuperCard (SuperFW) – build de test |
| `satoru_v0.30.1_rumble.gba` | cartouches avec vibration sur la broche GPIO 3 |
| `satoru_v0.30.1_batteryless_carts.gba` | cartouches repro avec SRAM mais sans pile |

**Problèmes connus**
- Dans les jeux qui défilent beaucoup, le plein écran reste plus lent que le mode normal (Donkey Kong Country, Beach'n Ball, Pooh's Hunny Safari, Dukes of Hazzard) : là, Normal est le choix le plus rapide.
- Build sans pile : l'écriture sur une vraie puce flash n'a pas encore été testée sur le matériel.

### v0.30.0 (28/11/2026)

**Nouveau : trois types de cartouche de plus**
- **MBC7** – Kirby Tilt 'n' Tumble et Command Master, avec capteur d'inclinaison et sauvegarde en EEPROM. La croix incline la Game Boy (progressivement, comme le capteur), B donne une secousse (Kirby saute) et, en maintenant R, le jeu reçoit la croix (Kirby regarde autour de lui). Dans Command Master c'est l'inverse : la croix va au jeu, R + croix incline.
- **MBC6** – Net de Get - Minigame @ 100 démarre ; les menus et les mini-jeux fonctionnent, la RAM de la cartouche est sauvegardée. La flash des mini-jeux téléchargés avec le Mobile Adapter se lit vide.
- **TAMA5** – Tamagotchi 3 avec son horloge : l'animal est gardé dans la sauvegarde et l'horloge rattrape le temps grâce à l'horloge de la cartouche GBA, si elle en a une.

**Nouveau : build pour cartouches repro sans pile**
- `satoru_v0.30.0_batteryless_carts.gba` garde la SRAM de la GBA aussi dans la flash ROM de la cartouche et la recopie à l'allumage. Il écrit à l'ouverture et à la fermeture du menu (il demande d'abord : A oui, B non), après une sauvegarde rapide et avec Veille, Redémarrer et Quitter, chaque fois seulement si quelque chose a changé. Select+Haut+B à l'allumage démarre sans la sauvegarde.
- La détection et l'écriture de la flash viennent du fork de Goomba Color de Lesserkuma. Les autres builds ne contiennent pas ce code et ne changent pas.

**Nouveau : mode d'écran Plein ecr. 10:9**
- **Affichage -> Ecran -> Plein ecr. 10:9** : la forme propre de la Game Boy, 177x160 au milieu, mise à l'échelle de la même façon dans les deux sens.

**Boutons**
- **Select+L** ouvre le menu (maintenez d'abord L, ainsi le jeu ne voit pas Select). L+R ne l'ouvre plus.
- **L+Gauche** passe tout de suite au mode d'écran suivant (Normal, Plein ecran, Plein ecr. 4:3, Plein ecr. 10:9).
- La note sur le plein écran s'affiche maintenant une fois à l'ouverture d'Affichage, et « Appuyez sur A » est plus bas.

**Plus rapide**
- Satoru reconnaît davantage de boucles d'attente (lecture d'un octet HRAM, de LY, de STAT ou de la manette) et termine la ligne aussitôt au lieu de les exécuter. Mode normal, 10 000 images chacun : Babe and Friends 81 -> 100 %, Casper 88 -> 99 %, Rugrats 88 -> 98 %, Die Maus 74 -> 95 %, Doug 88 -> 95 %, F1 Championship Season 2000 85 -> 95 %, Evel Knievel 82 -> 92 %, Toy Story Racer 80 -> 90 %, 3D Pocket Pool 69 -> 82 %.

**Corrections**
- Le chargement rapide dans les jeux Game Boy (sans Color) activait la double vitesse et plaçait une mauvaise banque de RAM en $D000 : Tamagotchi 3 redémarrait après chaque chargement rapide, dans Pokémon Rouge les sprites revenaient avec de mauvaises couleurs.
- Note plein écran en espagnol : une virgule au lieu d'un point-virgule (la police n'en a pas).

**Remarques**
- ROM de test : 206/916, comme avant. Les sauvegardes des versions précédentes sont reprises telles quelles.

**Téléchargements**

| Fichier | Pour |
|---|---|
| `satoru_v0.30.0.gba` | toutes les cartouches flash |
| `satoru_v0.30.0_everdrive.gba` | EverDrive GBA (code de jeu RTCX) |
| `satoru_v0.30.0_everdrive_SATR.gba` | EverDrive GBA avec le code de jeu SATR – build de test |
| `satoru_v0.30.0_ezo.gba` | EZ-Flash Omega |
| `satoru_v0.30.0_ezode.gba` | EZ-Flash Omega Definitive Edition |
| `satoru_v0.30.0_superchis.gba` | SuperChis / SuperCard (SuperFW) – build de test |
| `satoru_v0.30.0_rumble.gba` | cartouches avec vibration sur la broche GPIO 3 |
| `satoru_v0.30.0_batteryless_carts.gba` | cartouches repro avec SRAM mais sans pile – **nouveau** |

**Problèmes connus**
- Build sans pile : l'écriture sur une vraie puce flash n'a pas encore été testée sur le matériel ; dites-nous comment cela marche sur votre cartouche.
- MBC7 : la force et la vitesse de l'inclinaison n'ont été réglées que dans un émulateur ; le capteur d'inclinaison de l'EverDrive GBA Pro n'est pas encore utilisé. L'usage de l'inclinaison dans Command Master n'a pas été vérifié.

### v0.20.2 (28/11/2026)

Comprend aussi v0.20.1, publiée comme correctif sans notes.

**Nouveau : palettes perso**
- **Affichage -> Palette -> Perso 1-3** : trois palettes à vous à la fin de la liste. A ouvre un éditeur avec les couleurs du fond, des sprites 1 et des sprites 2 (quatre chacun) : choisissez une couleur avec la croix, A la modifie (Gauche/Droite : rouge, vert, bleu ; Haut/Bas : 0-31, répété en maintenant). Comme ailleurs dans Affichage, le fond est noir et le jeu apparaît 2 secondes après chaque changement.
- Une nouvelle palette commence comme copie de celle affichée avant ; chaque changement est conservé dans la sauvegarde.

**Palettes par jeu** (depuis v0.20.1)
- Une palette choisie à la main est maintenant conservée pour ce jeu (pour les 8 derniers jeux), aussi après Redémarrer et après l'extinction. Avant, chaque redémarrage ramenait la palette automatique, et à l'allumage la dernière palette choisie s'appliquait au jeu qui démarrait. Choisir de nouveau la palette automatique la supprime.

**Menu** (depuis v0.20.1)
- Allemand : l'entrée qui quitte Satoru s'appelle maintenant « Beenden » (avant « Zurueck », qui évoquait un retour au jeu).

**Remarques**
- Les réglages dans la sauvegarde grandissent de 112 octets pour cela ; les sauvegardes des versions précédentes sont reprises automatiquement.
- ROMs de test : 206/916, comme en v0.20.

**Téléchargements**

| Fichier | Pour |
|---|---|
| `satoru_v0.20.2.gba` | tous les linkers |
| `satoru_v0.20.2_everdrive.gba` | EverDrive GBA (code de jeu RTCX) |
| `satoru_v0.20.2_everdrive_SATR.gba` | EverDrive GBA avec le code SATR – build de test |
| `satoru_v0.20.2_ezo.gba` | EZ-Flash Omega |
| `satoru_v0.20.2_ezode.gba` | EZ-Flash Omega Definitive Edition |
| `satoru_v0.20.2_superchis.gba` | SuperChis / SuperCard (SuperFW) – build de test |
| `satoru_v0.20.2_rumble.gba` | cartouches avec vibration sur la broche GPIO 3 |

**Problèmes connus**
- Les palettes perso et par jeu valent pour les jeux Game Boy sans couleurs propres ; les jeux GBC et les jeux SGB qui envoient leurs couleurs les gardent.
- Les jeux hi-colour (The Fish Files, Deadly Skies, The New Addams Family) tournent à environ 57-60 %.
- Le plein écran est dessiné par logiciel ; beaucoup de jeux tournent alors en dessous de la pleine vitesse (81 % en moyenne).
- Rayman 2 tourne à environ 92 %, les courses de LEGO Racers à environ 85 %.
- Dans l'un des 83 scénarios de test, Polished Crystal a affiché son écran d'erreur (pile) après environ 31 000 images ; la cause reste inconnue.
- La police du menu n'a ni accents ni trémas, les traductions sont donc écrites sans eux.
- Pour sauvegarder en toute sécurité, utilisez une cartouche avec 64 Ko de SRAM. Pensez à sauvegarder vos parties importantes.

### v0.20 (28/11/2026)

**L'essentiel**
- Beaucoup de jeux lents tournent maintenant à pleine vitesse ou presque : Satoru reconnaît davantage de boucles dans lesquelles les jeux attendent une ligne d'écran, un mode d'écran ou un HDMA, et saute l'attente.
- Nouveau réglage d'écran **Plein écran 4:3** ; **Etiré** disparaît.
- Sept jeux qui plantaient, se figeaient ou affichaient de mauvaises images fonctionnent maintenant (voir Corrigé).
- 224 jeux ont tourné 10 000 images chacun en mode normal et en plein écran à côté du cœur Game Boy de mGBA : aucun ne bloque. Vitesse moyenne de 94 % en mode normal et de 81 % en plein écran.

**Affichage**
- **Affichage -> Ecran -> Plein ecr. 4:3** : l'image plein écran en 4:3 (213x160), centrée avec des bandes noires sur les côtés. Même vitesse que Plein écran.
- **Etiré** (160x160) a été supprimé ; Plein écran et Plein écran 4:3 le remplacent. Un réglage Etiré sauvegardé démarre en Normal.
- Plusieurs DMA d'OAM dans une même image affichent leurs sprites par bandes, chacune sur les lignes pour lesquelles elle a été chargée.
- L'avertissement du plein écran a maintenant un fond entièrement noir et reste au moins 2 secondes avant que A le ferme.

**Plus rapide** (mode normal, les mêmes scènes avant et après)
- Bibi Blocksberg 82 -> 100 %, Dracula 83 -> 100 %, Pooh and Tigger's Hunny Safari 77 -> 100 %, Tarzan de Disney 74 -> 100 %, Flipper & Lopaka 81 -> 98 %, Benjamin Blümchen 84 -> 97 %, Gold and Glory 83 -> 97 %, Gremlins 85 -> 97 %, Montezuma's Return 72 -> 97 %.
- Donkey Kong Country 82 -> 96 %, Rugrats: Typisch Angelica 74 -> 96 %, Supreme Snowboarding 68 -> 95 %, Antz World Sportz 71 -> 91 %, Tom and Jerry in Mouse Attacks 65 -> 87 %.
- Casper 43 -> 84 %, Babe and Friends 43 -> 76 %, Pokémon Prism 55 -> 69 %, Ottifanten 54 -> 63 %.
- Jeux hi-colour : The New Addams Family 42 -> 61 %, The Fish Files 38 -> 56 %, Alone in the Dark: The New Nightmare 51 -> 60 %.
- En plein écran, par exemple : Bibi Blocksberg 68 -> 90 %, Dracula 73 -> 92 %, Donkey Kong Country 64 -> 80 %, Rugrats 60 -> 79 %, Tarzan 60 -> 78 %, Pokémon Argent 81 -> 88 %.
- Un peu plus lents : LEGO Racers en plein écran 85 -> 81 %, 1001 pattes (A Bug's Life) en plein écran 87 -> 86 %, Alfred's Adventure 77 -> 76 %.

**Corrigé**
- Fort Boyard plantait dès le démarrage.
- Montezuma's Return se figeait peu après le début du premier niveau.
- A Bug's Life restait blanc dès le premier niveau.
- Extreme Ghostbusters avait de mauvaises couleurs à partir du niveau 2 (ciel vert, briques bleues).
- Rugrats: Typisch Angelica pouvait rester noir pendant des minutes.
- Mortal Kombat 4 : les combats affichaient une aire de jeu blanche.
- Moorhuhn 2 : le temps, le score et les cartouches manquaient ; de brèves pressions de touche n'étaient parfois pas vues.
- Plein écran : les sprites et l'écran de statut de Shantae, le héros de Dragon Warrior III, les oiseaux de Moorhuhn 2 et les combattants de Mortal Kombat 4 s'affichent ; Pokémon Trading Card Game ne se fige plus au démarrage ; Zelda DX ne fait plus clignoter l'ancienne image ; tant qu'un jeu a éteint son LCD, l'écran est blanc (Pokémon Pinball pendant le chargement).

**Testé**
- 224 jeux Game Boy et Game Boy Color, 10 000 images chacun, mode normal et plein écran : aucun ne bloque. Les plus lents sont les jeux hi-colour The Fish Files (57 %), Deadly Skies (57 %) et The New Addams Family (60 %).
- Pokémon Polished Crystal : 83 scénarios allant jusqu'à 60 000 images (environ 21 heures de jeu par mode), 98 % en moyenne en mode normal et 89 % en plein écran. Les sauvegardes qu'il a écrites se chargent dans mGBA.
- ROMs de test : 206/916, comme en v0.15a.

**Téléchargements**

| Fichier | Pour |
|---|---|
| `satoru_v0.20.gba` | tous les linkers |
| `satoru_v0.20_everdrive.gba` | EverDrive GBA (code de jeu RTCX) |
| `satoru_v0.20_everdrive_SATR.gba` | EverDrive GBA avec le code SATR – build de test |
| `satoru_v0.20_ezo.gba` | EZ-Flash Omega |
| `satoru_v0.20_ezode.gba` | EZ-Flash Omega Definitive Edition |
| `satoru_v0.20_superchis.gba` | SuperChis / SuperCard (SuperFW) – build de test |
| `satoru_v0.20_rumble.gba` | cartouches avec vibration sur la broche GPIO 3 |

**Problèmes connus**
- Les jeux hi-colour comme The Fish Files, Deadly Skies et The New Addams Family tournent à environ 57-60 % en mode normal.
- Le plein écran est dessiné par logiciel : beaucoup de jeux tournent en dessous de la pleine vitesse avec lui (81 % en moyenne). Les effets de sprites par ligne ne sont pas affichés en plein écran.
- Les jeux GBC exigeants en double vitesse peuvent tourner un peu en dessous de la pleine vitesse (Rayman 2 : environ 92 %).
- Les courses de LEGO Racers tournent à environ 85 % de la vitesse.
- Polished Crystal : dans l'un des 83 scénarios de test, le jeu a affiché son propre écran d'erreur (pile) après environ 31 000 images, alors que mGBA continuait. La cause n'est pas encore connue.
- La police du menu n'a ni accents ni trémas, les traductions sont donc écrites sans eux.
- Pour sauvegarder en toute sécurité, utilisez une cartouche avec 64 Ko de SRAM. Avec 32 Ko, attendez quelques secondes après avoir sauvegardé dans le jeu avant d'éteindre.
- Pensez à sauvegarder vos parties importantes.

### v0.15a (27/11/2026)

**Nouveau : plein écran**
- **Affichage -> Ecran -> Plein ecran** : l'image Game Boy sur tout l'écran de la GBA (240x160). Elle est dessinée par logiciel, en double tampon (pas de déchirement). A l'activation, un avertissement indique que seuls quelques jeux tournent de façon fluide.
- Vitesse en plein écran (mesurée dans les intros et écrans titres) : Tetris, LEGO Racers, Gex, Croc 100 % ; Rayman 2 environ 99 % ; Mickey's Racing Adventure environ 94 % ; Pokémon Cristal environ 87 % ; Croc 2 environ 81 % ; Pokémon Bleu environ 80 % ; Pokémon Or environ 77 % ; Polished Crystal sur la carte environ 70 %.
- **Plein ecran, ips : Auto / 60 / 30 / 20 / 15** : à quelle fréquence le plein écran dessine une image. Auto : une image sur 2 tant que le jeu suit, une sur 4 quand il est en retard. Moins d'images laissent plus de temps au jeu.
- **Plein ecran, pal./ligne : OUI / NON** (activé par défaut) : les couleurs qui changent d'une ligne à l'autre, comme en mode normal. Les logos de LEGO Racers, l'intro de Mickey's Racing Adventure et les cinématiques de Croc 2 s'affichent maintenant comme sur le matériel. Désactivé : au plus deux jeux de palettes par image.

**Menu**
- Nouvelle dernière entrée **Credits** : les personnes et projets sur lesquels Satoru s'appuie. « par Excalica » remonte à côté du logo.

**Corrigé**
- `tools/satorusave.py` : en important une sauvegarde avec horloge (Pokémon Or/Argent/Cristal et hacks) dans une sauvegarde GBA sans réglages, le mode de jeu passait à « GB ». Les jeux uniquement GBC comme Polished Crystal plantaient alors sur leur écran d'erreur. Les nouveaux réglages reçoivent maintenant les valeurs par défaut de Satoru.

**Téléchargements**

| Fichier | Pour |
|---|---|
| `satoru_v0.15a.gba` | tous les linkers |
| `satoru_v0.15a_everdrive.gba` | EverDrive GBA (code de jeu RTCX) |
| `satoru_v0.15a_everdrive_SATR.gba` | EverDrive GBA avec le code SATR – build de test |
| `satoru_v0.15a_ezo.gba` | EZ-Flash Omega |
| `satoru_v0.15a_ezode.gba` | EZ-Flash Omega Definitive Edition |
| `satoru_v0.15a_superchis.gba` | SuperChis / SuperCard (SuperFW) – build de test |
| `satoru_v0.15a_rumble.gba` | cartouches avec vibration sur la broche GPIO 3 |

**Problèmes connus**
- Certains jeux GBC exigeants en double vitesse peuvent tourner un peu en dessous de la vitesse normale (Rayman 2 : environ 94 %).
- Le plein écran est dessiné par logiciel : beaucoup de jeux tournent en dessous de la pleine vitesse (voir ci-dessus). Les effets de sprites par ligne ne sont pas affichés en plein écran.
- Les courses de LEGO Racers tournent à environ 85 % de la vitesse.
- La police du menu n'a ni accents ni trémas, les traductions sont donc écrites sans.
- Pour sauvegarder en toute sécurité, utilisez une cartouche avec 64 Ko de SRAM. Avec 32 Ko, attendez quelques secondes après avoir sauvegardé dans un jeu avant d'éteindre.
- C'est une version alpha. Sauvegardez vos parties importantes.

### v0.14a (27/11/2026)

**Nouveau : couleurs automatiques pour les jeux Game Boy**
- Les jeux Game Boy démarrent maintenant en couleur, choisie selon le jeu comme sur un vrai Super Game Boy :
  1. la palette propre du Super Game Boy pour le jeu (26 titres, p. ex. Tetris 3-A, Super Mario Land 1-F, Link's Awakening 1-E, Metroid II 4-G), reconnue par le titre du jeu, donc pour toutes les versions et régions ;
  2. sinon la palette recommandée par Nintendo Power pour le jeu (21 titres, p. ex. Contra: The Alien Wars, NBA Jam, Mortal Kombat II, Space Invaders) ;
  3. sinon la palette Game Boy Color du jeu (jeux Nintendo seulement, comme sur une Game Boy Color) ;
  4. sinon la palette standard 1-A du Super Game Boy, comme sur un vrai Super Game Boy. Plus aucun jeu ne démarre en niveaux de gris.
- Les jeux qui ont leurs propres couleurs Super Game Boy (p. ex. Pokémon Rouge/Bleu) les envoient toujours eux-mêmes. Toute palette peut toujours être choisie à la main.

**Menu**
- Le texte du menu a un fond noir et reste lisible au-dessus du jeu.
- Réglages d'affichage : le menu est noir ; après un changement (palette, gamma, couleurs), le jeu apparaît pendant 2 secondes pour montrer le résultat.
- La liste des palettes est découpée en pages : Gauche/Droite change de page.

**Corrigé**
- Avec un cadre Super Game Boy (p. ex. Pokémon Bleu), des parties du cadre apparaissaient à travers le menu noir.

**Téléchargements**

| Fichier | Pour |
|---|---|
| `satoru_v0.14a.gba` | tous les linkers |
| `satoru_v0.14a_everdrive.gba` | EverDrive GBA (code de jeu RTCX) |
| `satoru_v0.14a_everdrive_SATR.gba` | EverDrive GBA avec le code SATR – build de test |
| `satoru_v0.14a_ezo.gba` | EZ-Flash Omega |
| `satoru_v0.14a_ezode.gba` | EZ-Flash Omega Definitive Edition |
| `satoru_v0.14a_superchis.gba` | SuperChis / SuperCard (SuperFW) – build de test |
| `satoru_v0.14a_rumble.gba` | cartouches avec vibration sur la broche GPIO 3 |

**Problèmes connus**
- Certains jeux GBC exigeants en double vitesse peuvent tourner un peu en dessous de la vitesse normale (Rayman 2 : environ 94 %).
- Les courses de LEGO Racers tournent à environ 85 % de la vitesse.
- La police du menu n'a ni accents ni trémas, les traductions sont donc écrites sans.
- Pour sauvegarder en toute sécurité, utilisez une cartouche avec 64 Ko de SRAM. Avec 32 Ko, attendez quelques secondes après avoir sauvegardé dans un jeu avant d'éteindre.
- C'est une version alpha. Sauvegardez vos parties importantes.

### v0.13a (27/11/2026)

**Corrigé**
- **LEGO Racers** se bloquait sur l'écran du logo au démarrage.
- **LEGO Racers :** pendant les courses, le ciel, les nuages, la route et la barre d'état avaient de mauvaises couleurs. Les écritures de palette pendant le dessin de l'écran sont maintenant ignorées, comme sur le matériel.

**Plus rapide**
- **LEGO Racers :** courses d'environ 70 % à environ 85 % de la vitesse.
- **Mickey's Racing Adventure :** la carte du monde de 60 % à la pleine vitesse.

**Testé**
- **Gex – Enter the Gecko** tourne à pleine vitesse. Remarque : les logos du début ne défilent qu'avec le **bouton B**. A et Start n'y réagissent pas ; le jeu fait de même sur le matériel.
- **Mickey's Racing Adventure :** l'intro, les menus, les cinématiques, la carte du monde et la sauvegarde fonctionnent. Les courses n'ont pas encore été testées.
- ROM de test : 206 sur 916 réussies, comme avant.

**Téléchargements**

| Fichier | Pour |
|---|---|
| `satoru_v0.13a.gba` | tous les linkers |
| `satoru_v0.13a_everdrive.gba` | EverDrive GBA (code de jeu RTCX) |
| `satoru_v0.13a_everdrive_SATR.gba` | EverDrive GBA avec le code SATR – build de test |
| `satoru_v0.13a_ezo.gba` | EZ-Flash Omega |
| `satoru_v0.13a_ezode.gba` | EZ-Flash Omega Definitive Edition |
| `satoru_v0.13a_superchis.gba` | SuperChis / SuperCard (SuperFW) – build de test |
| `satoru_v0.13a_rumble.gba` | cartouches avec vibration sur la broche GPIO 3 |

**Problèmes connus**
- Certains jeux GBC exigeants en double vitesse peuvent tourner un peu en dessous de la vitesse normale (Rayman 2 : environ 94 %).
- Les courses de LEGO Racers tournent à environ 85 % de la vitesse.
- La police du menu n'a ni accents ni trémas, les traductions sont donc écrites sans.
- Pour sauvegarder en toute sécurité, utilisez une cartouche avec 64 Ko de SRAM. Avec 32 Ko, attendez quelques secondes après avoir sauvegardé dans un jeu avant d'éteindre.
- C'est une version alpha. Sauvegardez vos parties importantes.

### v0.12a (27/11/2026)

**Corrigé**
- **Pokémon Cristal** (allemand *Kristall*, japonais *Crystal* et autres versions) restait bloqué sur un écran noir après l'écran de copyright. Cela venait de la correction de Rayman 2 de la v0.11-alpha : l'interruption VBlank n'atteignait plus le jeu.
- **Croc** restait bloqué sur un écran noir après *Start Game* (même cause).
- **Croc 2 :** le bord de l'eau en bas de l'écran manquait ou était trop bas.
- **Pokémon Polished Crystal :** sur les pages de résumé des Pokémon, une fenêtre cachait les textes d'expérience, de talent et d'objet.
- **SRAM GBA de 32 Ko** (par défaut dans mGBA, certains linkers) : les jeux avec 32 Ko de RAM de cartouche qui l'activent et la désactivent très souvent, comme Polished Crystal lors de *New Game*, restaient figés sur un écran noir, car la sauvegarde automatique compressait toute la sauvegarde à chaque fois. Elle compresse maintenant quand le jeu laisse la RAM de cartouche désactivée une demi-seconde.

**Modifié**
- L'interruption HBlank arrive maintenant dans le HBlank de la ligne au lieu du début de la ligne suivante, comme sur le matériel. Cela corrige les effets d'écran ci-dessus, et la barre d'état de Rayman 2 fonctionne toujours. ROMs de test : 206 sur 916 réussis (205 avant) ; un peu plus rapide (−0,14 % de temps CPU).

**Autres**
- Satoru est maintenant sous licence GPL (version 2 ou ultérieure), voir `LICENSE`.
- Le README est disponible en anglais, allemand, espagnol, français et italien.

**Téléchargements**

| Fichier | Pour |
|---|---|
| `satoru_v0.12a.gba` | tous les linkers |
| `satoru_v0.12a_everdrive.gba` | EverDrive GBA (code de jeu RTCX) |
| `satoru_v0.12a_everdrive_SATR.gba` | EverDrive GBA avec le code SATR – build de test |
| `satoru_v0.12a_ezo.gba` | EZ-Flash Omega |
| `satoru_v0.12a_ezode.gba` | EZ-Flash Omega Definitive Edition |
| `satoru_v0.12a_superchis.gba` | SuperChis / SuperCard (SuperFW) – build de test |
| `satoru_v0.12a_rumble.gba` | cartouches avec vibration sur la broche GPIO 3 |

**Problèmes connus**
- Certains jeux GBC exigeants en double vitesse peuvent tourner un peu en dessous de la vitesse normale (Rayman 2 : environ 94 %).
- La police du menu n'a ni accents ni trémas, les traductions sont donc écrites sans.
- Pour sauvegarder en toute sécurité, utilisez une cartouche avec 64 Ko de SRAM. Avec 32 Ko, attendez quelques secondes après avoir sauvegardé dans un jeu avant d'éteindre.
- C'est une version alpha. Sauvegardez vos parties importantes.

### v0.11-alpha (26/11/2026)

**Corrigé**
- **Rayman 2 – The Great Escape :** la barre d'état manquait au début d'un niveau et, après la perte d'une vie, tout l'écran était corrompu. Le jeu divise l'écran avec une interruption HBlank sur la dernière ligne visible ; Satoru la déclenchait avec une image de retard, après l'interruption VBlank. Elle arrive maintenant en premier, comme sur le matériel. Rayman 2 correspond maintenant à l'émulateur de référence (mGBA) à chaque point de contrôle testé.

**Nouveau**
- **Version SuperChis / SuperCard** (`satoru_v0.11-alpha_superchis.gba`) pour les cartouches sous SuperFW. **Version de test :** pour l'instant identique à la version standard (horloge détectée, code de jeu GMBC). Elle n'a pas encore été testée sur la cartouche ; vos retours sont les bienvenus. Dans SuperFW, utilisez *Save to SD* dans le menu en jeu ou *Direct-Save* pour que la sauvegarde arrive sur la carte SD.

**Divers**
- Le menu affiche le nouveau numéro de version (v0.11-alpha).

Aucun changement sur les ROMs de test (916) ; vitesse inchangée (+0,07 %, dans le bruit de mesure).

**Téléchargements**

| Fichier | Pour |
|---|---|
| `satoru_v0.11-alpha.gba` | tous les linkers |
| `satoru_v0.11-alpha_everdrive.gba` | EverDrive GBA (code de jeu RTCX) |
| `satoru_v0.11-alpha_everdrive_SATR.gba` | EverDrive GBA avec le code SATR – version de test |
| `satoru_v0.11-alpha_ezo.gba` | EZ-Flash Omega |
| `satoru_v0.11-alpha_ezode.gba` | EZ-Flash Omega Definitive Edition |
| `satoru_v0.11-alpha_superchis.gba` | SuperChis / SuperCard (SuperFW) – version de test |
| `satoru_v0.11-alpha_rumble.gba` | cartouches avec vibration sur la broche GPIO 3 |

**Problèmes connus**
- Certains jeux GBC exigeants en double vitesse peuvent tourner légèrement sous la vitesse normale (Rayman 2 : environ 94 %).
- La police du menu n'a pas d'accents, les traductions sont donc écrites sans.
- Pour une sauvegarde la plus sûre, utilisez une cartouche avec 64 Ko de SRAM. Avec 32 Ko, attendez quelques secondes après avoir sauvegardé dans Pokémon avant d'éteindre.
- Version alpha : sauvegardez vos parties importantes.

### v0.1-alpha

Première alpha, sur le code de MiGoomba et Jagoomba Color (voir *D'où viennent les fonctions* dans le README). De MiGoomba : sauvegarde directe dans la SRAM sans le menu et la routine de vibration. De Jagoomba Color et MiGoomba : les versions EZ-Flash. Également inclus : sauvegarde automatique, horloge MBC3 complète, mode de sauvegarde pour Pokémon Cristal japonais, zones de couleur SGB, couleurs de l'écran LCD de la GBC, mode étiré et la version EverDrive. Nouveau dans Satoru : le nouveau menu en 5 langues.

---

## Italiano

Satoru si basa su Goomba, Goomba Color, Jagoomba Color e MiGoomba; ciò che viene da loro è elencato nel README in *Da dove vengono le funzioni*. Le note qui sotto descrivono cosa è cambiato in Satoru.

### Satoru v2.0a (2026-12-30)

Questa versione corregge tre difetti della v2.0. Tutto il resto è come prima: il menu, la velocità, i salvataggi e gli stati.

> [!CAUTION]
> **Satoru-Multi-Patcher v2.0a va con Satoru v2.0a.** Il traduttore accetta solo i file dell'emulatore di questa versione, quindi crea di nuovo i giochi tradotti se vuoi giocarli con la v2.0a. Quelli già creati continuano a funzionare, solo senza queste correzioni.
>
> **Fai una copia del salvataggio del GBA (`.sav`) prima del primo avvio.** I salvataggi e gli stati della v2.0 continuano a funzionare. La tua flashcart li trova dal nome del file, quindi dai al nuovo file il nome di quello vecchio.
>
> **I giochi tradotti finiscono ora con `-tl`** (per *translated*, tradotto), per esempio `Gioco-tl.gba`. Così li distingui dai giochi senza traduzione, e i due possono stare uno accanto all'altro. Dai il nuovo nome anche al salvataggio: `Gioco.sav` diventa `Gioco-tl.sav`. Altrimenti sembrerà che il salvataggio sia sparito.
>
> **EverDrive GBA Pro:** attiva Tilt per Satoru nell'EverDrive solo con `satoru_v2.0a_everdrive_pro_tilt_experimental.gba`. Con ogni altro build danneggerebbe i salvataggi.
>
> **SuperChis e SuperCard (SuperFW): sostituisci un vecchio file di Satoru con uno dello stesso nome?** Aprilo in SuperFW senza avviarlo, premi due volte R (*Opzioni di patch*) ed esegui *PatchEngine*. Altrimenti SuperFW mette le vecchie patch nel nuovo file e lo schermo resta bianco. Vale anche per un gioco che hai creato di nuovo. Con un nome di file nuovo SuperFW chiede da solo delle patch: rispondi **Sì**.

**Corretto**
- **Blocchi nei giochi che cambiano i colori a metà dell'immagine:** Sanrio Timenet - Kako Hen e Mirai Hen (Giappone, anche Rev 1), Marvin Strikes Back! (USA), WCW Mayhem (USA, Europa) e Nakayoshi Cooking Series 1 (Giappone) potevano bloccarsi, e su SuperChis e SuperCard anche il primo Tamagotchi (tutte le versioni) e, con la loro traduzione, Puzz Loop (Giappone) e Heroic Sword. Ora funzionano.
- **Immagine sbagliata dopo aver caricato uno stato:** alcuni giochi copiano la grafica un po' alla volta mentre l'immagine viene disegnata. Se caricavi uno stato proprio in quel momento, dopo alcune parti dell'immagine erano sbagliate, per esempio in A Bug's Life e NHL 2000. È corretto per tutti i giochi.
- **Blocco all'accensione:** a seconda del menu della flashcart, Satoru poteva fermarsi all'avvio appena c'era un salvataggio sulla cartuccia. Ora si avvia, qualunque cosa il menu lasci in memoria.

**Buono a sapersi**
- **Satoru come plugin sulla EZ-Flash Omega o Omega DE:** un gioco da 4 MB come Shantae mostra lì uno schermo bianco? Allora usa come plugin `satoru_v2.0a_ezo_plugin.gba` (Omega) o `satoru_v2.0a_ezode_plugin.gba` (Omega DE). Entrambi servono solo a questo, non al Multi-Patcher. Copia il file in `/SYSTEM/PLUG` sulla scheda SD, come `gbc.gba` per i giochi `.gbc` e un'altra volta come `gb.gba` per i `.gb`. Funziona solo con il kernel *SimpleLight*. Tutti i passi: [guida (in inglese)](docs/EZ-Flash_Plugin.md). Per favore, [raccontaci](https://github.com/Excalica/Satoru/issues) se con te funziona. Avvia Pokémon Cristallo (Giappone) solo come `.gba`, non come plugin: con lo stesso file di salvataggio, il plugin sovrascrive il salvataggio della `.gba`.
- **Pokémon Rosso, Verde e Blu (Giappone) e Pokémon Verde (USA):** anche su SuperChis e SuperCard, spegni solo quando il messaggio di salvataggio è **scomparso**. Con gli altri giochi di ruolo Pokémon, lì il salvataggio è già sulla scheda SD quando il gioco dice di aver salvato. Per questo il gioco deve essere avviato come `.gba` con *DirectSave*.
- Tutte le altre note della v2.0 restano valide: [Satoru v2.0](https://github.com/Excalica/Satoru/releases/tag/v2.0).

**Anche in questa versione: SuperFW 0.24 Satoru Edition** (`superfw-0.24-satoru-edition-chis.fw`)

Una versione non ufficiale del firmware SuperFW con Satoru v2.0a integrato. Scegli in SuperFW un file `.gb` o `.gbc` e si avvia in Satoru.
- **Solo per la SuperChis (ChisCart).** Non installarla su nessun'altra cartuccia, nemmeno su una SuperCard SD o Lite.
- **Provata solo brevemente su hardware reale.** Fai prima una copia della tua scheda SD e segnala come si comporta, nel bene e nel male.
- Installala solo con la batteria della console carica e non spegnere nel frattempo.
- I tuoi salvataggi sono in `GIOCO.satoru.sav` e arrivano sulla scheda SD alla prossima accensione. Se manca la corrente mentre il firmware li scrive, non vanno persi: l'avvio successivo finisce di scriverli. Un `GIOCO.sav` già presente viene importato al primo avvio e resta com'è.
- **Se la batteria della cartuccia è scarica, il firmware non sovrascrive più il tuo salvataggio sulla scheda SD con la memoria vuota.** SuperFW mostra allora «Battery empty? Kept the SD save». Va perso solo ciò che non era ancora sulla scheda SD. Vale solo per il Satoru integrato.
- **I giochi si avviano ora correttamente dall'elenco dei giochi recenti** (*ROM recenti*). Finora, con i giochi Game Boy e quelli degli altri emulatori, SuperFW caricava la voce sopra e usava per essa il file di salvataggio del gioco scelto.
- Codice sorgente (GPL): [github.com/Excalica/superfw](https://github.com/Excalica/superfw/tree/satoru), ramo `satoru`.

### Satoru v2.0 (2026-12-28)

Questa versione corregge ciò che nella XMas Edition ancora non andava. Caricare uno stato non blocca più nessun gioco, i salvataggi sono più sicuri, lo schermo intero mostra molte meno immagini spezzate e quasi tutti i difetti di immagine dell'ultima lista dei difetti noti sono spariti. Il menu ha tessere nuove, e ogni design ha tre bordi suoi.

▶ **Video:** [Satoru v2.0 su YouTube](https://youtu.be/r56jp-irHPw) (26 minuti, in inglese)

> [!CAUTION]
> **Satoru-Multi-Patcher v2.0 va con Satoru v2.0.** D'ora in poi i due hanno sempre lo stesso numero di versione, e una correzione porta una lettera in più: v2.0a, v2.0b. Il traduttore accetta solo i file dell'emulatore di questa versione, quindi crea di nuovo i giochi tradotti.
>
> **Fai una copia del salvataggio del GBA (`.sav`) prima del primo avvio** e conserva la versione precedente.
>
> **EverDrive GBA Pro:** attiva Tilt per Satoru nell'EverDrive solo con `satoru_v2.0_everdrive_pro_tilt_experimental.gba`. Con ogni altro build danneggerebbe i salvataggi. Questo build è sperimentale. Da usare solo nel Satoru Multi-Patcher, e solo per i giochi con sensore di inclinazione: Kirby Tilt 'n' Tumble (USA), Koro Koro Kirby (Giappone) e Command Master (Giappone).
>
> **SuperChis e SuperCard (SuperFW): questa versione è stata provata solo brevemente su hardware reale (SuperChis Prime).** Per favore, fai prima una copia della tua scheda SD e [raccontaci](https://github.com/Excalica/Satoru/issues) che cosa funziona bene e che cosa no.
>
> **SuperChis e SuperCard (SuperFW): prima di cambiare scheda SD o di modificarne i file sul PC, accendi la console una volta e aspetta che compaia l'elenco dei file di SuperFW.** Senza *DirectSave*, il tuo ultimo salvataggio è nel `.sav` solo da quel momento.
>
> **SuperChis e SuperCard (SuperFW): sostituisci un vecchio file di Satoru con uno dello stesso nome?** Aprilo in SuperFW senza avviarlo, premi due volte R (*Opzioni di patch*) ed esegui *PatchEngine*. Altrimenti SuperFW mette le vecchie patch nel nuovo file e lo schermo resta bianco. Vale anche per un gioco che hai creato di nuovo. Con un nome di file nuovo SuperFW chiede da solo delle patch: rispondi **Sì**.
>
> **Giocavi già con Satoru e sulla scheda SD non c'è ancora un `.sav` con quel nome?** Allora i tuoi salvataggi sono solo nella memoria a batteria della cartuccia, e SuperFW la cancella al primo avvio normale. Portali prima sulla scheda SD, con ognuno dei tuoi file di Satoru, prima di avviarne uno come al solito:
> 1. Dopo *PatchEngine* (o **Sì**) metti in *Opzioni di patch* il *Tipo salv.* su *SRAM*. Premi L (*Opz. di caricamento*) e metti *Carica salv.* su *Manuale*. Può esserci scritto *Cancella*, e quello cancella i tuoi salvataggi. Metti *Salva gioco* su *Al riavvio*.
> 2. Premi ancora L, scegli *Carica ROM GBA* ed esci da Satoru con *Esci*. SuperFW scrive il `.sav`.
> 3. Dall'avvio successivo (*Tipo salv.: DirectSave*) ogni salvataggio va da solo sulla scheda SD.
>
> **Aggiornamento da v1.1 o precedente:** leggi anche le note di v1.11 più sotto (nuova chiave dei salvataggi).

**Novità**
- **Satoru chiede prima che uno stato sostituisca un salvataggio**: se il salvataggio sulla cartuccia non è quello dello stato, chiede prima di caricarlo, anche all'avvio con *Carica stato auto*. Chiede anche prima di cancellare o sostituire uno stato. *Chiedi prima di caricare*, in *Opzioni*, disattiva la domanda quando carichi tu, nel menu e con R+Start. R+Select salva senza domande. (Le due combinazioni sono spente finché non le attivi nell'ultima riga dei menu *Salva* e *Carica*.)
- **Menu**: tessere nuove, con una placca propria per ogni design, anche per quello natalizio, e tre bordi Satoru per ogni design (*Schermo*, *Bordo Satoru*).
- **Il saluto non c'è più,** quello che compariva alla prima apertura del menu. Il design natalizio resta nella lista; una nuova installazione parte con il design «Satoru».
- **Game Boy Wars 3** ha bisogno di 128 KB per il suo salvataggio, e Satoru ha 32 KB per esso. Ti avverte a ogni avvio.
- **Una cartella intera in una volta**: Satoru-Multi-Patcher fa una ROM a sé di ogni gioco in una cartella e in tutte le sue sottocartelle, con la traduzione se c'è. Scegli *Cartella intera* in *Crea ROM*. Puoi fermarlo e riprendere più tardi, e una lista ti dice che cosa ne è stato di ogni gioco. Estrai prima i file ZIP. La sua finestra ha il nuovo aspetto del menu di Satoru.
- **SuperChis e SuperCard (SuperFW):** i salvataggi vanno direttamente sulla scheda SD (*DirectSave*) mentre continui a giocare. Se la console viene spenta mentre se ne scrive uno, resta il salvataggio vecchio o quello nuovo, mai un miscuglio. *Esci* usa i passi propri della SuperCard. ChisCart ha donato cartucce per provare Satoru. Grazie!
- **SuperChis e SuperCard (SuperFW):** con *Sì*, SuperFW adattava anche alcuni valori in 18 giochi, perché somigliano a codice GBA. In Shrek - Fairy Tale Freakdown un solo colpo toglieva quasi tutta l'energia, in Zelda - Oracle of Ages e Oracle of Seasons alcune animazioni restavano ferme. Satoru ripristina questi valori all'avvio del gioco.
- **Strumenti per i salvataggi:** `tools/satorusave.py` e il Satoru Multi-Patcher accettano ora anche i file `.sav` da 128 KB creati da SuperFW.

**Salvataggio**
- **Caricare uno stato non blocca più nessun gioco.** Bubsy II, Legend of Prince Valiant, WWF Superstars 2, The Jungle Book, Spirou, Game & Watch Gallery 2, Mogu Mogu Gombo e Nokia 3310 sono corretti. In un test con più di 200 giochi e 200 caricamenti ciascuno a metà partita non se n'è bloccato nessuno.
- Chou Gals! e Mobile Golf conservano i loro salvataggi. GB Harobots e Bouken! Dondoko-tou li conservano dal primo avvio, senza aprire il menu.
- Con una cartuccia quasi piena uno stato viene creato solo se dopo si può anche caricare. Altrimenti Satoru lo dice.
- Con una cartuccia piena Satoru poteva bloccarsi mentre salvava da solo, e a schermo intero l'immagine spariva dopo la domanda sullo spazio. Entrambe le cose sono corrette.
- I salvataggi degli hack di Pokémon sono sulla cartuccia prima che il gioco dica di aver salvato.
- Pokémon Puzzle Challenge e Pokémon de Panepon: una partita interrotta è sulla cartuccia dopo circa un secondo, anche con il *Salvataggio auto* disattivato.
- Pokémon Cristallo (Giappone), da solo su una cartuccia da 64 KB, non ha stati; ora il menu lo dice.
- Wizardry Gaiden 3 cancella ora la sua memoria anche sulla cartuccia al primo avvio.
- *Esci* non porta più a uno schermo vuoto in alcuni giochi, e «Salvataggio...» non resta più sullo schermo.

**Trucchi**
- 13 trucchi scrivevano due valori nello stesso punto, e solo uno dei due funzionava. Ora sono due voci, (A) e (B): Pokémon Silver, Final Fantasy Legend II e III, Mega Man Xtreme. Se ne avevi attivato uno, sceglilo di nuovo. Lo stesso vale per «Max Score» in Austin Powers - Welcome to My Underground Lair! e per «Infinite Slingshots» in Conker's Pocket Tales.

**Immagine**
- **Schermo intero: molte meno immagini spezzate e un movimento più regolare nei giochi in cui succedeva.**
- **Schermo intero: gli sprite che lampeggiano un fotogramma sì e uno no si vedono interi,** per esempio il titolo di Choplifter II, il testo che scorre in Mario Tennis, il tuo avversario in Top Ranking Tennis o Link nell'introduzione di Zelda - Oracle of Seasons e Oracle of Ages. In SWIV, Return of the Ninja, Spider-Man 2 e Powerpuff Girls - Paint the Townsville Green le figure che lampeggiano non spariscono più per secondi.
- **Schermo intero: i colori Super Game Boy seguono l'immagine riga per riga,** anche mentre scorre: Animaniacs, Dragon Ball Z, Real Bout Special, Battle Arena Toshinden e molti altri.
- Schermo intero: durante una dissolvenza l'immagine non resta più per metà nei colori vecchi e per metà in quelli nuovi: Driver, Test Drive 2001, Pro Pool, Power Pro Kun Pocket 2.
- I giochi Game Boy che cambiano i colori dei loro sprite nel corso dell'immagine mostrano quelli giusti con l'immagine normale: Taz-Mania, McDonaldland, RoboCop versus The Terminator, Roger Clemens' MVP Baseball. Anche in Test Drive Le Mans, Super Battletank e Medarot 5 colori e sprite sono corretti.
- **Gli sprite mancanti sono tornati** in European Super League, Mia Hamm Soccer Shootout e più di altri 35 giochi.
- **Bordo Satoru**: i colori sbagliati nei giochi Game Boy Color sono spariti (Tom and Jerry, Razor Freestyle Scooter, Dejiko no Mahjong Party e altri). Anche i giochi con un bordo proprio mostrano i colori giusti.
- Gli sprite stanno dietro una finestra dove devono: Tetris DX, Pac-Man, Ms. Pac-Man, Sky Ace, Street Rider, World Ice Hockey, Croc, Warau Inu no Bouken, George Foreman's KO Boxing.
- Road Rash: lo specchietto ha i colori giusti, e la «m» dopo la distanza c'è. Corretti anche: ECW Hardcore Revolution, Il Re Leone, Godzilla - The Series - Monster Wars, Pac-Panic, Moorhuhn 3, Madden '95, Super Chinese Land 1.2.3 Dash, The Wild Thornberrys - Rambler, Gold and Glory, Marie no Atelier GB, Darkman, Titus the Fox, The Grinch, a schermo intero Hoyle Card Games e Spider-Man - The Sinister Six, e The Mummy (l'eroe era a pezzi). Exodus, Joshua e i giochi biblici di Wisdom Tree mostrano per intero l'avviso sotto il logo.
- Super Black Bass Pocket e Nettou Garou 2 partono in bianco, non in crema.
- I giochi Game Boy Color con una traduzione girano senza di essa quando *Modo GB* è su *Gameboy Classic* o *Super Game Boy*. Rugrats - Time Travelers lì non aveva quasi sfondo.

**Velocità e suono**
- **Traduttore (Translator)**: 440 giochi hanno una traduzione, tutte rifatte per la v2.0. In media girano al 97 % della velocità piena a schermo intero (senza, all'87 %) e al 99 % con l'immagine normale (92 %). SuperChis e SuperCard leggono un po' più lentamente: in media i giochi tradotti vi girano da 1 a 2 punti percentuali più lenti che con la versione standard, e 8 giochi invece di 4 sono tradotti solo per lo schermo intero. Tutti i giochi sono in `Translator_Games.txt`. Le velocità che Satoru-Multi-Patcher mostra per un gioco sono state misurate in altri punti del gioco e possono differire da questa lista e dalla homepage, per alcuni giochi anche di molto.
- I giochi che con la frequenza fissa a 60 erano fino al 12 % più lenti che in v1.20 sono di nuovo veloci come lì, per esempio The Wild Thornberrys - Rambler, Chicken Run e Pocket Bomberman.
- Rugrats - Time Travelers e la sua versione francese Les Razmoket mostrano a schermo intero più fotogrammi che in v1.26.
- **Pokémon Prism:** camminando non va quasi più a scatti, alle porte l'immagine resta bianca solo la metà del tempo, le lotte iniziano a velocità piena con l'immagine normale e a schermo intero l'immagine si spezza molto più di rado.
- Vegas Stakes non si blocca più poco dopo l'inizio di una partita. Star Wars non si ferma più dopo Select, né FIFA 2000 al calcio d'inizio.
- Pokémon Giallo (Europa): premere Start nella scena del surf porta al titolo in meno di un secondo.
- I suoni registrati si sentono sempre a pieno volume: Gauntlet II, Ren & Stimpy: Veediots!, Medarot da 3 a 5, Yakouchuu, Cardcaptor Sakura, Gensan Quiz.

**Salvataggio: quando è sulla cartuccia la tua partita?**

> [!IMPORTANT]
> **Satoru salva da solo, per questo non ti serve il menu.** Salva nel gioco come sempre. Dove c'è spazio, Satoru scrive direttamente sulla cartuccia. Altrimenti ci pensa il *Salvataggio auto* (*Opzioni*, attivo di serie), in alcuni giochi con un ritardo.
>
> **Se vuoi spegnere subito o non sei sicuro, aspetta che il gioco abbia finito di salvare e poi apri una volta il menu di Satoru (L+R).** Appena vedi le tessere, il salvataggio è sulla cartuccia. Se lo spazio non basta, Satoru te lo chiede.

Quanto ci mette un salvataggio ad arrivare sulla cartuccia dipende dal gioco e dallo spazio:

| Gioco | Cartuccia da 64 KB, meno di 28 KB occupati | Cartuccia da 64 KB da 28 KB in su e ogni cartuccia da 32 KB, Salvataggio auto **attivo** | le stesse cartucce, Salvataggio auto **disattivato** |
|---|---|---|---|
| Salvataggio fino a 8 KB (la maggior parte dei giochi) | subito | subito | subito |
| Edizioni di Pokémon e Trading Card Game | subito | dopo 0,5 secondi al massimo | uguale |
| 151 giochi in ritardo, in cima a `Save_Times.txt` | subito | di solito dopo circa 5 secondi, **aspetta 30 secondi** | **solo dal menu** |
| Tutti gli altri con un salvataggio da 32 KB | subito | entro un secondo | **solo dal menu** |

- **`Save_Times.txt` elenca ogni gioco della raccolta provata:** con il tempo misurato, come salvato subito oppure senza un salvataggio proprio.
- **Occupato** significa: tutti i salvataggi e gli stati insieme. Con circa quattro stati si arriva ai 28 KB. Oltre, manca lo spazio per scrivere 32 KB direttamente. Cancellando degli stati lo spazio torna.
- **Hai aperto il menu troppo presto?** Se il gioco stava ancora salvando, lascialo finire e apri il menu un'altra volta.
- **Non fidarti del messaggio nel gioco.** Survival Kids e Wario Land 3 dicono che la partita è salvata prima che sia sulla cartuccia.
- **EverDrive GBA Pro con il sensore di inclinazione attivo** conta come cartuccia da 32 KB.
- **Gli stati** sono sulla cartuccia appena il menu ha finito di salvarli.

**Eccezioni**
- **Giochi che usano di continuo la loro memoria:** Arle no Bouken, Bakuten Shoot Beyblade, Data-Navi Pro Yakyuu, Hunter X Hunter - Hunter no Keifu, Power Pro GB (Rev 1), Robot Ponkottsu - Sun Version, Sangokushi 2, Yu-Gi-Oh! Monster Capsule GB e Zhong Zhuan Qi Bing. Qui il salvataggio può arrivare qualche secondo più tardi nonostante il menu. Chiudi il menu, gioca altri dieci secondi e riaprilo prima di spegnere.
- Arle no Bouken: senza il menu può volerci più di un minuto. Bakuten Shoot Beyblade e Sangokushi 2 hanno bisogno di quasi 30 secondi nel caso peggiore.
- Pokémon Rosso, Verde e Blu (Giappone) su cartucce da 32 KB, e Pokémon Verde (USA) su cartucce da 32 e 64 KB: spegni solo quando il messaggio di salvataggio è **scomparso**.
- Pokémon Puzzle Challenge e Pokémon de Panepon: una partita interrotta è sulla cartuccia dopo circa un secondo, anche con il Salvataggio auto disattivato.
- Pokémon Cristallo (Giappone) ha bisogno di una cartuccia da 64 KB tutta per sé e non ha stati.
- Game Boy Wars 3: il salvataggio va perso dopo il primo turno del nemico. Neanche il menu lo evita.
- Chou Gals!: un messaggio salvato nel gioco cancella parti del tuo profilo.

**La tua cartuccia richiede un altro passaggio?**
- EZ-Flash Omega DE: aspetta altri dieci secondi prima di spegnere.
- SuperChis e SuperCard (SuperFW): rispondi **Sì** alla domanda di SuperFW *Non sono state trovate patch per questa ROM, vuoi generarle?* Satoru scrive allora ogni salvataggio direttamente sulla scheda SD (*DirectSave*) mentre continui a giocare. Prima di spegnere, apri un momento il menu di Satoru: appena vedi le tessere, il salvataggio è sulla scheda SD. Oppure aspetta un minuto dopo aver salvato.
  - I giochi di ruolo Pokémon si fermano un momento quando salvano, di solito meno di un secondo. In cambio, il salvataggio è già sulla scheda SD quando il gioco dice di aver salvato.
  - Alcuni giochi girano un po' più lentamente per qualche secondo dopo il salvataggio.
  - Con **No**, il salvataggio arriva sulla scheda SD quando esci da Satoru con *Esci*, o la prossima volta che accendi la console con la stessa scheda.
  - Con *DirectSave*, il menu di SuperFW (L+R+Start) non si apre in Satoru. Usa gli stati di Satoru.
  - Se Satoru dice *Non salvato!*, non spegnere la console: scegli due volte *Esci*, poi il file `.sav` in SuperFW e *Scrivi SRAM sul file .sav*.
- Cartucce repro senza batteria: Satoru chiede se deve salvare quando il menu si apre e si chiude. Rispondi con A.

**Difetti noti**
- *Salvataggio*: in 151 giochi ci vogliono alcuni secondi prima che un salvataggio sia sulla cartuccia, come in v1.26. Che cosa puoi fare e quali eccezioni ci sono lo trovi più sopra, in «Salvataggio: quando è sulla cartuccia la tua partita?», e il tempo di ogni gioco in `Save_Times.txt`.
- *Schermo intero*: alcuni giochi mostrano ancora immagini spezzate nei movimenti veloci, più spesso con la frequenza fissa a 60 che con quella automatica. In NBA Hoopz gli sprite che lampeggiano mancano ancora per brevi momenti. In Lucky Luke l'eroe è a pezzi per un istante dopo un colpo, in Alien vs Predator il Predator quando cambia posizione. Dracula Densetsu II e Puyo Wars mostrano parti dello sfondo (le montagne, le carte blu) solo un fotogramma sì e uno no: con la frequenza automatica mancano, con la frequenza fissa a 60 ci sono.
- *Immagine normale*: Cross Country Racing e It's a World Rally: la strada ha delle strisce (a schermo intero è corretta). V-Rally: di rado l'auto è spezzata per uno o due fotogrammi.
- *Super Game Boy con l'immagine normale*: le aree di colore possono essere spostate fino a sette pixel mentre l'immagine scorre (a schermo intero sono corrette). Si nota di più in Animaniacs (una riga verde in basso nel livello), Captain Tsubasa, Real Bout Special, Nintama Rantarou, Super Chinese Land 1.2.3 Dash, Super Chinese Land 3, Slam Dunk 2 e nel logo di FIFA International Soccer.
- *Altri colori*: Taz-Mania a schermo intero: la figura sotto la linea dell'acqua. Logical: colori che cambiano nel corso dell'immagine.
- *Suono*: Kirby Tilt 'n' Tumble: la voce suona spezzettata.
- *Blocchi*: Space Invasion (Rocket Games, anche nelle due cartucce doppie) si ferma su «GET READY!» prima dello stage 1, come in v1.20 e v1.26.

### Satoru v1.26 XMas Edition (25/12/2026)

L'edizione di Natale: un traduttore che rende più veloci 445 giochi, trucchi integrati, salvataggi più sicuri e molte correzioni a immagine e suono. La prima volta che apri il menu dopo l'accensione ti saluta con un albero, la neve e Jingle Bells. Come versione il menu mostra solo «Xmas».

▶ **Video:** [Satoru v1.26 XMas Edition su YouTube](https://www.youtube.com/watch?v=dOjiHWQjnL0) (13 minuti, in inglese)

> [!CAUTION]
> **Satoru-Multi-Patcher 1.61 è compatibile solo con Satoru v1.26 XMas o successivo.** Non usarlo con versioni precedenti: per v1.20 e precedenti conserva Multi-Patcher 1.51. Il traduttore accetta solo i file dell'emulatore di questa versione.
>
> **Fai una copia del salvataggio del GBA (`.sav`) prima del primo avvio** e conserva la versione precedente.
>
> **EverDrive GBA Pro:** attiva Tilt per Satoru nell'EverDrive solo con `satoru_v1.26XMas_everdrive_pro_tilt_experimental.gba`. Con ogni altro build danneggerebbe i salvataggi.
>
> **Aggiornamento da v1.1 o precedente:** leggi anche le note di v1.11 più sotto (nuova chiave dei salvataggi).

**Novità**
- **Traduttore (Translator)**: Satoru-Multi-Patcher può trasformare in istruzioni per GBA le parti di un gioco eseguite più spesso, a partire dalla tua ROM. Sono supportati **445 giochi** (442 sulla SuperChis); 404 di questi guadagnano almeno 1 punto percentuale. Velocità media: schermo intero 91 → 97 %, immagine normale 94 → 99 %. Esempi a schermo intero: Soccer Manager 73 → 99 %, Tony Hawk's Pro Skater 2 79 → 99 %, Return of the Ninja (Europa) 73 → 95 %, Aladdin (Europa) 82 → 97 %, Halloween Racer 75 → 93 %. Tutti i giochi sono in `Translator_Games.txt`.
  - Scegli un solo gioco. Se esiste una traduzione, la casella è già spuntata quando il gioco diventa più veloce. Funziona solo con la versione esatta del gioco che è stata provata e con i build standard, EverDrive, EZ-Flash Omega, EZ-Flash Omega DE e SuperChis. Le raccolte girano senza traduzione.
  - I giochi tradotti non hanno trucchi. Salvataggi e stati funzionano con e senza traduzione. Se un gioco tradotto dà problemi, togli la spunta e crea di nuovo il file.
- **Trucchi**: codici GameShark e Game Genie integrati per 1.430 versioni di giochi, su una tessera propria nella seconda pagina del menu. Fino a 16 codici insieme; la scelta resta memorizzata per ogni gioco.
- **Natale**: il saluto, e il design natalizio fin dall'inizio. Puoi scegliere un altro design quando vuoi.
- Interruttore **Salvataggio auto** in *Opzioni*. I giochi Pokémon vengono salvati subito anche quando è spento.
- **Giochi senza licenza**: il Multi-Patcher accetta 42 ROM che prima rifiutava, per esempio le cartucce di Sachen e Rocket Games.

**Salvataggio**
- «Salvato» vuol dire salvato: se un salvataggio non sta più sulla cartuccia, Satoru chiede spazio e dice chiaramente quando il gioco non è salvato.
- Se manca la corrente durante il salvataggio, resta intero il vecchio o il nuovo. Provato in più di 250.000 punti senza perderne nessuno, con un build di sviluppo con lo stesso codice di salvataggio.
- Circa 50 giochi che su una cartuccia da 32 KB venivano salvati solo aprendo il menu ora si salvano da soli.
- Corretta una causa del blocco al caricamento di uno stato a schermo intero (un'altra, più rara, è in «Difetti noti»). Gli stati contengono il volume e, nei giochi Super Game Boy, i colori e il bordo.

**Immagine, velocità e suono**
- **Gli sprite mancanti sono tornati**: Barça Total 2000, O'Leary Manager 2000 e Total Soccer 2000 mostrano di nuovo tutti i giocatori, Quarth la sua nave. Sono di nuovo visibili anche parti che mancavano in Asterix & Obelix, WWF Attitude, The Wild Thornberrys - Rambler, Lunar Lander (Giappone), Alleyway, Pac-Man, Ms. Pac-Man, Spot e altri giochi.
- Pokémon Oro e Argento (Corea) mostrano il testo coreano. Le immagini del titolo di Puzzle Bobble Millennium, WWF Attitude e Aladdin (Game Boy Color) sono corrette.
- Yars' Revenge non aspetta più un minuto sul logo, Cardcaptor Sakura (Giappone) non si ferma più sul titolo e Yakouchuu (Giappone) non si ferma più sul logo Athena.
- Colori, sfondo e sprite di un fotogramma compaiono insieme: in un confronto di 470 giochi con l'immagine normale il numero di immagini sbagliate si è dimezzato, e solo 118 giochi invece di 330 ne mostrano ancora. Le dissolvenze non saltano quasi più passaggi.
- I giochi Super Game Boy che oscurano l'immagine per un momento mostrano il bianco a schermo intero molto più di rado: 33 giochi invece di 78.
- I giochi di corse guadagnano più velocità di tutti senza traduzione, per esempio Chiki Chiki Machine Mou Race a schermo intero (64 → 73 %).
- Pocket GT e Pocket Racing suonano la loro musica, 3D Pocket Pool la suona pulita, e i giochi che non impostano mai il volume non sono più muti o troppo bassi.
- L'ora e le tessere non sfarfallano più mentre ti muovi nel menu.

**Difetti noti** (anche quelli trovati dopo la fine di questa versione; «nuovo» vuol dire non presente in v1.20)
- *Stati*: in rari casi un gioco Game Boy si blocca dopo il caricamento di uno stato, per esempio Bubsy II, Legend of Prince Valiant (Europa), WWF Superstars 2, The Jungle Book (USA), Spirou (USA), Game & Watch Gallery 2 (Giappone), Mogu Mogu Gombo (Giappone) e Nokia 3310 (5 giochi su 270 in un test, come in v1.20). Lo stato in sé non è danneggiato; la correzione è prevista per la prossima versione. Fino ad allora salva anche dentro il gioco, dove è possibile.
- *Salvataggio*:
  - Con cartucce da 32 KB e Pokémon Rosso, Verde e Blu (Giappone), Pokémon Verde (USA) e Polished Crystal: spegni solo quando il messaggio di salvataggio è scomparso.
  - Chou Gals!, Game Boy Wars 3 e Mobile Golf: i salvataggi fatti dentro questi giochi non vengono conservati, e nemmeno i salvataggi di stato aiutano. Aprire il menu di Satoru addirittura li annulla. Corretto nella v2.0, tranne per Game Boy Wars 3. GB Harobots e Bouken! Dondoko-tou (Giappone): aprilo una volta dopo il primo avvio, perché il salvataggio automatico non si accorge che preparano la loro memoria.
  - Con *Salvataggio auto* spento, i giochi diversi da Pokémon vengono salvati solo aprendo il menu di Satoru.
  - Pokémon Cristallo (Giappone) da solo su una cartuccia vuota da 64 KB non ha stati, e Satoru non lo dice.
  - Prima di tornare a v1.20 con una cartuccia quasi piena, libera spazio. Aggiornando da v1.1 o precedente, due giochi gemelli come Pokémon Oro e Argento possono avere i salvataggi scambiati: controllali entrambi prima di iniziare una nuova partita.
- *Bordo di Satoru*: se è attivo, alcuni giochi Game Boy Color mostrano colori sbagliati con l'immagine normale, e in pochi casi un menu o un indicatore non si legge, per esempio in Tom and Jerry, Razor Freestyle Scooter e Dejiko no Mahjong Party (come in v1.20). Spegni il bordo, che è l'impostazione predefinita, o usa lo schermo intero.
- *Immagine normale*:
  - Singoli colori sbagliati nei giochi con un bordo proprio: Tetris DX, Madden NFL 2000, Chase H.Q. - Secret Police, Dear Daniel no Sweet Adventure, Hello Kitty no Sweet Adventure, J.League Big Wave Soccer.
  - Sprite davanti a una finestra invece che dietro: Tetris DX, Pac-Man, Ms. Pac-Man, Sky Ace, Street Rider, World Ice Hockey (Giappone), Croc (ModRetro), Warau Inu no Bouken. In George Foreman's KO Boxing il tuo pugile sta dietro l'avversario.
  - Gold and Glory - The Road to El Dorado (Europa): la figura è a pezzi per un solo fotogramma quando atterra. Marie no Atelier GB: il bordo superiore del riquadro di testo salta.
  - The Wild Thornberrys - Rambler: un minuscolo cuore sopra la barra di stato (nuovo).
- *Immagine normale e schermo intero*:
  - Road Rash: lo specchietto ha colori sbagliati nella versione Game Boy Color; nella versione Game Boy manca la «m» dopo la distanza. ECW Hardcore Revolution: il volto a sinistra ha macchie scure.
  - European Super League: mancano singoli sprite. Mia Hamm Soccer Shootout: strisce colorate sul bordo dell'immagine del titolo.
  - Super Black Bass Pocket e Nettou Garou 2 (Giappone) su Super Game Boy: all'avvio lo schermo è color crema invece che bianco per circa un secondo (nuovo).
  - Pokémon Giallo (Europa, Germania): premere Start mentre Pikachu fa surf nell'introduzione può richiedere fino a 15 secondi.
  - Boxxle, Double Dragon 3 e Ferrari - Grand Prix Challenge (Giappone) girano con un ritmo leggermente diverso da quello di un Game Boy.
- *Schermo intero*:
  - Il Re Leone (Germania, Francia): trattini colorati sopra la barra di stato, meno spesso che in v1.20. Godzilla - The Series - Monster Wars: una linea gialla attraverso una gamba, più spesso che in v1.20.
  - Con la frequenza fissa a 60 alcuni giochi sono fino al 12 % più lenti che in v1.20 (nuovo), per esempio The Wild Thornberrys - Rambler, Ren & Stimpy, Chicken Run, Pocket Bomberman, Jeff Gordon XS Racing, Army Men 2, Rocky and Bullwinkle (Game Boy) e Return of the Ninja. La frequenza automatica, quella predefinita, non è interessata.
  - Quando un gioco cambia insieme tile e colori, per un istante si può vedere un'immagine spezzata; più di rado con la frequenza automatica. Catz (Europa): al cambio di pagina, raramente un fotogramma con i colori vecchi.
  - Pac-Panic (Giappone): un breve pezzo di una riga in alto nel campo può sfarfallare (nuovo). Moorhuhn 3: la riga più bassa è in parte nera. NASCAR Challenge: singole righe della barra di stato possono essere spostate.
  - Madden '95: un'immagine disegnata a metà per circa 0,3 secondi al cambio di menu (nuovo). Super Chinese Land 1.2.3 Dash (Giappone): la vecchia immagine di selezione resta fino a un secondo al posto del nero (nuovo).
  - Lo schermo intero disegna al massimo 10 sprite per riga, come un vero Game Boy: nei giochi sportivi i giocatori uno accanto all'altro possono sfarfallare o perdere parti. L'immagine normale li mostra tutti.
- *Suono*: i suoni registrati possono essere quasi muti, a seconda dell'istante in cui il gioco parte, in Gauntlet II (nuovo), Ren & Stimpy: Veediots!, Medarot da 3 a 5, Yakouchuu, Cardcaptor Sakura (Giappone) e Gensan Quiz. Riavviare il gioco aiuta. Kirby Tilt 'n' Tumble: la voce suona spezzettata.
- *Giochi tradotti*: al cambio di scena può comparire un'immagine sbagliata per un solo fotogramma. Nel complesso è un po' più raro che senza traduzione, ma in alcuni giochi è più frequente (nuovo).

### Satoru v1.20 (21/12/2026)

Una pagina Modo GB con cui i giochi girano come un semplice Game Boy (spesso nettamente più veloci), nuove combinazioni di tasti, menu nei colori del design scelto, orologi di gioco che prendono l'ora del GBA e correzioni d'immagine trovate confrontando l'intera collezione con mGBA.

> [!CAUTION]
> **I tasti sono cambiati.** Il menu si apre con **L+R** (L+Select si può scegliere nel menu *Tasti*), la modalità schermo cambia con **R+Destra / R+Sinistra** (prima L+Sinistra), e salvataggio rapido / caricamento rapido (R+Select / R+Start) sono **disattivati** finché non li attivi nel menu *Salva* / *Carica*. Il tasto di velocità L+Start non c'è più: usa *VSync* nel menu *Opzioni*.
>
> **Aggiornamento dalla v1.1 o precedente:** fai prima una copia del salvataggio GBA (.sav) e leggi le note della v1.11 più sotto (nuova chiave di salvataggio, Satoru-Multi-Patcher 1.4 o successivo per i salvataggi).

**Novità**
- **Modo GB** (una casella a sé nella seconda pagina del menu): *Modo: Gameboy Classic / Gameboy Color / Super Game Boy* e *Identifica come GBA: Si / No*; una riga sotto mostra che cosa riceve un gioco ("GBC > SGB > GB"). Come *Gameboy Classic* ogni gioco gira come un semplice Game Boy: i giochi che girano anche sul Game Boy originale usano il loro codice monocromatico e sono spesso nettamente più veloci. In una misura su 655 di questi giochi ne sono partiti 584, metà dei quali almeno il 3,7 % più veloci nell'immagine normale e il 2,4 % a schermo intero, un quarto almeno il 15 % e il 12 %. I giochi solo Color mostrano il loro avviso o niente; il modo vale dal prossimo avvio del gioco.
- **Tasti**: il menu con L+R o L+Select; la modalità schermo successiva e precedente con R+Destra e R+Sinistra; salvataggio rapido e caricamento rapido come interruttori nei menu *Salva* e *Carica*. Nei giochi a inclinazione (Kirby Tilt 'n' Tumble, Command Master) e con il fuoco automatico "con R" non ci sono tasti per la modalità schermo.
- **Menu**: ogni pagina mostra le sue righe come l'elenco dei giochi, nei colori del design scelto, con il logo S in alto a destra. Il bordo Satoru sta sotto *Schermo* e prende i colori del design. Lo scambio di A e B sta solo sotto *Tasti*.
- **Menu dell'orologio**: prendere l'orologio del GBA dà a Pokémon Oro, Argento e Cristallo (e ai loro hack) e a Mary-Kate & Ashley Pocket Planner l'ora del GBA; i giochi con MBC3 e HuC-3 mantengono il contatore dei giorni. È bloccato per Harvest Moon GB, Tamagotchi 3 ed E.T. - Digital Companion, che non lo reggono.
- **Pokémon Cristallo (Giappone)**, l'unica cartuccia MBC30: l'orologio resta nel salvataggio, e con 32 KB di memoria di salvataggio o in una raccolta gira con il suo salvataggio, i box e il personaggio. Satoru-Multi-Patcher 1.51 ne trasferisce i salvataggi.
- **Giochi che ora partono**: Xin Feng Shen Bang (senza licenza; "TEST SRAM ERROR"), Stone Age (senza licenza) con la ROM così com'è, e Pocket Music e Chee-Chai Alien, che si rifiutano di girare su un GBA e non vengono più informati di farlo. Thunder Blast Man (senza licenza) avvia Thunder Blast Man come Game Boy (prima Rocman X, il gioco a colori della stessa cartuccia); questo segue mGBA, la cartuccia non era disponibile.
- I crediti hanno una terza pagina.
- **Build sperimentale per l'EverDrive GBA Pro** (`satoru_v1.20_everdrive_pro_tilt_experimental.gba`): la build per EverDrive, e il sensore di inclinazione della cartuccia inclina Kirby Tilt 'n' Tumble e Command Master quando è attivato per la ROM nel menu dell'EverDrive (Configure); la memoria di salvataggio del GBA è allora di 32 KB. Non provata su hardware.

**Corretto**
- **Sprite che cambiano colori durante l'immagine** (GBC): Halloween Racer, Le Mans 24 Hours, Test Drive Le Mans, Suzuki Alstare Extreme Racing, Wacky Races e Chiki Chiki Machine Mou Race li mostrano correttamente, nell'immagine normale e a schermo intero.
- **Dimensione degli sprite cambiata durante l'immagine**: Star Ocean - Blue Sphere mostrava nella schermata del titolo solo la metà superiore di ogni sprite del pianeta. Ogni sprite riceve ora la dimensione della riga in cui comincia; sono corretti anche Pocket Family, Heroes of Might and Magic I e II e X-Men - Mutant Academy, e la bocca delle immagini di prova dmg-acid2 e cgb-acid2. Dei 443 giochi della collezione che cambiano la dimensione, nessuno peggiora e 10 migliorano.
- The Smurfs 2: gli sprite non si strappano più. Rainbow Islands: la schermata del titolo è corretta. Sei Hai Densetsu: compare la riga di testo della schermata del titolo. Tales of Phantasia - Narikiri Dungeon (Giappone) non si ferma più sull'immagine d'introduzione.
- Pokémon Prism: niente più fotogramma deformato quando si parla con un personaggio.
- Schermo intero: NBA Jam 2001 mostra i giocatori in ogni fotogramma; Frommer's Travel Guide non ha più una linea tratteggiata né una riga di testo spostata.
- Come *Gameboy Classic*: Gex - Enter the Gecko e Sylvania Family - Otogi no Kuni no Pendant girano (restavano bianco e nero); Babe and Friends e altri dodici giochi non hanno più uno sfondo azzurro al posto del bianco.
- Stati salvati: due errori durante il salvataggio o il caricamento di uno stato grande (caricamento rapido di Test Drive Le Mans).
- Robopon e Pocket Family GB2 (HuC-3) vengono salvati anche con 32 KB di memoria di salvataggio GBA.
- Qix Adventure (Giappone) gira a piena velocità nei livelli (prima circa il 78 %).
- Su un DS *EWRAM: Veloce* non si può più attivare (lì si blocca).
- La build per EverDrive GBA di una versione di sviluppo restava nera sulla cartuccia; la v1.20 parte (provato su hardware).

**Note**
- Velocità: i colori degli sprite per riga costano a Wacky Races e ai giochi Le Mans circa dal 4 al 6,5 % di tempo GBA; le dimensioni degli sprite costano circa l'1,5 % nella schermata del titolo di Star Ocean e quasi niente altrove. Le altre modifiche restano entro la precisione di misura nei 26 giochi misurati a ogni modifica. Schermo intero: un fotogramma in ritardo sul tempo reale e che comincia molto in basso ora aspetta il successivo, il che elimina fotogrammi strappati (Pokémon Prism, meno in F-1 World Grand Prix e Rockman X2) e costa velocità in alcuni giochi in ritardo sul tempo reale (Toki Tori circa 4 punti, Moorhuhn 2 circa 2, Logical circa 1).
- Come *Gameboy Classic* alcuni giochi per entrambi i sistemi non superano l'avvio (49 su 655 nella misura), tra cui Klax, Logical, NHL Blades of Steel, Hugo 2.5, Top Gear Pocket, Top Gear Rally, V-Rally e Spy vs. Spy: usa *Gameboy Color* per loro. Pitfall GB (Giappone) resta bianco come su un vero Game Boy.
- Satoru-Multi-Patcher 1.51: salvataggi di Pokémon Cristallo (Giappone); il nome di un gioco non può più contenere un segno di uguale.

### Satoru v1.13 (17/12/2026)

Una versione di correzioni: il protagonista di Lucky Luke e di Bugs Bunny & Lola Bunny non si spezza più per un'immagine mentre corre e salta.

> [!CAUTION]
> **Aggiornamento da v1.1 o precedente:** fai prima una copia del salvataggio del GBA (.sav) e leggi le note di v1.11 qui sotto (nuova chiave dei salvataggi, Satoru-Multi-Patcher 1.4 o successivo per i salvataggi).

**Corretto**
- Lucky Luke (GB e GBC): correndo e saltando, il protagonista appariva ogni tanto spezzato per una sola immagine, con parti di due pose. Visto su un GBA SP con v1.12. Il gioco scrive i nuovi tile del protagonista tardi nell'immagine e copia le posizioni degli sprite poco dopo, a una riga che cambia con la scena. Satoru tratteneva già i tile per una di queste righe; ora lo fa per tutte. In una prova di corsa e salto di 2400 immagini, il gioco per GB è passato da 18 immagini spezzate a 0 e quello per GBC da 3 a 0. Confermato sull'hardware.
- Bugs Bunny & Lola Bunny: Operation Carrot Patch / Carrot Crazy (GBC): lo stesso difetto, parte superiore e inferiore del corpo da pose diverse, è sparito. Il gioco usa lo stesso motore e riceve lo stesso trattamento.
- I Puffi: Smurfs' Nightmare (GB e GBC) usa anch'esso quel motore e riceve lo stesso trattamento per precauzione; prima non vi era stato visto alcun difetto.

**Note**
- Questi tre giochi richiedono circa lo 0,4 % di tempo GBA in più nell'immagine normale; lo schermo intero è invariato. ROM di test, immagine della collezione di giochi e velocità di tutti gli altri giochi invariate rispetto a v1.12.
- README: l'impostazione dei colori GBC LCD cambia solo gli sprite nei giochi che cambiano i colori dello sfondo all'interno dell'immagine (Lucky Luke su GBC, immagini hi-colour). È voluto: convertire i colori di ogni riga costerebbe troppo tempo GBA.

### Satoru v1.12 (15/12/2026)

Una versione di correzioni: Super Mario Land riparte su qualsiasi flashcart e la sua barra di stato è pulita a schermo intero.

> [!CAUTION]
> **Aggiornamento da v1.1 o precedente:** fai prima una copia del salvataggio del GBA (.sav) e leggi le note di v1.11 qui sotto (nuova chiave dei salvataggi, Satoru-Multi-Patcher 1.4 o successivo per i salvataggi).

**Corretto**
- Le ROM con un solo gioco (senza elenco dei giochi) potevano bloccarsi con lo schermo nero all'avvio con v1.11. Segnalato su un SuperChis Prime (SuperFW) con Super Mario Land e Super Pika Land; v1.1 non era coinvolta. Prima ancora di caricare il gioco, v1.11 cercava il suo salvataggio e il suo orologio come se il cursore avesse lasciato una voce dell'elenco dei giochi. Ora questo avviene solo nell'elenco dei giochi. Chi l'ha segnalato ha confermato la correzione sull'hardware.
- Schermo intero: in Super Mario Land e nei suoi hack la prima riga di testo della barra di stato («MARIO … WORLD TIME») usciva deformata in 2 immagini su 8 durante lo scorrimento, almeno da v1.02. Il gioco riporta a zero lo scorrimento orizzontale della barra solo all'inizio della riga 1; lo schermo intero ora disegna quella riga con questo valore, come già faceva l'immagine normale. In un breve test Wario Land II ha richiesto l'1,5 % di tempo GBA in più a schermo intero.

**Note**
- ROM di test, immagine normale della raccolta di giochi e velocità nell'immagine normale invariate rispetto a v1.11.

### Satoru v1.11 (15/12/2026)

Salvataggi separati per i giochi con gli stessi primi 16 KB, orologi di gioco che restano e un menu di cancellazione che funziona. Alcune correzioni contano solo quando più giochi condividono un file di salvataggio (compilation multi-ROM e Pogoshell); sono indicate con *(multi-ROM)*.

> [!CAUTION]
> **Fai una copia del salvataggio del GBA (.sav) prima del primo avvio di v1.11.** Il salvataggio di ogni gioco è ora memorizzato con una nuova chiave; un salvataggio esistente viene ripreso al primo avvio del suo gioco. Se due giochi con gli stessi primi 16 KB condividevano un salvataggio in v1.1, va al gioco il cui titolo vi è registrato e l'altro parte senza salvataggio. Dopo, v1.1 o precedente non trova più questi salvataggi, quindi non tornare indietro. Usa Satoru-Multi-Patcher 1.4 o successivo per i salvataggi.

**Corretto**
- *(multi-ROM)* I giochi con gli stessi primi 16 KB hanno ora salvataggi separati, per esempio Pokémon Oro/Argento, Rosso/Blu e Medarot Kabuto/Kuwagata. Prima, una compilation con Pokémon Oro e Argento usava un solo salvataggio per entrambi, e Argento caricava il salvataggio di Oro. I salvataggi di v1.1 vanno da soli al gioco giusto.
- Gli orologi di gioco (RTC) si conservano meglio:
  - *(multi-ROM)* il salvataggio di ogni gioco porta il proprio orologio, così una compilation con più giochi con orologio (Pokémon Oro, Argento, Cristallo, Prism …) conserva tutti gli orologi;
  - Prism, Crystal Clear e Polished Crystal partono come con una batteria nuova;
  - *(multi-ROM)* Pokémon Oro/Argento non perdono più l'orologio durante l'avvio automatico con cornice SGB;
  - *(multi-ROM)* un gioco non prende né sovrascrive più l'orologio o la tavolozza scelta a mano di un altro gioco, p. es. Pokémon Argento non prende più l'orologio di Oro.
- Il menu di cancellazione che compare quando la memoria di salvataggio è piena ora cancella davvero la voce scelta. Mostra il numero giusto di byte da liberare e non cancella mai il salvataggio del gioco in corso.
- *(multi-ROM)* Spostare il cursore nella lista dei giochi non cambia più nessun salvataggio né orologio, con 32 KB e 64 KB di memoria di salvataggio. Prima, anche solo passare su Pokémon Prism o Cristallo poteva cambiarne il salvataggio o azzerarne l'orologio.
- Satoru-Multi-Patcher 1.4 legge e scrive i salvataggi con la nuova chiave (1.3 non trova i salvataggi di v1.11); i salvataggi delle versioni precedenti di Satoru vengono ancora trovati.

**Novità**
- I menu di salvataggio segnano con "*" le voci del gioco in corso. *(multi-ROM)* Mostrano anche i nomi della lista dei giochi, per distinguere p. es. Pokémon Crystal US e Kristall DE.
- Il menu di cancellazione indica se una voce è un salvataggio o uno stato salvato, sempre in inglese ("Save"/"State").

### Satoru v1.1 (14/12/2026)

Più veloce in molti giochi che aspettano in cicli, nomi per i giochi di una raccolta, un canale di rumore più pulito e correzioni trovate testando di nuovo l'intera collezione di 3.313 giochi.

**Più veloce**
- I **cicli di ritardo** che contano solo un registro all'indietro fanno ora in una volta i passaggi di un'intera riga, nel banco 0 e negli altri banchi della ROM. I cicli brevi, dove costerebbe più di quanto fa risparmiare, restano come sono.
- **Più attese riconosciute**: attesa di una riga con `ld a,(c) / cp r`, attese che contano i loro passaggi in RAM, cicli senza fine che si limitano a rimescolare o incrementare un byte di RAM mentre gli interrupt fanno il lavoro, altri cicli che interrogano un DMA HBlank, cicli fino a 32 byte, e rotazioni e scorrimenti di A in un'attesa.
- Le **sequenze di scritture della palette di sfondo** (i colori di una riga scritti in un colpo, come nelle immagini hi-colour) sono fatte in una volta, nell'immagine normale e a schermo intero.
- Esempi (velocità, 100 % = tempo reale): Toki Tori in gioco 58,7 → 100 %, Mary-Kate & Ashley – Crush Course intro 47,5 → 79,4 % e in gioco 60,2 → 79,7 % (schermo intero 39 → 80 %), Pro Pool intro 70,2 → 94,0 %, Puzzle Bobble Millennium intro 72,9 → 89,0 % e in gioco 45,4 → 56,6 %.
- Su tutta la collezione, rispetto a v1.0: in media l'1,6 % di tempo GBA in meno, nell'immagine normale e a schermo intero; giochi più lenti del tempo reale 52 → 39 (immagine normale) e 77 → 63 (schermo intero).

**Novità**
- **Nomi nella lista dei giochi**: con Satoru-Multi-Patcher 1.3 ogni gioco di una raccolta può avere un nome fino a 23 caratteri, che il menu di selezione di Satoru mostra al posto del titolo dell'intestazione (al massimo 16 maiuscole, spesso un codice). Ogni riga del menu inizia anche con un piccolo gettone colorato.
- Le **multicartucce Sachen** (4B-002, 4B-004, 8B-002, le cartucce 31 in 1) avviano il menu proprio della cartuccia invece della selezione di Satoru.
- **Cartucce senza licenza**: Rocman X Gold + 4 in 1, 31 in 1 (Rocman X) e Final Robot partono. Il Multi-Patcher converte Zelda Shi Kong Zhi Zhang (GGB-81) e divide Shu Ma Bao Long Zhuan Ji 10 in 1 nei suoi giochi.
- **Suono**: il GBA campiona i canali del Game Boy a 262 kHz invece che a 32 kHz, così il rumore veloce non si ripiega più in uno sfrigolio aspro (suono delle monete di Kaeru no Tame ni Kane wa Naru).

**Corretto**
- Schermo intero:
  - NBA Jam 2001 (giocatori e palla, quando si disegna ogni immagine) e Godzilla – The Series / Monster Wars (le gambe di Godzilla): mancavano gli sprite che il gioco scrive durante le righe. Monster Wars richiede per questo circa il 4,6 % di tempo GBA in più a schermo intero.
  - Alone in the Dark – The New Nightmare: dopo un cambio di scena alcune immagini arrivavano con i colori di una sola riga.
  - Le sequenze di palette fatte in una volta e le palette della riga 0 restavano in uno stato errato in ogni immagine disegnata.
- Moorhuhn 2: cielo nero e buchi neri nell'erba durante la transizione dopo un round (finestra che inizia a metà riga, GBC, bit 0 di LCDC a zero).
- Interrupt STAT: nessun interrupt nell'HBlank di una riga in cui LY=LYC tiene già alto il segnale. Mary-Kate & Ashley – Crush Course mostrava righe attraverso i testi e tonalità sbagliate in ogni immagine.
- Lucky Luke (immagine normale): l'eroe era strappato per un'immagine a molti cambi di posa.
- Super Game Boy:
  - Giochi per più giocatori: il controller successivo viene preso a ogni salita di P15, come sul SGB. Gamera – Daikai Jukuchuu Kessen contava i tasti due volte e finiva nel menu di pausa; command_mlt_req_1_incrementing di SameSuite ora passa.
  - Aree di colore, palette e bordi inviati con l'immagine scorsa vengono letti dalla cella in SCX/SCY (Dragon Ball Z – Gokuu Gekitouden: i volti nel riquadro di testo erano nella palette di base).
- Lista dei giochi: # & e " in un nome erano disegnati come blocchi.

**Satoru-Multi-Patcher 1.3**
- Cinque lingue (English, Deutsch, Español, Français, Italiano), scelte con gettoni accanto ai temi; senza scelta si usa la lingua del sistema.
- La finestra è disposta per ogni lingua: ogni testo riceve le righe che gli servono, la finestra è larga 800 pixel invece di 640 e la lista dei giochi mostra fino a 9 righe invece di 3.
- Un nome per ogni gioco di una raccolta (vedi sopra); da riga di comando `--name "Nome"` dopo un gioco. `-h`/`--help` mostra l'uso.

**Problemi noti**
- Visti nel test della collezione e aperti, tutti come in v1.0: Uchuu Senkan Yamato (tile rimescolati nella scena della cabina), Xin Feng Shen Bang (si ferma su «TEST SRAM ERROR»), Mary-Kate & Ashley Pocket Planner (una riga di disturbo in una foto hi-colour a schermo intero), Le Mans 24 Hours / Test Drive Le Mans (colori degli sprite e dell'HUD).

**Note**
- ROM di test: 213 su 916 superate (v1.02: 212).
- Ogni modifica è stata confrontata con la versione precedente sulle ROM di test e su una collezione di giochi, nell'immagine normale e a schermo intero, con il core Game Boy di mGBA come riferimento.

### Satoru v1.02 (10/12/2026)

Una versione di manutenzione: due correzioni da test su hardware, due tipi in più di cartucce senza licenza e codice vecchio rimosso.

**Corretto**
- Salvataggio rapido (tenere R, premere Select) e caricamento rapido (tenere R, premere Start) a schermo intero: l'immagine restava rovinata finché non si apriva il menu (segnalato su GBA e Nintendo DSi con EverDrive GBA Pro, Pokémon Crystal Clear). Ora entrambi escono prima dallo schermo intero e lo riavviano dopo, come il menu.
- Bordo Satoru disattivato nel menu mentre era visibile (per esempio dopo un riavvio con il bordo attivo): il testo del menu era tagliato dove si trova l'immagine del gioco (riscontrato su GBA con The Legend of Zelda: Link's Awakening). Ora disattivarlo rende il bordo nero; dal riavvio successivo sparisce del tutto.

**Nuovo**
- Mapper Li Cheng: Tezhong Budui 2 – Jidi (Unl) funziona (un MBC5 che ignora le scritture in $2101–$2FFF). Il Multi-Patcher tiene intera una tale ROM invece di tagliarla ai 64 KB indicati dalla sua intestazione.
- Multi-Patcher: valori Sintax per Kou Dai Yao Guai – Bai Jin Ban, Spider-Man 3 (Movie Version, E) e Jing Ling Wang III. Zhen San Guo Wu Shuang 2 e Shu Ma Bao Long – Shui Jing Ban II erano già nella tabella: patchati, tutti e cinque mostrano le stesse immagini di mGBA.

**Rimosso**
- Il codice multiboot (riquadri Link e MBoot del menu): era disattivato in tutte le versioni fin dall'inizio e non si poteva più compilare.

**Note**
- ROM di test: 212/916, invariato.
- Ogni modifica confrontata con la versione precedente su tutti i giochi della collezione: velocità e immagini invariate tranne Tezhong Budui 2, che ora funziona.

### Satoru v1.01 (09/12/2026)

Una versione di manutenzione con correzioni trovate testando la collezione di giochi e le ROM di test.

**Corretto**
- Schermo intero:
  - NBA Jam 2001 non mostrava i giocatori (sprite che il gioco scrive mentre l'immagine viene disegnata); in gioco ora va anche un po' più veloce (62,7/63,1 → 64,3/65,1 % della velocità piena);
  - la finestra dei giochi Game Boy prendeva i colori degli sprite invece di quelli dello sfondo: il campo e il pubblico di Top Rank Tennis uscivano blu e bianchi, il pannello POW/CATCH di Magnetic Soccer blu;
  - The Legend of Zelda: Link's Awakening: Link si spezzava in due per due fotogrammi quando si girava camminando (alzare lo scudo, estrarre la spada); il gioco carica i suoi sprite alla fine del VBlank, dopo i nuovi tile di Link.
- Timer: DIV e TIMA andavano lo 0,65 % troppo veloci (SameSuite div_write_trigger ora passa; rtc3test misura un secondo come 992,5 ms invece di 985,3 ms).
- DMA in HBlank: un trasferimento fermato ora si legge come fermato in FF55.
- Super Game Boy: l'oscuramento dello schermo che mostra il colore 0 mostrava il nero (Harvest Moon GB lampeggiava in nero tra le schermate).
- Pac-In-Time (E) non si blocca più alla prima pressione di Start.
- Caricare uno stato ora svuota tutta la lista dei trasferimenti VRAM in sospeso (le ultime voci conservavano quelle del gioco in corso).

**Note**
- ROM di test: 212/916 (v1.0: 211/916).
- Le correzioni di timer, DMA in HBlank e schermo intero, confrontate ciascuna con la build precedente su tutti i 3.270 giochi della collezione: velocità invariata entro il rumore di misura; le immagini differiscono solo nel momento (la correzione del timer sposta transizioni e valori casuali), nessun difetto di visualizzazione.
- Strumenti (tools/gbtest): `gbtrace` nell'harness scrive una traccia delle istruzioni GB di Satoru con fotogramma e riga; `poke` in gbref scrive un byte della memoria GB.

### Satoru v1.0 (08/12/2026)

La prima versione stabile: lo schermo intero ridisegna solo ciò che è cambiato, il core della CPU è più veloce e sono corretti errori trovati testando l'intera collezione di giochi.

**Più veloce**
- **Schermo intero** ridisegna solo le righe cambiate: se un gioco scrive tile o mappe mentre l'immagine viene disegnata, solo le righe che li mostrano; gli sprite solo sulle righe degli sprite che si sono mossi; una barra di stato sotto la finestra non più per lo scorrimento dietro di essa; una mappa reinviata via DMA solo se una cella è cambiata. Esempi (tempo GBA per fotogramma Game Boy): Harvest Moon 2 −29 %, Cardcaptor Sakura – Tomoeda Shougakkou Daiundoukai −9 %, Kirby Tilt 'n' Tumble −18 % (96,9 → 100 % della velocità piena), Pokémon Polished Crystal con disegno riga per riga −40 %. Su 2.945 giochi a schermo intero: −4,4 % in media.
- **Core della CPU**: `LD A,(nnnn)` e `LD (nnnn),A` accedono direttamente alla WRAM, `JR` non controlla più a ogni salto se esce dallo spazio di 64 KB, un `JR cc` non preso, `RET`/`RETI` e `DEC` richiedono meno istruzioni, lo STAT HBlank e il controllo dell'interrupt di riga lavorano meno per riga.

**Corretto**
- Schermo intero:
  - la riga 0 mostrava un'immagine più vecchia (Robopon, Bear in the Big Blue House, Hamster Paradise 4, SD Gundam Gaiden, Xenon 2, Donkey Kong Country e altri);
  - righe non aggiornate in Akumajou Special, Razor Freestyle Scooter, Prince of Persia (E) e nella barra di stato di Pokémon Pinball;
  - sprite mancanti in Hugo – Black Diamond Fever;
  - un pixel vagante alla riga 54 dopo un salvataggio (Pokémon Polished Crystal, Fuurai no Shiren GB2);
  - Frogger 2 con colori sbagliati o bianco;
  - Beetlejuice restava nei colori pallidi di una dissolvenza.
- Donkey Kong 2001: il nome del luogo sulla mappa del mondo veniva disegnato due volte sovrapposto (dimensione degli sprite cambiata durante l'immagine).
- Shengui Diguo Zhi Emo Cheng (Unl) restava bianco dopo l'intro.
- `IF` conserva solo i suoi cinque bit di interrupt (halt_bug di blargg).
- Il codice GB che supera $FFFF prosegue a $0000.
- I segni grigi in alto a sinistra su SuperChis Prime ed EZ-Flash Omega DE con il plugin DSSMM (Pokémon Trading Card Game), segnalati da Merkin.

**Problemi noti**
- In alcuni giochi lo schermo intero costa più tempo GBA per fotogramma che in v0.99-rc1, pur restando a piena velocità: Galaga & Galaxian, Choplifter III, Tiger Woods PGA Tour 2000. Antz Racing perde circa l'1 % di velocità.
- Raccolte Sachen 4 in 1 / 8 in 1 a schermo intero: le cifre dell'orologio nella barra di stato possono apparire con 1–2 fotogrammi di ritardo.
- EverDrive GBA Pro: ancora nessun sensore di inclinazione per Satoru (vedi il README).

**Note**
- Schermo intero confrontato con la versione precedente a queste modifiche su 2.945 + 323 giochi della collezione, nel funzionamento normale e con il disegno riga per riga forzato: nessuna esecuzione fallita; velocità media 99,05 → 99,20 %.

### Satoru v0.99-rc1 (05/12/2026)

L'ultima release candidate prima della 1.0: compatibilità e velocità, più qualche aggiunta al menu.

**Novità**
- **Riquadro Orario** nel menu principale, visibile per i giochi con orologio (MBC3 come Pokémon Oro/Argento/Cristallo, HuC-3, TAMA5): mostra l'orologio del gioco, lo modifica campo per campo, prende l'orologio della cartuccia GBA, lo porta avanti di un'ora, un giorno o una settimana, lo azzera e lo salva. Nulla arriva al gioco prima di *Salva*. L'interruttore *Usa orologio GBA* fa sì che l'orologio del gioco non segua più quello della cartuccia GBA.
- **Schermo -> Design**: dieci set di colori per il menu (Satoru, Berry, Indigo, Glacier, Arctic, Lime, Sunset, Onyx, Gold, Classic). Su/Giù mostrano subito un design, A lo tiene, B torna indietro. Salvato.
- **Impostazioni -> Bordo Satoru**: un bordo con il logo Satoru intorno all'immagine dei giochi senza un proprio bordo Super Game Boy (schermo normale; spento di default).
- **Scelta del gioco** (più giochi sulla cartuccia) nello stile del menu di gioco, con il logo Satoru.
- **Schermata di caricamento** mentre *Bordo SGB auto* raccoglie il bordo di un gioco Game Boy Color: niente più suono né sfarfallio del passaggio in modalità SGB, e finisce prima.
- **Satoru-Multi-Patcher 1.1**:
  - trasforma altre 32 cartucce Sintax (cartucce pirata con mapper cifrato, come Donkey Kong 5, Digimon Yellow Jade, Pokémon Sapphire, Super Robot War X, Zhen San Guo Wu Shuang 2) in ROM normali che Satoru esegue;
  - mantiene intera una ROM MBC5 più grande di quanto dice la sua intestazione e le dà la dimensione giusta (Bokujou Monogatari GB2 (Unl));
  - rende un gioco MBC1 una ROM più grande sotto un'intestazione «solo ROM, 32 KB» (Captain Knick-Knack (Sachen)).

**Più veloce**
- I cicli di attesa di molti giochi chiudono la riga invece di girare istruzione per istruzione: letture di LY, STAT e HRAM in più forme, cicli di ritardo (`dec bc / ld a,b / or c / jr nz`, R-Type DX), il ciclo di moltiplicazione a 16 bit (Microsoft Puzzle Collection, Puzzled, Logical), letture dei tasti. Esempi (tempo GBA per fotogramma Game Boy): Ice Age −56 %, Catz/Dogz −42 %, Missile Command (E) (CGB) −42 %, Konami GB Collection Vol.3 da −57 a −64 %.
- Attese specifiche di singoli giochi: Qix Adventure (E) 73 → 100 % della velocità piena, The Flintstones – Burgertime in Bedrock 76 → 100 %, Elmo in Grouchland (E) 88 → 100 %, menu di Grand Theft Auto (E) 80 → 94 %, Knockout Kings, Bomberman Max, Doki x Doki (anche Dondoko-tou, Sylvanian Families 3), Konami Winter Games, Golden Goal; Cruis'n Exotica e David Beckham Soccer dividono in un colpo.
- Schermo intero: le schermate hi-colour prendono le vie veloci (The Fish Files e New Addams Family 49 → 100 %, Alone in the Dark 48–59 → 75–98 %, intro di Tomb Raider 42 → 89 %), e un fotogramma lungo non penalizza più i successivi (RoboCop 84 → 100 %, Il Re Leone 84 → 98–100 %).
- *Bordo SGB auto*: 34 giochi GBC che non inviano mai un bordo partono subito in modalità GBC; 24 che lo inviano tardi hanno più tempo.

**Corretto**
- Digimon 2 e Digimon 4 (Unl) partono (banchi ROM da 8 KB del loro mapper); Chong Wu Xiao Jing Ling (Unl) parte.
- Asteroids e Centipede di ModRetro partono: la modalità CGB/AGB inizia con i registri che lascia la ROM di avvio della GBC.
- Densha de Go! 2: ROM oltre 4 MB (banchi MBC5 da 256 in su).
- Il DMA HBlank copia con il banco ROM e il banco VRAM del suo avvio: Soreike! Anpanman, Logical, Dragon Tales, Alfred's Adventure, The Little Mermaid II.
- Le sequenze filmate hi-colour di The Jungle Book (colori mescolati in due fotogrammi).
- Barre di stato fatte di sprite caricati in VBlank prima di un secondo DMA OAM (Chiki Chiki Machine Mou Race, Le Mans 24 Hours).
- 4x4 World Trophy e Test Drive Off-Road 3: schermo nero alla partenza della gara, camion avversari mancanti (sprite scritti durante le righe).
- Shin Nihon Pro Wrestling si bloccava sul logo (tempi del trasferimento seriale).
- Madden '95 a schermo intero: il blocco schermo del SGB ora mantiene l'immagine.

**Note**
- ROM di test: 210/916, come nella v0.91-rc1 (nessun test ha cambiato risultato).
- Test dei giochi: 2.110 giochi, 20.000 fotogrammi ciascuno a schermo normale e a schermo intero, confrontati con la build di test precedente: stessa velocità (±0,01 % in media), nessuna immagine cambiata a schermo normale, 8 immagini a schermo intero solo sfasate nel tempo.

### Satoru v0.91-rc1 (03/12/2026)

**Novità**
- **Satoru-Multi-Patcher 1.0**: il ROM builder con un nuovo nome e un numero di versione proprio (programma per Windows, Linux, macOS; i file si chiamano `satoru-multi-patcher_1.0_...`), ora con schede:
  - *Patch ROM*: applica patch IPS, EBP, BPS, UPS, xdelta, BDF, APS (GBA e N64), RUP, PPF e Paper Mario Star Rod, se serve una seconda sopra (ad es. la traduzione di un hack); poi corregge le somme di controllo dell'intestazione Game Boy.
  - *Saves*: sposta il salvataggio di un gioco tra Satoru e salvataggi normali (emulatori, EverDrive GB, lettori di cartucce, Goomba), come `tools/satorusave.py`.
  - Un limite di dimensione per formato di patch, modificabile nell'*Advanced mode* con avviso.

**Modificato**
- **Codice gioco `SATR` in tutti i build** (prima: `GMBC`, il codice di Goomba Color, e `RTCX` nel build EverDrive). Il build di test EverDrive separato con `SATR` non c'è più. Dove un emulatore o una flash cart riceve il tipo di salvataggio dal codice gioco (mGBA: `[override.GMBC]`), la voce ora richiede `SATR`. `make GAMECODE=XXXX` compila ancora con un codice proprio.

**Rimosso**
- La pagina per il browser del ROM builder (`satoru-rom-builder.html`): Satoru-Multi-Patcher fa tutto ciò che faceva, e di più.

**Corretto**
- La palette *Pea Soup* tornava in scala di grigi al successivo avvio del gioco (issue #1).
- Gli opcode illegali (D3, DB, DD, E3, E4, EB, EC, ED, F4, FC, FD) ora bloccano la CPU, come sull'hardware.
- I giochi per Game Boy Color partono con palette di colori bianche, come dopo la ROM di avvio del Game Boy Color.

**Note**
- ROM di test: 210/916 (v0.9-rc1: 206): ora passano anche intr_timing (Mooneye e wilbertpol), ei_delay_halt (SameSuite) ed ei-halt (AGE).

### v0.9-rc1 (29/11/2026)

Il primo candidato al rilascio verso la 1.0: da qui in poi conta la stabilità, non nuove funzioni. Segnalate tutto ciò che funzionava nella v0.32.0 e ora non più.

**Novità**
- **ROM Builder**: crea la ROM giocabile (Satoru + i vostri giochi) senza riga di comando. Come pagina per il browser (`tools/rombuilder/satoru-rom-builder.html`, funziona anche offline) e come programma per Windows (con finestra), Linux e macOS (vedi download).

**Più veloce**
- Austin Powers - Oh Behave!: 83,8 -> 87,8 % di velocità (schermo intero 79,0 -> 82,4 %). Legge lo stato dell'LCD da cinque punti a turno; Satoru ora ne ricorda sei invece di quattro.
- Thunderbirds: 80,7 -> 84,0 % (schermo intero 63,1 -> 65,2 %). Le sue scritture di palette durante il disegno di una riga ora girano dalla memoria veloce.
- Sabrina - The Animated Series: Zapped!: 96,4 -> 97,8 % (schermo intero 92,1 -> 93,3 %).

**Corretto**
- Sachen 4B-008: Captain Knick-Knack si riavviava subito dopo il titolo. Quando EI è seguito da RET, il RET ora viene eseguito prima di un interrupt in attesa, come sull'hardware.

**Note**
- ROM di test: 206/916, come prima. I salvataggi delle versioni precedenti vengono mantenuti così come sono.
- Numeri di versione: dopo la v0.32.0 la numerazione conta verso la 1.0; la v0.9-rc1 è più recente della v0.32.0.
- Il programma per Windows non è ancora firmato: Windows mostra "autore sconosciuto" al primo avvio.

**Download**

| File | Per |
|---|---|
| `satoru_v0.9-rc1.gba` | tutte le cartucce flash |
| `satoru_v0.9-rc1_everdrive.gba` | EverDrive GBA (codice gioco RTCX) |
| `satoru_v0.9-rc1_everdrive_SATR.gba` | EverDrive GBA con codice gioco SATR – build di test |
| `satoru_v0.9-rc1_ezo.gba` | EZ-Flash Omega |
| `satoru_v0.9-rc1_ezode.gba` | EZ-Flash Omega Definitive Edition |
| `satoru_v0.9-rc1_superchis.gba` | SuperChis / SuperCard (SuperFW) – build di test |
| `satoru_v0.9-rc1_rumble.gba` | cartucce con vibrazione sul pin GPIO 3 |
| `satoru_v0.9-rc1_batteryless_carts.gba` | cartucce repro con SRAM ma senza batteria |
| `satoru-rom-builder_v0.9-rc1_windows.zip` | ROM Builder per Windows |
| `satoru-rom-builder_v0.9-rc1_linux_x64.tar.gz` | ROM Builder per Linux (x64) |
| `satoru-rom-builder_v0.9-rc1_linux_arm64.tar.gz` | ROM Builder per Linux (ARM64) |
| `satoru-rom-builder_v0.9-rc1_macos_intel.tar.gz` | ROM Builder per macOS (Intel) – non ancora provato |
| `satoru-rom-builder_v0.9-rc1_macos_arm.tar.gz` | ROM Builder per macOS (Apple Silicon) – non ancora provato |

**Problemi noti**
- Nei giochi che scorrono molto, lo schermo intero resta più lento della modalità normale: lì Normale è la scelta più veloce.
- European Super League gira al 77 % di velocità (schermo intero 69 %).
- Non ancora provato su hardware reale: il multiboot (MBoot) con il nuovo menu e la scrittura in flash della versione batteryless. Commenti graditi (vedi il README).

### v0.32.0 (29/11/2026)

**Novità**
- Multicartucce Sachen: le 4-in-1 da 4B-001 a 4B-009 e la 8-in-1 ora vengono trovate e partono. Sono gestiti la loro intestazione cifrata, il cambio di banco e il logo di avvio che controllano.

**Corretto**
- Dopo il ritorno da una modalità a schermo intero a Normale (L+Sinistra), l'immagine mostrava riquadri errati (Shantae, Donkey Kong Country, Moorhuhn 2, Alice nel paese delle meraviglie).
- Sospensione auto: l'impostazione salvata ora vale all'accensione. Prima il GBA si sospendeva sempre dopo 5 minuti, anche con 30min o NO.
- Sospensione auto ora è su NO finché non la attivi. Su alcune console con schermo IPS o modifica LED i tasti non riescono a risvegliare il GBA: lì lascia Sospensione auto su NO e non usare Sospeso.

**Note**
- ROM di test: 206/916, come prima. I salvataggi delle versioni precedenti vengono mantenuti così come sono; un tempo di sospensione salvato prima ora vale davvero.

**Download**

| File | Per |
|---|---|
| `satoru_v0.32.0.gba` | tutte le cartucce flash |
| `satoru_v0.32.0_everdrive.gba` | EverDrive GBA (codice gioco RTCX) |
| `satoru_v0.32.0_everdrive_SATR.gba` | EverDrive GBA con codice gioco SATR – build di test |
| `satoru_v0.32.0_ezo.gba` | EZ-Flash Omega |
| `satoru_v0.32.0_ezode.gba` | EZ-Flash Omega Definitive Edition |
| `satoru_v0.32.0_superchis.gba` | SuperChis / SuperCard (SuperFW) – build di test |
| `satoru_v0.32.0_rumble.gba` | cartucce con vibrazione sul pin GPIO 3 |
| `satoru_v0.32.0_batteryless_carts.gba` | cartucce repro con SRAM ma senza batteria |

**Problemi noti**
- Sachen 4B-008: Captain Knick-Knack si riavvia da solo; gli altri tre giochi funzionano.
- Nei giochi che scorrono molto, lo schermo intero resta più lento della modalità normale: lì Normale è la scelta più veloce.
- Non ancora provato su hardware reale: la luminosità dei riquadri del menu sopra il gioco scurito, la scrittura in flash della versione batteryless, le versioni multiboot con il nuovo menu.

### v0.31.0 (29/11/2026)

**Nuovo menu principale**
- Il menu principale è ora composto da due pagine di riquadri, ognuno con immagine e nome: Sinistra/Destra passano da un riquadro all'altro e all'altra pagina, Su/Giù cambiano riga, A apre un riquadro, B chiude il menu. Dietro i riquadri ci sono i menu di sempre.
- Nuovo menu **Tasti** (autofuoco A e B, scambiare A/B); i riquadri Colori e Lingua agiscono subito.
- In tutti i menu Sinistra/Destra ora spostano un valore indietro e avanti (prima: salto di 10 voci). Nell'elenco delle palette B torna alla palette precedente, A prende la nuova.
- L'editor delle palette sta intorno all'immagine del gioco, che resta visibile mentre si modifica.
- Carattere del menu: la i e la j hanno il loro punto; i nomi delle palette entrano nella riga. L'avviso dello schermo intero all'apertura di Schermo non c'è più.

**Più veloce**
- Schermo intero: le righe senza sprite vengono saltate quando cambiano solo gli sprite, i riquadri modificati delle mappe si trovano prima, l'immagine finita viene copiata dalla memoria veloce e i registri per riga non vengono più scritti due volte. 41 giochi, disegnando un fotogramma su due: carico del GBA -3,7 % di mediana, Donkey Kong Country -18 %, Pokémon Pinball -13 %, Super Mario Land -7 %, Zelda Oracle of Ages -7 %, Hugo -6 %, i giochi Pokémon da -4 a -5 %.
- Modalità normale: un fotogramma i cui registri per riga sono uguali a quelli del precedente non viene riscritto (mediana -1,4 %, Link's Awakening DX -5 %).
- Cicli di attesa che Satoru ora riconosce e salta: Tomb Raider (tutte e quattro le versioni; 71 -> 89 % di velocità), Les Visiteurs (86 -> 99 %, schermo intero 74 -> 97 %), Penta Dragon e Aretha II (schermo intero).
- Specifici per gioco: Heroes of Might and Magic (79 -> 94 %), Popeye (J) (77 -> 100 %), Dragon Warrior III (carico del GBA -15 %).
- MBC1: riscrivere lo stesso numero di banco non ricostruisce più la mappa di memoria; Yu-Gi-Oh! Duel Monsters (J) 87 -> 99 %.
- Le letture dello stato HDMA girano dalla memoria veloce: Donkey Kong Country -8 %, A Bug's Life -6 %, Atlantis -5 %, Hugo -4 % di carico del GBA.

**Corretto**
- Schermo intero: la scritta scorrevole di Mario Tennis veniva disegnata spostata e doppia.
- Intera 4:3 e 10:9 restavano nere in alcuni casi in cui Intera mostrava l'immagine.

**Note**
- ROM di test: 206/916, come prima. I salvataggi delle versioni precedenti vengono mantenuti così come sono.
- 47 giochi hanno girato 10.000 fotogrammi ciascuno contro v0.30.1 (normale e schermo intero): nessuno più lento, nessuno bloccato.
- I giochi che dipendono dalla velocità del GBA (European Super League e altri) possono prendere un altro corso con gli stessi tasti. Non è un errore.

**Download**

| File | Per |
|---|---|
| `satoru_v0.31.0.gba` | tutte le cartucce flash |
| `satoru_v0.31.0_everdrive.gba` | EverDrive GBA (codice gioco RTCX) |
| `satoru_v0.31.0_everdrive_SATR.gba` | EverDrive GBA con codice gioco SATR – build di test |
| `satoru_v0.31.0_ezo.gba` | EZ-Flash Omega |
| `satoru_v0.31.0_ezode.gba` | EZ-Flash Omega Definitive Edition |
| `satoru_v0.31.0_superchis.gba` | SuperChis / SuperCard (SuperFW) – build di test |
| `satoru_v0.31.0_rumble.gba` | cartucce con vibrazione sul pin GPIO 3 |
| `satoru_v0.31.0_batteryless_carts.gba` | cartucce repro con SRAM ma senza batteria |

**Problemi noti**
- Dopo il ritorno da una modalità a schermo intero a Normale (L+Sinistra o Schermo -> Immagine), l'immagine può mostrare riquadri errati (Shantae, Donkey Kong Country, Moorhuhn 2).
- Nei giochi che scorrono molto, lo schermo intero resta più lento della modalità normale: lì Normale è la scelta più veloce.
- Non ancora provato su hardware reale: la luminosità dei riquadri del menu sopra il gioco scurito, la scrittura in flash della versione batteryless, le versioni multiboot con il nuovo menu.

### v0.30.1 (29/11/2026)

**Schermo intero molto più veloce**
- Lo schermo intero ridisegna ora solo ciò che è cambiato: le linee con registri, tile, mappe e sprite invariati vengono mantenute; tile e mappe che un gioco riscrive uguali, o un semplice cambio di palette, non ridisegnano più l'immagine; una linea viene disegnata subito all'inizio solo dove il gioco nel frattempo scrive tile.
- 58 giochi, 10.000 fotogrammi ciascuno (Auto): 94,9 % di velocità media (v0.30.0: 89,7 %), 41 di essi in tempo reale (v0.30.0: 28). Carico del GBA, Auto: Beach'n Ball 185 -> 88 %, I Puffi 208 -> 124 %, Link's Awakening DX 81 -> 36 %, Pokémon Oro 85 -> 64 %, Polished Crystal 80 -> 56 %, Donkey Kong Country 100 -> 83 %.
- Modalità normale: le scritture in VRAM che non cambiano nulla non segnano più i tile come modificati (Pokémon un po' più veloce).

**ROM con intestazione di copiatore**
- Una ROM Game Boy preceduta dall'intestazione di 512 byte di un copiatore ora parte come senza (Battle Arena Toshinden, FIFA Soccer '97, Home Alone 2, Mini 4 Boy in alcune raccolte), anche quando la carica il menu di un EverDrive o EZ-Flash; prima Satoru mostrava "No ROMs found".

**Note**
- ROM di test: 206/916, come prima. I salvataggi delle versioni precedenti vengono mantenuti così come sono.
- Alcuni giochi dipendono da quanto velocemente lavora il GBA (European Super League, Batman of the Future e altri): con il codice più veloce possono prendere un altro corso con gli stessi tasti rispetto alla v0.30.0. Non è un errore.
- I crediti citano il fork di Goomba Color di Lesserkuma come fonte del salvataggio senza batteria.

**Download**

| File | Per |
|---|---|
| `satoru_v0.30.1.gba` | tutte le cartucce flash |
| `satoru_v0.30.1_everdrive.gba` | EverDrive GBA (codice gioco RTCX) |
| `satoru_v0.30.1_everdrive_SATR.gba` | EverDrive GBA con codice gioco SATR – build di test |
| `satoru_v0.30.1_ezo.gba` | EZ-Flash Omega |
| `satoru_v0.30.1_ezode.gba` | EZ-Flash Omega Definitive Edition |
| `satoru_v0.30.1_superchis.gba` | SuperChis / SuperCard (SuperFW) – build di test |
| `satoru_v0.30.1_rumble.gba` | cartucce con vibrazione sul pin GPIO 3 |
| `satoru_v0.30.1_batteryless_carts.gba` | cartucce repro con SRAM ma senza batteria |

**Problemi noti**
- Nei giochi che scorrono molto lo schermo intero resta più lento della modalità normale (Donkey Kong Country, Beach'n Ball, Pooh's Hunny Safari, Dukes of Hazzard): lì Normale è la scelta più veloce.
- Build senza batteria: la scrittura su un vero chip flash non è ancora stata provata sull'hardware.

### v0.30.0 (28/11/2026)

**Novità: altri tre tipi di cartuccia**
- **MBC7** – Kirby Tilt 'n' Tumble e Command Master, con sensore di inclinazione e salvataggio in EEPROM. La croce direzionale inclina il Game Boy (gradualmente, come il sensore), B dà un colpo (Kirby salta) e, tenendo premuto R, il gioco riceve la croce (Kirby si guarda intorno). In Command Master è il contrario: la croce va al gioco, R + croce inclina.
- **MBC6** – Net de Get - Minigame @ 100 si avvia; menu e minigiochi funzionano, la RAM della cartuccia viene salvata. La flash per i minigiochi scaricati con il Mobile Adapter risulta vuota.
- **TAMA5** – Tamagotchi 3 con il suo orologio: l'animale resta nel salvataggio e l'orologio recupera il tempo con l'orologio della cartuccia GBA, se ne ha uno.

**Novità: build per cartucce repro senza batteria**
- `satoru_v0.30.0_batteryless_carts.gba` tiene la SRAM della GBA anche nella flash ROM della cartuccia e la ricopia all'accensione. Scrive all'apertura e alla chiusura del menu (chiede prima: A sì, B no), dopo un salvataggio rapido e con Sospendi, Riavvia ed Esci, ogni volta solo se qualcosa è cambiato. Select+Su+B all'accensione parte senza il salvataggio.
- Il rilevamento e la scrittura della flash vengono dal fork di Goomba Color di Lesserkuma. Gli altri build non contengono questo codice e restano invariati.

**Novità: modalità schermo Intera 10:9**
- **Schermo -> Immagine -> Intera 10:9**: la forma propria del Game Boy, 177x160 al centro, scalata allo stesso modo in entrambe le direzioni.

**Tasti**
- **Select+L** apre il menu (prima tieni premuto L, così il gioco non vede Select). L+R non lo apre più.
- **L+Sinistra** passa subito alla modalità schermo successiva (Normale, Intera, Intera 4:3, Intera 10:9).
- L'avviso sullo schermo intero compare ora una volta all'apertura di Schermo, e "Premi A" è più in basso.

**Più veloce**
- Satoru riconosce più cicli di attesa (lettura di un byte HRAM, di LY, di STAT o del joypad) e termina subito la linea invece di eseguirli. Modalità normale, 10.000 fotogrammi ciascuno: Babe and Friends 81 -> 100 %, Casper 88 -> 99 %, Rugrats 88 -> 98 %, Die Maus 74 -> 95 %, Doug 88 -> 95 %, F1 Championship Season 2000 85 -> 95 %, Evel Knievel 82 -> 92 %, Toy Story Racer 80 -> 90 %, 3D Pocket Pool 69 -> 82 %.

**Correzioni**
- Il caricamento rapido nei giochi Game Boy (senza Color) attivava la doppia velocità e mappava un banco di RAM sbagliato in $D000: Tamagotchi 3 ripartiva dopo ogni caricamento rapido, in Pokémon Rosso gli sprite tornavano con colori sbagliati.
- Avviso schermo intero in spagnolo: una virgola al posto del punto e virgola (il font non ce l'ha).

**Note**
- ROM di test: 206/916, come prima. I salvataggi delle versioni precedenti vengono mantenuti così come sono.

**Download**

| File | Per |
|---|---|
| `satoru_v0.30.0.gba` | tutte le cartucce flash |
| `satoru_v0.30.0_everdrive.gba` | EverDrive GBA (codice gioco RTCX) |
| `satoru_v0.30.0_everdrive_SATR.gba` | EverDrive GBA con codice gioco SATR – build di test |
| `satoru_v0.30.0_ezo.gba` | EZ-Flash Omega |
| `satoru_v0.30.0_ezode.gba` | EZ-Flash Omega Definitive Edition |
| `satoru_v0.30.0_superchis.gba` | SuperChis / SuperCard (SuperFW) – build di test |
| `satoru_v0.30.0_rumble.gba` | cartucce con vibrazione sul pin GPIO 3 |
| `satoru_v0.30.0_batteryless_carts.gba` | cartucce repro con SRAM ma senza batteria – **nuovo** |

**Problemi noti**
- Build senza batteria: la scrittura su un vero chip flash non è ancora stata provata sull'hardware; fateci sapere come funziona sulla vostra cartuccia.
- MBC7: forza e velocità dell'inclinazione sono state regolate solo in un emulatore; il sensore di inclinazione dell'EverDrive GBA Pro non viene ancora usato. Dove Command Master usa l'inclinazione non è stato verificato.

### v0.20.2 (28/11/2026)

Comprende anche la v0.20.1, uscita come correzione senza note.

**Nuovo: palette personali**
- **Schermo -> Tavolozza -> Personale 1-3**: tre palette tue alla fine della lista. A apre un editor con i colori dello sfondo, degli sprite 1 e degli sprite 2 (quattro ciascuno): scegli un colore con la croce, A lo modifica (Sinistra/Destra: rosso, verde, blu; Su/Giù: 0-31, tenendo premuto si ripete). Come nel resto di Schermo, lo sfondo è nero e il gioco compare per 2 secondi dopo ogni modifica.
- Una palette nuova parte come copia di quella mostrata prima; ogni modifica resta nel salvataggio.

**Palette per gioco** (dalla v0.20.1)
- Una palette scelta a mano ora resta per quel gioco (per gli ultimi 8 giochi), anche dopo Riavvia e dopo lo spegnimento. Prima ogni riavvio riportava la palette automatica, e all'accensione l'ultima palette scelta valeva per il gioco che partiva. Scegliere di nuovo quella automatica la rimuove.

**Menu** (dalla v0.20.1)
- Tedesco: la voce che esce da Satoru ora si chiama "Beenden" (prima "Zurueck", che sembrava "torna al gioco").

**Note**
- Le impostazioni nel salvataggio crescono di 112 byte; i salvataggi delle versioni precedenti vengono ripresi automaticamente.
- ROM di test: 206/916, come nella v0.20.

**Download**

| File | Per |
|---|---|
| `satoru_v0.20.2.gba` | tutte le flashcart |
| `satoru_v0.20.2_everdrive.gba` | EverDrive GBA (codice gioco RTCX) |
| `satoru_v0.20.2_everdrive_SATR.gba` | EverDrive GBA con codice SATR – build di test |
| `satoru_v0.20.2_ezo.gba` | EZ-Flash Omega |
| `satoru_v0.20.2_ezode.gba` | EZ-Flash Omega Definitive Edition |
| `satoru_v0.20.2_superchis.gba` | SuperChis / SuperCard (SuperFW) – build di test |
| `satoru_v0.20.2_rumble.gba` | cartucce con vibrazione sul pin GPIO 3 |

**Problemi noti**
- Le palette personali e per gioco valgono per i giochi Game Boy senza colori propri; i giochi GBC e i giochi SGB che inviano i propri colori li mantengono.
- I giochi hi-colour (The Fish Files, Deadly Skies, The New Addams Family) girano a circa il 57-60 %.
- Lo schermo intero è disegnato via software; molti giochi girano così sotto la velocità piena (81 % in media).
- Rayman 2 gira a circa il 92 %, le gare di LEGO Racers a circa l'85 %.
- In uno degli 83 scenari di test Polished Crystal ha mostrato la sua schermata di errore (stack) dopo circa 31.000 fotogrammi; la causa è ancora aperta.
- Il font del menu non ha accenti né dieresi, quindi le traduzioni sono scritte senza.
- Per salvare nel modo più sicuro, usa una cartuccia con 64 KB di SRAM. Fai una copia dei salvataggi importanti.

### v0.20 (28/11/2026)

**In breve**
- Molti giochi che andavano lenti ora girano a velocità piena o quasi: Satoru riconosce più cicli in cui i giochi aspettano una linea dello schermo, un modo dello schermo o un HDMA, e salta l'attesa.
- Nuova impostazione dell'immagine **Intera 4:3**; **Allungata** non c'è più.
- Sette giochi che si bloccavano, si fermavano o mostravano immagini sbagliate ora funzionano (vedi Corretto).
- 224 giochi hanno girato 10.000 fotogrammi ciascuno in modalità normale e a schermo intero accanto al core Game Boy di mGBA: nessuno si blocca. Velocità media del 94 % in modalità normale e dell'81 % a schermo intero.

**Schermo**
- **Schermo -> Immagine -> Intera 4:3**: l'immagine a schermo intero in 4:3 (213x160), centrata con bande nere ai lati. Stessa velocità di Intera.
- **Allungata** (160x160) è stata rimossa; Intera e Intera 4:3 la sostituiscono. Un'impostazione Allungata salvata parte come Normale.
- Più DMA di OAM nello stesso fotogramma mostrano i loro sprite a fasce, ciascuna sulle linee per cui è stata caricata.
- L'avviso dello schermo intero ha ora uno sfondo completamente nero e resta almeno 2 secondi prima che A lo chiuda.

**Più veloce** (modalità normale, le stesse scene prima e dopo)
- Bibi Blocksberg 82 -> 100 %, Dracula 83 -> 100 %, Pooh and Tigger's Hunny Safari 77 -> 100 %, Tarzan Disney 74 -> 100 %, Flipper & Lopaka 81 -> 98 %, Benjamin Blümchen 84 -> 97 %, Gold and Glory 83 -> 97 %, Gremlins 85 -> 97 %, Montezuma's Return 72 -> 97 %.
- Donkey Kong Country 82 -> 96 %, Rugrats: Typisch Angelica 74 -> 96 %, Supreme Snowboarding 68 -> 95 %, Antz World Sportz 71 -> 91 %, Tom and Jerry in Mouse Attacks 65 -> 87 %.
- Casper 43 -> 84 %, Babe and Friends 43 -> 76 %, Pokémon Prism 55 -> 69 %, Ottifanten 54 -> 63 %.
- Giochi hi-colour: The New Addams Family 42 -> 61 %, The Fish Files 38 -> 56 %, Alone in the Dark: The New Nightmare 51 -> 60 %.
- A schermo intero, per esempio: Bibi Blocksberg 68 -> 90 %, Dracula 73 -> 92 %, Donkey Kong Country 64 -> 80 %, Rugrats 60 -> 79 %, Tarzan 60 -> 78 %, Pokémon Argento 81 -> 88 %.
- Leggermente più lenti: LEGO Racers a schermo intero 85 -> 81 %, A Bug's Life a schermo intero 87 -> 86 %, Alfred's Adventure 77 -> 76 %.

**Corretto**
- Fort Boyard si bloccava subito all'avvio.
- Montezuma's Return si fermava poco dopo l'inizio del primo livello.
- A Bug's Life restava bianco dal primo livello in poi.
- Extreme Ghostbusters aveva colori sbagliati dal livello 2 (cielo verde, mattoni blu).
- Rugrats: Typisch Angelica poteva restare nero per minuti.
- Mortal Kombat 4: i combattimenti mostravano un campo di gioco bianco.
- Moorhuhn 2: mancavano il tempo, il punteggio e le cartucce; a volte le pressioni brevi dei tasti non venivano viste.
- Schermo intero: si vedono gli sprite e la schermata di stato di Shantae, l'eroe di Dragon Warrior III, gli uccelli di Moorhuhn 2 e i lottatori di Mortal Kombat 4; Pokémon Trading Card Game non si blocca più all'avvio; Zelda DX non fa più lampeggiare l'immagine vecchia; mentre un gioco tiene spento il suo LCD lo schermo è bianco (Pokémon Pinball durante il caricamento).

**Testato**
- 224 giochi Game Boy e Game Boy Color, 10.000 fotogrammi ciascuno, modalità normale e schermo intero: nessuno si blocca. I più lenti sono i giochi hi-colour The Fish Files (57 %), Deadly Skies (57 %) e The New Addams Family (60 %).
- Pokémon Polished Crystal: 83 scenari fino a 60.000 fotogrammi (circa 21 ore di gioco per modalità), 98 % in media in modalità normale e 89 % a schermo intero. I salvataggi che ha scritto si caricano in mGBA.
- ROM di test: 206/916, come nella v0.15a.

**Download**

| File | Per |
|---|---|
| `satoru_v0.20.gba` | tutte le flashcart |
| `satoru_v0.20_everdrive.gba` | EverDrive GBA (codice gioco RTCX) |
| `satoru_v0.20_everdrive_SATR.gba` | EverDrive GBA con codice SATR – build di test |
| `satoru_v0.20_ezo.gba` | EZ-Flash Omega |
| `satoru_v0.20_ezode.gba` | EZ-Flash Omega Definitive Edition |
| `satoru_v0.20_superchis.gba` | SuperChis / SuperCard (SuperFW) – build di test |
| `satoru_v0.20_rumble.gba` | cartucce con vibrazione sul pin GPIO 3 |

**Problemi noti**
- I giochi hi-colour come The Fish Files, Deadly Skies e The New Addams Family girano a circa il 57-60 % in modalità normale.
- Lo schermo intero è disegnato via software: molti giochi girano sotto la velocità piena con esso (81 % in media). Gli effetti degli sprite per linea non vengono mostrati a schermo intero.
- I giochi GBC impegnativi a doppia velocità possono girare un po' sotto la velocità piena (Rayman 2: circa 92 %).
- Le gare di LEGO Racers girano a circa l'85 % della velocità.
- Polished Crystal: in uno degli 83 scenari di test il gioco ha mostrato la propria schermata di errore (stack) dopo circa 31.000 fotogrammi, mentre mGBA proseguiva. La causa non è ancora nota.
- Il font del menu non ha accenti né dieresi, quindi le traduzioni sono scritte senza.
- Per salvare nel modo più sicuro, usa una cartuccia con 64 KB di SRAM. Con 32 KB, attendi qualche secondo dopo aver salvato nel gioco prima di spegnere.
- Fai una copia dei salvataggi importanti.

### v0.15a (27/11/2026)

**Novità: schermo intero**
- **Schermo -> Immagine -> Intera**: l'immagine del Game Boy su tutto lo schermo del GBA (240x160). Viene disegnata via software, con doppio buffer (niente tearing). All'attivazione un avviso ricorda che solo alcuni giochi girano fluidi.
- Velocità a schermo intero (misurata in intro e schermate del titolo): Tetris, LEGO Racers, Gex, Croc 100 %; Rayman 2 circa 99 %; Mickey's Racing Adventure circa 94 %; Pokémon Cristallo circa 87 %; Croc 2 circa 81 %; Pokémon Blu circa 80 %; Pokémon Oro circa 77 %; Polished Crystal nella mappa circa 70 %.
- **Intera, fps: Auto / 60 / 30 / 20 / 15**: ogni quanto lo schermo intero disegna un fotogramma. Auto: uno ogni 2 finché il gioco tiene il passo, uno ogni 4 quando è in ritardo. Meno fotogrammi lasciano più tempo al gioco.
- **Intera, pal./riga: SI / NO** (attivo di default): colori che cambiano da una linea all'altra, come in modalità normale. I loghi di LEGO Racers, l'intro di Mickey's Racing Adventure e le scene di Croc 2 ora appaiono come sull'hardware. Disattivato: al massimo due set di palette per immagine.

**Menu**
- Nuova ultima voce **Crediti**: le persone e i progetti su cui si basa Satoru. "di Excalica" sale accanto al logo.

**Corretto**
- `tools/satorusave.py`: importando un salvataggio con orologio (Pokémon Oro/Argento/Cristallo e hack) in un salvataggio GBA senza impostazioni, la modalità di gioco diventava "GB". I giochi solo GBC come Polished Crystal finivano allora sulla loro schermata di errore. Le nuove impostazioni ricevono ora i valori predefiniti di Satoru.

**Download**

| File | Per |
|---|---|
| `satoru_v0.15a.gba` | tutte le flashcart |
| `satoru_v0.15a_everdrive.gba` | EverDrive GBA (codice gioco RTCX) |
| `satoru_v0.15a_everdrive_SATR.gba` | EverDrive GBA con codice SATR – build di test |
| `satoru_v0.15a_ezo.gba` | EZ-Flash Omega |
| `satoru_v0.15a_ezode.gba` | EZ-Flash Omega Definitive Edition |
| `satoru_v0.15a_superchis.gba` | SuperChis / SuperCard (SuperFW) – build di test |
| `satoru_v0.15a_rumble.gba` | cartucce con vibrazione sul pin GPIO 3 |

**Problemi noti**
- Alcuni giochi GBC impegnativi a doppia velocità possono girare un po' sotto la velocità piena (Rayman 2: circa 94 %).
- Lo schermo intero è disegnato via software: molti giochi girano sotto la piena velocità (vedi sopra). Gli effetti degli sprite per linea non sono mostrati a schermo intero.
- Le gare di LEGO Racers girano a circa l'85 % della velocità.
- Il font del menu non ha accenti né dieresi, quindi le traduzioni sono scritte senza.
- Per salvare nel modo più sicuro, usa una cartuccia con 64 KB di SRAM. Con 32 KB, aspetta qualche secondo dopo aver salvato nel gioco prima di spegnere.
- È una versione alpha. Fai una copia dei salvataggi importanti.

### v0.14a (27/11/2026)

**Novità: colori automatici per i giochi Game Boy**
- I giochi Game Boy ora partono a colori, scelti in base al gioco come su un vero Super Game Boy:
  1. la palette propria del Super Game Boy per il gioco (26 titoli, ad es. Tetris 3-A, Super Mario Land 1-F, Link's Awakening 1-E, Metroid II 4-G), riconosciuta dal titolo del gioco, quindi per tutte le versioni e regioni;
  2. altrimenti la palette consigliata da Nintendo Power per il gioco (21 titoli, ad es. Contra: The Alien Wars, NBA Jam, Mortal Kombat II, Space Invaders);
  3. altrimenti la palette Game Boy Color del gioco (solo giochi Nintendo, come su un Game Boy Color);
  4. altrimenti la palette standard 1-A del Super Game Boy, come su un vero Super Game Boy. Nessun gioco parte più in scala di grigi.
- I giochi con colori Super Game Boy propri (ad es. Pokémon Rosso/Blu) continuano a inviarli da soli. Ogni palette si può ancora scegliere a mano.

**Menu**
- Il testo del menu ha uno sfondo nero e resta leggibile sopra il gioco.
- Impostazioni schermo: il menu è nero; dopo una modifica (palette, gamma, colori) il gioco compare per 2 secondi per mostrare il risultato.
- L'elenco delle palette è diviso in pagine: Sinistra/Destra cambia pagina.

**Corretto**
- Con una cornice Super Game Boy (ad es. Pokémon Blu), parti della cornice si vedevano attraverso il menu nero.

**Download**

| File | Per |
|---|---|
| `satoru_v0.14a.gba` | tutte le flashcart |
| `satoru_v0.14a_everdrive.gba` | EverDrive GBA (codice gioco RTCX) |
| `satoru_v0.14a_everdrive_SATR.gba` | EverDrive GBA con codice SATR – build di test |
| `satoru_v0.14a_ezo.gba` | EZ-Flash Omega |
| `satoru_v0.14a_ezode.gba` | EZ-Flash Omega Definitive Edition |
| `satoru_v0.14a_superchis.gba` | SuperChis / SuperCard (SuperFW) – build di test |
| `satoru_v0.14a_rumble.gba` | cartucce con vibrazione sul pin GPIO 3 |

**Problemi noti**
- Alcuni giochi GBC impegnativi a doppia velocità possono girare un po' sotto la velocità piena (Rayman 2: circa 94 %).
- Le gare di LEGO Racers girano a circa l'85 % della velocità.
- Il font del menu non ha accenti né dieresi, quindi le traduzioni sono scritte senza.
- Per salvare nel modo più sicuro, usa una cartuccia con 64 KB di SRAM. Con 32 KB, aspetta qualche secondo dopo aver salvato nel gioco prima di spegnere.
- È una versione alpha. Fai una copia dei salvataggi importanti.

### v0.13a (27/11/2026)

**Corretto**
- **LEGO Racers** si bloccava sulla schermata del logo all'avvio.
- **LEGO Racers:** nelle gare il cielo, le nuvole, la strada e la barra di stato avevano colori sbagliati. Le scritture della palette mentre lo schermo viene disegnato ora vengono ignorate, come sull'hardware.

**Più veloce**
- **LEGO Racers:** gare da circa il 70 % a circa l'85 % della velocità.
- **Mickey's Racing Adventure:** la mappa del mondo dal 60 % alla piena velocità.

**Testato**
- **Gex – Enter the Gecko** funziona a piena velocità. Nota: i loghi all'inizio si saltano solo con il **tasto B**. A e Start lì non fanno nulla; il gioco si comporta allo stesso modo sull'hardware.
- **Mickey's Racing Adventure:** intro, menu, filmati, mappa del mondo e salvataggio funzionano. Le gare non sono ancora state testate.
- ROM di test: 206 su 916 superate, come prima.

**Download**

| File | Per |
|---|---|
| `satoru_v0.13a.gba` | tutte le flashcart |
| `satoru_v0.13a_everdrive.gba` | EverDrive GBA (codice gioco RTCX) |
| `satoru_v0.13a_everdrive_SATR.gba` | EverDrive GBA con codice SATR – build di test |
| `satoru_v0.13a_ezo.gba` | EZ-Flash Omega |
| `satoru_v0.13a_ezode.gba` | EZ-Flash Omega Definitive Edition |
| `satoru_v0.13a_superchis.gba` | SuperChis / SuperCard (SuperFW) – build di test |
| `satoru_v0.13a_rumble.gba` | cartucce con vibrazione sul pin GPIO 3 |

**Problemi noti**
- Alcuni giochi GBC impegnativi a doppia velocità possono girare un po' sotto la velocità piena (Rayman 2: circa 94 %).
- Le gare di LEGO Racers girano a circa l'85 % della velocità.
- Il font del menu non ha accenti né dieresi, quindi le traduzioni sono scritte senza.
- Per salvare nel modo più sicuro, usa una cartuccia con 64 KB di SRAM. Con 32 KB, aspetta qualche secondo dopo aver salvato nel gioco prima di spegnere.
- È una versione alpha. Fai una copia dei salvataggi importanti.

### v0.12a (27/11/2026)

**Corretto**
- **Pokémon Cristallo** (tedesco *Kristall*, giapponese *Crystal* e altre versioni) restava bloccato su uno schermo nero dopo la schermata del copyright. Era arrivato con la correzione di Rayman 2 della v0.11-alpha: l'interrupt VBlank non raggiungeva più il gioco.
- **Croc** restava bloccato su uno schermo nero dopo *Start Game* (stessa causa).
- **Croc 2:** il bordo dell'acqua in fondo allo schermo mancava o era troppo in basso.
- **Pokémon Polished Crystal:** nelle pagine di riepilogo dei Pokémon una finestra copriva i testi di esperienza, abilità e strumento.
- **SRAM GBA da 32 KB** (predefinita in mGBA e in alcune flashcart): i giochi con 32 KB di RAM della cartuccia che la attivano e disattivano molto spesso, come Polished Crystal con *New Game*, restavano bloccati su uno schermo nero, perché il salvataggio automatico comprimeva ogni volta l'intero salvataggio. Ora comprime quando il gioco lascia la RAM della cartuccia disattivata per mezzo secondo.

**Modificato**
- L'interrupt HBlank arriva ora nell'HBlank della riga invece che all'inizio della riga successiva, come sull'hardware reale. Questo corregge gli effetti grafici sopra, e la barra di stato di Rayman 2 funziona ancora. ROM di test: 206 su 916 superati (prima 205); un po' più veloce (−0,14 % di tempo CPU).

**Altro**
- Satoru è ora distribuito sotto licenza GPL (versione 2 o successiva), vedi `LICENSE`.
- Il README è disponibile in inglese, tedesco, spagnolo, francese e italiano.

**Download**

| File | Per |
|---|---|
| `satoru_v0.12a.gba` | tutte le flashcart |
| `satoru_v0.12a_everdrive.gba` | EverDrive GBA (codice gioco RTCX) |
| `satoru_v0.12a_everdrive_SATR.gba` | EverDrive GBA con codice SATR – build di test |
| `satoru_v0.12a_ezo.gba` | EZ-Flash Omega |
| `satoru_v0.12a_ezode.gba` | EZ-Flash Omega Definitive Edition |
| `satoru_v0.12a_superchis.gba` | SuperChis / SuperCard (SuperFW) – build di test |
| `satoru_v0.12a_rumble.gba` | cartucce con vibrazione sul pin GPIO 3 |

**Problemi noti**
- Alcuni giochi GBC impegnativi a doppia velocità possono girare un po' sotto la velocità piena (Rayman 2: circa 94 %).
- Il font del menu non ha accenti né dieresi, quindi le traduzioni sono scritte senza.
- Per salvare nel modo più sicuro, usa una cartuccia con 64 KB di SRAM. Con 32 KB, aspetta qualche secondo dopo aver salvato nel gioco prima di spegnere.
- È una versione alpha. Fai una copia dei salvataggi importanti.

### v0.11-alpha (26/11/2026)

**Corretto**
- **Rayman 2 – The Great Escape:** all'inizio di un livello mancava la barra di stato e, dopo aver perso una vita, l'intero schermo appariva corrotto. Il gioco divide lo schermo con un interrupt HBlank sull'ultima riga visibile; Satoru lo generava con un fotogramma di ritardo, dopo l'interrupt VBlank. Ora arriva per primo, come sull'hardware reale. Rayman 2 ora coincide con l'emulatore di riferimento (mGBA) in tutti i punti di controllo testati.

**Novità**
- **Versione per SuperChis / SuperCard** (`satoru_v0.11-alpha_superchis.gba`) per le cartucce con SuperFW. **Versione di prova:** per ora è uguale alla versione standard (orologio rilevato, codice di gioco GMBC). Non è ancora stata provata sulla cartuccia, quindi i vostri commenti sono molto graditi. In SuperFW usate *Save to SD* nel menu di gioco oppure *Direct-Save*, così il salvataggio arriva sulla scheda SD.

**Altro**
- Il menu mostra il nuovo numero di versione (v0.11-alpha).

Nessuna modifica nelle ROM di test (916); velocità invariata (+0,07 %, entro il rumore di misura).

**Download**

| File | Per |
|---|---|
| `satoru_v0.11-alpha.gba` | tutte le flashcart |
| `satoru_v0.11-alpha_everdrive.gba` | EverDrive GBA (codice di gioco RTCX) |
| `satoru_v0.11-alpha_everdrive_SATR.gba` | EverDrive GBA con codice SATR – versione di prova |
| `satoru_v0.11-alpha_ezo.gba` | EZ-Flash Omega |
| `satoru_v0.11-alpha_ezode.gba` | EZ-Flash Omega Definitive Edition |
| `satoru_v0.11-alpha_superchis.gba` | SuperChis / SuperCard (SuperFW) – versione di prova |
| `satoru_v0.11-alpha_rumble.gba` | cartucce con vibrazione sul pin GPIO 3 |

**Problemi noti**
- Alcuni giochi GBC impegnativi a doppia velocità possono girare leggermente sotto la velocità piena (Rayman 2: circa il 94 %).
- Il font del menu non ha accenti, quindi le traduzioni sono scritte senza.
- Per salvare nel modo più sicuro, usate una cartuccia con 64 KB di SRAM. Con 32 KB, dopo aver salvato in Pokémon aspettate qualche secondo prima di spegnere.
- Versione alpha: fate una copia dei salvataggi importanti.

### v0.1-alpha

Prima alpha, sul codice di MiGoomba e Jagoomba Color (vedi *Da dove vengono le funzioni* nel README). Da MiGoomba: salvataggio diretto nella SRAM senza il menu e la routine di vibrazione. Da Jagoomba Color e MiGoomba: le versioni per EZ-Flash. Inclusi inoltre: salvataggio automatico, orologio MBC3 completo, modalità di salvataggio per Pokémon Cristallo giapponese, aree di colore SGB, colori dello schermo LCD del GBC, modalità allungata e la versione per EverDrive. Nuovo in Satoru: il nuovo menu in 5 lingue.
