# image-splitter

Split any image into a **3×3 grid of tiles**, each sized for printing on an **8½×11" sheet**, so you can assemble them into a physical poster.

## Requirements

- [UV](https://docs.astral.sh/uv/) (Python dependency manager)

## Usage

```bash
uv run main.py <IMAGE_PATH> [OPTIONS]
```

### Arguments

| Argument | Description |
|---|---|
| `IMAGE_PATH` | Path to the source image (JPEG, PNG, TIFF, etc.) |

### Options

| Option | Default | Description |
|---|---|---|
| `-o`, `--output-dir PATH` | `<image_stem>_tiles/` | Directory to write the 9 tile files into |
| `--dpi INT` | `300` | Print resolution in DPI |
| `--orientation [portrait\|landscape]` | `portrait` | Paper orientation per tile |
| `--fit [cover\|contain\|stretch]` | `cover` | How to map the image to the grid |
| `--overlap INCHES` | `0.0` | Overlap between adjacent tiles (useful as a cutting margin when assembling) |
| `--format [png\|jpg\|tiff]` | `png` | Output file format |

### Fit modes

- **cover** — scales and center-crops the image to fill the full grid (no white borders, some edge content may be clipped)
- **contain** — scales the image to fit entirely inside the grid with white padding on two sides
- **stretch** — distorts the image to fill the grid exactly

## Examples

```bash
# Basic usage — split photo.jpg into 9 PNG tiles in ./photo_tiles/
uv run main.py photo.jpg

# Landscape orientation, JPEG output, saved to ./output/
uv run main.py photo.jpg --orientation landscape --format jpg -o ./output

# Add 0.25" overlap for easier assembly alignment
uv run main.py photo.jpg --overlap 0.25
```

## Output

Nine files are created named `tile_ROW_COL.<ext>`:

```
tile_1_1  tile_1_2  tile_1_3
tile_2_1  tile_2_2  tile_2_3
tile_3_1  tile_3_2  tile_3_3
```

Each tile is a full 8½×11" page at the specified DPI. Print all nine, lay them out in order, and tape or mount them together to form the poster.

At 300 DPI (default), each tile is **2550×3300 px** (portrait) and the assembled poster is **25.5×33"**.
