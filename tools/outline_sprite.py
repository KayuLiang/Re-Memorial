"""Outline a transparent, stroke-free PNG, smoothing long edges and tapering tufts.

Install with: python -m pip install Pillow numpy scipy opencv-python-headless
Use --raw for the original distance-only stroke (no OpenCV needed).
"""

import argparse
from pathlib import Path

import numpy as np
from PIL import Image, ImageColor
from scipy.ndimage import distance_transform_edt, gaussian_filter1d, maximum_filter1d


def refine_contour(points, width):
    """Smooth a closed stroke boundary in contour order, never the sprite pixels."""
    span = round(3 * width)
    if len(points) < 3 * span:
        return points

    # Limit the pull of the long filter at bends so the ears keep their shape.
    fine = gaussian_filter1d(points, 0.3 * width, axis=0, mode="wrap")
    delta = gaussian_filter1d(points, 1.9 * width, axis=0, mode="wrap") - fine
    limit = 0.3 * width
    length = np.linalg.norm(delta, axis=1, keepdims=True)
    curve = fine + delta / np.hypot(1, length / limit)
    curve = gaussian_filter1d(curve, 0.3 * width, axis=0, mode="wrap")

    # OpenCV winds holes oppositely. Only sharpen acute, outward-facing turns.
    left = fine - np.roll(fine, span, axis=0)
    right = fine - np.roll(fine, -span, axis=0)
    convex = left[:, 0] * right[:, 1] > left[:, 1] * right[:, 0]
    lengths = np.linalg.norm(left, axis=1) * np.linalg.norm(right, axis=1)
    cosine = (left * right).sum(axis=1) / np.maximum(lengths, 1e-8)
    score = np.where(convex, cosine, 0)
    peaks = maximum_filter1d(score, 2 * span + 1, mode="wrap")
    reach = round(2.5 * width)
    for i in np.flatnonzero((score > 0) & (score == peaks) & (score > np.roll(score, 1))):
        direction = left[i] + right[i]
        tip = fine[i] + 0.9 * width * direction / np.linalg.norm(direction)
        for side in (-1, 1):
            indices = (i + side * np.arange(reach + 1)) % len(curve)
            curve[indices] = np.linspace(tip, curve[indices[-1]], reach + 1)
    return curve


def refined_alpha(silhouette, width):
    import cv2

    mask = silhouette.astype(np.uint8)
    distance = cv2.distanceTransform(1 - mask, cv2.DIST_L2, cv2.DIST_MASK_PRECISE)
    contours, _ = cv2.findContours(
        (distance <= width).astype(np.uint8), cv2.RETR_LIST, cv2.CHAIN_APPROX_NONE
    )
    # Render all loops together at 3x so the gaps between the arm and head survive.
    height, image_width = mask.shape
    canvas = np.zeros((height * 3, image_width * 3), np.uint8)
    paths = []
    for contour in contours:
        # A single uncovered pixel between two touching strokes traces a diamond.
        if len(contour) == 4 and cv2.contourArea(contour, oriented=True) == 2:
            continue
        curve = refine_contour(contour[:, 0].astype(float), width)
        paths.append(np.rint((curve * 3 + 1) * 16).astype(np.int32))
    cv2.fillPoly(canvas, paths, 255, lineType=cv2.LINE_AA, shift=4)
    alpha = cv2.resize(canvas, (image_width, height), interpolation=cv2.INTER_AREA)
    # Back the antialiased edge with color without tinting translucent interiors.
    inset = 2 * round(width * 0.6) + 1
    alpha[cv2.erode(mask, np.ones((inset, inset), np.uint8)) > 0] = 0
    return alpha


def outline(sprite, width, color, *, raw=False):
    sprite = sprite.convert("RGBA")
    silhouette = np.asarray(sprite.getchannel("A")) >= 128
    if not silhouette.any() or silhouette.all():
        raise ValueError("Input needs both an opaque sprite and a transparent background.")

    if raw or width < 2:
        distance = distance_transform_edt(~silhouette)
        coverage = np.clip(width + 0.5 - distance, 0, 1)
        coverage[silhouette] = 0
        alpha = (coverage * 255).round().astype(np.uint8)
    else:
        alpha = refined_alpha(silhouette, width)
    stroke = Image.new("RGBA", sprite.size, ImageColor.getrgb(color))
    stroke.putalpha(Image.fromarray(alpha))
    return Image.alpha_composite(stroke, sprite)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--width", type=float, default=8, help="Stroke width in source pixels.")
    parser.add_argument("--color", default="#00f2c1", help="A CSS color for the outer stroke.")
    parser.add_argument("--raw", action="store_true", help="Skip contour smoothing and tip shaping.")
    args = parser.parse_args()
    if not 0 < args.width < float("inf"):
        parser.error("--width must be finite and positive")
    if args.input.resolve() == args.output.resolve():
        parser.error("choose a separate output path")
    with Image.open(args.input) as sprite:
        outline(sprite, args.width, args.color, raw=args.raw).save(args.output, format="PNG")


if __name__ == "__main__":
    main()
