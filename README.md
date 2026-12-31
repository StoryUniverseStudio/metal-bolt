# Metal bolt

One adjustable machine bolt for Blender, with real threads, five head choices, and an optional nut and washers.

![A threaded rod and nine bolts with hex, socket, domed and button heads](images/preview.jpg)

- **Real threads:** modelled, not painted on, and they fade out properly at the ends
- **Any size:** from tiny screws to structural bolts
- **Three detail levels:** for 4K close-ups, normal shots and backgrounds
- **CC0:** free for anything, with no credit needed

## Quick start

1. **For an adjustable one,** open `Metal bolt.blend`, or append the **Metal bolt** object to your scene. Select it and change the settings in its **Metal bolt** modifier.
2. **For a common size,** use the settings under [Common sizes](#common-sizes).
3. Replace the placeholder **Metal** material with [Powder coat](https://github.com/StoryUniverseStudio/powder-coat), or with your own. The picture here uses a plain bright metal.

The origin is under the head, so it sits straight on a surface or in a hole, with the shaft pointing down. Made and tested in Blender 5.3. Older versions haven't been tested.

## Settings

| Setting | What it does |
|---|---|
| Length | From under the head to the tip |
| Shaft width | Measured over the thread |
| Thread length, Thread spacing | How far the thread runs from the tip, and the gap between ridges |
| Head | Hex, Socket cap, Button, Domed or None |
| Head size, Head height | Size is across the flats of a hex head, or across a round one |
| Key size, Key depth | The six-sided hole in Socket cap and Button heads |
| Nut, Nut size, Nut height | An optional nut |
| Grip | How thick the things it holds are. The nut goes on the far side |
| Washer under head, Washer under nut | Optional washers |
| Washer size, Washer thickness | For both washers |
| Turn | Turns the bolt, but not the nut |
| Seed | Slightly different wear for each number |
| Edge wear | Marks rubbed edges, for materials that show wear |
| Metal | The material |
| Detail | Hero, Standard or Background |

## Common sizes

These are settings, not finished files. Each one is under `presets` in [asset.json](asset.json), so you can set the same numbers yourself, or have a finished shape made. For that you need [Asset format](https://github.com/StoryUniverseStudio/asset-format) in a folder beside this one:

```
blender -b --factory-startup --python-exit-code 1 -P ../asset-format/compile.py -- asset.json --library .. --make "hex-bolt-m8:Hero"
```

| Bolt | Length | Thread |
|---|---|---|
| Hex bolt M8 | 40 mm | 8 mm |
| Hex bolt M8 with nut | 45 mm, holds 28 mm | 8 mm |
| Hex bolt M12 | 80 mm | 12 mm |
| Socket cap bolt M8 | 30 mm | 8 mm |
| Button bolt M6 | 20 mm | 6 mm |
| Domed bolt M6 | 35 mm | 6 mm |
| Threaded rod M8 | 100 mm | 8 mm |

Names, sizes and origins match at every level, so you can swap one level for another.

## Where the design comes from

The common sizes are close to common metric bolts, and haven't been checked against the standards. Don't use them for engineering.

## Changing the design

You don't need any scripts to use this. The one that makes the Blender file is in [Asset authoring](https://github.com/StoryUniverseStudio/asset-authoring), with those for our other assets.

Notes for AI agents are in [AGENTS.md](AGENTS.md). The version and other details are in [asset.json](asset.json), in a [format](https://github.com/StoryUniverseStudio/asset-format) that programs can read.

## Textures

None. Nothing here uses any image files.

The black coating on the thumbnail is [Powder coat](https://github.com/StoryUniverseStudio/powder-coat).

## Made with AI assistance

This was made with AI assistance, using **Claude Opus 5.6** by [Anthropic](https://www.anthropic.com/) (model ID `claude-opus-5-6`) in [Claude Code](https://claude.com/claude-code).

- **What the AI did:** wrote the Blender Python scripts that generate the models and materials, rendered the previews and wrote this readme.
- **What a person did:** directed the work, set the quality target and reviewed the results.

## Licence

[CC0 1.0 Universal](https://creativecommons.org/publicdomain/zero/1.0/). You can copy, change and use this for anything, including commercial work, without asking or giving credit. The full text is in [LICENSE](LICENSE).

## Versions

- **1.1.0:** finished files are no longer stored here. Their settings are under `presets` in `asset.json`, and [Asset format](https://github.com/StoryUniverseStudio/asset-format) makes them. The script has moved to [Asset authoring](https://github.com/StoryUniverseStudio/asset-authoring). The adjustable file is the same
- **1.0.0:** first version
