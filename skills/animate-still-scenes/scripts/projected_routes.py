"""Perspective routes and ordered depth planes for a fixed camera."""

import math

import numpy as np
from PIL import Image, ImageDraw


def make_depth(size, definition):
    """Build an 8-bit map storing camera distance, with brighter pixels farther away."""
    depth = Image.new("L", size, definition.get("far", 255))
    paint = ImageDraw.Draw(depth)
    planes = sorted(definition.get("planes", []), key=lambda plane: plane["distance"], reverse=True)
    for plane in planes:
        distance = plane["distance"]
        if not isinstance(distance, int) or not 1 <= distance <= 255 or len(plane["polygon"]) < 3:
            raise ValueError("A depth plane needs an integer distance 1–255 and a polygon.")
        paint.polygon([tuple(point) for point in plane["polygon"]], fill=distance)
    return depth


def catmull(a, b, c, d, t):
    return .5 * (2 * b + (-a + c) * t + (2 * a - 5 * b + 4 * c - d) * t**2 +
                 (-a + 3 * b - 3 * c + d) * t**3)


def sample_route(points):
    if len(points) < 2 or any(len(p) != 3 or p[2] <= 0 for p in points):
        raise ValueError("A route needs at least two camera-space xyz points with positive z.")
    points = np.array(points, dtype=np.float64)
    samples = []
    for i in range(len(points) - 1):
        neighbors = points[[max(i - 1, 0), i, i + 1, min(i + 2, len(points) - 1)]]
        samples.extend(catmull(*neighbors, step / 28) for step in range(28))
    samples.append(points[-1])
    samples = np.asarray(samples)
    cumulative = np.append(0, np.cumsum(np.linalg.norm(np.diff(samples, axis=0), axis=1)))
    keep = np.r_[True, np.diff(cumulative) > 1e-8]
    cumulative = cumulative[keep]
    samples = samples[keep]
    if len(samples) < 2 or np.any(samples[:, 2] <= 0):
        raise ValueError("A route must span a distance and remain in front of the camera.")
    return samples, cumulative


def view_azimuth(point, tangent):
    """Return 0 facing the lens, 90 heading screen-right, and 180 heading away."""
    x, _, z = point
    dx, _, dz = tangent
    return math.degrees(math.atan2(dx * z - dz * x, -dx * x - dz * z)) % 360


def nearest_view(views, angle):
    return min(views, key=lambda view: abs((view[0] - angle + 180) % 360 - 180))[1]


def make_route(canvas_size, sprite, spec, camera, depth, fps, duration, *, views=()):
    samples, cumulative = sample_route(spec["points"])
    focal = camera["focal"]
    cx, cy = camera.get("center", [axis / 2 for axis in canvas_size])
    width, height = spec["size"]
    start = spec.get("start", 0)
    end = spec.get("end", duration)
    if not 0 <= start < end <= duration or min(focal, width, height) <= 0:
        raise ValueError("Camera focal length and route size must be positive, with an active time inside the scene.")

    def at(progress):
        distance = max(0, min(1, progress)) * cumulative[-1]
        return [np.interp(distance, cumulative, samples[:, axis]) for axis in range(3)]

    def project(point):
        x, y, z = point
        return cx + focal * x / z, cy + focal * y / z

    def draw(surface, frame):
        elapsed = frame / fps
        if not start <= elapsed < end:
            return
        progress = (elapsed - start) / (end - start)
        point = at(progress)
        x, y = project(point)
        z = point[2]
        scaled = (max(1, round(width * focal / z)), max(1, round(height * focal / z)))
        if scaled[0] > canvas_size[0] * 4 or scaled[1] > canvas_size[1] * 4:
            return  # Skip an object passing through the camera's near plane.
        before, after = at(progress - .004), at(progress + .004)
        if views:
            tangent = [b - a for a, b in zip(before, after)]
            asset = nearest_view(views, view_azimuth(point, tangent))
        else:
            asset = sprite
        asset = asset.resize(scaled, Image.Resampling.LANCZOS)
        if not views and spec.get("orient", True):
            ax, ay = project(before)
            bx, by = project(after)
            if math.hypot(bx - ax, by - ay) > .01:
                asset = asset.rotate(-math.degrees(math.atan2(by - ay, bx - ax)),
                                     Image.Resampling.BICUBIC, expand=True)
        left, top = round(x - asset.width / 2), round(y - asset.height / 2)
        if depth is None:
            surface.alpha_composite(asset, (left, top))
            return
        box = (max(left, 0), max(top, 0), min(left + asset.width, canvas_size[0]),
               min(top + asset.height, canvas_size[1]))
        if box[0] >= box[2] or box[1] >= box[3]:
            return
        asset = asset.crop((box[0] - left, box[1] - top, box[2] - left, box[3] - top))
        terrain = np.asarray(depth.crop(box))
        alpha = np.asarray(asset.getchannel("A"))
        asset.putalpha(Image.fromarray(np.where(terrain >= z, alpha, 0).astype(np.uint8)))
        surface.alpha_composite(asset, box[:2])

    return draw
