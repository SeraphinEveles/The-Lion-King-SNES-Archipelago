# The-Lion-King-SNES-Archipelago

An AP implementation for The Lion King made utilizing Claude AI

An [Archipelago](https://archipelago.gg) world for the SNES version of The Lion King (US), with clients for BizHawk and SNI and a
PopTracker pack.

**Version 1.0.0.** Tested in an emulator with automated play. Please report any problems as issues.

## Downloads

Get these from the [Releases page](https://github.com/SeraphinEveles/The-Lion-King-SNES-Archipelago/releases):

| File | What it is |
|---|---|
| `lion_king.apworld` | The Archipelago world, the ROM patch and the clients |
| `The.Lion.King.yaml` | Options template |
| `lion-king-poptracker.zip` | PopTracker pack with level maps and auto-tracking |

The [documentation](DOCUMENTATION.md) has the full details. This page is the short version.

## What gets shuffled

The title screen leads to a new level select, where you can play any level you have found.

- **125 checks by default:** level clears, checkpoints, extra lives, Circles of Life, every beetle and grub, and bugs caught in
  the bonus stages.
- **Items:** access to levels and bonus stages, five of Simba's moves (climb, roar, roll, slash and throw), health and roar
  upgrades, lives, continues, refills and traps.

## Options

| Option | Default | What it does |
|---|---|---|
| `goal` | `scar` | Throw Scar off Pride Rock, or clear all ten levels |
| `levels_required` | `6` | Levels to clear before Pride Rock opens, 0 to 9 |
| `starting_level` | `the_pridelands` | Start in The Pridelands or in a random level |
| `shuffled_moves` | all five | The moves Simba has to find. He knows the others from the start |
| `health_pickup_checks` | `true` | Grubs and beetles that heal are checks |
| `checkpoint_checks` | `true` | Touching a checkpoint is a check |
| `bonus_stages` | `true` | Adds Bug Toss and the three Bug Hunts |
| `red_beetles`, `blue_beetles` | `4`, `6` | Health and roar upgrades in the item pool |
| `trap_percentage` | `10` | How much filler becomes traps |
| `death_link` | `false` | Share deaths with other players |

## Setup

You need your own US copy of The Lion King for SNES, Archipelago 0.6.4 or newer, and BizHawk or anything that works with SNI.

1. Double-click `lion_king.apworld`, or put it in Archipelago's `custom_worlds` folder, then restart the Launcher.
2. Edit the yaml, set your name, and generate a seed as usual.
3. Open your `.aplionking` file and pick your ROM when asked. The BizHawk Client opens.
4. Load the new `.sfc` in BizHawk and run `connector_bizhawk_generic.lua` in its Lua Console.
5. Connect the client to your room and press START on the title screen.

To leave a level, pause and press SELECT.

## PopTracker

1. Put `lion-king-poptracker.zip` in PopTracker's `packs` folder. Do not unzip it.
2. Load **The Lion King Archipelago**, click **AP**, and enter your room address and slot name.

It needs PopTracker 0.26.2 or newer.

## Building

`python tools/build.py` packs everything into `dist/`. The [documentation](DOCUMENTATION.md#building) covers the ROM patch and the
tracker data.

## AI disclosure

This project was made with Claude, an AI model by Anthropic. Claude wrote the Archipelago world, the ROM patch, the clients, the
PopTracker pack and the documentation, and ran the automated tests. The maps and icons are captured from the game, not AI-generated.

## Credits

The Lion King for SNES was developed by Westwood Studios, published by Virgin Interactive and is based on the Disney film. The map and
icon art in the PopTracker pack comes from the game and belongs to its owners. This is an unofficial fan project, and you need
your own copy of the game to play. No ROM is included.

## License

The code is under the [MIT License](LICENSE). The game art in the PopTracker pack is not covered by it.
