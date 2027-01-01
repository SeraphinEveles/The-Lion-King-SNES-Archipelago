import base64
import os
from typing import Any, ClassVar, TextIO

import settings
from BaseClasses import CollectionState, Item, ItemClassification as IC, LocationProgressType, Region, Tutorial
from worlds.AutoWorld import WebWorld, World

from . import bizhawk_client, sni_client  # noqa: F401, registers both clients
from .items import FILLER, ITEM_GROUPS, ITEMS, TRAPS, LionKingItem
from .locations import (BUG_STEPS, CLEAR_NEEDS, HEALTH_KINDS, LOCATION_GROUPS, LOCATIONS, PICKUPS, LionKingLocation,
                        bugs_name, clear_name)
from .names import *
from .options import OPTION_GROUPS, Goal, LionKingOptions, StartingLevel
from .rom import TOKEN_SIZE, LionKingPatch, check_rom, write_patch

LEVEL_CLEARED = "Level Cleared"
SCAR_DEFEATED = "Scar Defeated"
MIN_START_CHECKS = 5


class LionKingSettings(settings.Group):
    class RomFile(settings.SNESRomPath):
        """File name of the US SNES ROM of The Lion King"""
        description = "The Lion King (US) SNES ROM File"
        copy_to = "Lion King, The (USA).sfc"

        def browse(self, filetypes=None, **kwargs):
            return super().browse(filetypes or [("SNES ROM", [".sfc", ".smc"])], **kwargs)

        @classmethod
        def validate(cls, path: str) -> None:
            with open(path, "rb") as file:
                check_rom(file.read())

    rom_file: RomFile = RomFile(RomFile.copy_to)


class LionKingWeb(WebWorld):
    theme = "grass"
    option_groups = OPTION_GROUPS
    tutorials = [Tutorial("Multiworld Setup Guide", "How to set up The Lion King for Archipelago.", "English",
                          "setup_en.md", "setup/en", ["SeraphinEveles"])]


class LionKingWorld(World):
    """Grow from a cub into a king in the 1994 SNES platformer. Simba has lost his way and most of his moves: find the
    paths to all ten levels, learn to climb, roar and fight again, and throw Scar off Pride Rock."""
    game = GAME
    web = LionKingWeb()
    origin_region_name = "Level Select"
    options_dataclass = LionKingOptions
    options: LionKingOptions
    settings_key = "lion_king_options"
    settings: ClassVar[LionKingSettings]
    item_name_to_id = {name: data.code for name, data in ITEMS.items()}
    location_name_to_id = LOCATIONS
    item_name_groups = ITEM_GROUPS
    location_name_groups = LOCATION_GROUPS

    start_level: int
    start_items: list[str]  # given on top of the first level, if there would be too little to do without them
    token: bytes

    # ------------------------------------------------------------------ setup
    def generate_early(self) -> None:
        self.token = bytes(self.random.getrandbits(8) for _ in range(TOKEN_SIZE))
        passthrough = getattr(self.multiworld, "re_gen_passthrough", {}).get(self.game)  # Universal Tracker
        if passthrough:
            for name in ("goal", "levels_required", "health_pickup_checks", "checkpoint_checks", "bonus_stages"):
                getattr(self.options, name).value = passthrough[name]
            self.options.shuffled_moves.value = set(passthrough["shuffled_moves"])
            self.start_level = passthrough["start_level"]
            self.start_items = []
            return

        known = self.known_moves()
        if self.options.starting_level == StartingLevel.option_the_pridelands:
            self.start_level = 0
        else:
            # The Stampede has a single check, so it needs the help of a bonus stage
            self.start_level = self.random.choice(
                [level for level in range(FINAL) if self.options.bonus_stages or level != STAMPEDE])
        self.start_items = self.pick_start_items(known)
        for name in self.start_items:
            self.push_precollected(self.create_item(name))

    def pick_start_items(self, known: int) -> list[str]:
        """A bonus stage, or moves that are useful in the first level, until there are enough checks in reach."""
        names = []
        if self.options.bonus_stages and self.free_checks(self.start_level, known) < MIN_START_CHECKS:
            return [access(self.random.randrange(FIRST_BONUS, len(STAGES)))]
        while self.free_checks(self.start_level, known) < MIN_START_CHECKS:
            left = [name for name, bit in MOVES.items() if not known & bit]
            if not left:
                break
            best = max(left, key=lambda name: self.free_checks(self.start_level, known | MOVES[name]))
            names.append(best)
            known |= MOVES[best]
        return names

    def known_moves(self) -> int:
        """Moves that are not shuffled. The game gives them to the player from the start."""
        return sum(bit for name, bit in MOVES.items() if name not in self.options.shuffled_moves.value)

    def active_pickups(self) -> list:
        return [pickup for pickup in PICKUPS
                if (self.options.health_pickup_checks or pickup.kind not in HEALTH_KINDS)
                and (self.options.checkpoint_checks or pickup.kind != "checkpoint")]

    def enough(self, needs: list[int], moves: int) -> bool:
        return any(not need & ~moves for need in needs)

    def free_checks(self, level: int, known: int) -> int:
        count = sum(pickup.level == level and pickup.proven and self.enough(pickup.needs, known)
                    for pickup in self.active_pickups())
        return count + self.enough(CLEAR_NEEDS[level], known)

    # ------------------------------------------------------------------ rules
    def moves(self, state: CollectionState) -> int:
        return self.known_moves() | sum(bit for name, bit in MOVES.items() if state.has(name, self.player))

    def rule(self, needs: list[int]):
        if self.enough(needs, self.known_moves()):
            return None
        return lambda state: self.enough(needs, self.moves(state))

    def create_regions(self) -> None:
        menu = Region(self.origin_region_name, self.player, self.multiworld)
        self.multiworld.regions.append(menu)
        regions = []
        for stage in range(len(STAGES) if self.options.bonus_stages else len(LEVELS)):
            region = Region(STAGES[stage], self.player, self.multiworld)
            self.multiworld.regions.append(region)
            regions.append(region)
            if stage == self.start_level:
                rule = None
            elif stage == FINAL:
                needed = self.options.levels_required.value
                rule = (lambda state, needed=needed: state.has(LEVEL_CLEARED, self.player, needed))
            else:
                rule = (lambda state, name=access(stage): state.has(name, self.player))
            menu.connect(region, f"Play {STAGES[stage]}", rule)

        for pickup in self.active_pickups():
            self.add_location(regions[pickup.level], pickup.name, pickup.needs, pickup.proven)
        for level in range(FINAL):
            self.add_location(regions[level], clear_name(level), CLEAR_NEEDS[level])
            self.add_event(regions[level], f"{LEVELS[level]} - Cleared", LEVEL_CLEARED, CLEAR_NEEDS[level])
        self.add_event(regions[FINAL], "Pride Rock - Scar", SCAR_DEFEATED, CLEAR_NEEDS[FINAL])
        for region in regions[FIRST_BONUS:]:
            for count in BUG_STEPS:
                self.add_location(region, bugs_name(STAGES.index(region.name), count), [0])

        if self.options.goal == Goal.option_all_levels:
            self.multiworld.completion_condition[self.player] = lambda state: (
                state.has(SCAR_DEFEATED, self.player) and state.has(LEVEL_CLEARED, self.player, FINAL))
        else:
            self.multiworld.completion_condition[self.player] = lambda state: state.has(SCAR_DEFEATED, self.player)

    def add_location(self, region: Region, name: str, needs: list[int], proven: bool = True) -> None:
        location = LionKingLocation(self.player, name, LOCATIONS[name], region)
        if rule := self.rule(needs):
            location.access_rule = rule
        if not proven:
            location.progress_type = LocationProgressType.EXCLUDED
        region.locations.append(location)

    def add_event(self, region: Region, location_name: str, item_name: str, needs: list[int]) -> None:
        location = LionKingLocation(self.player, location_name, None, region)
        if rule := self.rule(needs):
            location.access_rule = rule
        location.place_locked_item(LionKingItem(item_name, IC.progression, None, self.player))
        region.locations.append(location)

    # ------------------------------------------------------------------ items
    def create_item(self, name: str) -> Item:
        return LionKingItem(name, ITEMS[name].classification, ITEMS[name].code, self.player)

    def get_filler_item_name(self) -> str:
        if self.random.randrange(100) < self.options.trap_percentage:
            return self.random.choice(TRAPS)
        return self.random.choices(list(FILLER), list(FILLER.values()))[0]

    def create_items(self) -> None:
        stages = range(len(STAGES) if self.options.bonus_stages else len(LEVELS))
        pool = [access(stage) for stage in stages if stage not in (self.start_level, FINAL)]
        pool += [name for name in MOVES if name in self.options.shuffled_moves.value]
        for name in self.start_items:
            pool.remove(name)
        pool += [RED_BEETLE] * self.options.red_beetles.value + [BLUE_BEETLE] * self.options.blue_beetles.value
        room = len(self.multiworld.get_unfilled_locations(self.player)) - len(pool)
        pool += [self.get_filler_item_name() for _ in range(room)]
        self.multiworld.itempool += map(self.create_item, pool)

    # ------------------------------------------------------------------ output
    def generate_output(self, output_directory: str) -> None:
        patch = LionKingPatch(player=self.player, player_name=self.player_name)
        write_patch(self, patch)
        patch.write(os.path.join(output_directory, f"{self.multiworld.get_out_file_name_base(self.player)}"
                                                   f"{patch.patch_file_ending}"))

    def modify_multidata(self, multidata: dict[str, Any]) -> None:
        key = base64.b64encode(self.token).decode()
        multidata["connect_names"][key] = multidata["connect_names"][self.player_name]

    def fill_slot_data(self) -> dict[str, Any]:
        return self.options.as_dict(
            "goal", "levels_required", "health_pickup_checks", "checkpoint_checks", "bonus_stages", "death_link",
        ) | {"shuffled_moves": sorted(self.options.shuffled_moves.value), "start_level": self.start_level,
             "known_moves": self.known_moves(), "version": 1}

    @staticmethod
    def interpret_slot_data(slot_data: dict[str, Any]) -> dict[str, Any]:
        return slot_data

    def write_spoiler_header(self, spoiler_handle: TextIO) -> None:
        spoiler_handle.write(f"Level At The Start:              {LEVELS[self.start_level]}\n")
