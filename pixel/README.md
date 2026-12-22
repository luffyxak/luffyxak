# How the picture works

One painting, 320 pixels wide, drawn in Python with numpy and cut into the tiles that the profile README links.

| File | What it does |
| --- | --- |
| `engine.py` | Canvas, materials, lights and the SVG writer. A pixel stores a material and a brightness, and colour comes last, so the same painting can be lit as day or night. |
| `font.py` | The pixel alphabet and the block letters, both drawn for this page |
| `top.py` | Sky, kites, rooftops and the street |
| `well.py` | The stepwell, floor by floor, down to the water |
| `build.py` | Cuts the tiles. `uv run pixel/build.py all` rebuilds everything. |
| `kite.py` | Hangs the kites that visitors fly |

**Opening a private floor.** In `data/profile.json`, put the repo address in `url` and the label turns into a button. Set `reveal` to `false` and the floor becomes a locked door with no details. Then link the tile, and update its alt text, in the main README.

**Taking a kite down.** Delete its line in `data/kites.json` and push.

**Turning kites off.** Remove the `issues:` trigger in `.github/workflows/world.yml` and the four kite tiles in the README.

The art, the letters and the icons are original. The icons are little objects, not the projects' logos.
