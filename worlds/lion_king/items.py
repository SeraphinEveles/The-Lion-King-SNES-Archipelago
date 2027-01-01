from typing import NamedTuple

from BaseClasses import Item, ItemClassification as IC

from .names import *


class ItemData(NamedTuple):
    code: int
    classification: IC
    short: str  # for messages in the game, at most 15 letters, digits, spaces or apostrophes
    effect: int = 9  # what the game does with it, see .effects in tools/rom_patch/main.asm. 9 does nothing


class LionKingItem(Item):
    game = GAME


_SHORT = ["PRIDELANDS", "CAN'T WAIT", "GRAVEYARD", "THE STAMPEDE", "SIMBA'S EXILE", "HAKUNA MATATA", "SIMBAS DESTINY",
          "BE PREPARED", "SIMBA'S RETURN", "PRIDE ROCK", "BUG TOSS", "BUG HUNT 1", "BUG HUNT 2", "BUG HUNT 3"]

ITEMS: dict[str, ItemData] = {
    **{access(i): ItemData(1 + i, IC.progression, _SHORT[i])
       for i in range(len(STAGES)) if i != FINAL},
    CLIMB: ItemData(20, IC.progression, "CLIMB"),
    ROAR: ItemData(21, IC.progression, "ROAR"),
    ROLL: ItemData(22, IC.progression, "ROLL"),
    SLASH: ItemData(23, IC.progression, "SLASH"),
    THROW: ItemData(24, IC.progression, "THROW"),
    RED_BEETLE: ItemData(30, IC.useful, "MORE HEALTH"),
    BLUE_BEETLE: ItemData(31, IC.useful, "MORE ROAR"),
    "Extra Life": ItemData(40, IC.filler, "EXTRA LIFE", 1),
    "Plain Grub": ItemData(41, IC.filler, "PLAIN GRUB", 2),
    "Patterned Beetle": ItemData(42, IC.filler, "FULL HEALTH", 3),
    "Deep Breath": ItemData(43, IC.filler, "FULL ROAR", 4),
    "Circle of Life": ItemData(44, IC.filler, "CONTINUE", 8),
    "Black Spider Trap": ItemData(50, IC.trap, "BLACK SPIDER", 5),
    "Buzzing Fly Trap": ItemData(51, IC.trap, "BUZZING FLY", 6),
    "Upside Down Trap": ItemData(52, IC.trap, "UPSIDE DOWN", 7),
}

FILLER = {"Extra Life": 30, "Plain Grub": 25, "Patterned Beetle": 20, "Deep Breath": 15, "Circle of Life": 10}
TRAPS = ["Black Spider Trap", "Buzzing Fly Trap", "Upside Down Trap"]
CODE_TO_NAME = {data.code: name for name, data in ITEMS.items()}

ITEM_GROUPS = {
    "Levels": {access(i) for i in range(FINAL)},
    "Bonus Stages": {access(i) for i in range(FIRST_BONUS, len(STAGES))},
    "Moves": set(MOVES),
    "Upgrades": {RED_BEETLE, BLUE_BEETLE},
    "Traps": set(TRAPS),
}
