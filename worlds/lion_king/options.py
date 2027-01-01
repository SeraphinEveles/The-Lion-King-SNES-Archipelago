from dataclasses import dataclass

from Options import (Choice, DeathLink, DefaultOnToggle, OptionGroup, OptionSet, PerGameCommonOptions, Range,
                     StartInventoryPool)

from .names import MOVES


class Goal(Choice):
    """
    What it takes to finish.

    Scar: reach the end of Pride Rock and throw Scar off the edge.
    All Levels: clear all ten levels, Pride Rock included.
    """
    display_name = "Goal"
    option_scar = 0
    option_all_levels = 1
    default = 0


class LevelsRequired(Range):
    """How many of the other nine levels have to be cleared before Pride Rock opens."""
    display_name = "Levels Required"
    range_start = 0
    range_end = 9
    default = 6


class StartingLevel(Choice):
    """
    The level you start with. The other levels are items in the multiworld.
    Surprise Me picks any of them but Pride Rock. If there is too little to do there without the shuffled moves, you also
    start with a bonus stage, or with a few moves if bonus stages are off.
    """
    display_name = "Starting Level"
    option_the_pridelands = 0
    option_surprise_me = 1
    default = 0


class ShuffledMoves(OptionSet):
    """
    Moves that Simba has forgotten and has to find. Moves that are not in the list are known from the start.

    Climb: grab ledges, branches and bones to hang from them and pull up.
    Roar: needed to turn monkeys around and to scare enemies.
    Roll: young Simba's roll attack.
    Slash: adult Simba's claws.
    Throw: adult Simba's throw, the only way to beat Scar.
    """
    display_name = "Shuffled Moves"
    valid_keys = list(MOVES)
    default = frozenset(MOVES)


class HealthPickupChecks(DefaultOnToggle):
    """The grubs and beetles that restore health are checks. They still heal. 51 locations."""
    display_name = "Health Pickup Checks"


class CheckpointChecks(DefaultOnToggle):
    """Touching a checkpoint for the first time is a check. 11 locations."""
    display_name = "Checkpoint Checks"


class BonusStages(DefaultOnToggle):
    """
    Adds Timon and Pumbaa's four bonus stages to the level select, each with its own item. Catching 5, 10, 15, 20 and 25
    bugs in one go are checks. 20 locations.
    """
    display_name = "Bonus Stages"


class RedBeetles(Range):
    """How many Red Beetles are in the item pool. Each one makes the health meter longer."""
    display_name = "Red Beetles"
    range_start = 0
    range_end = 4
    default = 4


class BlueBeetles(Range):
    """How many Blue Beetles are in the item pool. Each one makes the roar meter longer."""
    display_name = "Blue Beetles"
    range_start = 0
    range_end = 6
    default = 6


class TrapPercentage(Range):
    """
    Percentage of filler items replaced with traps.
    Black spiders hurt a little but never kill, flies empty the roar meter, and Upside Down turns Simba over for a while.
    """
    display_name = "Trap Percentage"
    range_start = 0
    range_end = 100
    default = 10


@dataclass
class LionKingOptions(PerGameCommonOptions):
    start_inventory_from_pool: StartInventoryPool
    goal: Goal
    levels_required: LevelsRequired
    starting_level: StartingLevel
    shuffled_moves: ShuffledMoves
    health_pickup_checks: HealthPickupChecks
    checkpoint_checks: CheckpointChecks
    bonus_stages: BonusStages
    red_beetles: RedBeetles
    blue_beetles: BlueBeetles
    trap_percentage: TrapPercentage
    death_link: DeathLink


OPTION_GROUPS = [
    OptionGroup("Goal and Levels", [Goal, LevelsRequired, StartingLevel, ShuffledMoves]),
    OptionGroup("Locations", [HealthPickupChecks, CheckpointChecks, BonusStages]),
    OptionGroup("Items", [RedBeetles, BlueBeetles, TrapPercentage]),
]
