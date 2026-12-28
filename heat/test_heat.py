"""Run with: uv run heat/test_heat.py (no GPU or camera needed)"""
import numpy as np

from camera import crop_square
from gpu import Gpu
from main import approach
from prompts import PROMPT_PAIRS

gpu = Gpu.__new__(Gpu)
gpu.low, gpu.high, gpu.target = 150, 500, 60
for temperature, limit, expected in [(50, 450, 455), (70, 450, 445), (60, 450, 450), (50, 498, 500), (70, 152, 150)]:
    gpu.temperature, gpu.limit = temperature, limit
    assert gpu.next_limit() == expected

assert [approach(25, t) for t in (50, 0, 25)] == [26, 24, 25]

frame = np.zeros((100, 300, 3), np.uint8)
frame[:, 100:200, 0] = 255  # blue centre square in OpenCV's BGR order
assert (crop_square(frame, 64) == (0, 0, 255)).all()

for pair in PROMPT_PAIRS:
    assert pair["display"] and ("target_temp" in pair or (pair["generate"] and 0 <= pair["steps"] <= 50))
print("ok")
