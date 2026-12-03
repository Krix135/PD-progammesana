"""Person segmentation with the U2-Net human-seg ONNX model (from rembg releases).

usage: python3 segment.py MODEL.onnx IN.png OUT_MASK.png
"""
import sys
import numpy as np
import cv2
import onnxruntime as ort

model, src, dst = sys.argv[1:4]
img = cv2.imread(src)[:, :, ::-1].astype(np.float32) / 255.0
h, w = img.shape[:2]
sess = ort.InferenceSession(model, providers=["CPUExecutionProvider"])
inp = cv2.resize(img, (320, 320), interpolation=cv2.INTER_AREA)
inp = inp / max(inp.max(), 1e-6)
inp = (inp - np.array([0.485, 0.456, 0.406])) / np.array([0.229, 0.224, 0.225])
inp = inp.transpose(2, 0, 1)[None].astype(np.float32)
out = sess.run(None, {sess.get_inputs()[0].name: inp})[0][0, 0]
out = (out - out.min()) / (out.max() - out.min() + 1e-8)
mask = cv2.resize(out, (w, h), interpolation=cv2.INTER_CUBIC)
mask = np.clip(mask, 0, 1)
cv2.imwrite(dst, (mask * 255).astype(np.uint8))
print("mask", dst, mask.mean())
