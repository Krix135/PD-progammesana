"""Prepare layers for the Part 1 edit.

Builds, from the two AI portraits and their person masks:
  * clean background plates (person removed + inpainted) for 2.5D parallax
  * a small cut-out of the boy, colour-matched and blurred, composited into
    Maya's background (the hidden clue), in two positions ("A" and "B")

usage: python3 prep.py IMAGES_DIR
"""
import os
import sys

import cv2
import numpy as np

D = sys.argv[1]


def load(name):
    return cv2.imread(os.path.join(D, name), cv2.IMREAD_UNCHANGED)


def save(name, img):
    cv2.imwrite(os.path.join(D, name), img)


def clean_plate(img, mask, dilate=40):
    """Remove the person and fill the hole so the background can move separately."""
    m = (mask > 100).astype(np.uint8) * 255
    m = cv2.dilate(m, np.ones((dilate, dilate), np.uint8))
    small = cv2.resize(img, None, fx=0.25, fy=0.25, interpolation=cv2.INTER_AREA)
    ms = cv2.resize(m, (small.shape[1], small.shape[0]), interpolation=cv2.INTER_NEAREST)
    filled = cv2.inpaint(small, ms, 12, cv2.INPAINT_TELEA)
    filled = cv2.GaussianBlur(filled, (0, 0), 6)
    filled = cv2.resize(filled, (img.shape[1], img.shape[0]), interpolation=cv2.INTER_CUBIC)
    a = cv2.GaussianBlur(m.astype(np.float32) / 255.0, (0, 0), 8)[..., None]
    return (img * (1 - a) + filled * a).astype(np.uint8)


def boy_cutout(img, mask):
    ys, xs = np.where(mask > 128)
    y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
    rgb = img[y0:y1, x0:x1]
    a = mask[y0:y1, x0:x1]
    return rgb, a


def paste_small(bg, rgb, a, cx, foot_y, height, blur, gain, tint, hide_below=None):
    """Composite the boy (waist-up) small into a background.

    foot_y is where his waist line sits; below hide_below the cut-out fades so
    it reads as being behind parked cars.
    """
    s = height / rgb.shape[0]
    w = max(2, int(rgb.shape[1] * s))
    h = max(2, int(rgb.shape[0] * s))
    r = cv2.resize(rgb, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32)
    al = cv2.resize(a, (w, h), interpolation=cv2.INTER_AREA).astype(np.float32) / 255.0
    # match the soft, warm, out-of-focus street: darker, warmer, less contrast
    r = r * gain
    r = r * np.array(tint, np.float32)[None, None, :]
    mean = r.mean(axis=(0, 1), keepdims=True)
    r = mean + (r - mean) * 0.75
    if blur > 0:
        r = cv2.GaussianBlur(r, (0, 0), blur)
        al = cv2.GaussianBlur(al, (0, 0), blur * 0.8)
    x0 = int(cx - w / 2)
    y0 = int(foot_y - h)
    if hide_below is not None:
        rows = np.arange(h)[:, None] + y0
        fade = np.clip((hide_below - rows) / 20.0, 0, 1) ** 1.5
        al = al * fade
    out = bg.astype(np.float32).copy()
    ys0, ys1 = max(0, y0), min(bg.shape[0], y0 + h)
    xs0, xs1 = max(0, x0), min(bg.shape[1], x0 + w)
    sub_r = r[ys0 - y0:ys1 - y0, xs0 - x0:xs1 - x0]
    sub_a = al[ys0 - y0:ys1 - y0, xs0 - x0:xs1 - x0][..., None]
    out[ys0:ys1, xs0:xs1] = out[ys0:ys1, xs0:xs1] * (1 - sub_a) + sub_r * sub_a
    return np.clip(out, 0, 255).astype(np.uint8), (x0, y0, w, h)


maya = load("ref_maya.png")
boy = load("ref_boy.png")
m_maya = load("mask_maya.png")
m_boy = load("mask_boy.png")

save("plate_maya.png", clean_plate(maya, m_maya))
save("plate_boy.png", clean_plate(boy, m_boy))

rgb, a = boy_cutout(boy, m_boy)

# Hidden boy, position A: right-hand sidewalk under the street lamp, waist
# hidden behind the parked cars. Same in the wide shot and the street close-up.
maya_a, box_a = paste_small(maya, rgb, a, cx=1098, foot_y=805, height=96, blur=2.2,
                            gain=0.62, tint=(0.92, 0.97, 1.08), hide_below=806)
save("maya_boyA.png", maya_a)
plate_a, _ = paste_small(clean_plate(maya, m_maya), rgb, a, cx=1098, foot_y=805, height=96,
                         blur=2.2, gain=0.62, tint=(0.92, 0.97, 1.08), hide_below=806)
save("plate_maya_boyA.png", plate_a)

# Position B ("another rainy day"): mirrored frame, left-of-bus sidewalk.
maya_f = cv2.flip(maya, 1)
plate_f = cv2.flip(clean_plate(maya, m_maya), 1)
bx = 1152 - 815
maya_b, box_b = paste_small(maya_f, rgb, a, cx=bx, foot_y=792, height=88, blur=2.6,
                            gain=0.58, tint=(0.92, 0.97, 1.08), hide_below=796)
save("mayaflip_boyB.png", maya_b)
plate_b, _ = paste_small(plate_f, rgb, a, cx=bx, foot_y=792, height=88, blur=2.6,
                         gain=0.58, tint=(0.92, 0.97, 1.08), hide_below=796)
save("plate_mayaflip_boyB.png", plate_b)
save("mask_mayaflip.png", cv2.flip(m_maya, 1))

# Boy shots are mirrored so he faces left, toward Maya across the street.
save("boy_flip.png", cv2.flip(boy, 1))
save("plate_boy_flip.png", cv2.flip(cv2.imread(os.path.join(D, "plate_boy.png")), 1))
save("mask_boy_flip.png", cv2.flip(m_boy, 1))

with open(os.path.join(D, "hidden_boy_boxes.txt"), "w") as f:
    f.write(f"A {box_a}\nB {box_b}\n")
print("A", box_a, "B", box_b)
