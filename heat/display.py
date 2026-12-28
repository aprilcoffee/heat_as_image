"""Fullscreen window: the diffused image with its caption, or the GPU temperature."""
from pathlib import Path

import pygame

FONT = Path(__file__).with_name("anonymous_pro.ttf")


class Display:
    def __init__(self):
        pygame.init()
        screens = pygame.display.get_num_displays()
        self.screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN, display=min(1, screens - 1))
        pygame.mouse.set_visible(False)
        self.title_font = pygame.font.Font(FONT, 150)
        self.caption_font = pygame.font.Font(FONT, 27)
        self.caption_font.align = pygame.FONT_CENTER
        self.show_temperature = False
        self.caption = ""
        self.frame = None
        self.image = pygame.Surface(self.screen.get_size())
        self.previous = self.image

    def handle_events(self):
        """Any key toggles the temperature, Esc quits. Returns False to quit."""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYUP:
                if event.key == pygame.K_ESCAPE:
                    return False
                self.show_temperature = not self.show_temperature
        return True

    def draw(self, frame, temperature):
        w, h = self.screen.get_size()
        self.screen.fill("black")
        if self.show_temperature:
            text = self.title_font.render(f"{temperature:.1f}°C", True, "white")
            self.screen.blit(text, text.get_rect(center=(w // 2, h // 2)))
        elif frame is not None:
            if frame is not self.frame:
                self.frame = frame
                self.previous = self.image
                # The square image fills the whole screen, as in the Processing sketch.
                surface = pygame.surfarray.make_surface(frame.swapaxes(0, 1))
                self.image = pygame.transform.smoothscale(surface, (w, h))
            # Two consecutive frames multiplied: the dark, ghosted look of the sketch.
            self.screen.blit(self.previous, (0, 0))
            self.screen.blit(self.image, (0, 0), special_flags=pygame.BLEND_RGB_MULT)
            # A black outline under the white text keeps it readable on bright images.
            for color, outline in (("black", 2), ("white", 0)):
                self.caption_font.outline = outline
                text = self.caption_font.render(self.caption, True, color, wraplength=int(w * 0.86))
                self.screen.blit(text, text.get_rect(center=(w // 2, h * 0.85)))
        pygame.display.flip()
