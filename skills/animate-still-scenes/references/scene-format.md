# Scene input

Paths in a scene are relative to its JSON file. Keep everything in the source image's pixel coordinates, with the top-left as (0, 0). Layers composite in array order. The frame sequence starts at zero and excludes the duration endpoint.

| Field | Meaning |
| --- | --- |
| `still` | Source image file |
| `duration`, `fps` | Duration in seconds and whole frames per second |
| `layers` | Moving layers in back-to-front order. Each layer requires a `type` of `sway`, `drift`, or `route`. |
| Sway `strokes` | Array of objects with a pixel `width` and `points` as arrays of [x, y] |
| Sway `root_y`, `amplitude` | Fixed root in image rows and peak tip travel in pixels |
| Sway `cycles`, `phase` | Optional whole cycles over the scene and phase offset in radians |
| Drift `image`, `size` | Transparent sprite and optional [width, height] in pixels |
| Drift `path` | At least two [seconds, left, top] keyframes from zero to the duration |
| Drift `occluder` | Optional polygon tracing the area in front of the sprite |
| `camera.focal`, `camera.center` | Focal length in pixels and optional [x, y] principal point, which defaults to the image center |
| `depth.far`, `depth.planes` | Default distance and array of objects with `distance` and `polygon`. Distances are integer camera units from 1 (near) to 255 (far). Nearer polygons cover farther ones. |
| Route `image`, `size` | Transparent sprite facing right and its [width, height] in camera units |
| Route `views` | Alternative to `image`. An array of objects with unique numeric `angle` values in [0, 360) and an `image` path. All images must have equal dimensions and aligned pivots. 0 faces the lens, 90 faces screen-right, 180 faces away, and 270 faces screen-left. |
| Route `points` | Camera-space [x, y, z] waypoints, with y pointing down and positive z away from camera |
| Route `start`, `end`, `orient` | Optional active interval in seconds and whether the sprite faces its projected direction (default true) |

The renderer projects a camera-space point to `[cx + focal * x / z, cy + focal * y / z]`. To place a waypoint on a reference pixel `(u, v)` at an authored distance `z`, use `[(u - cx) * z / focal, (v - cy) * z / focal, z]`. Place the first and last points outside the visible path or behind scenery. The renderer samples the curve at constant distance per second and clips pixels that are behind the static terrain. Export the grayscale distance map with `--depth-output path.png`. The map represents authored depth planes and is most accurate at the traced edges.

With `views`, the renderer selects the nearest azimuth and keeps the supplied image upright. Scale follows depth and the same terrain matte clips the selected view. See [multi-view setup](multi-view.md).

For a returning path, put the sprite behind terrain or outside the crop for the return if it should not be seen reversing. For a seamless visible loop, match position and motion across the seam. The sway export includes the small background repair that covers the original stem. Composite it over the same registered reference.

To use the PNG sequence in a webpage, keep the still as the base and register the full alpha sequence or a cropped sequence with recorded pixel offsets. Apply the same object-fit and object-position transform to both. Keep a still available in reduced-motion mode. If the project uses AVAL, feed the transparent PNGs to its compiler. [AVAL documentation](https://github.com/pixel-point/aval)
