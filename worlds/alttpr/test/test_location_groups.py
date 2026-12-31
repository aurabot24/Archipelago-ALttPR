from collections import Counter
from unittest import TestCase

from ..ALttPDoorRandomizer.Dungeons import dungeon_regions
from ..LocationGroups import (dark_world_zones, light_world_zones, location_name_groups,
                              location_zones, real_location_names, shared_cave_districts, take_any_zone)
from ..World import ALttPRWorld


class TestLocationZones(TestCase):
    def test_every_location_is_in_one_zone(self):
        # If this fails, a location's region wasn't found, or its cave is entered from two districts:
        # check LocationGroups._build_zones, or add the cave to LocationGroups.shared_cave_districts.
        zone_counts = Counter(name for names in location_zones.values() for name in names)

        self.assertEqual(set(), real_location_names - set(zone_counts), "Locations missing from every zone")
        self.assertEqual(set(), set(zone_counts) - real_location_names, "Zones list locations that don't exist")
        self.assertEqual({}, {name: count for name, count in zone_counts.items() if count > 1},
                         "Locations in more than one zone")

    def test_every_district_is_in_one_world(self):
        districts = set(light_world_zones) | set(dark_world_zones)
        self.assertEqual(set(), set(light_world_zones) & set(dark_world_zones))
        self.assertEqual(set(), districts - set(location_zones), "Light/Dark World lists a zone that doesn't exist")

        dungeons_and_others = set(location_zones) - districts
        self.assertEqual(set(dungeon_regions) | {take_any_zone}, dungeons_and_others)

    def test_shared_caves_go_to_a_light_or_dark_world_district(self):
        for cave, district in shared_cave_districts.items():
            self.assertIn(district, light_world_zones + dark_world_zones, cave)

    def test_world_uses_the_groups(self):
        for group_name, location_names in location_name_groups.items():
            self.assertEqual(frozenset(location_names), ALttPRWorld.location_name_groups[group_name])
