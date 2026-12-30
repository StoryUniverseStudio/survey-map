# Survey map: notes for AI agents

Three land surveys from about 1800 for Blender, drawn in brown ink and thin colour on rag paper. They are flat, rolled, curled or folded. Every place on them is invented. `README.md` explains it to people. This file covers what you need to use or change it.

## Files

| File | What it is |
|---|---|
| `Survey map - *.blend` | Six ready-made maps, at each detail level |
| `Survey map.blend` | The adjustable one, with the Paper sheet modifier |
| `maps/` | The drawings: `plat_<map>_Ink.png` and `plat_<map>_Wash.png`, at four sizes. No file uses the 8K ones yet |
| `source/draw_map.py`, `source/pen.py` | Draw the maps, and the handwriting. They need Pillow, not Blender |
| `source/build.py` | Rebuilds every `.blend` here |
| `asset.json` | The version, and which other repositories this needs. [Format](https://github.com/StoryUniverseStudio/asset-format) |

**`Survey map - Hero.blend` isn't in git.** It's attached to the GitHub release, and `release_files` in `asset.json` has the size and checksum. Run `asset_tool.py fetch` from [Asset format](https://github.com/StoryUniverseStudio/asset-format) to get it. If you rebuild, update both and attach those exact files, because a rebuilt file never has the same checksum.

## Use it from Python

```python
import bpy

with bpy.data.libraries.load("Survey map - Standard.blend", link=False) as (src, dst):
    dst.objects = ["Survey map 1, flat"]
bpy.context.scene.collection.objects.link(dst.objects[0])
```

- **Keep the `maps` folder** beside the `.blend` files. The drawings are linked. The folders listed under `open` in `asset.json` have to be beside this one too, because the paper is linked from them.
- Units are metres.

## What to rely on

- **Objects:** `Survey map 1, flat`, `Survey map 1, half rolled`, `Survey map 2, curled`, `Survey map 2, rolled`, `Survey map 3, opened folds` and `Survey map 3, rolled`. The names are the same at every level.
- **Origin:** the middle of the sheet when it's flat. X runs across, Y runs up the page, and Z = 0 is the table.
- **Size:** 559 x 457 mm. One mile is 50.8 mm.
- **UVs:** `UVMap` starts at the bottom left corner of the sheet, and 1 unit is 1 metre.
- **Ink and colour are separate pictures.** The ink is white where the pen touched, and goes into the `Ink on paper` node group from [Rag paper](https://github.com/StoryUniverseStudio/paper-rag).

## Known traps

- **The sheet's size is written twice:** `SHEET` in `draw_map.py`, and `WIDE, HIGH` in `build.py`. They have to match.
- **The ink is pale and brown on purpose.** Iron gall ink looked like that.
- **Don't use real names or places.** Every place here is made up.

## Change it

1. For the drawings, edit `source/draw_map.py` and run it with `python3`. For the paper, edit `READY_MADE` in `source/build.py`.
2. Get what it needs with `asset_tool.py fetch survey-map --build`, then run:
   ```
   blender -b --factory-startup --python-exit-code 1 -P source/build.py
   ```
3. Look at renders, close up and from a few metres away.
4. Keep object names and origins the same, because other scenes depend on them.

## Rules for changes

- Keep everything CC0. Only add textures or models that are CC0 themselves, and link each one in the readme.
- Say in the readme that AI was used, and name the model.
- Don't put personal details, private project names or folder paths in any file. Blender writes your folder path into every `.blend` it saves, so search the uncompressed file for it before committing.
- Keep each file under 100 MB, which is GitHub's limit.
- Add a line to **Versions** in the readme, change `version` in `asset.json`, and tag the release to match.
- Keep the rest of `asset.json` true. After a rebuild, set each dependency to the version you built with. If you add or remove a texture, change `sources`.
