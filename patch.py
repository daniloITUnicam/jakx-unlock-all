"""Patch staged OpenGOAL 0.4.3 sources. Refuse mismatched inputs."""
import hashlib
import re
from pathlib import Path

INFO = "engine/game/game-info.gc"
SAVE = "engine/game/game-save.gc"
SHOP = "engine/ui/menu/lobby-secrets.gc"
HASHES = {
    INFO: "44239cf7082bcb49b6ad3573e79b72228353b6c91e03a1c5351e29e294743b1f",
    SAVE: "16841d5bd64da4416692bc5534e35405f8d388170ab582878eedb384613593b9",
    SHOP: "07066d981af33f0c9a961896c05772214ea9aff30299ab4a0358f182534c9646",
}

def insert(text, anchor, block):
    if text.count(anchor) != 1:
        raise ValueError(anchor)
    return text.replace(anchor, block + anchor)

def apply(staging):
    base = staging / "goal_src/jakx"
    for path, digest in HASHES.items():
        if hashlib.sha256((base / path).read_bytes()).hexdigest() != digest:
            raise ValueError("Unexpected OpenGOAL source: " + path)
    shop = (base / SHOP).read_text(encoding="utf-8")
    items = re.findall(r":price\s+([^\s]+)\s+:secret \(game-secrets ([\w-]+)\)", shop)
    flags = [name for price, name in items if price != "-1"]
    assert len(items) == shop.count(":secret (game-secrets ") and len(flags) > 30
    unlock = Path(__file__).with_name("unlock.gc").read_text(encoding="utf-8")
    unlock = unlock.replace("SHOP_FLAGS", " ".join(flags))
    info = (base / INFO).read_text(encoding="utf-8")
    info = insert(info, "(defmethod reset ((this game-info)", unlock + "\n\n")
    info = insert(info, "    (case arg0\n      (('game 'boot 'try 'life 'new-game)",
                  "    (case arg0\n      (('game 'boot 'new-game) (jakx-unlock-all! this)))\n")
    save = (base / SAVE).read_text(encoding="utf-8")
    save = insert(save, "  (label cfg-203)", "  (jakx-unlock-all! this)\n")
    (base / INFO).write_text(info, encoding="utf-8", newline="\n")
    (base / SAVE).write_text(save, encoding="utf-8", newline="\n")
    print(f"Included {len(flags)} shop flags")

