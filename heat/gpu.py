"""Reads the GPU temperature and steers it by moving the power limit."""
import subprocess


def nvidia_smi(*args):
    return subprocess.run(["nvidia-smi", "-i", "0", *args], capture_output=True, text=True, check=True).stdout


def query(fields):
    return [float(v) for v in nvidia_smi(f"--query-gpu={fields}", "--format=csv,noheader,nounits").split(",")]


class Gpu:
    def __init__(self):
        self.default, self.low, self.high = query("power.default_limit,power.min_limit,power.max_limit")
        self.limit = self.default
        self.target = 50
        self.temperature = 0.0
        self.can_set = True

    def next_limit(self):
        if self.temperature < self.target:
            return min(self.high, self.limit + 5)
        if self.temperature > self.target:
            return max(self.low, self.limit - 5)
        return self.limit

    def update(self):
        try:
            self.temperature, = query("temperature.gpu")
        except (OSError, ValueError, subprocess.CalledProcessError) as e:
            print(f"GPU reading failed: {e}")
            return
        if self.can_set:
            self.set_limit(self.next_limit())

    def set_limit(self, watts):
        try:
            nvidia_smi("-pl", str(int(watts)))
            self.limit = watts
        except (OSError, subprocess.CalledProcessError):
            self.can_set = False
            print("Cannot set the GPU power limit (needs an administrator terminal). Showing temperature only.")

    def close(self):
        if self.can_set:
            self.set_limit(self.default)
