# The Lion King (SNES) Setup Guide

## You need

* [Archipelago](https://github.com/ArchipelagoMW/Archipelago/releases) 0.6.4 or newer
* `lion_king.apworld`, in Archipelago's `custom_worlds` folder (or double-click it)
* The US version of The Lion King for SNES. Files with or without a copier header both work, and so do copies whose
  internal title was replaced by a download site.
* One of:
  * [BizHawk](https://tasvideos.org/BizHawk/ReleaseHistory) 2.7 or newer (recommended)
  * anything that works with SNI, such as snes9x-nwa, RetroArch with a bsnes-mercury core, or an FX Pak Pro

## Creating a game

1. Put your yaml in Archipelago's `Players` folder. `The Lion King.yaml` explains every option, or use
   **Options Creator** in the Launcher.
2. Generate, then host the resulting file as usual.

## Playing with BizHawk

1. Open your `.aplionking` file. The first time, you'll be asked for your ROM. The BizHawk Client then opens.
2. Load the new `.sfc` file in BizHawk, unless that happened by itself.
3. In BizHawk, open **Tools > Lua Console** and run `data/lua/connector_bizhawk_generic.lua` from your Archipelago
   folder.
4. Type the server's address at the top of the client and connect.
5. Press START on the title screen to open the level select.

## Playing with SNI

1. Open your `.aplionking` file once to create the `.sfc`, then close the BizHawk Client.
2. Start **SNI Client** from the Launcher and load the `.sfc` in your emulator or on your console.
3. Connect to the server.

## Troubleshooting

* **No items arrive**: they wait until you are in one of the ten levels. New levels and moves work right away.
* **The ROM is refused**: it has to be the US version without other patches.
* **BizHawk does not connect**: check that the Lua script from step 3 is running.
