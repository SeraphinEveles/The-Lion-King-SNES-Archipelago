from test.bases import WorldTestBase

from ..items import ITEMS
from ..client_core import message
from ..locations import CLEAR_NEEDS, LOCATIONS, PICKUPS
from ..names import *


class LionKingTestBase(WorldTestBase):
    game = GAME


class TestDefault(LionKingTestBase):
    def test_pride_rock_needs_cleared_levels(self) -> None:
        self.collect_by_name(list(MOVES))
        self.assertFalse(self.can_reach_region(LEVELS[FINAL]))
        self.collect_by_name([access(level) for level in range(1, 6)])
        self.assertTrue(self.can_reach_region(LEVELS[FINAL]))

    def test_scar_has_to_be_thrown(self) -> None:
        self.collect_all_but([THROW, "Scar Defeated"])
        self.assertTrue(self.can_reach_region(LEVELS[FINAL]))
        self.assertBeatable(False)
        self.collect_by_name(THROW)
        self.assertBeatable(True)


class TestStart(LionKingTestBase):
    run_default_tests = False

    def test_there_is_something_to_do(self) -> None:
        for bonus in (True, False):
            self.options = {"bonus_stages": bonus, "checkpoint_checks": False}
            self.world_setup()
            reachable = [location for location in self.multiworld.get_reachable_locations(self.multiworld.state, 1)
                         if location.address]
            self.assertGreaterEqual(len(reachable), 4)


class TestEverythingAtOnce(LionKingTestBase):
    options = {"goal": "all_levels", "levels_required": 9, "starting_level": "surprise_me", "trap_percentage": 100}


class TestSmall(LionKingTestBase):
    options = {"health_pickup_checks": False, "checkpoint_checks": False, "bonus_stages": False}


class TestAllMovesKnown(LionKingTestBase):
    options = {"shuffled_moves": [], "levels_required": 0, "starting_level": "surprise_me"}

    def test_beatable_from_the_start(self) -> None:
        self.assertBeatable(True)


class TestData(LionKingTestBase):
    def test_tables(self) -> None:
        self.assertEqual(len(PICKUPS), 96)
        self.assertEqual(len(LOCATIONS), len(set(LOCATIONS.values())))
        self.assertEqual(sorted(CLEAR_NEEDS), list(range(len(LEVELS))))

    def test_messages_fit_the_screen(self) -> None:
        for data in ITEMS.values():
            self.assertLessEqual(len(data.short), 15)
        text = message("Bob's Very Long Item: Name (x5)", "TO ünïcode_player")
        self.assertLessEqual(len(text), 40)
        self.assertTrue(all(len(part) <= 15 for part in text[:-1].split(b"\r")))


class TestSurpriseStart(LionKingTestBase):
    options = {"starting_level": "surprise_me", "bonus_stages": False, "health_pickup_checks": False}

    def test_not_the_stampede(self) -> None:
        for _ in range(20):
            self.world_setup()
            self.assertNotEqual(self.world.start_level, STAMPEDE)
