from PIL import Image
import os
import sys

# python wallpaper_multi.py iphone
# python wallpaper_multi.py desktop


# -------- CONFIG --------
IPHONE_RATIO = 19.5 / 9      # height / width
DESKTOP_RATIO = 16 / 9       # width / height
IPADE_RATIO = 4 / 3       # height / width

SRC_DIR = os.path.expanduser("~/Downloads/Src")
SUPPORTED_EXTS = (".png", ".jpg", ".jpeg", ".webp")
# ------------------------

if len(sys.argv) != 3 or sys.argv[1] not in ("iphone", "desktop", "ipad") or sys.argv[2] not in ("td", "sd") :
    print("Usage: python wallpaper_pad.py [iphone|desktop|ipad] [td|sd]")
    sys.exit(1)

MODE = sys.argv[1]
MTHD = sys.argv[2].lower().strip() if sys.argv[2].lower().strip() in ("td", "sd") else "td"

def avg_color_from_strip(img, box):
    strip = img.crop(box)
    pixels = list(strip.getdata())
    return tuple(
        sum(p[i] for p in pixels) // len(pixels)
        for i in range(3)
    )

for filename in os.listdir(SRC_DIR):
    if not filename.lower().endswith(SUPPORTED_EXTS):
        continue

    path = os.path.join(SRC_DIR, filename)

    try:
        img = Image.open(path).convert("RGB")
    except Exception as e:
        print(f"Skipping {filename}: {e}")
        continue

    w, h = img.size

    if MODE == "iphone":
        target_h = int(w * IPHONE_RATIO)

        if target_h <= h:
            print(f"Skipping {filename}: already tall enough")
            continue
        
        if MTHD == "td":
            pad_top = (target_h - h) // 2
            pad_bottom = target_h - h - pad_top
            # Top 2 pixel rows
            color_top = avg_color_from_strip(img, (0, 0, w, 2))
            # Bottom 2 pixel rows
            color_bottom = avg_color_from_strip(img, (0, h - 2, w, h))

            canvas = Image.new("RGB", (w, target_h))

            top_fill = Image.new("RGB", (w, pad_top), color_top)
            bottom_fill = Image.new("RGB", (w, pad_bottom), color_bottom)

            canvas.paste(top_fill, (0,0))
            canvas.paste(img, (0, pad_top))
            canvas.paste(bottom_fill, (0, pad_top + h) )
            suffix = "_iphone"

        else:
            pad_top = target_h - h

            # Top 2 pixel rows
            color = avg_color_from_strip(img, (0, 0, w, 2))

            canvas = Image.new("RGB", (w, target_h), color)
            canvas.paste(img, (0, pad_top))

            suffix = "_iphone"

    else:  # desktop
        
        target_w = int(h * DESKTOP_RATIO)
        suffix = "_desktop"
        if MODE == "ipad":
            target_w = int(h * IPADE_RATIO)
            suffix = "_ipad"
        
        if target_w <= w:
            print(f"Skipping {filename}: already wide enough")
            continue

        total_pad = target_w - w
        pad_left = total_pad // 2
        pad_right = total_pad - pad_left

        # Left & right 2 pixel columns
        left_color = avg_color_from_strip(img, (0, 0, 2, h))
        right_color = avg_color_from_strip(img, (w - 2, 0, w, h))

        canvas = Image.new("RGB", (target_w, h))
        canvas.paste(left_color, (0, 0, pad_left, h))
        canvas.paste(right_color, (pad_left + w, 0, target_w, h))
        canvas.paste(img, (pad_left, 0))

        

    name, ext = os.path.splitext(filename)
    out_path = os.path.join(SRC_DIR, f"{name}{suffix}{ext}")
    canvas.save(out_path)

    print(f"Processed ({MODE}): {filename}")

print("Done.")
