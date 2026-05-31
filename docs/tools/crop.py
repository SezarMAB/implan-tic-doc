#!/usr/bin/env python3
"""Crop a region from a rendered page PNG.
Usage:
  crop.py <src_png> <out_png> <x> <y> <w> <h> [--frac]
Pixel mode (default): x,y,w,h are pixels.
--frac: x,y,w,h are fractions (0..1) of image width/height.
"""
import sys
from PIL import Image

def main():
    a = sys.argv[1:]
    frac = '--frac' in a
    a = [x for x in a if x != '--frac']
    src, out, x, y, w, h = a[0], a[1], float(a[2]), float(a[3]), float(a[4]), float(a[5])
    im = Image.open(src)
    W, H = im.size
    if frac:
        x, y, w, h = x*W, y*H, w*W, h*H
    box = (int(x), int(y), int(x+w), int(y+h))
    im.crop(box).save(out)
    print(f"cropped {out} {box} from {src} ({W}x{H})")

if __name__ == '__main__':
    main()
