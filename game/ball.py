import pygame
import os
import random

class Ball:
    def __init__(self, x, y, width, height, screen_width, screen_height, speed=6):
        self.start_x = x
        self.start_y = y
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.screen_width = screen_width
        self.screen_height = screen_height
        self.speed = speed

        # initial velocities (serve randomly left or right)
        direction = random.choice([-1, 1])
        self.velocity_x = self.speed * direction
        self.velocity_y = random.choice([-self.speed, self.speed])
        self.rect = pygame.Rect(self.x, self.y, self.width, self.height)

        # Keep previous velocities for detecting change
        self._prev_vx = self.velocity_x
        self._prev_vy = self.velocity_y

        # Load sounds (gracefully handle missing files)
        assets_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "assets")
        try:
            self.sound_hit = pygame.mixer.Sound(os.path.join(assets_dir, "hit.wav"))
        except Exception as e:
            print("Warning: could not load hit.wav:", e)
            self.sound_hit = None
        try:
            self.sound_wall = pygame.mixer.Sound(os.path.join(assets_dir, "wall.wav"))
        except Exception as e:
            print("Warning: could not load wall.wav:", e)
            self.sound_wall = None
        try:
            self.sound_score = pygame.mixer.Sound(os.path.join(assets_dir, "score.wav"))
        except Exception as e:
            print("Warning: could not load score.wav:", e)
            self.sound_score = None

    def _play(self, sound):
        if sound:
            try:
                sound.play()
            except Exception:
                pass

    def reset_position(self, serve_left=False):
        # Reset to center and choose new initial velocity
        self.x = self.start_x
        self.y = self.start_y
        # For fairness alternate serve direction or random
        direction = -1 if serve_left else 1
        self.velocity_x = self.speed * direction
        self.velocity_y = random.choice([-self.speed, self.speed])
        self.rect.topleft = (self.x, self.y)
        self._prev_vx = self.velocity_x
        self._prev_vy = self.velocity_y

    def draw(self, surface, color=(255,255,255)):
        pygame.draw.rect(surface, color, self.rect)

    def update(self, left_paddle, right_paddle):
        """
        Move the ball, handle collisions, play sounds when velocity changes.
        Returns:
            "Player" if player scored,
            "AI" if AI scored,
            None otherwise.
        """
        # Move
        self.x += self.velocity_x
        self.y += self.velocity_y
        self.rect.topleft = (self.x, self.y)

        # Wall collisions (top/bottom)
        if self.y <= 0:
            self.y = 0
            self.velocity_y *= -1
            self._play(self.sound_wall)
        elif self.y + self.height >= self.screen_height:
            self.y = self.screen_height - self.height
            self.velocity_y *= -1
            self._play(self.sound_wall)

        # Paddle collisions - check after movement (snap outside & reverse)
        if self.rect.colliderect(left_paddle.rect):
            # snap outside
            self.x = left_paddle.rect.right
            self.velocity_x = abs(self.velocity_x)  # ensure positive (to the right)
            # Slight variation depending on where it hit the paddle
            offset = (self.rect.centery - left_paddle.rect.centery) / (left_paddle.height / 2)
            self.velocity_y = self.speed * offset
            self._play(self.sound_hit)

        elif self.rect.colliderect(right_paddle.rect):
            self.x = right_paddle.rect.left - self.width
            self.velocity_x = -abs(self.velocity_x)  # ensure negative (to the left)
            offset = (self.rect.centery - right_paddle.rect.centery) / (right_paddle.height / 2)
            self.velocity_y = self.speed * offset
            self._play(self.sound_hit)

        # Scoring — if ball goes past left or right edges
        if self.x + self.width < 0:
            # AI scored
            self._play(self.sound_score)
            return "AI"
        elif self.x > self.screen_width:
            # Player scored
            self._play(self.sound_score)
            return "Player"

        # Play sounds when a velocity component changed since last frame
        if (self.velocity_x != self._prev_vx) and (self.sound_hit is not None):
            # We already played sound for paddle or wall above; this is extra guard.
            pass

        # store current velocities
        self._prev_vx = self.velocity_x
        self._prev_vy = self.velocity_y
        self.rect.topleft = (self.x, self.y)
        return None
