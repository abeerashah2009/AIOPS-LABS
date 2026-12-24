import numpy as np
import torch
from torchvision.ops import box_iou as tv_iou, nms as tv_nms

from cvlab_utils import box_iou, nms, yolo_to_xyxy, xyxy_to_yolo


def rand_boxes(rng, n):
    xy = rng.uniform(0, 300, (n, 2))
    wh = rng.uniform(5, 100, (n, 2))
    return np.hstack([xy, xy + wh])


rng = np.random.default_rng(0)
a = np.array([[0, 0, 10, 10]], dtype=float)
cases = [
    ([0, 0, 10, 10], 1.0),
    ([5, 0, 15, 10], 1 / 3),
    ([10, 0, 20, 10], 0.0),
    ([20, 20, 30, 30], 0.0),
    ([2, 2, 8, 8], 0.36),
]
for b, exp in cases:
    got = box_iou(a, np.array([b], dtype=float))[0, 0]
    assert abs(got - exp) < 1e-6, (
        f"IoU([0,0,10,10], {b}) = {got:.4f}, expected {exp:.4f}"
    )
print("[ok] hand-computed IoU cases (identical, half overlap, touching, disjoint, contained)")

A, B = rand_boxes(rng, 50), rand_boxes(rng, 40)
ref = tv_iou(torch.from_numpy(A), torch.from_numpy(B)).numpy()
got = box_iou(A, B)
assert got.shape == (50, 40), f"wrong shape {got.shape}"
assert np.allclose(got, ref, atol=1e-6), "box_iou differs from torchvision"
print("[ok] box_iou matches torchvision on 50x40 random boxes")

for thr in (0.3, 0.5, 0.7):
    boxes, scores = rand_boxes(rng, 200), rng.uniform(0, 1, 200)
    ref = tv_nms(torch.from_numpy(boxes), torch.from_numpy(scores), thr).numpy()
    got = nms(boxes, scores, thr)
    assert np.array_equal(got, ref), (
        f"nms differs at thr={thr}: kept {len(got)} vs {len(ref)}"
    )
print("[ok] nms matches torchvision at IoU thresholds 0.3 / 0.5 / 0.7")

box = yolo_to_xyxy(0.5, 0.5, 0.25, 0.5, 640, 480)
assert np.allclose(box, [240, 120, 400, 360])
assert np.allclose(xyxy_to_yolo(*box, 640, 480), [0.5, 0.5, 0.25, 0.5])
print("[ok] YOLO <-> xyxy round trip")
print("ALL TESTS PASSED")
