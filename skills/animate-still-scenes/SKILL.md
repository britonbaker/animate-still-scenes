---
name: animate-still-scenes
description: Add localized motion to a still photograph or a fixed-camera web scene. Use when foreground details should sway, an object should pass behind terrain, a sprite should follow a route in depth, or multiple lighting plates must share landmarks and framing.
license: MIT
---

# Animate still scenes

Keep one reference image as the coordinate system. Keep its crop, camera, terrain, and fixed landmarks stable. Author local changes as transparent layers that share that coordinate system. When several lighting plates are involved, register stable landmarks before compositing. Check alignment at the horizon and in the foreground because a single global transform cannot repair parallax or a changed silhouette.

- **Swaying objects.** Start with pixels from the source photo when preserving texture matters. Trace a close mask around visibly exposed stems, petals, or cloth. Make a clean plate under their swept area, feather the repair narrowly, and bend the extracted pixels around a fixed root. Offset neighboring motion phases. Check for a second stem, a bright cutout edge, and a moving root at the extremes.
- **An object moving through depth.** Place a transparent sprite on an explicit path. Trace the near object or ridge as an occlusion matte, then check mid-crossing when only part of the sprite should be visible. Evaluate the same crop and coordinates used for playback, including responsive cover crops.
- **Perspective routes.** Add a camera and author waypoints on the actual route, including points before and after the visible portion. Sample by distance along the 3D path. Project sprite size and direction using camera depth. Generate a registered depth map from nearby terrain silhouettes and review a partially hidden frame. See the [reef example](examples/reef/scene.json).
- **Photographic actors.** Generate or photograph the same subject at evenly spaced azimuths under fixed lighting. Register every cutout at the same body pivot. Use a multi-view route to pick views from the route tangent relative to the camera, then project and occlude the chosen view. Read the [multi-view workflow](references/multi-view.md) and see the [bee](examples/bee/scene.json).
- **Lighting or scene variants.** Reuse the registered source, motion paths, and mattes. Vary the lighting on the moving layer to match the plate. If two lighting clips crossfade, give them the same phase. At the loop seam, compare the pose and direction of motion.

## Render a reference

Run `uv run path/to/scripts/render_scene.py --help`. The bundled [meadow](examples/meadow/scene.json) and [ridge](examples/ridge/scene.json) input files demonstrate photographic sway and depth occlusion. Use `--alpha` for transparent PNGs and `--preview path.webp` for a composited animation. Both options can be used together. The renderer accepts one fixed image and ordered layers. A `sway` layer uses traced strokes in image pixels. A `drift` layer uses a transparent image, time-position keyframes, and an optional occluder polygon. A `route` layer follows camera-space waypoints and can use an exported depth map. [Input reference](references/scene-format.md)

The bundled renderer repairs small masks from nearby pixels. Use a manually repaired background for large or complex removals. Review the source and at least two motion extremes at full size, then view the composite at the intended page size. Compare pixels away from moving layers, check alpha against a contrasting background, and inspect an occlusion crossing frame.

For a website, keep the still image available while motion loads and when animation is disabled. Export transparent frames to the playback format the project already supports. AVAL is an optional path for authored playback states. Keep a fallback appropriate for the target browsers.
