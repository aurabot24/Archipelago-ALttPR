import math
import typing

from test.param import classvar_matrix
from .bases import ALttPRTestBaseNoDefaultTests


class TestTriforceTotalBaseSettings(ALttPRTestBaseNoDefaultTests):
    options = {
        "goal": "triforcehunt",
        "triforce_hunt_goal": 100,
        "triforce_hunt_total": 100,
    }

    def test_max_triforce_pieces_base_settings(self):
        assert self.world.door_rando_world.treasure_hunt_count[1] == 100
        assert self.world.door_rando_world.treasure_hunt_total[1] == 100


class TestTriforceTotalBaseSettingsClamped(ALttPRTestBaseNoDefaultTests):
    options = {
        "goal": "triforcehunt",
        "triforce_hunt_goal": 100,
        "triforce_hunt_total": 200,
    }

    def test_max_triforce_pieces_base_settings_clamped(self):
        assert self.world.door_rando_world.treasure_hunt_count[1] == 50
        assert self.world.door_rando_world.treasure_hunt_total[1] == 100


# This tests the maximum number of triforce pieces allowed with different settings,
# and whether the total is correctly clamped down if it's too high.
# The info passed in is Shopsanity, Pottery, Enemy Drop Shuffle, and total Triforce Pieces.
# @classvar_matrix(triforce_info=[
#     (False, "none", "none", 100),  # Default settings
#     (True, "none", "none", 124),  # Shopsanity
#     (False, "cave", "none", 244),  # Cave pots
#     (True, "cave", "none", 268),  # Cave pots + shopsanity
#     (False, "dungeon", "none", 739),  # Dungeon pots
#     (True, "dungeon", "none", 763),  # Dungeon pots + shopsanity
#     (False, "lottery", "none", 850),  # Pottery Lottery
#     (True, "lottery", "none", 850),  # Pottery Lottery + shopsanity
#     (False, "none", "underworld", 814),  # Underworld drop
#     (True, "none", "underworld", 838),  # Underworld drop + shopsanity
#     (False, "cave", "underworld", 850),  # Underworld drop + cave pots
#     (True, "cave", "underworld", 850),  # Underworld drop + cave pots + shopsanity
#     (False, "dungeon", "underworld", 850),  # Underworld drop + dungeon pots
#     (True, "dungeon", "underworld", 850),  # Underworld drop + dungeon pots + shopsanity
#     (False, "lottery", "underworld", 850),  # Underworld drop + pottery lottery
#     (True, "lottery", "underworld", 850),  # Underworld drop + pottery lottery + shopsanity
# ])
class TestTriforceGoal(ALttPRTestBaseNoDefaultTests):
    auto_construct = False
    options = {
        "goal": "triforcehunt",
    }
    triforce_info = [
     (False, "none", "none", 100),  # Default settings
     (True, "none", "none", 124),  # Shopsanity
     (False, "cave", "none", 244),  # Cave pots
     (True, "cave", "none", 268),  # Cave pots + shopsanity
     (False, "dungeon", "none", 739),  # Dungeon pots
     (True, "dungeon", "none", 763),  # Dungeon pots + shopsanity
     (False, "lottery", "none", 850),  # Pottery Lottery
     (True, "lottery", "none", 850),  # Pottery Lottery + shopsanity
     (False, "none", "underworld", 814),  # Underworld drop
     (True, "none", "underworld", 838),  # Underworld drop + shopsanity
     (False, "cave", "underworld", 850),  # Underworld drop + cave pots
     (True, "cave", "underworld", 850),  # Underworld drop + cave pots + shopsanity
     (False, "dungeon", "underworld", 850),  # Underworld drop + dungeon pots
     (True, "dungeon", "underworld", 850),  # Underworld drop + dungeon pots + shopsanity
     (False, "lottery", "underworld", 850),  # Underworld drop + pottery lottery
     (True, "lottery", "underworld", 850),  # Underworld drop + pottery lottery + shopsanity
    ]

    def test_triforce_goal(self):
        for info in self.triforce_info:
            with self.subTest(info=info):
                triforce_hunt_goal = math.floor(info[3] / 2)
                triforce_hunt_total = info[3]
                self.options["shopsanity"] = info[0]
                self.options["potsanity"] = info[1]
                self.options["enemy_drop_shuffle"] = info[2]
                self.options["triforce_hunt_goal"] = triforce_hunt_goal
                self.options["triforce_hunt_total"] = triforce_hunt_total

                self.world_setup()
                assert self.world.door_rando_world.treasure_hunt_count[1] == triforce_hunt_goal
                assert self.world.door_rando_world.treasure_hunt_total[1] == triforce_hunt_total

                if triforce_hunt_total < 850:
                    self.options["bombless_start"] = True
                    self.world_setup()
                    assert self.world.door_rando_world.treasure_hunt_count[1] == triforce_hunt_goal - 1
                    assert self.world.door_rando_world.treasure_hunt_total[1] == triforce_hunt_total - 2
                    self.options["bombless_start"] = False

                    self.options["goal"] = "trinity"
                    self.world_setup()
                    assert self.world.door_rando_world.treasure_hunt_count[1] == triforce_hunt_goal - 1
                    assert self.world.door_rando_world.treasure_hunt_total[1] == triforce_hunt_total - 1
                    self.options["goal"] = "triforcehunt"

                    self.options["triforce_hunt_goal"] = triforce_hunt_goal + 1
                    self.options["triforce_hunt_total"] = triforce_hunt_total + 1
                    self.world_setup()
                    assert self.world.door_rando_world.treasure_hunt_count[1] == triforce_hunt_goal
                    assert self.world.door_rando_world.treasure_hunt_total[1] == triforce_hunt_total

                if triforce_hunt_total <= 425:
                    self.options["triforce_hunt_goal"] = triforce_hunt_goal * 2
                    self.options["triforce_hunt_total"] = triforce_hunt_total * 2
                    self.world_setup()
                    assert self.world.door_rando_world.treasure_hunt_count[1] == triforce_hunt_goal
                    assert self.world.door_rando_world.treasure_hunt_total[1] == triforce_hunt_total


class TestTriforceGoalWithExtraKeys(ALttPRTestBaseNoDefaultTests):
    # Extra keys for door shuffle can throw off the number of triforce pieces allowed
    options = {
        "goal": "triforcehunt",
        "triforce_hunt_goal": 50,
        "triforce_hunt_total": 100,
        "door_shuffle": "basic",
        "extra_keys": 40,
    }

    def test_triforce_goal_with_extra_keys(self):
        # Conservatively reducing the triforce pieces by (40% of keys) + 13, in case every dungeon rounds unfavorably,
        # plus 4 for HC/CT map/compass/big key
        assert self.world.door_rando_world.treasure_hunt_count[1] == 29
        assert self.world.door_rando_world.treasure_hunt_total[1] == 59


class TestKeyDropOverridesNoPottery(ALttPRTestBaseNoDefaultTests):
    options = {
        "key_drop_shuffle": True,
        "pot_shuffle": "none",
    }

    def test_key_drop_overrides_no_pottery(self):
        assert self.world.door_rando_world.pottery[1] == "keys"


class TestKeyDropOverridesCavePottery(ALttPRTestBaseNoDefaultTests):
    options = {
        "key_drop_shuffle": True,
        "potsanity": "cave",
    }

    def test_key_drop_overrides_cave_pottery(self):
        assert self.world.door_rando_world.pottery[1] == "cavekeys"

class TestCavePotteryWithoutKeyDrop(ALttPRTestBaseNoDefaultTests):
    options = {
        "potsanity": "cave",
    }

    def test_cave_pottery_without_key_drop(self):
        assert self.world.door_rando_world.pottery[1] == "cave"


class TestKeyDropAndNoSwordWithNoEnemyDropShuffle(ALttPRTestBaseNoDefaultTests):
    options = {
        "key_drop_shuffle": True,
        "enemy_drop_shuffle": "none",
    }

    def test_key_drop_overrides_no_enemy_drop(self):
        assert self.world.door_rando_world.dropshuffle[1] == "keys"
        assert len(self.world.door_rando_world.precollected_items) == 0
        assert self.world.door_rando_world.dungeon_counters[1] == "pickup"


num_cave_keys = 144
num_dungeon_keys = 658
num_pot_keys = 19

class TestPotteryCaveShuffle(ALttPRTestBaseNoDefaultTests):
    options = {
        "potsanity": "cave",
    }

    def test_pottery_cave_shuffle(self):
        assert len([location for location in self.world.get_locations() if location.address]) == 216 + num_cave_keys


class TestPotteryCaveKeysShuffle(ALttPRTestBaseNoDefaultTests):
    options = {
        "potsanity": "cavekeys",
    }

    def test_pottery_cave_keys_shuffle(self):
        assert len([location for location in self.world.get_locations() if location.address]) == 216 + num_cave_keys + num_pot_keys


class TestPotteryDungeonShuffle(ALttPRTestBaseNoDefaultTests):
    options = {
        "potsanity": "dungeon",
    }

    def test_pottery_dungeon_shuffle(self):
        assert len([location for location in self.world.get_locations() if location.address]) == 216 + num_dungeon_keys


class TestPotteryLotteryShuffle(ALttPRTestBaseNoDefaultTests):
    options = {
        "potsanity": "lottery",
    }

    def test_pottery_lottery_shuffle(self):
        assert len([location for location in self.world.get_locations() if location.address]) == 216 + num_cave_keys + num_dungeon_keys


class TestEnemyDropShuffleUnderworld(ALttPRTestBaseNoDefaultTests):
    options = {
        "enemy_drop_shuffle": "underworld",
    }

    def test_enemy_drop_shuffle_underworld(self):
        assert self.world.door_rando_world.dropshuffle[1] == "underworld"
        assert len(self.world.door_rando_world.precollected_items) == 0
        assert self.world.door_rando_world.dungeon_counters[1] == "on"


class TestBosshuntTwelveWithoutAgasClampedDown(ALttPRTestBaseNoDefaultTests):
    options = {
        "goal": "bosshunt",
        "bosses_needed_for_ganon": 12,
        "bosshunt_include_aga": "false",
    }

    def test_bosshunt_twelve_without_agas_clamped_down(self):
        assert self.world.door_rando_world.bosses_ganon[1] == 10


class TestBosshuntElevenWithoutAgasClampedDown(ALttPRTestBaseNoDefaultTests):
    options = {
        "goal": "bosshunt",
        "bosses_needed_for_ganon": 11,
        "bosshunt_include_aga": "false",
    }

    def test_bosshunt_eleven_without_agas_clamped_down(self):
        assert self.world.door_rando_world.bosses_ganon[1] == 9