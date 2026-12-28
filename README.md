# Unlock All for Jak X

Play Jak X on OpenGOAL with Adventure at 100% as soon as the profile starts. Works with Windows x64 and OpenGOAL 0.4.3. You need your own installed copy of Jak X.

## Install from the launcher

1. In **Settings → Mods**, add this source once.

   ```text
   https://raw.githubusercontent.com/daniloITUnicam/jakx-unlock-all/main/mods.json
   ```

2. Open **Jak X → Mods → Unlock All** and select **Install**. Let the launcher compile the game.
3. Launch **Unlock All** from that page. No save import, button combination or extra program is required.

For manual installation, use **Add from File** with [UnlockAll.zip](https://github.com/daniloITUnicam/jakx-unlock-all/releases/download/v1.0.0/UnlockAll.zip). Choose one installation method.

## What changes

- All drivers, 15 vehicles, maximum tuning and vehicle parts.
- Tracks and events, gold medals and four gold Grand Prix trophies.
- Story scenes and all 38 shop entries. Optional effects stay under your control in Secrets.

The launcher uses a separate mod profile. Starting a new game or loading a save in this mod applies the unlocks again. Autosaves can retain them in that profile. Use the regular Jak X Play button to return to your original progress. Intended for offline play.

## Build and test

Run these commands from the repository with Python 3.10+ and the official Windows 0.4.3 tools installed via the launcher.

```powershell
python build.py
python test_package.py dist/UnlockAll.zip
```

Use `--tools` with the folder containing `gk.exe` to select an installation manually. The builder checks three source hashes and patches private copies. Disc files, saves and compiled game data stay outside the package.

## Credits

Unofficial mod for [OpenGOAL](https://github.com/open-goal/jak-project/releases/tag/v0.4.3). The Windows release includes unmodified OpenGOAL tools and shared FFmpeg libraries. See [NOTICE.md](NOTICE.md), [OpenGOAL license](LICENSE-OpenGOAL) and [FFmpeg license](LICENSE-FFmpeg). The [release](https://github.com/daniloITUnicam/jakx-unlock-all/releases/tag/v1.0.0) includes the FFmpeg source and build recipe.
