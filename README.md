# vallechiara_images

Small image utilities for the Vallechiara banner assets.

## Recolor a brand color in an existing image

`recolor.py` replaces every pixel whose color is close to a source hex color with a target hex color, while preserving the alpha channel and (optionally) per-pixel brightness. Use it to swap a flat brand color (e.g. dark navy used in text/icons) for a different hex value without re-rendering the image.

### Setup

```bash
pip install -r requirements.txt
```

### Examples

Swap the dark navy in the Vallechiara banner for `#3E5C66`:

```bash
python recolor.py vallechiara_banner.png vallechiara_banner_recolored.png \
    --from "#0E2A47" --to "#3E5C66" --tolerance 50
```

Tips:

- Increase `--tolerance` (try 50–80) if the source color appears in anti-aliased text/icon edges and you see fringing after recolor.
- Add `--preserve-luminance` if the source isn't a perfectly flat fill (e.g. has gradients or shadow).
- The `--from` color does **not** have to match the original color name — sample it from the image (e.g. with a color picker) for best results.

## Generate a recreated banner

The `assets/` folder contains generated re-creations of the banner with alternate brand colors. These are *re-renders*, not pixel-accurate edits of the original PNG; use `recolor.py` on the original file when you need exact preservation of layout, photo, and typography.
