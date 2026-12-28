"""Heat as (Generative) Image Making."""
import argparse
import itertools
import threading
import time

import pygame

from camera import Camera
from display import Display
from gpu import Gpu
from prompts import PROMPT_PAIRS
from stream_diffusion import StreamDiffusion
from voice import Voice

PROMPT_SECONDS = 10
TEMPERATURE_SECONDS = 8
STEP_SECONDS = 0.05  # time to move the diffusion steps by one


def approach(value, target):
    return value + (target > value) - (target < value)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", default="0", help="webcam index, video file or image file")
    parser.add_argument("--model", default="stabilityai/sd-turbo", help="for example stabilityai/sdxl-turbo")
    args = parser.parse_args()

    diffusion = StreamDiffusion(args.model)
    camera = Camera(args.source, diffusion.size)
    gpu = Gpu()
    voice = Voice()
    display = Display()
    stop = threading.Event()
    output = None

    def diffuse():
        # Runs without a frame limit on purpose: this load is what heats the GPU.
        nonlocal output
        try:
            while not stop.is_set():
                output = diffusion(camera.frame)
        finally:
            stop.set()  # a crash here closes the program instead of freezing the picture

    def regulate():
        while not stop.wait(0.2):
            gpu.update()

    workers = [threading.Thread(target=diffuse), threading.Thread(target=regulate)]
    try:
        camera.start()
        for worker in workers:
            worker.start()
        prompts = itertools.cycle(PROMPT_PAIRS)
        steps = target_steps = 25
        next_prompt = time.monotonic() + PROMPT_SECONDS
        next_step = 0
        clock = pygame.time.Clock()
        while display.handle_events() and not stop.is_set():
            now = time.monotonic()
            if now >= next_prompt:
                pair = next(prompts)
                print(pair)
                voice.say(pair["display"])
                display.show_temperature = "target_temp" in pair
                if display.show_temperature:
                    gpu.target = pair["target_temp"]
                    next_prompt = now + TEMPERATURE_SECONDS
                else:
                    target_steps = pair["steps"]
                    diffusion.prompt = pair["generate"]
                    display.caption = pair["display"]
                    next_prompt = now + PROMPT_SECONDS
            if now >= next_step:
                steps = approach(steps, target_steps)
                diffusion.step = steps
                next_step = now + STEP_SECONDS
            display.draw(output, gpu.temperature)
            clock.tick(60)
    except KeyboardInterrupt:
        pass
    finally:
        stop.set()
        for worker in workers:
            if worker.is_alive():
                worker.join()
        gpu.close()
        voice.close()
        pygame.quit()


if __name__ == "__main__":
    main()
