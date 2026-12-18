import vdf
import shutil
from pathlib import Path


steam_paths = Path(r"C:\Program Files (x86)\Steam\config\loginusers.vdf"), Path(r"C:\Program Files\Steam\config\loginusers.vdf")
steam_loginuser_data = None
steam_id = None
gsi_source = Path(__file__).parent / "gamestate_integration_GSI.cfg"


for steam_path in steam_paths:
    try:
        with open(steam_path, encoding = "utf-8") as f:
            steam_loginuser_data = vdf.load(f)
            break
    except FileNotFoundError:
        pass

if steam_loginuser_data is None:
    raise LookupError("No Steam installation found!")
else:
    users = steam_loginuser_data["users"]
    if not users:
        raise LookupError("No Steam accounts found!")
    for steam_id, data in users.items():
        if data.get("AutoLogin") == "1":
            break
    else:
        steam_id = next(iter(users))

steam_root = steam_path.parent.parent

cs2_cfg_location = steam_root / "userdata" / steam_id / "730" / "local" / "cfg"
cs2_cfg_location.mkdir(parents = True, exist_ok = True)
gsi_destination = cs2_cfg_location / "gamestate_integration_GSI.cfg"

if not gsi_source.is_file():
    raise FileNotFoundError("Did not find the original GSI file.")
if gsi_destination.exists():
    print("GSI file already exists!")
else:
    try:
        shutil.copy2(gsi_source, gsi_destination)
        if gsi_destination.is_file() and gsi_source.read_bytes() == gsi_destination.read_bytes():
            print("Successfully installed GSI")
        else:
            raise IOError("GSI file verification failed!")
    except PermissionError:
        raise PermissionError("Could not install GSI!")
