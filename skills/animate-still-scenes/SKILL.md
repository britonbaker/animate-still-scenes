---
name: animate-still-scenes
description: Add localized motion to a still photograph or a fixed-camera web scene. Use when foreground details should sway, an object should pass behind terrain, a sprite should follow a route in depth, or multiple lighting plates must share landmarks and framing, or a logo should emerge from natural materials in a photograph.
license: MIT
---

# Animate still scenes

Keep one reference image as the coordinate system. Keep its crop, camera, terrain, and fixed landmarks stable. Author local changes as transparent layers that share that coordinate system. When several lighting plates are involved, register stable landmarks before compositing. Check alignment at the horizon and in the foreground because a single global transform cannot repair parallax or a changed silhouette.

- **Swaying objects.** Start with pixels from the source photo when preserving texture matters. Trace a close mask around visibly exposed stems, petals, or cloth. Make a clean plate under their swept area, feather the repair narrowly, and bend the extracted pixels around a fixed root. Offset neighboring motion phases. Check for a second stem, a bright cutout edge, and a moving root at the extremes.
- **An object moving through depth.** Place a transparent sprite on an explicit path. Trace the near object or ridge as an occlusion matte, then check mid-crossing when only part of the sprite should be visible. Evaluate the same crop and coordinates used for playback, including responsive cover crops.
- **Perspective routes.** Add a camera and author waypoints on the actual route, including points before and after the visible portion. Sample by distance along the 3D path. Project sprite size and direction using camera depth. Generate a registered depth map from nearby terrain silhouettes and review a partially hidden frame. See the [reef example](examples/reef/scene.json).
- **Photographic actors.** Generate or photograph the same subject at evenly spaced azimuths under fixed lighting. Register every cutout at the same body pivot. Use a multi-view route to pick views from the route tangent relative to the camera, then project and occlude the chosen view. Read the [multi-view workflow](references/multi-view.md) and see the [bee](examples/bee/scene.json).
- **Lighting or scene variants.** Reuse the registered source, motion paths, and mattes. Vary the lighting on the moving layer to match the plate. If two lighting clips crossfade, give them the same phase. At the loop seam, compare the pose and direction of motion.

## Form a mark from scenery

Supply the registered photo, a transparent logo (SVG or PNG), the material, and four corners on its apparent plane. For a word without supplied artwork, pass the exact spelling directly to the image editor. For a supplied mark, run the helper to produce a second reference:

```sh
uv run scripts/formation_guide.py sky.jpg mark.svg guide.png --quad .04 .08 .37 .13 .36 .18 .03 .17
```

Send the original photo first and the guide second to an image editor. Ask it to build the mark out of the actual material visible nearby. Use the guide for placement and topology only. For high cirrus, leave clear air through the strokes and let strands follow the surrounding wind. For a canopy, use individual crowns, ground spacing and the local cast-shadow direction. Let distance compress the far end. Keep foreground occluders and the original horizon.

Compare the spelling or silhouette at delivery size. Extract the generated material as a registered layer when the scene needs to relight or animate. Remove residual source sky from translucent edges and check over day and night plates. Keep wind displacement small enough for the word to hold together. The guide is an authoring input; export the generated formation for playback.

## Render a reference

Run `uv run path/to/scripts/render_scene.py --help`. The bundled [meadow](examples/meadow/scene.json) and [ridge](examples/ridge/scene.json) input files demonstrate photographic sway and depth occlusion. Use `--alpha` for transparent PNGs and `--preview path.webp` for a composited animation. Both options can be used together. The renderer accepts one fixed image and ordered layers. A `sway` layer uses traced strokes in image pixels. A `drift` layer uses a transparent image, time-position keyframes, and an optional occluder polygon. A `route` layer follows camera-space waypoints and can use an exported depth map. [Input reference](references/scene-format.md)

The bundled renderer repairs small masks from nearby pixels. Use a manually repaired background for large or complex removals. Review the source and at least two motion extremes at full size, then view the composite at the intended page size. Compare pixels away from moving layers, check alpha against a contrasting background, and inspect an occlusion crossing frame.

For a website, keep the still image available while motion loads and when animation is disabled. Export transparent frames to the playback format the project already supports. AVAL is an optional path for authored playback states. Keep a fallback appropriate for the target browsers.
