"""image-splitter: Split an image into a 3×3 grid of tiles for poster printing."""

from pathlib import Path

import click
from PIL import Image

ROWS = 3
COLS = 3
SHEET_WIDTH_IN = 8.5
SHEET_HEIGHT_IN = 11.0


def _grid_dimensions(dpi: int, orientation: str, overlap_in: float):
    """Return (tile_w, tile_h, grid_w, grid_h, overlap_px) in pixels."""
    if orientation == "portrait":
        tile_w_in, tile_h_in = SHEET_WIDTH_IN, SHEET_HEIGHT_IN
    else:
        tile_w_in, tile_h_in = SHEET_HEIGHT_IN, SHEET_WIDTH_IN

    tile_w = round(tile_w_in * dpi)
    tile_h = round(tile_h_in * dpi)
    overlap_px = round(overlap_in * dpi)

    grid_w = COLS * tile_w - (COLS - 1) * overlap_px
    grid_h = ROWS * tile_h - (ROWS - 1) * overlap_px

    return tile_w, tile_h, grid_w, grid_h, overlap_px


def _resize(img: Image.Image, target_w: int, target_h: int, fit: str) -> Image.Image:
    """Resize image to (target_w, target_h) using the requested fit strategy."""
    src_w, src_h = img.size

    if fit == "stretch":
        return img.resize((target_w, target_h), Image.LANCZOS)

    src_ratio = src_w / src_h
    tgt_ratio = target_w / target_h

    if fit == "cover":
        # Scale to fill, then center-crop any excess.
        scale = target_h / src_h if src_ratio > tgt_ratio else target_w / src_w
        new_w, new_h = round(src_w * scale), round(src_h * scale)
        img = img.resize((new_w, new_h), Image.LANCZOS)
        left = (new_w - target_w) // 2
        top = (new_h - target_h) // 2
        return img.crop((left, top, left + target_w, top + target_h))

    # contain — scale to fit, pad remainder with white.
    scale = target_w / src_w if src_ratio > tgt_ratio else target_h / src_h
    new_w, new_h = round(src_w * scale), round(src_h * scale)
    img = img.resize((new_w, new_h), Image.LANCZOS)
    canvas = Image.new("RGB", (target_w, target_h), (255, 255, 255))
    canvas.paste(img, ((target_w - new_w) // 2, (target_h - new_h) // 2))
    return canvas


@click.command()
@click.argument("image_path", type=click.Path(exists=True, readable=True, path_type=Path))
@click.option(
    "-o", "--output-dir",
    default=None, type=click.Path(path_type=Path),
    help="Directory to write tiles into (default: <image_stem>_tiles/).",
)
@click.option("--dpi", default=300, show_default=True, help="Print resolution in DPI.")
@click.option(
    "--orientation", default="portrait", show_default=True,
    type=click.Choice(["portrait", "landscape"]),
    help="Paper orientation for each tile.",
)
@click.option(
    "--fit", default="cover", show_default=True,
    type=click.Choice(["cover", "contain", "stretch"]),
    help=(
        "cover: fill grid, crop edges  |  "
        "contain: fit inside, white borders  |  "
        "stretch: distort to fill exactly."
    ),
)
@click.option(
    "--overlap", default=0.0, show_default=True, metavar="INCHES",
    help="Overlap between adjacent tiles in inches (useful cutting margin when assembling).",
)
@click.option(
    "--format", "img_format", default="png", show_default=True,
    type=click.Choice(["png", "jpg", "tiff"]),
    help="Output file format.",
)
def main(image_path, output_dir, dpi, orientation, fit, overlap, img_format):
    """Split IMAGE_PATH into a 3×3 grid of tiles sized for 8.5×11\" printing.

    Tile naming: tile_ROW_COL.ext  (row 1 = top, col 1 = left)
    """
    tile_w, tile_h, grid_w, grid_h, overlap_px = _grid_dimensions(dpi, orientation, overlap)

    if output_dir is None:
        output_dir = image_path.parent / f"{image_path.stem}_tiles"
    output_dir.mkdir(parents=True, exist_ok=True)

    sheet_label = (
        f"{SHEET_WIDTH_IN}×{SHEET_HEIGHT_IN}"
        if orientation == "portrait"
        else f"{SHEET_HEIGHT_IN}×{SHEET_WIDTH_IN}"
    )

    click.echo(f"Loading  : {image_path}")
    img = Image.open(image_path).convert("RGB")
    click.echo(f"Source   : {img.size[0]}×{img.size[1]} px")

    click.echo(f"Resizing : {grid_w}×{grid_h} px (fit={fit}) …")
    img = _resize(img, grid_w, grid_h, fit)

    click.echo(f"Splitting: {ROWS}×{COLS} tiles, {tile_w}×{tile_h} px each ({sheet_label}\" @ {dpi} DPI)")
    if overlap_px:
        click.echo(f"Overlap  : {overlap_px} px ({overlap}\")")

    save_kwargs = {"dpi": (dpi, dpi)}
    if img_format == "jpg":
        save_kwargs.update(quality=95, subsampling=0)

    for row in range(ROWS):
        for col in range(COLS):
            left = col * (tile_w - overlap_px)
            top = row * (tile_h - overlap_px)
            tile = img.crop((left, top, left + tile_w, top + tile_h))
            out_path = output_dir / f"tile_{row + 1}_{col + 1}.{img_format}"
            tile.save(out_path, **save_kwargs)
            click.echo(f"  → {out_path}")

    click.echo(f"\nDone! {ROWS * COLS} tiles written to {output_dir}/")
    click.echo(f"Print each tile at {sheet_label}\" and assemble as a {ROWS}×{COLS} poster.")


if __name__ == "__main__":
    main()
