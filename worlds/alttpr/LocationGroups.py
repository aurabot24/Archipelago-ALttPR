"""
Location groups, built at import from the Door Randomizer's vanilla tables.

Every location belongs to one zone: its vanilla dungeon or overworld district. Zones don't follow door, entrance or
overworld shuffle, just like location names don't.
* Dungeon locations go to their dungeon (Dungeons.dungeon_regions).
* Overworld locations go to the district of their overworld screen (OWEdges.OWTileDistricts),
  the same districts the randomizer uses for its hints.
* Cave locations go to the district of the cave's vanilla entrances.
* Retro mode's Take-Any caves move around every seed, so they get their own zone.
"""
import re
from collections.abc import Iterable

from . import Regions
from .ALttPDoorRandomizer import Regions as DoorRandomizerRegions
from .ALttPDoorRandomizer.BaseClasses import Region, RegionType
from .ALttPDoorRandomizer.Dungeons import dungeon_regions
from .ALttPDoorRandomizer.OWEdges import OWTileDistricts, OWTileRegions
from .ALttPDoorRandomizer.PotShuffle import key_drop_data
from .ALttPDoorRandomizer.source.overworld.EntranceShuffle2 import default_connections, mandatory_connections


light_world_zones = ["Central Hyrule", "Death Mountain", "The Desert Area", "Eastern Hyrule", "Kakariko", "Lake Hylia",
                     "Northwest Hyrule"]
dark_world_zones = ["Dark Death Mountain", "East Dark World", "Northwest Dark World", "South Dark World",
                    "The Mire Area"]
take_any_zone = "Take-Any Caves"

# Caves whose vanilla entrances lie in two districts (the hints list them in both): the district they're grouped in.
shared_cave_districts = {
    "Old Man Cave (West)": "Death Mountain",
    "Old Man Cave (East)": "Death Mountain",
    "Death Mountain Return Cave (left)": "Death Mountain",
    "Death Mountain Return Cave (right)": "Death Mountain",
    "Bonk Fairy Pool": "Central Hyrule",
}

# Every location that can hold an item: the entries without an id are events.
real_location_names = {name for name, location_id in Regions.lookup_name_to_id.items() if location_id is not None}

# The Door Randomizer's region creation is run for one throwaway player.
_PLAYER = 1


class _RegionCollector:
    """Stands in for the Door Randomizer world: its region creation only adds regions to a list."""

    regions: list[Region]
    mode: dict[int, str]
    _regions_by_name: dict[str, Region]

    def __init__(self) -> None:
        self.regions = []
        self.mode = {_PLAYER: "open"}
        self._regions_by_name = {}

    def __getattr__(self, name: str) -> None:
        # Only called for attributes this class lacks: say where to add them instead of a bare AttributeError.
        raise AttributeError(f"The Door Randomizer's region creation now reads world.{name}: "
                             f"add it to LocationGroups._RegionCollector.")

    def initialize_regions(self) -> None:
        self._regions_by_name = {region.name: region for region in self.regions}

    def get_region(self, name: str, player: int) -> Region:
        # Only used to flag crystal switches, which don't matter here.
        return self._regions_by_name[name]


def _vanilla_regions() -> dict[str, Region]:
    collector = _RegionCollector()
    DoorRandomizerRegions.create_regions(collector, _PLAYER)
    DoorRandomizerRegions.create_dungeon_regions(collector, _PLAYER)
    return {region.name: region for region in collector.regions}


def _location_regions(regions: dict[str, Region]) -> dict[str, str]:
    location_regions = {location.name: region.name for region in regions.values() for location in region.locations}
    for location_name, data in DoorRandomizerRegions.bonk_prize_table.items():
        location_regions[location_name] = data[4]

    # Pots and enemies are named after their region, e.g. "Spike Cave Pot #3" or "Mimic Cave Enemy #5"
    suffix = re.compile(r" (Enemy #\d+|Pot #\d+|Large Block)$")
    for location_name in real_location_names:
        if location_name not in location_regions and suffix.search(location_name):
            region_name = suffix.sub("", location_name)
            if region_name in regions:
                location_regions[location_name] = region_name

    return location_regions


def _overworld_districts() -> dict[str, str]:
    # Vanilla layout: no inverted world, no swapped tiles.
    # Light World screens use the first district, Dark World the second.
    districts: dict[str, str] = {}
    for owid, (alt_regions, alt_districts, default_districts) in OWTileDistricts.items():
        for offset, index in ((0x00, 0), (0x40, 1)):
            for region_name in OWTileRegions.inverse.get(owid + offset, []):
                if alt_regions and region_name in alt_regions:
                    districts[region_name] = alt_districts[index]
                else:
                    districts[region_name] = default_districts[index]

    return districts


def _cave_districts(regions: dict[str, Region], districts: dict[str, str]) -> dict[str, set[str]]:
    # Follow the vanilla entrances from the overworld into each cave, then through the cave's inner connections.
    # A cave reached from several districts keeps them all, until shared_cave_districts settles it.
    def is_overworld(region_name: str) -> bool:
        return regions[region_name].type in (RegionType.LightWorld, RegionType.DarkWorld)

    exit_parents = {exit.name: region.name for region in regions.values() for exit in region.exits}
    connections = {**default_connections, **dict(mandatory_connections)}

    cave_districts: dict[str, set[str]] = {}
    for entrance_name, target in default_connections.items():
        parent = exit_parents.get(entrance_name)
        if parent in districts and target in regions and not is_overworld(target):
            cave_districts.setdefault(target, set()).add(districts[parent])

    changed = True
    while changed:
        changed = False
        for entrance_name, target in connections.items():
            parent = exit_parents.get(entrance_name)
            if parent in cave_districts and target in regions and not is_overworld(target):
                target_districts = cave_districts.setdefault(target, set())
                if not cave_districts[parent] <= target_districts:
                    target_districts |= cave_districts[parent]
                    changed = True

    return cave_districts


def _build_zones(regions: dict[str, Region], location_regions: dict[str, str],
                 districts: dict[str, str]) -> dict[str, set[str]]:
    dungeons = {region_name: dungeon for dungeon, region_names in dungeon_regions.items()
                for region_name in region_names}
    cave_districts = _cave_districts(regions, districts)
    take_any_locations = {name for location_list in DoorRandomizerRegions.retro_shops.values()
                          for name in location_list}

    zones: dict[str, set[str]] = {}
    for location_name in real_location_names:
        region_name = location_regions.get(location_name)
        if region_name in dungeons:
            zone = dungeons[region_name]
        elif location_name in take_any_locations:
            zone = take_any_zone
        else:
            if region_name in districts:
                location_districts = {districts[region_name]}
            else:
                location_districts = cave_districts.get(region_name, set())
            if region_name in shared_cave_districts:
                zone = shared_cave_districts[region_name]
            elif len(location_districts) == 1:
                zone = next(iter(location_districts))
            else:
                # No district, or several: left out instead of failing the world's import.
                # Trackers list it ungrouped, and the tests catch it.
                continue

        zones.setdefault(zone, set()).add(location_name)

    return zones


def _real_locations(location_names: Iterable[str]) -> set[str]:
    """The given names that are real locations of this world."""
    return set(location_names) & real_location_names


_regions = _vanilla_regions()
_location_region_names = _location_regions(_regions)
_districts = _overworld_districts()
location_zones = _build_zones(_regions, _location_region_names, _districts)


def _union_of_zones(zone_names: Iterable[str]) -> set[str]:
    return {name for zone in zone_names for name in location_zones.get(zone, ())}


location_name_groups: dict[str, set[str]] = {zone: set(names) for zone, names in location_zones.items()}
location_name_groups.update({
    # Zones grouped by kind and by world, so trackers can nest them.
    "Dungeons": _union_of_zones(dungeon_regions),
    "Light World": _union_of_zones(light_world_zones),
    "Dark World": _union_of_zones(dark_world_zones),

    # Kinds of checks across every zone, mostly to exclude or prioritize them in a yaml.
    "Bosses": {name for name in real_location_names if name.endswith(" - Boss")},
    "Big Chests": {name for name in real_location_names if name.endswith(" - Big Chest")},
    "Prizes": {name for name in real_location_names if name.endswith(" - Prize")},
    # Checks on an overworld screen rather than in a cave or dungeon (NPCs and minigames outside included);
    # bonks have their own group.
    "Overworld Checks": {name for name in real_location_names if _location_region_names.get(name) in _districts}
                        - set(DoorRandomizerRegions.bonk_prize_table),
    "Shops": _real_locations(name for location_list in DoorRandomizerRegions.shop_to_location_table.values()
                             for name in location_list),
    "Bonk Drops": _real_locations(DoorRandomizerRegions.bonk_prize_table),
    "Key Drops": _real_locations(key_drop_data),
    "Pots": _real_locations(Regions.location_table_pot_items),
    "Enemy Drops": _real_locations(Regions.location_table_sprite_items),
})
