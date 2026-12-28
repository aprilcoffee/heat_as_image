# Heat as (Generative) Image Making

[Writing and research can be found here](https://aprilcoffee.github.io/heat_as_image/)

A camera image is diffused in real time. The computation heats the GPU, the program steers that heat towards a target temperature, and the screen alternates between the generated image and the temperature. A synthetic voice reads the captions.

Everything runs in one Python program. The original version (Processing, TouchDesigner, OSC and NDI) is kept in [`archive/`](archive/).

## Run

Needs an NVIDIA GPU, a webcam and [uv](https://docs.astral.sh/uv/).

```bash
uv run heat/main.py                      # webcam 0
uv run heat/main.py --source video.mp4   # another webcam index, a video or an image
uv run heat/main.py --model stabilityai/sdxl-turbo   # larger model: slower, more heat
```

The first run downloads the models. The window opens on the second screen if there is one. Any key switches between image and temperature, Esc quits.

Changing the GPU power limit needs an administrator terminal. Without it the program runs normally and only shows the temperature. The default limit is restored on exit.

## Files

| File | Role |
|---|---|
| `heat/main.py` | Sequence of prompts, main loop |
| `heat/stream_diffusion.py` | `StreamDiffusion` class, replaces the TouchDesigner component |
| `heat/display.py` | Fullscreen image, caption and temperature, replaces the Processing sketch |
| `heat/camera.py` | Webcam, video or image input |
| `heat/gpu.py` | Temperature reading and power limit |
| `heat/voice.py` | Parler TTS in a separate process |
| `heat/prompts.py` | Prompts, diffusion steps and target temperatures |

## License

MIT, see [LICENSE](LICENSE).
