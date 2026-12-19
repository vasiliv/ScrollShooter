import math
import os
import random
import sys
import pygame

from levels import Level1
from sounds import AudioManager

# --- Configuration ---
WIDTH, HEIGHT = 600, 800
FPS = 60
TITLE = "Vanguard Scroll — Pygame Space Shooter"

ASSETS_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "assets")

BG_COLOR = (8, 10, 20)
PLAYER_COLOR = (80, 220, 255)
BULLET_COLOR = (255, 240, 120)
HUD_COLOR = (230, 240, 255)


class Particle:
    def __init__(self, x: float, y: float, color: tuple[int, int, int]):
        angle = random.uniform(0, math.tau)
        speed = random.uniform(60, 260)
        self.x = x
        self.y = y
        self.vx = math.cos(angle) * speed
        self.vy = math.sin(angle) * speed
        self.life = random.uniform(0.25, 0.6)
        self.max_life = self.life
        self.color = color
        self.size = random.randint(2, 5)

    def update(self, dt: float):
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.vx *= 0.96
        self.vy *= 0.96
        self.life -= dt

    def draw(self, surf: pygame.Surface):
        if self.life <= 0:
            return
        alpha = max(0.0, self.life / self.max_life)
        radius = max(1, int(self.size * alpha))
        pygame.draw.circle(surf, self.color, (int(self.x), int(self.y)), radius)


class Bullet:
    def __init__(self, x: float, y: float, vy: float = -620, color=BULLET_COLOR, friendly: bool = True):
        self.x = x
        self.y = y
        self.vy = vy
        self.color = color
        self.friendly = friendly
        self.radius = 4 if friendly else 5

    @property
    def rect(self) -> pygame.Rect:
        return pygame.Rect(int(self.x - self.radius), int(self.y - 10), self.radius * 2, 20)

    def update(self, dt: float):
        self.y += self.vy * dt

    def draw(self, surf: pygame.Surface):
        if self.friendly:
            pygame.draw.rect(surf, self.color, (int(self.x - 2), int(self.y - 10), 4, 16), border_radius=2)
        else:
            pygame.draw.circle(surf, self.color, (int(self.x), int(self.y)), self.radius)


def load_enemy_sprites() -> list[pygame.Surface]:
    enemies_dir = os.path.join(ASSETS_DIR, "enemies")
    sprites = []
    for i in range(1, 7):
        path = os.path.join(enemies_dir, f"enemy_{i}.png")
        if os.path.exists(path):
            sprites.append(pygame.image.load(path).convert_alpha())
    return sprites


class Enemy:
    def __init__(self, kind: str, x: float, wave: int, sprites: list[pygame.Surface] | None = None):
        self.kind = kind
        self.x = x
        self.y = -42
        self.phase = random.uniform(0, math.tau)
        self.fire_timer = random.uniform(1.0, 2.4)

        if kind == "scout":
            target_max = 48
            self.vy = 140 + wave * 8
            self.hp = 1 + wave // 4
            self.score = 100
            self.color = (255, 95, 110)
        elif kind == "weaver":
            target_max = 56
            self.vy = 105 + wave * 6
            self.hp = 2 + wave // 3
            self.score = 180
            self.color = (255, 165, 60)
        else:  # cruiser
            target_max = 70
            self.vy = 65 + wave * 4
            self.hp = 5 + wave // 2
            self.score = 350
            self.color = (190, 90, 255)

        if sprites:
            raw = random.choice(sprites)
            rw, rh = raw.get_size()
            scale = target_max / max(rw, rh)
            self.w = max(18, int(rw * scale))
            self.h = max(18, int(rh * scale))
            self.sprite = pygame.transform.smoothscale(raw, (self.w, self.h))
        else:
            self.w, self.h = target_max, int(target_max * 0.85)
            self.sprite = None

    @property
    def rect(self) -> pygame.Rect:
        return pygame.Rect(int(self.x - self.w / 2), int(self.y - self.h / 2), self.w, self.h)

    def update(self, dt: float, enemy_bullets: list[Bullet]):
        self.y += self.vy * dt
        self.phase += dt * 3.0
        if self.kind == "weaver":
            self.x += math.sin(self.phase) * 140 * dt
            self.x = max(self.w / 2 + 10, min(WIDTH - self.w / 2 - 10, self.x))

        self.fire_timer -= dt
        if self.fire_timer <= 0 and 40 < self.y < HEIGHT * 0.65:
            if self.kind == "scout":
                self.fire_timer = random.uniform(2.0, 3.2)
            elif self.kind == "weaver":
                enemy_bullets.append(Bullet(self.x, self.y + self.h / 2, vy=290, color=(255, 120, 90), friendly=False))
                self.fire_timer = random.uniform(1.6, 2.5)
            else:
                for offset in (-14, 0, 14):
                    enemy_bullets.append(
                        Bullet(self.x + offset, self.y + self.h / 2, vy=250, color=(230, 110, 255), friendly=False)
                    )
                self.fire_timer = random.uniform(2.0, 3.0)

    def draw(self, surf: pygame.Surface):
        cx, cy = int(self.x), int(self.y)
        if self.sprite is not None:
            surf.blit(self.sprite, self.sprite.get_rect(center=(cx, cy)))
        else:
            hw, hh = self.w // 2, self.h // 2
            pts = [(cx, cy + hh), (cx - hw, cy - hh), (cx, cy - hh // 2), (cx + hw, cy - hh)]
            pygame.draw.polygon(surf, self.color, pts)
            pygame.draw.polygon(surf, (255, 255, 255), pts, width=2)


class Player:
    def __init__(self):
        self.x = WIDTH / 2
        self.y = HEIGHT - 85
        self.w, self.h = 48, 75
        self.speed = 380
        self.cooldown = 0.0
        self.invuln = 0.0
        self.lives = 3

        sprite_path = os.path.join(ASSETS_DIR, "player_ship.png")
        raw_sprite = pygame.image.load(sprite_path).convert_alpha()
        self.sprite = pygame.transform.smoothscale(raw_sprite, (self.w, self.h))

    @property
    def rect(self) -> pygame.Rect:
        return pygame.Rect(int(self.x - self.w * 0.35), int(self.y - self.h * 0.30), int(self.w * 0.7), int(self.h * 0.6))

    def update(self, dt: float, keys: pygame.key.ScancodeWrapper, bullets: list[Bullet]):
        dx = (keys[pygame.K_RIGHT] or keys[pygame.K_d]) - (keys[pygame.K_LEFT] or keys[pygame.K_a])
        dy = (keys[pygame.K_DOWN] or keys[pygame.K_s]) - (keys[pygame.K_UP] or keys[pygame.K_w])
        if dx and dy:
            inv = 1 / math.sqrt(2)
            dx *= inv
            dy *= inv

        self.x += dx * self.speed * dt
        self.y += dy * self.speed * dt
        self.x = max(self.w / 2 + 8, min(WIDTH - self.w / 2 - 8, self.x))
        self.y = max(self.h / 2 + 8, min(HEIGHT - self.h / 2 - 8, self.y))

        self.cooldown = max(0.0, self.cooldown - dt)
        self.invuln = max(0.0, self.invuln - dt)

        firing = keys[pygame.K_SPACE] or keys[pygame.K_z] or pygame.mouse.get_pressed()[0]
        if firing and self.cooldown <= 0:
            bullets.append(Bullet(self.x, self.y - self.h // 2 + 4))
            self.cooldown = 0.16
            return True
        return False

    def draw(self, surf: pygame.Surface):
        if self.invuln > 0 and int(self.invuln * 16) % 2 == 0:
            return
        cx, cy = int(self.x), int(self.y)
        hh = self.h // 2
        # Engine flame behind the thruster
        flame_h = random.randint(10, 20)
        pygame.draw.polygon(surf, (255, 160, 50), [(cx - 6, cy + hh - 8), (cx + 6, cy + hh - 8), (cx, cy + hh - 8 + flame_h)])
        surf.blit(self.sprite, self.sprite.get_rect(center=(cx, cy)))


def main():
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption(TITLE)
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("consolas", 22, bold=True)
    level_font = pygame.font.SysFont("consolas", 44, bold=True)
    big_font = pygame.font.SysFont("consolas", 48, bold=True)

    audio = AudioManager("mystic_bg.wav", volume=0.45)
    enemy_sprites = load_enemy_sprites()

    def reset_game():
        return (
            Player(),
            Level1(WIDTH, HEIGHT),
            [],
            [],
            [],
            [],
            0,      # score
            0.0,    # shake
            False,  # game_over
            False,  # level_complete
        )

    (
        player,
        level,
        bullets,
        enemy_bullets,
        enemies,
        particles,
        score,
        shake,
        game_over,
        level_complete,
    ) = reset_game()

    def spawn_explosion(x: float, y: float, color, count: int = 18, shake_amt: float = 6.0):
        nonlocal shake
        for _ in range(count):
            particles.append(Particle(x, y, color))
        shake = max(shake, shake_amt)

    def damage_player():
        nonlocal game_over
        if player.invuln > 0 or game_over or level_complete:
            return
        player.lives -= 1
        player.invuln = 1.6
        spawn_explosion(player.x, player.y, PLAYER_COLOR, count=28, shake_amt=12.0)
        if player.lives <= 0:
            game_over = True

    while True:
        dt = min(clock.tick(FPS) / 1000.0, 0.05)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_m:
                audio.toggle_mute()
            if event.type == pygame.KEYDOWN and event.key == pygame.K_r and (game_over or level_complete):
                (
                    player,
                    level,
                    bullets,
                    enemy_bullets,
                    enemies,
                    particles,
                    score,
                    shake,
                    game_over,
                    level_complete,
                ) = reset_game()

        keys = pygame.key.get_pressed()

        if not game_over and not level_complete:
            level.update(dt)
            if player.update(dt, keys, bullets):
                audio.play_shoot()

            # Spawn enemies from Level 1 timeline
            spec = level.next_enemy_spec(dt)
            if spec is not None:
                kind, x = spec
                enemies.append(Enemy(kind, x, level.wave, enemy_sprites))

            # Update bullets
            for b in bullets[:]:
                b.update(dt)
                if b.y < -20:
                    bullets.remove(b)

            for b in enemy_bullets[:]:
                b.update(dt)
                if b.y > HEIGHT + 20:
                    enemy_bullets.remove(b)
                elif b.rect.colliderect(player.rect):
                    enemy_bullets.remove(b)
                    damage_player()

            # Update enemies & collisions
            for enemy in enemies[:]:
                enemy.update(dt, enemy_bullets)

                hit = False
                for b in bullets[:]:
                    if b.rect.colliderect(enemy.rect):
                        bullets.remove(b)
                        enemy.hp -= 1
                        audio.play_hit()
                        spawn_explosion(b.x, b.y, (255, 240, 160), count=5, shake_amt=1.5)
                        if enemy.hp <= 0:
                            score += enemy.score
                            spawn_explosion(enemy.x, enemy.y, enemy.color, count=24, shake_amt=7.0)
                            enemies.remove(enemy)
                            hit = True
                        break

                if hit:
                    continue

                if enemy.rect.colliderect(player.rect):
                    spawn_explosion(enemy.x, enemy.y, enemy.color, count=20, shake_amt=8.0)
                    enemies.remove(enemy)
                    damage_player()
                elif enemy.y > HEIGHT + 50:
                    enemies.remove(enemy)

            if level.spawning_done and not enemies:
                level_complete = True
        else:
            # Keep background stars scrolling on end screens
            level.update_stars(dt)

        for p in particles[:]:
            p.update(dt)
            if p.life <= 0:
                particles.remove(p)

        # Render with optional camera shake
        canvas = pygame.Surface((WIDTH, HEIGHT))
        canvas.fill(BG_COLOR)

        level.draw_stars(canvas)
        for b in bullets:
            b.draw(canvas)
        for b in enemy_bullets:
            b.draw(canvas)
        for enemy in enemies:
            enemy.draw(canvas)
        if not game_over:
            player.draw(canvas)
        for p in particles:
            p.draw(canvas)

        # HUD
        hud_text = font.render(
            f"SCORE {score:06d}   TIME {level.formatted_time_left()}   LIVES {max(0, player.lives)}",
            True,
            HUD_COLOR,
        )
        canvas.blit(hud_text, (16, 14))
        if not game_over and not level_complete and level.elapsed < 5.0:
            level_title = level_font.render(level.NAME, True, PLAYER_COLOR)
            canvas.blit(level_title, level_title.get_rect(center=(WIDTH // 2, HEIGHT // 2)))

        if game_over:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 150))
            canvas.blit(overlay, (0, 0))

            go_surf = big_font.render("GAME OVER", True, (255, 95, 110))
            sub_surf = font.render(f"Final Score: {score}  —  Press R to Restart", True, HUD_COLOR)
            canvas.blit(go_surf, go_surf.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 26)))
            canvas.blit(sub_surf, sub_surf.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 28)))
        elif level_complete:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 150))
            canvas.blit(overlay, (0, 0))

            win_surf = big_font.render("LEVEL 1 COMPLETE", True, PLAYER_COLOR)
            sub_surf = font.render(f"Final Score: {score}  —  Press R to Play Again", True, HUD_COLOR)
            canvas.blit(win_surf, win_surf.get_rect(center=(WIDTH // 2, HEIGHT // 2 - 26)))
            canvas.blit(sub_surf, sub_surf.get_rect(center=(WIDTH // 2, HEIGHT // 2 + 28)))

        offset_x = offset_y = 0
        if shake > 0.1:
            offset_x = random.randint(-int(shake), int(shake))
            offset_y = random.randint(-int(shake), int(shake))
            shake *= 0.86

        screen.fill(BG_COLOR)
        screen.blit(canvas, (offset_x, offset_y))
        pygame.display.flip()


if __name__ == "__main__":
    main()
