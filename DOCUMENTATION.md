# The Lion King (SNES) for Archipelago: Documentation

Version 1.0.0

## Contents

- [Setup](#setup)
- [The game](#the-game)
- [Options](#options)
- [Logic](#logic)
- [PopTracker](#poptracker)
- [What has been tested](#what-has-been-tested)
- [Building](#building)

## Setup

### You need

* [Archipelago](https://github.com/ArchipelagoMW/Archipelago/releases) 0.6.4 or newer
* `lion_king.apworld`, in Archipelago's `custom_worlds` folder (or double-click it)
* The US version of The Lion King for SNES. Files with or without a copier header both work, and so do copies whose
  internal title was replaced by a download site.
* One of:
  * [BizHawk](https://tasvideos.org/BizHawk/ReleaseHistory) 2.7 or newer (recommended)
  * anything that works with SNI, such as snes9x-nwa, RetroArch with a bsnes-mercury core, or an FX Pak Pro

### Creating a game

1. Put your yaml in Archipelago's `Players` folder. `The Lion King.yaml` explains every option, or use **Options Creator** in the
   Launcher.
2. Generate, then host the resulting file as usual.

### Playing with BizHawk

1. Open your `.aplionking` file. The first time, you'll be asked for your ROM. The BizHawk Client then opens.
2. Load the new `.sfc` file in BizHawk, unless that happened by itself.
3. In BizHawk, open **Tools > Lua Console** and run `data/lua/connector_bizhawk_generic.lua` from your Archipelago folder.
4. Type the server's address at the top of the client and connect.
5. Press START on the title screen to open the level select.

### Playing with SNI

1. Open your `.aplionking` file once to create the `.sfc`, then close the BizHawk Client.
2. Start **SNI Client** from the Launcher and load the `.sfc` in your emulator or on your console.
3. Connect to the server.

### Troubleshooting

| Problem | What to do |
|---|---|
| No items arrive | They wait until you are in one of the ten levels. New levels and moves work right away |
| The ROM is refused | It has to be the US version without other patches |
| BizHawk does not connect | Check that the Lua script from step 3 is running |
| Your progress is gone from the level select | Connect the client. It puts back everything the server knows about |

## The game

### The level select

START on the title screen opens the level select.

| Shown | Meaning |
|---|---|
| `-----` | You have not found this level yet |
| `03/14` | Pickups collected in this level, out of all of them |
| `*` | Level cleared |
| `02/06` next to Pride Rock | Levels cleared, out of the number you need |
| A number next to a bonus stage | The most bugs you have caught there in one go |

The bottom line lists the moves Simba knows. The pickup count always covers every pickup, also the ones that are not checks in
your seed.

| Where | Button | What it does |
|---|---|---|
| Level select | Up and Down | Choose a level |
| Level select | START, A, B, X or Y | Play it |
| Level, paused | SELECT | Return to the level select |

### What is the goal?

* **Scar** (default): clear Pride Rock. It opens once you have cleared enough other levels, 6 by default. There is no item for it.
* **All Levels**: clear all ten levels, Pride Rock included.

### What are the checks?

| Check | Number | Option |
|---|---|---|
| Clearing a level, other than Pride Rock | 9 | |
| Extra lives | 16 | |
| Circles of Life | 4 | |
| Blue Beetles | 4 | |
| Red Beetles | 3 | |
| The beetles that used to open a bonus stage | 7 | |
| Grubs and beetles that heal | 51 | `health_pickup_checks` |
| Checkpoints | 11 | `checkpoint_checks` |
| 5, 10, 15, 20 and 25 bugs in one go, in each bonus stage | 20 | `bonus_stages` |

Pickups come back when you enter a level again, but each one only counts once. Extra lives, Circles of Life and health pickups also
do what they always did. Red and Blue Beetles, and the beetles for the bonus stages, are only checks now.

### What items can you receive?

| Item | What it does |
|---|---|
| Access to a level or bonus stage | Opens it in the level select |
| Climb | Simba can grab ledges, branches and bones |
| Roar | Turns monkeys around and scares enemies |
| Roll | Young Simba's roll. He can still duck without it |
| Slash | Adult Simba's claws |
| Throw | Adult Simba's throw, which is how you beat Scar |
| Red Beetle | Longer health meter, in every level |
| Blue Beetle | Longer roar meter, in every level |
| Extra Life, Circle of Life | A life or a continue |
| Plain Grub, Patterned Beetle | Half or all of your health |
| Deep Breath | Fills the roar meter |
| Black Spider Trap | Takes some health, but never the last of it |
| Buzzing Fly Trap | Empties the roar meter |
| Upside Down Trap | Turns Simba over for 15 seconds |

### Good to know

* Running out of lives and continues takes you to the title screen. Nothing is lost.
* You always start a level with at least three lives and one continue.
* The game saves your progress in the cartridge's battery save. Each seed has its own.
* The difficulty in the game's own options menu still works.
* The demo that used to play on the title screen is gone.
* The original game has a Circle of Life in Be Prepared that no one can reach on SNES. It is not a check.

## Options

See the table in the [README](README.md#options). Some details:

- If you would have fewer than five checks in reach at the start, you get some help: a random bonus stage, or moves that are useful in
  your first level if bonus stages are off.
- `starting_level: surprise_me` can pick any level but Pride Rock. It leaves out The Stampede if bonus stages are off, because that
  level has only one check.
- A move that is not in `shuffled_moves` is known from the start. Climb makes the biggest difference.

## Logic

- A level needs its access item. Pride Rock needs the number of cleared levels you chose.
- Young Simba's levels are The Pridelands to Hakuna Matata, adult Simba's are Simba's Destiny to Pride Rock. Adult Simba can't
  roll, and young Simba can't slash or throw.
- What every pickup needs was worked out by a program that played the levels with and without the moves. If it did not get somewhere
  without a move, logic asks for every move that Simba can use in that level. You can often get there sooner.
- The Stampede needs no moves at all.
- Pickups that neither the program nor a published walkthrough confirms are still checks, but they never hold anything important.
  They have `"proven": false` in `worlds/lion_king/data/logic.json`.

## PopTracker

Needs PopTracker 0.26.2 or newer. Put `lion-king-poptracker.zip` in the `packs` folder without unzipping it, load **The Lion King
Archipelago**, click **AP**, and enter your room address and slot name.

The **Levels** tab has the level clears and the bonus stages. Every level except The Stampede, which has no pickups, has its own tab
with a full map. Long levels are cut into strips, from top to bottom. The pack opens the right tab when you enter a level.

PopTracker offers new versions of the pack by itself.

## What has been tested

Tested with scripts:

- The world's own tests, Archipelago's general tests, and 1000 sets of random options, which all generated.
- The patched game running in an SNES emulator core with the real BizHawk client and a real Archipelago server: items, messages,
  DeathLink, a lost save and the goal. The SNI client's code was run against the same emulator.
- All 96 pickups, each of which registers as the right check.
- Reaching pickups: a bot collected 56 of the 96 by playing from the start of their level, with its health kept full. A published
  walkthrough confirms 12 more. The other 28 never hold anything important.
- The Stampede, played to the end without any moves, and the bug counts: bots caught 84 bugs in Bug Toss and 25, 26 and 42 in the Bug
  Hunts.
- The tracker's logic, which gives the same answers as the world's.

Not tested yet:

- BizHawk, SNI and PopTracker themselves.
- A seed played from start to finish. Apart from The Stampede, the levels' own endings have not been played through.

## Building

| Command | What it does |
|---|---|
| `python tools/build.py` | Packs the apworld, the tracker and the yaml into `dist/` |
| `python tools/rom_patch/build_patch.py ROM ASAR` | Assembles the ROM patch and updates `data/base.json`. Needs your ROM and [asar](https://github.com/RPGHacker/asar) |
| `python tools/make_tracker.py` | Writes the tracker's JSON files and `scripts/data.lua` from the world's data. Needs an Archipelago source checkout on `PYTHONPATH` |

To fix what a check needs, edit `worlds/lion_king/data/logic.json` and run `make_tracker.py`. The numbers in `needs` add up moves: 1 is
Climb, 2 Roar, 4 Roll, 8 Slash and 16 Throw. With more than one number, any of them is enough.

To run the tests, copy `worlds/lion_king` into the `worlds` folder of an Archipelago source checkout and run
`python -m pytest worlds/lion_king`.

PopTracker reads `tracker/versions.json` to offer updates. When you release a new tracker, add its version, download link and the
SHA-256 that `build.py` prints.
