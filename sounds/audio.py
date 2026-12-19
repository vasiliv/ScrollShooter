import os
import pygame


class AudioManager:
    """Manages background music and sound effects."""

    def __init__(
        self,
        bg_filename: str = "mystic_bg.wav",
        volume: float = 0.45,
        shoot_filename: str = "shoot.wav",
        hit_filename: str = "hit.wav",
        sfx_volume: float = 0.35,
        hit_volume: float = 0.42,
    ):
        self.volume = volume
        self.sfx_volume = sfx_volume
        self.hit_volume = hit_volume
        self.loaded = False
        self.muted = False
        self.mixer_ready = False
        self.shoot_sound = None
        self.hit_sound = None

        sound_dir = os.path.dirname(os.path.abspath(__file__))
        self.bg_path = os.path.join(sound_dir, bg_filename)
        self.shoot_path = os.path.join(sound_dir, shoot_filename)
        self.hit_path = os.path.join(sound_dir, hit_filename)

        try:
            pygame.mixer.init()
            self.mixer_ready = True
        except pygame.error:
            return

        if os.path.exists(self.bg_path):
            try:
                pygame.mixer.music.load(self.bg_path)
                pygame.mixer.music.set_volume(self.volume)
                pygame.mixer.music.play(-1)
                self.loaded = True
            except pygame.error:
                pass

        if os.path.exists(self.shoot_path):
            try:
                self.shoot_sound = pygame.mixer.Sound(self.shoot_path)
                self.shoot_sound.set_volume(self.sfx_volume)
            except pygame.error:
                pass

        if os.path.exists(self.hit_path):
            try:
                self.hit_sound = pygame.mixer.Sound(self.hit_path)
                self.hit_sound.set_volume(self.hit_volume)
            except pygame.error:
                pass

    def play_shoot(self):
        if self.shoot_sound is not None and not self.muted:
            self.shoot_sound.play()

    def play_hit(self):
        if self.hit_sound is not None and not self.muted:
            self.hit_sound.play()

    def toggle_mute(self):
        if not self.mixer_ready:
            return
        self.muted = not self.muted
        if self.loaded:
            pygame.mixer.music.set_volume(0.0 if self.muted else self.volume)
        if self.shoot_sound is not None:
            self.shoot_sound.set_volume(0.0 if self.muted else self.sfx_volume)
        if self.hit_sound is not None:
            self.hit_sound.set_volume(0.0 if self.muted else self.hit_volume)
