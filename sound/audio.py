import os
import pygame


class AudioManager:
    """Manages background music and audio playback."""

    def __init__(self, bg_filename: str = "mystic_bg.wav", volume: float = 0.45):
        self.volume = volume
        self.loaded = False
        self.muted = False
        self.bg_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), bg_filename)

        if os.path.exists(self.bg_path):
            try:
                pygame.mixer.init()
                pygame.mixer.music.load(self.bg_path)
                pygame.mixer.music.set_volume(self.volume)
                pygame.mixer.music.play(-1)
                self.loaded = True
            except pygame.error:
                pass

    def toggle_mute(self):
        if not self.loaded:
            return
        self.muted = not self.muted
        pygame.mixer.music.set_volume(0.0 if self.muted else self.volume)
