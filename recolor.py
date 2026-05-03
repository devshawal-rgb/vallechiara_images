"""Pixel-accurate color replacement for an image.

Replaces every pixel whose color is "close enough" to a source color with a
target color, while preserving the original alpha channel. This is the right
tool when you want to swap a flat brand color (e.g. dark navy used in text
and icons of a banner) for a different hex value, without re-rendering the
image.

Usage:
    python recolor.py INPUT OUTPUT --from "#0E2A47" --to "#3E5C66" [--tolerance 40]

Notes:
- Increase --tolerance if the source color has anti-aliased edges (text,
  icons) so the soft pixels around the shape are also recolored. A tolerance
  of 40-60 typically works well for crisp anti-aliased text on a light
  background.
- Use --preserve-luminance to keep per-pixel brightness variation from the
  original (useful when the source isn't a perfectly flat fill).
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import numpy as np
from PIL import Image


def hex_to_rgb(value: str) -> tuple[int, int, int]:
    value = value.strip().lstrip("#")
    if len(value) == 3:
        value = "".join(ch * 2 for ch in value)
    if len(value) != 6:
        raise ValueError(f"Invalid hex color: {value!r}")
    return tuple(int(value[i : i + 2], 16) for i in (0, 2, 4))  # type: ignore[return-value]


def recolor(
    src_path: Path,
    dst_path: Path,
    from_rgb: tuple[int, int, int],
    to_rgb: tuple[int, int, int],
    tolerance: int,
    preserve_luminance: bool,
) -> None:
    img = Image.open(src_path).convert("RGBA")
    arr = np.array(img)
    rgb = arr[..., :3].astype(np.float32)
    alpha = arr[..., 3:4]

    diff = rgb - np.array(from_rgb, dtype=np.float32)
    distance = np.sqrt((diff * diff).sum(axis=-1))
    mask = distance <= tolerance

    if preserve_luminance:
        src_l = (0.2126 * from_rgb[0] + 0.7152 * from_rgb[1] + 0.0722 * from_rgb[2]) or 1.0
        per_pixel_l = 0.2126 * rgb[..., 0] + 0.7152 * rgb[..., 1] + 0.0722 * rgb[..., 2]
        scale = (per_pixel_l / src_l)[..., None]
        new_rgb = np.clip(np.array(to_rgb, dtype=np.float32) * scale, 0, 255).astype(np.uint8)
    else:
        weight = np.clip(1.0 - (distance / max(tolerance, 1)), 0.0, 1.0)[..., None]
        target = np.array(to_rgb, dtype=np.float32)
        blended = rgb * (1 - weight) + target * weight
        new_rgb = np.clip(blended, 0, 255).astype(np.uint8)

    out = arr.copy()
    out[..., :3] = np.where(mask[..., None], new_rgb, arr[..., :3])
    out[..., 3:4] = alpha

    Image.fromarray(out, mode="RGBA").save(dst_path)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Replace a color in an image with another color.")
    parser.add_argument("input", type=Path, help="Path to the input image (PNG/JPG/WEBP).")
    parser.add_argument("output", type=Path, help="Where to write the recolored image.")
    parser.add_argument("--from", dest="from_color", required=True, help="Source hex color, e.g. #0E2A47")
    parser.add_argument("--to", dest="to_color", required=True, help="Target hex color, e.g. #3E5C66")
    parser.add_argument(
        "--tolerance",
        type=int,
        default=40,
        help="Max RGB distance from --from that still counts as a match (0-441). Default: 40.",
    )
    parser.add_argument(
        "--preserve-luminance",
        action="store_true",
        help="Preserve per-pixel brightness variation from the source.",
    )
    args = parser.parse_args(argv)

    if not args.input.exists():
        print(f"error: input not found: {args.input}", file=sys.stderr)
        return 2

    args.output.parent.mkdir(parents=True, exist_ok=True)
    recolor(
        src_path=args.input,
        dst_path=args.output,
        from_rgb=hex_to_rgb(args.from_color),
        to_rgb=hex_to_rgb(args.to_color),
        tolerance=args.tolerance,
        preserve_luminance=args.preserve_luminance,
    )
    print(f"wrote {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
