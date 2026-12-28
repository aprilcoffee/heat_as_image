"""Real-time img2img in plain Python. Replaces the StreamDiffusionTD TouchDesigner component."""
import torch
from diffusers import AutoencoderTiny, AutoPipelineForText2Image, LCMScheduler


class StreamDiffusion:
    """Call with an RGB uint8 array (size, size, 3), get the diffused one back.

    `step` follows the TouchDesigner "Step Schedule": 1 changes the image most, 49 stays closest to it.
    Set `prompt` and `step` from any thread, the next call uses them.
    Works with one-step models of the SD and SDXL families, such as sd-turbo and sdxl-turbo.
    """

    @torch.inference_mode()
    def __init__(self, model="stabilityai/sd-turbo", size=512, seed=2, device="cuda"):
        half = {"device": device, "dtype": torch.float16}
        self.size, self.step, self.prompt = size, 25, ""
        self.pipe = AutoPipelineForText2Image.from_pretrained(model, torch_dtype=torch.float16, variant="fp16")
        self.xl = hasattr(self.pipe, "text_encoder_2")
        self.pipe.vae = AutoencoderTiny.from_pretrained(
            "madebyollin/taesdxl" if self.xl else "madebyollin/taesd", torch_dtype=torch.float16)
        self.pipe.to(device)
        scheduler = LCMScheduler.from_config(self.pipe.scheduler.config)
        scheduler.set_timesteps(50)
        self.schedule = [(t, scheduler.alphas_cumprod[t].item()) for t in scheduler.timesteps.tolist()]

        # Fixed input tensors: the recorded graph always reads from these.
        # The same noise for every frame keeps the moving image stable.
        self.noise = torch.randn(1, 4, size // 8, size // 8, generator=torch.Generator(device).manual_seed(seed), **half)
        self.image = torch.zeros(size, size, 3, device=device, dtype=torch.uint8)
        self.timestep = torch.tensor(0, device=device)
        self.alpha = torch.tensor(1.0, device=device)
        self.time_ids = torch.tensor([[size, size, 0, 0, size, size]], **half)  # image size, SDXL only
        self.encoded_prompt = self.prompt
        self.embeds = self._encode(self.prompt)

        # Replaying a CUDA graph skips the Python overhead, which took longer than the GPU work itself.
        self._diffuse()  # warm up before recording
        self.graph = torch.cuda.CUDAGraph()
        with torch.cuda.graph(self.graph):
            self.output = self._diffuse()

    def _encode(self, prompt):
        encoded = self.pipe.encode_prompt(
            prompt=prompt, device=self.pipe.device, num_images_per_prompt=1, do_classifier_free_guidance=False)
        return (encoded[0], encoded[2]) if self.xl else (encoded[0],)

    def _diffuse(self):
        added = {"text_embeds": self.embeds[1], "time_ids": self.time_ids} if self.xl else None
        latents = self.pipe.vae.encode(self.image.permute(2, 0, 1)[None].half() / 127.5 - 1).latents
        signal, noise = self.alpha ** 0.5, (1 - self.alpha) ** 0.5
        noisy = signal * latents + noise * self.noise
        predicted = self.pipe.unet(
            noisy, self.timestep, encoder_hidden_states=self.embeds[0], added_cond_kwargs=added).sample
        image = self.pipe.vae.decode((noisy - noise * predicted) / signal).sample[0].permute(1, 2, 0)
        return ((image + 1) * 127.5).clamp(0, 255).byte()

    @torch.inference_mode()
    def __call__(self, frame):
        # Encoding here, not in the caller's thread: competing with this one froze the picture for a second.
        prompt = self.prompt
        if prompt != self.encoded_prompt:
            for tensor, new in zip(self.embeds, self._encode(prompt)):
                tensor.copy_(new)
            self.encoded_prompt = prompt
        timestep, alpha = self.schedule[min(max(self.step, 1), 49)]
        self.image.copy_(torch.from_numpy(frame))
        self.timestep.fill_(timestep)
        self.alpha.fill_(alpha)
        self.graph.replay()
        return self.output.cpu().numpy()
