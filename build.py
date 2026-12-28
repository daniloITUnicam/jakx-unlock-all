"""Build the Windows OpenGOAL Launcher archive from clean official tools."""
from pathlib import Path
import argparse
import os
import json
import tempfile
import zipfile
import patch

HERE = Path(__file__).resolve().parent
TOOLS = ["extractor.exe", "goalc.exe", "gk.exe", "avcodec-63.dll", "avformat-63.dll", "avutil-61.dll"]
ROOTS = ["goal_src", "decompiler/config", "game/assets", "game/graphics", "launcher"]


def installed():
    config = Path(os.environ["APPDATA"]) / "OpenGOAL-Launcher/settings.json"
    cfg = json.loads(config.read_text(encoding="utf-8"))
    return Path(cfg["installationDir"]) / "versions/official" / cfg["activeVersion"]


def build(version, dest):
    version = version.resolve()
    data = version / "data"
    if not all((version / exe).is_file() for exe in TOOLS):
        raise SystemExit("Select a clean Windows x64 OpenGOAL toolchain.")
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as temp:
        staging = Path(temp)
        for name in patch.HASHES:
            rel = Path("goal_src/jakx") / name
            (staging / rel).parent.mkdir(parents=True, exist_ok=True)
            (staging / rel).write_bytes((data / rel).read_bytes())
        patch.apply(staging)
        with zipfile.ZipFile(dest, "w", zipfile.ZIP_DEFLATED, compresslevel=4) as archive:
            for name in TOOLS:
                archive.write(version / name, name)
            archive.write(HERE / "LICENSE-OpenGOAL", "LICENSE-OpenGOAL")
            archive.write(HERE / "LICENSE-FFmpeg", "LICENSE-FFmpeg")
            archive.write(HERE / "NOTICE.md", "NOTICE.md")
            # Jak X's project-lib.gp compiles three shared sources from Jak 1.
            for name in ["pckernel-h.gc", "pckernel-common.gc", "debug/pc-debug-common.gc"]:
                rel = "goal_src/jak1/pc/" + name
                archive.write(data / rel, "data/" + rel)
            for folder in ROOTS:
                for file in sorted((data / folder).rglob("*")):
                    if not file.is_file():
                        continue
                    rel = file.relative_to(data)
                    if any(part in {"jak1", "jak2", "jak3", "user", "__pycache__", ".git"} for part in rel.parts):
                        continue
                    if file.suffix.lower() not in {
                        ".gc", ".gs", ".gp", ".gd", ".json", ".jsonc", ".png",
                        ".vert", ".frag", ".ttf", ".txt", ".xd3", ".sql"
                    }:
                        continue
                    replacement = staging / rel
                    archive.write(replacement if replacement.exists() else file, "data/" + rel.as_posix())
            for directory in ["data/log/", "data/custom_assets/", "data/goal_src/user/"]:
                archive.writestr(directory, b"")
    with zipfile.ZipFile(dest) as z:
        if z.testzip() is not None:
            raise RuntimeError("Archive verification failed")
    print(dest.resolve())


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--tools", type=Path, help="Official version folder with gk.exe and data/")
    cli.add_argument("--out", type=Path, default=HERE / "dist/UnlockAll.zip")
    args = cli.parse_args()
    build(args.tools or installed(), args.out)

