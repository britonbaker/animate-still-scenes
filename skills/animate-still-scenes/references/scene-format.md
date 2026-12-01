# Scene input

Paths in a scene are relative to its JSON file. Keep everything in the source image's pixel coordinates, with the top-left as (0, 0). Layers composite in array order. The frame sequence starts at zero and excludes the duration endpoint.

| Field | Meaning |
| --- | --- |
| `still` | Source image file |
| `duration`, `fps` | Duration in seconds and whole frames per second |
| `layers` | Moving layers in back-to-front order |
| Sway `strokes` | Array of objects with a pixel `width` and `points` as arrays of [x, y] |
| Sway `root_y`, `amplitude` | Fixed root in image rows and peak tip travel in pixels |
| Sway `cycles`, `phase` | Optional whole cycles over the scene and phase offset in radians |
| Drift `image`, `size` | Transparent sprite and optional [width, height] in pixels |
| Drift `path` | At least two [seconds, left, top] keyframes from zero to the duration |
| Drift `occluder` | Optional polygon tracing the area in front of the sprite |

For a returning path, put the sprite behind terrain or outside the crop for the return if it should not be seen reversing. For a seamless visible loop, match position and motion across the seam. The sway export includes the small background repair that covers the original stem. Composite it over the same registered reference.

To use the PNG sequence in a webpage, keep the still as the base and register the full alpha sequence or a cropped sequence with recorded pixel offsets. Apply the same object-fit and object-position transform to both. Keep a still available in reduced-motion mode. If the project uses AVAL, feed the transparent PNGs to its compiler. [AVAL documentation](https://github.com/pixel-point/aval)
