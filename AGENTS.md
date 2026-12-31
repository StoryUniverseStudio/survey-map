# Survey map: notes for AI agents

Three land surveys from about 1800 for Blender, drawn in brown ink and thin colour on rag paper. They are flat, rolled, curled or folded. Every place on them is invented. `README.md` explains it to people.

**Read the [shared guide](https://github.com/StoryUniverseStudio/asset-format/blob/main/AGENT_GUIDE.md) first.** It covers getting, linking, changing and releasing any of our assets. This file covers only what is special about this one.

## Files

| File | What it is |
|---|---|
| `Survey map.blend` | The adjustable one, with the Paper sheet modifier |
| `maps/` | The drawings: `plat_<map>_Ink.png` and `plat_<map>_Wash.png`, at four sizes. No file uses the 8K ones yet |
| `asset.json` | The version, and which other repositories this needs. [Format](https://github.com/StoryUniverseStudio/asset-format) |

## Use it from Python

```python
import bpy

with bpy.data.libraries.load("Survey map.blend", link=False) as (src, dst):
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

- **The sheet's size is written twice:** `SHEET` in `draw_map.py`, and `WIDE, HIGH` in `make.py`. They have to match.
- **The ink is pale and brown on purpose.** Iron gall ink looked like that.
- **Don't use real names or places.** Every place here is made up.

## Change it

The drawings come from `survey-map/draw_map.py` in Asset authoring. Run it first if you change them.

The script is `survey-map/make.py` in [Asset authoring](https://github.com/StoryUniverseStudio/asset-authoring). Change it there, make the Blender file again with its `build.py`, then follow the shared guide. Common sizes are `presets` in `asset.json`. Look at it close up and from a few metres away, at all three detail levels.
