# /// script
# requires-python = ">=3.11"
# dependencies = ["pillow>=11", "numpy>=1.26", "resvg-py>=0.2"]
# ///
"""Place a logo on a photographic plane as a shape reference for an image edit."""

import argparse
from io import BytesIO
from pathlib import Path

import numpy as np
from PIL import Image, ImageOps


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("photo", type=Path)
    parser.add_argument("logo", type=Path, help="Transparent SVG or raster logo")
    parser.add_argument("output", type=Path, help="Guide image (.png)")
    parser.add_argument("--quad", type=float, nargs=8, required=True,
                        help="Normalized x y corners: top left, top right, bottom right, bottom left")
    args = parser.parse_args()
    photo = ImageOps.exif_transpose(Image.open(args.photo)).convert("RGBA")
    if args.logo.suffix.lower() == ".svg":
        from resvg_py import svg_to_bytes
        logo = Image.open(BytesIO(svg_to_bytes(svg_path=str(args.logo), width=1024)))
    else:
        logo = Image.open(args.logo)
    alpha = logo.convert("RGBA").getchannel("A")
    if alpha.getextrema()[0] == 255 or not alpha.getbbox():
        parser.error("Supply a logo with a transparent background and a visible mark.")
    alpha = alpha.crop(alpha.getbbox())
    quad = np.array(args.quad).reshape(4, 2)
    if not np.isfinite(quad).all() or np.any((quad < 0) | (quad > 1)):
        parser.error("Corners must be within the photo, between 0 and 1.")
    quad *= photo.size
    edges = np.roll(quad, -1, axis=0) - quad
    following = np.roll(edges, -1, axis=0)
    if np.any(edges[:, 0]*following[:, 1] - edges[:, 1]*following[:, 0] <= 0):
        parser.error("Corners must form a convex clockwise quad in image coordinates.")
    w, h = alpha.size
    rows, target = [], []
    for (x, y), (u, v) in zip(quad, [(0, 0), (w, 0), (w, h), (0, h)]):
        rows.extend([[x,y,1,0,0,0,-u*x,-u*y], [0,0,0,x,y,1,-v*x,-v*y]])
        target.extend([u, v])
    coeffs = np.linalg.solve(rows, target)
    guide = alpha.transform(photo.size, Image.Transform.PERSPECTIVE, coeffs, Image.Resampling.BICUBIC)
    photo.paste("white", mask=guide.point(lambda a: round(a * .60)))
    photo.save(args.output, format="PNG")


if __name__ == "__main__":
    main()
