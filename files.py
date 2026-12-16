import os
from pathlib import Path


def find_steam_user_id():
    steam_roots = [
        Path(r"C:\Program Files (x86)\Steam"),
        Path(r"C:\Program Files\Steam"),
    ]
    for steam_root in steam_roots:
        userdata = steam_root / "userdata"
        if not userdata.exists():
            continue
        candidates = sorted((p for p in userdata.iterdir() if p.is_dir()), key=lambda p: p.name)
        if candidates:
            return candidates[0].name
    return None


def find_cs2_setting_file():
    steam_id = find_steam_user_id()
    if steam_id is None:
        return None

    cfg_candidates = [
        Path(rf"C:\Program Files (x86)\Steam\userdata\{steam_id}\730\local\cfg"),
        Path(rf"C:\Program Files\Steam\userdata\{steam_id}\730\local\cfg"),
    ]
    for cfg_folder in cfg_candidates:
        if not cfg_folder.exists():
            continue
        matches = sorted(cfg_folder.glob("cs2_user_convars*.vcfg"))
        if matches:
            return matches[0]
    return None


def gamestateinfo():
    gamestate_integration_location = (
        r"C:\Program Files (x86)\Steam\steamapps\common\Counter-Strike Global Offensive\game\csgo\cfg\gamestate_integration_python.cfg"
    )
    if not os.path.exists(gamestate_integration_location):
        os.makedirs(os.path.dirname(gamestate_integration_location), exist_ok=True)
        with open(gamestate_integration_location, "w", encoding="utf-8") as f:
            f.write('''"PythonGSI"
    {
    "uri" "http://127.0.0.1:3000/gsi"
    "timeout" "5.0"
    "buffer" "0.1"
    "throttle" "0.1"
    "heartbeat" "30.0"

    "data"
    {
        "provider" "1"
        "map" "1"
        "round" "1"
        "player_id" "1"
        "player_state" "1"
        "player_weapons" "1"
        "player_match_stats" "1"
        "player_position" "1"
        "allplayers_id" "1"
        "allplayers_state" "1"
        "allplayers_weapons" "1"
        "allplayers_position" "1"
    }
    }''')


def game_setting():
    setting_location = find_cs2_setting_file()
    if setting_location is None:
        return 1.0, "Player"

    convars = {}
    with open(setting_location, "r", encoding="utf-8") as f:
        for line in f:
            parts = line.split('"')
            if len(parts) >= 4:
                convars[parts[1]] = parts[3]

    mouse_sensitivity = float(convars.get("sensitivity", 1.0))
    name = convars.get("name", "Player")
    return mouse_sensitivity, name


gamestateinfo()