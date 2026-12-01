# /// script
# requires-python = ">=3.11"
# dependencies = ["pillow>=11", "opencv-python-headless>=4.10", "numpy>=1.26"]
# ///
"""Exercise the two packaged inputs and their visible invariants."""

import json
from pathlib import Path
import sys
import unittest

from PIL import ImageChops

SKILL = Path(__file__).resolve().parents[1] / "skills" / "animate-still-scenes"
sys.path.insert(0, str(SKILL / "scripts"))

from projected_routes import make_depth, make_route
from render_scene import load_image, make_drift, open_scene, render


def example(name):
    return SKILL / "examples" / name / "scene.json"


class SceneTests(unittest.TestCase):
    def test_foreground_moves_with_fixed_roots_and_unchanged_background(self):
        base, layers, _, count = open_scene(example("meadow"))
        self.assertEqual(count, 64)
        first = render(base, layers, 0)
        moved = render(base, layers, 16)
        difference = ImageChops.difference(first.convert("RGB"), moved.convert("RGB"))
        self.assertIsNotNone(difference.crop((30, 12, 156, 90)).getbbox())
        self.assertIsNotNone(difference.crop((16, 176, 87, 249)).getbbox())
        self.assertIsNone(difference.crop((175, 0, base.width, base.height)).getbbox())
        self.assertEqual(first.getpixel((78, 268)), base.getpixel((78, 268)))
        alpha = render(base, layers, 16, alpha=True).getchannel("A")
        self.assertLess(sum(alpha.histogram()[1:]) / (base.width * base.height), .18)

    def test_ridge_hides_only_the_part_behind_it_and_finally_all_of_it(self):
        config = example("ridge")
        base, layers, fps, count = open_scene(config)
        document = json.loads(config.read_text(encoding="utf-8"))
        full_spec = dict(document["layers"][0])
        del full_spec["occluder"]
        no_ridge = [make_drift(base.size, config.parent, full_spec, fps, document["duration"])]

        def coverage(active_layers, frame):
            return sum(render(base, active_layers, frame, alpha=True).getchannel("A").histogram()[1:])

        self.assertEqual(count, 96)
        self.assertGreater(coverage(layers, 28), 0)
        exposed = coverage(layers, 52)
        self.assertGreater(exposed, 0)
        self.assertLess(exposed, coverage(no_ridge, 52))
        self.assertEqual(coverage(layers, 78), 0)
        self.assertIsNone(ImageChops.difference(base, render(base, layers, 78)).getbbox(alpha_only=False))


    def test_reef_exports_registered_depth_and_hides_fish_by_distance(self):
        config = example("reef")
        base, layers, fps, count = open_scene(config)
        doc = json.loads(config.read_text(encoding="utf-8"))
        depth = make_depth(base.size, doc["depth"])
        self.assertEqual(depth.size, base.size)
        self.assertEqual(depth.getpixel((120, 195)), 32)
        self.assertEqual(depth.getpixel((380, 190)), 7)
        self.assertEqual(count, 126)
        unobstructed = [
            make_route(base.size, load_image(config.parent, spec["image"]), spec,
                       doc["camera"], None, fps, doc["duration"])
            for spec in doc["layers"]
        ]

        def coverage(active_layers, frame):
            return sum(render(base, active_layers, frame, alpha=True).getchannel("A").histogram()[1:])

        self.assertEqual(coverage(layers, 30), coverage(unobstructed, 30))
        self.assertGreater(coverage(layers, 58), 0)
        self.assertLess(coverage(layers, 58), coverage(unobstructed, 58))
        self.assertEqual(coverage(layers, 62), 0)
        self.assertGreater(coverage(unobstructed, 62), 0)
        self.assertGreater(coverage(layers, 91), 0)
        self.assertIsNone(ImageChops.difference(base, render(base, layers, 62)).getbbox(alpha_only=False))


if __name__ == "__main__":
    unittest.main()
