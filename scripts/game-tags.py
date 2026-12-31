import json
import re
from pathlib import Path

versions = json.loads(Path("supported-versions.json").read_text())["supportedGameVersions"]
if not isinstance(versions, list) or not versions or any(
    not isinstance(v, str) or not re.fullmatch(r"[0-9]+\.[0-9]+\.[0-9]+", v) for v in versions
):
    raise ValueError("Expected a non-empty list of game versions in x.y.z format")

for version in versions:
    print(f"type=raw,value=bs-{version}")
