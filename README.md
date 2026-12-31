# Survey map

Three land surveys from about 1800 for Blender, drawn in brown ink and thin colour on rag paper. They are flat, rolled, curled or folded. Every place on them is invented.

![An open map and two rolled ones](images/preview.jpg)

- **Drawn like the real ones:** each shows one township of 36 squares, called sections, with rivers, hills, notes and a table of acres
- **16K drawings** for close-ups, with the ink and the colour in separate pictures
- **Your own maps:** the script that draws them is included, with its own handwriting
- **Three detail levels:** for 4K close-ups, normal shots and backgrounds
- **CC0:** free for anything, with no credit needed

## Quick start

The paper comes from other repositories, so those folders have to sit beside this one. This gets everything, at the right versions:

```
git clone https://github.com/StoryUniverseStudio/asset-format
git clone https://github.com/StoryUniverseStudio/survey-map
python3 asset-format/asset_tool.py fetch survey-map
```

Then append the map you want from `Survey map.blend`. Keep the `maps` folder beside the files, because the drawings are linked:

| File | Drawings | For |
|---|---|---|
| `Survey map.blend` | 16K | Close-ups. It also has six sheets of paper, ready to append |
| `Survey map - 4K.blend` | 4K | Normal shots. Only the materials |
| `Survey map - 1K.blend` | 1K | Backgrounds. Only the materials |

| Map | Shape |
|---|---|
| **Survey map 1** | Flat, or half rolled |
| **Survey map 2** | Curled, or rolled |
| **Survey map 3** | Opened folds, or rolled |

Each sheet is adjustable. Its modifier is [Paper sheet](https://github.com/StoryUniverseStudio/paper-sheet), so it can be rolled, curled and folded in other ways.

Made and tested in Blender 5.3. Older versions haven't been tested.

![Handwriting and hills, close up](images/close-up.jpg)

![Curled, and half rolled](images/curl.jpg)

![Opened out after being folded](images/folds.jpg)

## Drawing your own

`draw_map.py` in [Asset authoring](https://github.com/StoryUniverseStudio/asset-authoring) draws every map again. It needs [Pillow](https://python-pillow.org/). Names, rivers and hills are near the end of that file, and the handwriting is in `pen.py`. Then run `build.py` there.

**How accurate it is:** maps 1 and 2 number their sections back and forth, as American surveys did from 1796. Map 3 uses the older way, from 1785. Two inches to a mile is an estimate, because no source for the scale was found.

## Changing the design

You don't need any scripts to use this. The one that makes the Blender file is in [Asset authoring](https://github.com/StoryUniverseStudio/asset-authoring), with those for our other assets.

Notes for AI agents are in [AGENTS.md](AGENTS.md). The version and other details are in [asset.json](asset.json), in a [format](https://github.com/StoryUniverseStudio/asset-format) that programs can read.

## Textures

None from other people are in this repository. The maps were drawn by the script here. The table in the pictures is [Wooden board](https://github.com/StoryUniverseStudio/wooden-board) with [Aged pine](https://github.com/StoryUniverseStudio/wood-pine-aged), which use the textures below.

They were made by [ambientCG](https://ambientcg.com/) and released under CC0. No credit is required, but they deserve it.

| Used for | Texture | Original | Also listed at | Download used |
|---|---|---|---|---|
| Pine boards | Wood 098 | [ambientCG](https://ambientcg.com/a/Wood098) | [CC0 Textures](https://cc0-textures.com/t/cc0t-wood-098) | [8K JPG](https://ambientcg.com/get?file=Wood098_8K-JPG.zip) |
| Board ends | Tree End 003 | [ambientCG](https://ambientcg.com/a/TreeEnd003) | [CC0 Textures](https://cc0-textures.com/t/cc0t-tree-end-003) | [4K JPG](https://ambientcg.com/get?file=TreeEnd003_4K-JPG.zip) |

See [ambientCG's licence page](https://docs.ambientcg.com/license/) for their terms.

## Made with AI assistance

This was made with AI assistance, using **Claude Opus 5.6** by [Anthropic](https://www.anthropic.com/) (model ID `claude-opus-5-6`) in [Claude Code](https://claude.com/claude-code).

- **What the AI did:** wrote the Blender Python scripts that generate the models and materials, rendered the previews and wrote this readme.
- **What a person did:** directed the work, set the quality target and reviewed the results.
- **What isn't from this process:** the texture images, which are ambientCG's work, as credited above.

## Licence

[CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/). You can copy, change and use this for anything, including commercial work, without asking or giving credit. The full text is in [LICENSE](LICENSE).

## Versions

- **1.2.1:** the Blender files are cleaned of leftover data. Nothing looks different
- **1.2.0:** finished files are no longer stored here. Their settings are under `presets` in `asset.json`, and [Asset format](https://github.com/StoryUniverseStudio/asset-format) makes them. The script has moved to [Asset authoring](https://github.com/StoryUniverseStudio/asset-authoring). The main file now has the 16K drawings, and the 4K and 1K ones have a file each. The shapes are the same
- **1.1.0:** links to the paper instead of holding a copy, so it needs those folders beside it. The shapes and settings are the same
- **1.0.0:** first version
