"""Speaks each prompt with Parler TTS, in its own process because the model can crash."""
import subprocess
import sys


class Voice:
    MAX_RESTARTS = 10

    def __init__(self):
        self.starts = 0
        self.start()

    def start(self):
        self.starts += 1
        self.process = subprocess.Popen([sys.executable, __file__], stdin=subprocess.PIPE, text=True, encoding="utf-8")

    def say(self, text):
        if self.process.poll() is not None:
            if self.starts > self.MAX_RESTARTS:
                return
            print("Voice stopped, restarting")
            self.start()
        try:
            print(text, file=self.process.stdin, flush=True)
        except OSError:
            pass  # it died just now, the next prompt restarts it

    def close(self):
        self.process.terminate()


def main():
    import sounddevice as sd
    import torch
    from parler_tts import ParlerTTSForConditionalGeneration
    from transformers import AutoTokenizer

    name = "parler-tts/parler-tts-mini-v1"
    device = "cuda" if torch.cuda.is_available() else "cpu"
    model = ParlerTTSForConditionalGeneration.from_pretrained(name).to(device)
    tokenizer = AutoTokenizer.from_pretrained(name)

    def encode(text):
        return tokenizer(text, return_tensors="pt").input_ids.to(device)

    speaker = encode("Cate Blanchett, speaking in a slow and emotional way")
    sys.stdin.reconfigure(encoding="utf-8")
    for line in sys.stdin:
        audio = model.generate(input_ids=speaker, prompt_input_ids=encode(line.strip() + "    "))
        sd.wait()  # let the previous sentence finish
        sd.play(audio.cpu().numpy().squeeze(), model.config.sampling_rate)
    sd.wait()


if __name__ == "__main__":
    main()
