"""Generate the star background with Python 3 and WebP-enabled Pillow."""

import io
import math
import random
from pathlib import Path

from PIL import Image, ImageSequence, features

IMAGES_DIR = Path(__file__).resolve().parent / "src/assets/images"
STARS_DIR = IMAGES_DIR / "pixel stars"
OUTPUT_FILE = IMAGES_DIR / "star_background.webp"
CANVAS_SIZE = (800, 400)
CELLS_PER_SIDE = 8
CELL_SIZE = (CANVAS_SIZE[0] // CELLS_PER_SIDE, CANVAS_SIZE[1] // CELLS_PER_SIDE)
MIN_DISTANCE = 20


def load_sprites():
    sprites = []
    cell_width, cell_height = CELL_SIZE
    for path in sorted(STARS_DIR.glob("*.gif")):
        with Image.open(path) as sprite:
            frames = [frame.convert("RGBA") for frame in ImageSequence.Iterator(sprite)]
        width, height = frames[0].size
        if width <= cell_width * 0.9 and height <= cell_height * 0.9:
            sprites.append(frames)
    if not sprites:
        raise SystemExit(f"No usable star GIFs in {STARS_DIR}")
    return sprites


def place_stars(sprites):
    stars = []
    centers = []
    cell_width, cell_height = CELL_SIZE
    for cell_x in range(CELLS_PER_SIDE):
        for cell_y in range(CELLS_PER_SIDE):
            if random.random() >= 0.6:
                continue
            frames = random.choice(sprites)
            width, height = frames[0].size
            left, top = cell_x * cell_width, cell_y * cell_height
            for _ in range(50):
                x = random.randint(left, left + cell_width - width)
                y = random.randint(top, top + cell_height - height)
                center = (x + width / 2, y + height / 2)
                if all(math.dist(center, other) >= MIN_DISTANCE for other in centers):
                    stars.append((x, y, frames))
                    centers.append(center)
                    break
    return stars


def render_frame(stars, index):
    canvas = Image.new("RGBA", CANVAS_SIZE)
    height = CANVAS_SIZE[1]
    for x, y, frames in stars:
        frame = frames[index % len(frames)]
        canvas.paste(frame, (x, (y + index) % height), frame)
    return canvas


def encode_frames(frames):
    # Pass a single seekable animation to Pillow's WebP writer so it doesn't
    # collect the rendered RGBA canvases in a list.
    with io.BytesIO() as indexed, io.BytesIO() as webp:
        next(frames).save(
            indexed,
            append_images=frames,
            format="GIF",
            save_all=True,
            disposal=2,
            optimize=False,
        )
        with Image.open(indexed) as animation:
            animation.save(
                webp,
                format="WEBP",
                save_all=True,
                background=(0, 0, 0, 0),
                duration=0,
                loop=0,
                lossless=True,
                method=6,
                minimize_size=True,
            )
        return webp.getvalue()


def create_star_background():
    sprites = load_sprites()
    if not features.check("webp"):
        raise SystemExit("Missing dependency: Pillow must have WebP support")
    stars = place_stars(sprites)
    frames = (render_frame(stars, index) for index in range(CANVAS_SIZE[1]))
    OUTPUT_FILE.write_bytes(encode_frames(frames))
    print(f"Generated star background saved to {OUTPUT_FILE}")


if __name__ == "__main__":
    create_star_background()