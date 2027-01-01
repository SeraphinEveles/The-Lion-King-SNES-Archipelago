"""
Writes the PopTracker pack's JSON files and scripts/data.lua from the world's data, so both always agree.

    python tools/make_tracker.py

Run it after changing worlds/lion_king/data/logic.json. Needs an Archipelago source checkout on PYTHONPATH.
"""
import importlib.util
import json
import sys
import types
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PACK = ROOT / "poptracker"


def load_world_data():
    """Imports names, items and locations without the rest of the world."""
    package = types.ModuleType("lion_king")
    package.__path__ = [str(ROOT / "worlds" / "lion_king")]
    package.__spec__ = importlib.util.spec_from_file_location(
        "lion_king", ROOT / "worlds" / "lion_king" / "names.py", submodule_search_locations=package.__path__)
    package.__file__ = str(ROOT / "worlds" / "lion_king" / "__init__.py")
    sys.modules["lion_king"] = package
    import lion_king.items
    import lion_king.locations
    import lion_king.names
    return lion_king.names, lion_king.items, lion_king.locations


names, items, locations = load_world_data()
LAYOUT = json.loads((ROOT / "tools" / "map_layout.json").read_text())
MOVE_CODES = {name: name.lower() for name in names.MOVES}
SHORT = ["Pridelands", "Can't Wait", "Graveyard", "Stampede", "Exile", "Hakuna Matata", "Destiny", "Be Prepared", "Return",
         "Pride Rock"]


def save(path: str, data) -> None:
    (PACK / path).write_text(json.dumps(data, indent=1) + "\n", encoding="utf-8", newline="\n")


def rules(stage: int, needs: list[int]) -> list[str]:
    start = "$pride_rock" if stage == names.FINAL else f"level{stage}"
    return [",".join([start] + [MOVE_CODES[name] for name, bit in names.MOVES.items() if need & bit]) for need in needs]


def on_map(level: int, x: int, y: int) -> dict:
    layout = LAYOUT["levels"][str(level)]
    if "step_x" in layout:
        row, x = divmod(x, layout["step_x"])
        y += row * layout["row"]
    elif "step_y" in layout:
        column, y = divmod(y, layout["step_y"])
        x += column * layout["col"]
    return {"map": f"level{level}", "x": x, "y": y}


def chest(kind: str) -> dict:
    return {"chest_unopened_img": f"images/checks/{kind}.png", "chest_opened_img": f"images/checks/{kind}_done.png"}


codes: dict[int, str] = {}


def location(stage: int, code: int, kind: str, needs: list[int], spots: list[dict], visible: str = "") -> dict:
    full = next(name for name, value in locations.LOCATIONS.items() if value == code)
    short = full.split(": ", 1)[1]
    codes[code] = f"@{names.STAGES[stage]}/{short}/Check"
    result = {"name": short, **chest(kind), "access_rules": rules(stage, needs), "map_locations": spots,
              "sections": [{"name": "Check", "item_count": 1}]}
    if visible:
        result["visibility_rules"] = [visible]
    return result


# ---- locations
positions = json.loads((ROOT / "worlds" / "lion_king" / "data" / "logic.json").read_text())["pickups"]
tree = []
for stage, stage_name in enumerate(names.STAGES):
    children = []
    card_x, card_y = LAYOUT["cards"][str(stage)]
    for pickup, entry in zip(locations.PICKUPS, positions):
        if pickup.level != stage:
            continue
        x, y = entry["x"], entry["y"]
        if pickup.kind == "checkpoint":
            x, y = max(0, x - 30), y - 42
        visible = "health_checks" if pickup.kind in locations.HEALTH_KINDS else \
            "checkpoint_checks" if pickup.kind == "checkpoint" else ""
        children.append(location(stage, locations.PICKUP_BASE + pickup.index, pickup.kind, pickup.needs,
                                 [on_map(stage, x, y)], visible))
    if stage < names.FINAL:
        children.append(location(stage, locations.CLEAR_BASE + stage, "clear", locations.CLEAR_NEEDS[stage],
                                 [{"map": "levels", "x": card_x + 137, "y": card_y + 267}]))
    for i, count in enumerate(locations.BUG_STEPS if stage >= names.FIRST_BONUS else ()):
        children.append(location(stage, locations.bugs_id(stage, count), "bugs", [0],
                                 [{"map": "levels", "x": card_x + 57 + i * 40, "y": card_y + 267}], "bonus_stages"))
    tree.append({"name": stage_name, "children": children})
tree[names.FINAL]["children"].append({
    "name": "Scar", **chest("clear"), "access_rules": rules(names.FINAL, locations.CLEAR_NEEDS[names.FINAL]),
    "map_locations": [{"map": "levels", "x": LAYOUT["cards"]["9"][0] + 137, "y": LAYOUT["cards"]["9"][1] + 267}],
    "sections": [{"name": "Goal", "item_count": 1}]})
save("locations/locations.json", tree)

# ---- maps
maps = [{"name": "levels", "location_size": 26, "location_border_thickness": 2, "location_shape": "rect",
         "img": "images/maps/levels.png"}]
for level, layout in LAYOUT["levels"].items():
    size = round(max(layout["size"]) / 56)
    maps.append({"name": f"level{level}", "location_size": size, "location_border_thickness": max(2, size // 10),
                 "location_shape": "rect", "img": f"images/maps/level{level}.png"})
save("maps/maps.json", maps)

# ---- items
pack_items = [{"name": name, "type": "toggle", "img": f"images/items/{code}.png", "codes": code}
              for name, code in MOVE_CODES.items()]
pack_items += [{"name": names.access(stage), "type": "toggle", "img": f"images/items/level{stage}.png",
                "codes": f"level{stage}"} for stage in range(len(names.STAGES)) if stage != names.FINAL]
pack_items += [
    {"name": "Red Beetles", "type": "consumable", "img": "images/items/red.png", "codes": "red", "max_quantity": 4},
    {"name": "Blue Beetles", "type": "consumable", "img": "images/items/blue.png", "codes": "blue", "max_quantity": 6},
    {"name": "Levels cleared", "type": "consumable", "img": "images/checks/clear.png", "codes": "cleared",
     "max_quantity": 9},
    {"name": "Levels needed for Pride Rock", "type": "consumable", "img": "images/items/level9.png", "codes": "needed",
     "initial_quantity": 6, "min_quantity": 0, "max_quantity": 9},
    {"name": "Health pickups are checks", "type": "toggle", "img": "images/checks/grub.png", "codes": "health_checks",
     "initial_active_state": True},
    {"name": "Checkpoints are checks", "type": "toggle", "img": "images/checks/checkpoint.png",
     "codes": "checkpoint_checks", "initial_active_state": True},
    {"name": "Bonus stages are checks", "type": "toggle", "img": "images/checks/bugs.png", "codes": "bonus_stages",
     "initial_active_state": True},
    {"name": "Goal: clear all levels", "type": "toggle", "img": "images/items/all_levels.png", "codes": "all_levels"},
]
save("items/items.json", pack_items)

# ---- layout


def group(header: str, size: str, rows: list[list[str]]) -> dict:
    return {"type": "group", "header": header, "content": {
        "type": "itemgrid", "item_size": size, "item_margin": "3,3", "h_alignment": "center", "rows": rows}}


def tab(title: str, map_name: str) -> dict:
    return {"title": title, "content": {"type": "map", "maps": [map_name]}}


sidebar = [
    group("Moves", "52,52", [list(MOVE_CODES.values())]),
    group("Levels", "72,48", [["level0", "level1", "level2"], ["level3", "level4", "level5"],
                              ["level6", "level7", "level8"]]),
    group("Bonus Stages", "60,40", [["level10", "level11", "level12", "level13"]]),
    group("Upgrades", "44,44", [["red", "blue"]]),
    group("Pride Rock", "60,44", [["cleared", "needed"]]),
    group("Seed Options", "34,34", [["health_checks", "checkpoint_checks", "bonus_stages", "all_levels"]]),
    {"type": "group", "header": "Pinned", "content": {"type": "recentpins", "style": "wrapped", "compact": True}},
]
save("layouts/tracker.json", {"tracker_default": {"type": "container", "background": "#1c1024", "content": {
    "type": "dock", "content": [
        {"type": "array", "dock": "left", "orientation": "vertical", "content": sidebar},
        {"type": "tabbed", "tabs": [tab("Levels", "levels")] + [
            tab(SHORT[int(level)], f"level{level}") for level in LAYOUT["levels"]]},
    ]}}})

# ---- data for the scripts
lua = ["-- written by tools/make_tracker.py", "ITEM_CODES = {"]
for name, data in items.ITEMS.items():
    stage = data.code - 1
    code = MOVE_CODES.get(name) or {names.RED_BEETLE: "red", names.BLUE_BEETLE: "blue"}.get(name) \
        or (f"level{stage}" if 0 <= stage < len(names.STAGES) else None)
    if code:
        lua.append(f'  [{data.code}] = "{code}",')
lua += ["}", "LOCATION_CODES = {"]
lua += [f'  [{code}] = "{path}",' for code, path in sorted(codes.items())]
lua += ["}", "CLEAR_IDS = { " + ", ".join(f"[{locations.CLEAR_BASE + i}] = true" for i in range(names.FINAL)) + " }",
        "-- sets of moves that are enough to clear each level: 1 climb, 2 roar, 4 roll, 8 slash, 16 throw", "CLEAR_NEEDS = {"]
lua += [f"  [{level}] = {{ {', '.join(map(str, needs))} }}," for level, needs in sorted(locations.CLEAR_NEEDS.items())]
tabs = ", ".join(f'[{int(level)}] = "{SHORT[int(level)]}"' for level in LAYOUT["levels"])
lua += ["}", f"TABS = {{ {tabs} }}", ""]
(PACK / "scripts" / "data.lua").write_text("\n".join(lua), encoding="utf-8", newline="\n")
print(len(codes), "locations,", len(pack_items), "items")
