import pygame

class Paddle:
    def __init__(self, x, y, width, height, screen_height, speed=6):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.screen_height = screen_height
        self.speed = speed

        self.velocity = 0
        self.rect = pygame.Rect(self.x, self.y, self.width, self.height)

    def move_up(self):
        self.velocity = -self.speed

    def move_down(self):
        self.velocity = self.speed

    def stop(self):
        self.velocity = 0

    def update(self):
        # Update position and clamp to screen
        self.y += self.velocity
        if self.y < 0:
            self.y = 0
        if self.y + self.height > self.screen_height:
            self.y = self.screen_height - self.height
        self.rect.topleft = (self.x, self.y)

    def ai_move_towards(self, target_y):
        # Simple AI: move towards the ball center with capped speed
        center = self.y + self.height / 2
        if center < target_y - 6:
            self.velocity = self.speed
        elif center > target_y + 6:
            self.velocity = -self.speed
        else:
            self.velocity = 0
        self.update()

    def draw(self, surface, color=(255,255,255)):
        pygame.draw.rect(surface, color, self.rect)
