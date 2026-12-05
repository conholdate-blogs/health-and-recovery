"""Side-by-side BEFORE | AFTER images for slides and the post: pair.py <screenshots dir> <out dir> (needs pillow)."""
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

FONT = ImageFont.truetype("/System/Library/Fonts/Supplemental/Arial Bold.ttf", 26)
BAR, GAP = 46, 16


def main() -> None:
    src, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(exist_ok=True)
    for before in sorted(src.glob("*-before.png")):
        key = before.name[: -len("-before.png")]
        after = src / f"{key}-after.png"
        if not after.exists():
            continue
        ims = [Image.open(before).convert("RGB"), Image.open(after).convert("RGB")]
        canvas = Image.new("RGB", (sum(i.width for i in ims) + GAP, max(i.height for i in ims) + BAR), "white")
        draw = ImageDraw.Draw(canvas)
        x = 0
        for im, label, colour in zip(ims, ["BEFORE", "AFTER"], ["#c0392b", "#1e8e3e"], strict=True):
            draw.rectangle([x, 0, x + im.width, BAR - 6], fill=colour)
            draw.text((x + 16, 8), label, font=FONT, fill="white")
            canvas.paste(im, (x, BAR))
            draw.rectangle([x, BAR, x + im.width - 1, BAR + im.height - 1], outline="#d0d0d0", width=2)
            x += im.width + GAP
        canvas.save(out / f"{key}-pair.png")
        print(key, canvas.size)


if __name__ == "__main__":
    main()
