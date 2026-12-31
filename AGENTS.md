# Metal bolt: notes for AI agents

One adjustable machine bolt for Blender, with real threads, five head choices, and an optional nut and washers. `README.md` explains it to people.

**Read the [shared guide](https://github.com/StoryUniverseStudio/asset-format/blob/main/AGENT_GUIDE.md) first.** It covers getting, linking, changing and releasing any of our assets. This file covers only what is special about this one.

## Files

| File | What it is |
|---|---|
| `Metal bolt.blend` | One adjustable object |
| `asset.json` | The version. [Format](https://github.com/StoryUniverseStudio/asset-format) |

## Use it from Python

```python
import bpy

with bpy.data.libraries.load("Metal bolt.blend", link=False) as (src, dst):
    dst.objects = ["Metal bolt"]
bolt = dst.objects[0]
bpy.context.scene.collection.objects.link(bolt)

modifier = bolt.modifiers["Metal bolt"]
ids = {s.name: s.identifier for s in modifier.node_group.interface.items_tree if s.item_type == "SOCKET" and s.in_out == "INPUT"}
getattr(modifier.properties.inputs, ids["Head"]).value = "Socket cap"
getattr(modifier.properties.inputs, ids["Length"]).value = 0.05
bolt.update_tag()
```

## What to rely on

- **Origin:** under the head. The shaft runs down -Z and the head is above.
- **Heads:** `Hex`, `Socket cap`, `Button`, `Domed`, `None`.
- **Material slot:** `Metal`. **UVs:** `UVMap`, in metres. **Attribute:** `wear`, on points, 0 to 1.
- Units are metres.

## Known traps

- **Head and nut sizes don't follow Shaft width.** Change them together.
- **The nut and washers are part of the same object,** and overlap the thread slightly.
- **Background has no thread.**

## Change it

The script is `metal-bolt/make.py` in [Asset authoring](https://github.com/StoryUniverseStudio/asset-authoring). Change it there, make the Blender file again with its `build.py`, then follow the shared guide. Common sizes are `presets` in `asset.json`. Render it close up at every detail level.
