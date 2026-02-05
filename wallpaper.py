from PIL import Image
import os

# iPhone portrait aspect ratio (height / width)
IPHONE_RATIO = 19.5 / 9

SRC_DIR = os.path.expanduser("~/Downloads/Src")

SUPPORTED_EXTS = (".png", ".jpg", ".jpeg", ".webp")

for filename in os.listdir(SRC_DIR):
    if not filename.lower().endswith(SUPPORTED_EXTS):
        continue

    input_path = os.path.join(SRC_DIR, filename)

    try:
        img = Image.open(input_path).convert("RGB")
    except Exception as e:
        print(f"Skipping {filename}: {e}")
        continue

    w, h = img.size
    target_h = int(w * IPHONE_RATIO)

    # Skip if no padding needed
    if target_h <= h:
        print(f"Skipping {filename}: already tall enough")
        continue

    extra_h = target_h - h

    # Average top 2 pixel rows
    top_strip = img.crop((0, 0, w, 2))
    pixels = list(top_strip.getdata())
    avg_color = tuple(
        sum(p[i] for p in pixels) // len(pixels)
        for i in range(3)
    )

    # New canvas
    canvas = Image.new("RGB", (w, target_h), avg_color)
    canvas.paste(img, (0, extra_h))

    name, ext = os.path.splitext(filename)
    out_path = os.path.join(SRC_DIR, f"{name}_iphone{ext}")
    canvas.save(out_path)

    print(f"Processed: {filename} → {name}_iphone{ext}")

print("Done.")
