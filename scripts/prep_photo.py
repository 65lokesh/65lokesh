#!/usr/bin/env python3
"""
prep_photo.py <input.jpg>

Removes the background, boosts local contrast (CLAHE), and composites
onto pure white so the ASCII ramp maps background -> blank space.
Writes source-prepped.png next to the script's working directory.
"""
import sys
import io
import numpy as np
import cv2
from PIL import Image
from rembg import remove


def prep(input_path: str, output_path: str = "source-prepped.png"):
    with open(input_path, "rb") as f:
        input_bytes = f.read()

    # 1. Remove background -> RGBA with subject isolated
    result_bytes = remove(input_bytes)
    subject = Image.open(io.BytesIO(result_bytes)).convert("RGBA")

    # 2. Composite onto pure white
    white_bg = Image.new("RGBA", subject.size, (255, 255, 255, 255))
    composited = Image.alpha_composite(white_bg, subject).convert("RGB")

    # 3. Boost local contrast with CLAHE (on the grayscale version)
    gray = cv2.cvtColor(np.array(composited), cv2.COLOR_RGB2GRAY)
    clahe = cv2.createCLAHE(clipLimit=2.5, tileGridSize=(8, 8))
    contrasted = clahe.apply(gray)

    # Re-flatten background to pure white using the alpha mask from rembg
    alpha = np.array(subject)[:, :, 3]
    contrasted[alpha < 10] = 255

    out = Image.fromarray(contrasted)
    out.save(output_path)
    print(f"Wrote {output_path} ({out.size[0]}x{out.size[1]})")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python prep_photo.py <input.jpg>")
        sys.exit(1)
    prep(sys.argv[1])
