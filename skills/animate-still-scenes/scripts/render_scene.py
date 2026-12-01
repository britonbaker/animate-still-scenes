# /// script
# requires-python = ">=3.11"
# dependencies = ["pillow>=11", "opencv-python-headless>=4.10", "numpy>=1.26"]
# ///
"""Render registered layers from a JSON scene to RGBA PNG frames."""

import argparse
import json
import math
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from projected_routes import make_depth, make_route


def load_image(directory, name):
    with Image.open(directory / name) as image:
        return image.convert("RGBA")


def make_sway(base, spec, frame_count):
    strokes = spec["strokes"]
    if not strokes:
        raise ValueError("A sway layer needs at least one stroke.")
    pad = math.ceil(abs(spec["amplitude"]) + max(s["width"] for s in strokes) + 8)
    xs, ys = zip(*(point for stroke in strokes for point in stroke["points"]))
    left, top = max(0, min(xs) - pad), max(0, min(ys) - pad)
    right = min(base.width, max(xs) + pad + 1)
    bottom = min(base.height, max(ys) + pad + 1)
    if left >= right or top >= bottom:
        raise ValueError("The sway mask must intersect the still.")
    box = (left, top, right, bottom)
    rgb = np.asarray(base.crop(box).convert("RGB"))
    matte = Image.new("L", (right - left, bottom - top))
    pen = ImageDraw.Draw(matte)
    for stroke in strokes:
        points = [(x - left, y - top) for x, y in stroke["points"]]
        if len(points) < 2 or stroke["width"] < 1:
            raise ValueError("A stroke needs at least two points and a positive width.")
        pen.line(points, fill=255, width=stroke["width"], joint="curve")
        radius = stroke["width"] / 2
        for x, y in points:
            pen.ellipse((x - radius, y - radius, x + radius, y + radius), fill=255)

    mask = np.asarray(matte)
    yy, xx = np.indices(mask.shape, dtype=np.float32)
    root = spec["root_y"] - top
    if root <= 0:
        raise ValueError("The sway root must be below the top of the mask.")
    height = np.clip((root - yy) / max(1, spec["root_y"] - min(ys)), 0, 1)
    root_fade = np.minimum(1, height * 8)
    alpha = cv2.GaussianBlur(mask, (0, 0), 1.05) * root_fade
    original = np.dstack((rgb, alpha.astype(np.uint8)))
    repair = cv2.dilate(mask, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (5, 5)))
    clean = cv2.inpaint(rgb, repair, 4, cv2.INPAINT_TELEA)
    clean_alpha = cv2.GaussianBlur(repair, (0, 0), 1.6) * root_fade
    repaired = Image.fromarray(np.dstack((clean, clean_alpha.astype(np.uint8))))

    cycles = spec.get("cycles", 1)
    if not isinstance(cycles, int) or cycles < 1:
        raise ValueError("Use whole positive cycles for a continuous sway loop.")

    def draw(surface, frame):
        phase = 2 * math.pi * cycles * frame / frame_count + spec.get("phase", 0)
        shift = spec["amplitude"] * math.sin(phase) * height ** 1.9
        pixels = cv2.remap(original, xx - shift, yy, cv2.INTER_LINEAR)
        surface.alpha_composite(repaired, (left, top))
        surface.alpha_composite(Image.fromarray(pixels), (left, top))

    return draw


def make_drift(canvas_size, directory, spec, fps, duration):
    sprite = load_image(directory, spec["image"])
    if "size" in spec:
        sprite = sprite.resize(tuple(spec["size"]), Image.Resampling.LANCZOS)
    path = spec["path"]
    if len(path) < 2 or path[0][0] != 0 or path[-1][0] != duration:
        raise ValueError("A drift path must span the scene from zero to its duration.")
    if any(a[0] >= b[0] for a, b in zip(path, path[1:])):
        raise ValueError("Drift keyframes must have strictly increasing times.")
    occluder = None
    if "occluder" in spec:
        if len(spec["occluder"]) < 3:
            raise ValueError("An occluder needs at least three points.")
        occluder = Image.new("L", canvas_size, 255)
        ImageDraw.Draw(occluder).polygon(spec["occluder"], fill=0)
        occluder = occluder.filter(ImageFilter.GaussianBlur(.55))

    def draw(surface, frame):
        t = frame / fps
        a, b = next((a, b) for a, b in zip(path, path[1:]) if a[0] <= t <= b[0])
        mix = (t - a[0]) / (b[0] - a[0])
        mix = mix * mix * (3 - 2 * mix)
        position = tuple(round(start + mix * (end - start)) for start, end in zip(a[1:], b[1:]))
        if occluder is None:
            surface.alpha_composite(sprite, position)
            return
        layer = Image.new("RGBA", canvas_size)
        layer.alpha_composite(sprite, position)
        alpha = np.asarray(layer.getchannel("A"), dtype=np.uint16)
        alpha = (alpha * np.asarray(occluder) // 255).astype(np.uint8)
        layer.putalpha(Image.fromarray(alpha))
        surface.alpha_composite(layer)

    return draw


def open_scene(config, *, depth_output=None):
    document = json.loads(config.read_text(encoding="utf-8"))
    duration = document.get("duration", 4)
    fps = document.get("fps", 24)
    if not isinstance(fps, int) or not 1 <= fps <= 60 or not 0 < duration <= 30:
        raise ValueError("Choose a duration from 0 to 30 seconds and an integer fps from 1 to 60.")
    frame_count = round(duration * fps)
    if frame_count < 1 or abs(frame_count / fps - duration) > 1e-8:
        raise ValueError("Duration times fps must be a positive whole number of frames.")
    base = load_image(config.parent, document["still"])
    depth = make_depth(base.size, document['depth']) if 'depth' in document else None
    if depth_output:
        if depth is None:
            raise ValueError("The scene has no depth definition to export.")
        depth_output.parent.mkdir(parents=True, exist_ok=True)
        depth.save(depth_output)
    layers = []
    for spec in document["layers"]:
        if spec["type"] == "sway":
            layers.append(make_sway(base, spec, frame_count))
        elif spec["type"] == "drift":
            layers.append(make_drift(base.size, config.parent, spec, fps, duration))
        elif spec['type'] == 'route':
            if ('image' in spec) == ('views' in spec):
                raise ValueError("A route needs exactly one of image or views.")
            views = []
            for view in spec.get('views', []):
                angle = view['angle']
                if not 0 <= angle < 360 or any(angle == existing for existing, _ in views):
                    raise ValueError("Route view angles must be unique and in [0, 360).")
                views.append((angle, load_image(config.parent, view['image'])))
            if 'views' in spec and (len(views) < 2 or len({asset.size for _, asset in views}) != 1):
                raise ValueError("A multi-view route needs two or more views on the same-sized canvas.")
            sprite = load_image(config.parent, spec['image']) if 'image' in spec else None
            layers.append(make_route(base.size, sprite, spec, document['camera'], depth, fps, duration, views=views))
        else:
            raise ValueError(f"Unknown layer type {spec['type']!r}.")
    return base, layers, fps, frame_count


def render(base, layers, frame, alpha=False):
    overlay = Image.new("RGBA", base.size)
    for draw in layers:
        draw(overlay, frame)
    return overlay if alpha else Image.alpha_composite(base, overlay)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scene", type=Path, help="Path to scene.json.")
    parser.add_argument("--output", type=Path, required=True, help="Directory for PNG frames.")
    parser.add_argument("--frame", type=int, action="append", help="Render specific zero-based frames. Repeat for multiple frames.")
    parser.add_argument("--alpha", action="store_true", help="Export moving layers on transparency.")
    parser.add_argument("--preview", type=Path, help="Also save a composited looping WebP preview.")
    parser.add_argument('--depth-output', type=Path, help='Write the scene depth map as an 8-bit grayscale PNG.')
    options = parser.parse_args()
    try:
        base, layers, fps, count = open_scene(options.scene, depth_output=options.depth_output)
        frames = options.frame if options.frame is not None else range(count)
        if any(frame < 0 or frame >= count for frame in frames):
            raise ValueError(f"Frame must be between 0 and {count - 1}.")
        if options.preview and options.frame is not None:
            raise ValueError("Use the complete sequence when saving an animated preview.")
        options.output.mkdir(parents=True, exist_ok=True)
        preview = []
        for frame in frames:
            overlay = render(base, layers, frame, alpha=True)
            composite = Image.alpha_composite(base, overlay) if options.preview or not options.alpha else None
            image = overlay if options.alpha else composite
            image.save(options.output / f"frame-{frame:04d}.png")
            if options.preview:
                composite.thumbnail((640, 360), Image.Resampling.LANCZOS)
                preview.append(composite)
        if options.preview:
            options.preview.parent.mkdir(parents=True, exist_ok=True)
            preview[0].save(options.preview, save_all=True, append_images=preview[1:],
                            duration=[round(1000 * (i + 1) / fps) - round(1000 * i / fps)
                                      for i in range(count)], loop=0, quality=82, method=4)
        print(f"Rendered {len(frames)} frames to {options.output}")
    except (OSError, ValueError, KeyError, TypeError) as error:
        parser.exit(2, f"Could not render scene: {error}\n")


if __name__ == "__main__":
    main()
