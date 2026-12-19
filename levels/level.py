import random
import pygame


class Star:
    def __init__(self, width: int, height: int):
        self.width = width
        self.height = height
        self.reset(random_y=True)

    def reset(self, random_y: bool = False):
        self.x = random.uniform(0, self.width)
        self.y = random.uniform(0, self.height) if random_y else -4
        layer = random.choices([1, 2, 3], weights=[0.55, 0.30, 0.15])[0]
        self.speed = layer * 1.1 + random.uniform(0, 0.5)
        self.size = layer
        shade = 90 + layer * 50
        self.color = (shade, shade, min(255, shade + 25))

    def update(self, dt: float):
        self.y += self.speed * dt * 60
        if self.y > self.height + 4:
            self.reset(random_y=False)

    def draw(self, surf: pygame.Surface):
        pygame.draw.rect(surf, self.color, (int(self.x), int(self.y), self.size, self.size))


class Level:
    """Manages scrolling starfield, wave progression, and enemy spawning."""

    def __init__(self, width: int, height: int, star_count: int = 110):
        self.width = width
        self.height = height
        self.stars = [Star(width, height) for _ in range(star_count)]
        self.wave = 1
        self.kills_in_wave = 0
        self.spawn_timer = 0.9

    def update_stars(self, dt: float):
        for star in self.stars:
            star.update(dt)

    def draw_stars(self, surf: pygame.Surface):
        for star in self.stars:
            star.draw(surf)

    def register_kill(self):
        self.kills_in_wave += 1
        wave_target = 8 + self.wave * 4
        if self.kills_in_wave >= wave_target:
            self.wave += 1
            self.kills_in_wave = 0

    def next_enemy_spec(self, dt: float):
        """Returns (kind, x) when it's time to spawn an enemy, else None."""
        self.spawn_timer -= dt
        if self.spawn_timer <= 0:
            roll = random.random()
            if self.wave >= 3 and roll < 0.18:
                kind = "cruiser"
            elif self.wave >= 2 and roll < 0.50:
                kind = "weaver"
            else:
                kind = "scout"
            x = random.uniform(45, self.width - 45)
            self.spawn_timer = max(0.35, 1.05 - self.wave * 0.06) * random.uniform(0.7, 1.25)
            return kind, x
        return None
