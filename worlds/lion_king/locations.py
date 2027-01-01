import json
import pkgutil
from typing import NamedTuple

from BaseClasses import Location

from .names import *

KINDS = {
    "checkpoint": "Checkpoint", "1up": "Extra Life", "circle": "Circle of Life", "blue": "Blue Beetle",
    "red": "Red Beetle", "grub": "Plain Grub", "beetle": "Patterned Beetle", "hunt": "Bug Hunt Beetle",
    "toss": "Bug Toss Beetle",
}
HEALTH_KINDS = ("grub", "beetle")

PICKUP_BASE = 100
CLEAR_BASE = 1
BUGS_BASE = 300
BUG_STEPS = (5, 10, 15, 20, 25)


class LionKingLocation(Location):
    game = GAME


class Pickup(NamedTuple):
    index: int  # its bit in the save, the order of tools/rom_patch/pickups.asm
    level: int
    kind: str
    name: str
    needs: list[int]  # sets of moves, any one of them is enough
    proven: bool  # a requirement that was checked in the game


def _load() -> tuple[list[Pickup], dict[int, list[int]]]:
    """data/logic.json has the pickups of every level from left to right, with the moves they need."""
    data = json.loads(pkgutil.get_data(__name__, "data/logic.json").decode())
    totals: dict[tuple[int, str], int] = {}
    for entry in data["pickups"]:
        key = entry["level"], entry["kind"]
        totals[key] = totals.get(key, 0) + 1
    seen: dict[tuple[int, str], int] = {}
    pickups = []
    for index, entry in enumerate(data["pickups"]):
        key = entry["level"], entry["kind"]
        seen[key] = seen.get(key, 0) + 1
        number = f" {seen[key]}" if totals[key] > 1 else ""
        pickups.append(Pickup(index, entry["level"], entry["kind"],
                              f"{LEVELS[entry['level']]}: {KINDS[entry['kind']]}{number}", entry["needs"],
                              entry["proven"]))
    return pickups, {int(level): needs for level, needs in data["clears"].items()}


PICKUPS, CLEAR_NEEDS = _load()


def clear_name(level: int) -> str:
    return f"{LEVELS[level]}: Level Cleared"


def bugs_name(stage: int, count: int) -> str:
    return f"{STAGES[stage]}: {count} Bugs"


def bugs_id(stage: int, count: int) -> int:
    return BUGS_BASE + (stage - FIRST_BONUS) * 10 + BUG_STEPS.index(count)


LOCATIONS: dict[str, int] = {
    **{clear_name(level): CLEAR_BASE + level for level in range(FINAL)},
    **{pickup.name: PICKUP_BASE + pickup.index for pickup in PICKUPS},
    **{bugs_name(stage, count): bugs_id(stage, count) for stage in range(FIRST_BONUS, len(STAGES))
       for count in BUG_STEPS},
}

LOCATION_GROUPS = {
    **{name: {location for location in LOCATIONS if location.startswith(name + ":")} for name in STAGES},
    "Levels Cleared": {clear_name(level) for level in range(FINAL)},
    "Checkpoints": {pickup.name for pickup in PICKUPS if pickup.kind == "checkpoint"},
    "Grubs and Beetles": {pickup.name for pickup in PICKUPS if pickup.kind in HEALTH_KINDS},
    "Bonus Stages": {bugs_name(stage, count) for stage in range(FIRST_BONUS, len(STAGES)) for count in BUG_STEPS},
}
