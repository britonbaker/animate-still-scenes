# Animate Still Scenes

An open-source Agent Skill for giving a still photo a little motion without shifting the scene. It grew out of [Stickerboard](https://stickerboard.britonbaker.chatgpt.site/), where grass moves in the foreground and a balloon disappears behind the distant hills.

| Sway from the original photograph | Occlusion behind a ridge | Perspective routes through a reef |
| --- | --- | --- |
| ![Two real grass stems swaying in the foreground](skills/animate-still-scenes/examples/meadow/preview.webp) | ![A balloon moving across the sky and disappearing behind the ridge](skills/animate-still-scenes/examples/ridge/preview.webp) | ![Two fish following 3D paths and swimming behind a reef](skills/animate-still-scenes/examples/reef/preview.webp) |
| [Still and editable scene](skills/animate-still-scenes/examples/meadow) | [Still, sprite, and editable scene](skills/animate-still-scenes/examples/ridge) | [Scene, sprite, and depth map](skills/animate-still-scenes/examples/reef) |

The [bee example](skills/animate-still-scenes/examples/bee) adds eight photographic angles. The renderer selects the view from the actor’s heading and camera position, so the same approach works for a fish or aircraft.

## Install

Copy the entire [skill folder](skills/animate-still-scenes) into `.agents/skills/` in a Codex project or `.claude/skills/` in a Claude Code project. Start a new session and ask it to use **animate-still-scenes**. The included renderer uses [uv](https://docs.astral.sh/uv/getting-started/installation/), Python, Pillow, and OpenCV. The instructions can also be applied with an existing compositing tool.

> Animate two of the foreground plants in this photo. Keep the roots and background locked to the original image. Show me a loop and export the transparent layers.

## Run the examples

From this repository's root:

```sh
uv run skills/animate-still-scenes/scripts/render_scene.py skills/animate-still-scenes/examples/meadow/scene.json --output .out/meadow --preview .out/meadow.webp
uv run skills/animate-still-scenes/scripts/render_scene.py skills/animate-still-scenes/examples/ridge/scene.json --output .out/ridge-alpha --alpha --preview .out/ridge.webp
uv run skills/animate-still-scenes/scripts/render_scene.py skills/animate-still-scenes/examples/reef/scene.json --output .out/reef-alpha --alpha --depth-output .out/reef-depth.png --preview .out/reef.webp
uv run skills/animate-still-scenes/scripts/render_scene.py skills/animate-still-scenes/examples/bee/scene.json --output .out/bee --preview .out/bee.webp
uv run tests/test_examples.py
```

The renderer produces numbered PNG frames. Add `--alpha` when exporting layers for a web player. The optional WebP preview always shows the composite. The meadow and ridge examples use Stickerboard scene art. The reef uses generated original art and shows two perspective routes sharing an authored depth map. The scripts and example assets are included under the MIT license.
