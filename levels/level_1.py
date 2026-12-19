import random
from .level import Level


class Level1(Level):
    """Level 1: 2-minute (120s) scripted pacing using the current enemy types."""

    NAME = "Level 1"
    DURATION = 120.0  # seconds (2 minutes)

    def __init__(self, width: int, height: int, star_count: int = 110):
        super().__init__(width, height, star_count=star_count)
        self.elapsed = 0.0
        self.time_left = self.DURATION
        self.spawning_done = False

    def update(self, dt: float):
        """Advance level timer and background stars."""
        self.update_stars(dt)
        if not self.spawning_done:
            self.elapsed = min(self.DURATION, self.elapsed + dt)
            self.time_left = max(0.0, self.DURATION - self.elapsed)
            if self.elapsed >= self.DURATION:
                self.spawning_done = True

        # Escalate wave phase smoothly across the 2 minutes
        if self.elapsed < 25.0:
            self.wave = 1
        elif self.elapsed < 55.0:
            self.wave = 2
        elif self.elapsed < 90.0:
            self.wave = 3
        else:
            self.wave = 4

    def formatted_time_left(self) -> str:
        total = max(0, int(self.time_left + 0.999))
        mins, secs = divmod(total, 60)
        return f"{mins:02d}:{secs:02d}"

    def next_enemy_spec(self, dt: float):
        """Returns (kind, x) when it's time to spawn an enemy, else None."""
        if self.spawning_done:
            return None

        self.spawn_timer -= dt
        if self.spawn_timer > 0:
            return None

        roll = random.random()
        if self.wave == 1:
            # 0:00 - 0:25: Scouts only
            kind = "scout"
            base_delay = 0.95
        elif self.wave == 2:
            # 0:25 - 0:55: Scouts and weavers
            kind = "weaver" if roll < 0.45 else "scout"
            base_delay = 0.82
        elif self.wave == 3:
            # 0:55 - 1:30: All enemy types
            if roll < 0.20:
                kind = "cruiser"
            elif roll < 0.55:
                kind = "weaver"
            else:
                kind = "scout"
            base_delay = 0.72
        else:
            # 1:30 - 2:00: Intense finale
            if roll < 0.30:
                kind = "cruiser"
            elif roll < 0.65:
                kind = "weaver"
            else:
                kind = "scout"
            base_delay = 0.58

        x = random.uniform(45, self.width - 45)
        self.spawn_timer = max(0.32, base_delay * random.uniform(0.75, 1.25))
        return kind, x
