import pygame
import sys
import time
from .paddle import Paddle
from .ball import Ball

class GameEngine:
    def __init__(self, screen, screen_width, screen_height):
        self.screen = screen
        self.screen_width = screen_width
        self.screen_height = screen_height

        # Fonts
        self.font_large = pygame.font.Font(None, 74)
        self.font_small = pygame.font.Font(None, 36)

        # Scores and winning target
        self.player_score = 0
        self.ai_score = 0
        self.winning_score = 5  # default
        self.game_over = False

        # Create paddles and ball
        paddle_w, paddle_h = 12, 100
        margin = 20
        self.left_paddle = Paddle(margin, (screen_height - paddle_h) // 2, paddle_w, paddle_h, screen_height)
        self.right_paddle = Paddle(screen_width - margin - paddle_w, (screen_height - paddle_h) // 2,
                                   paddle_w, paddle_h, screen_height)

        ball_size = 14
        self.ball = Ball((screen_width - ball_size) // 2, (screen_height - ball_size) // 2,
                         ball_size, ball_size, screen_width, screen_height, speed=7)

        # Clock for internal delays if needed
        self._clock = pygame.time.Clock()

    def update(self):
        # Update paddles
        self.left_paddle.update()
        # Basic AI: right paddle follows ball center
        self.right_paddle.ai_move_towards(self.ball.y + self.ball.height / 2)

        # Update ball and check scoring
        scorer = self.ball.update(self.left_paddle, self.right_paddle)
        if scorer == "Player":
            self.player_score += 1
            # reset ball to center (serve toward AI)
            pygame.time.delay(200)
            self.ball.reset_position(serve_left=False)
        elif scorer == "AI":
            self.ai_score += 1
            pygame.time.delay(200)
            self.ball.reset_position(serve_left=True)

    def draw(self):
        # Clear
        self.screen.fill((0, 0, 0))

        # Draw center line
        for i in range(10, self.screen_height, 30):
            pygame.draw.rect(self.screen, (100, 100, 100), (self.screen_width // 2 - 2, i, 4, 16))

        # Draw paddles and ball
        self.left_paddle.draw(self.screen)
        self.right_paddle.draw(self.screen)
        self.ball.draw(self.screen)

        # Draw scores
        player_surf = self.font_large.render(str(self.player_score), True, (255, 255, 255))
        ai_surf = self.font_large.render(str(self.ai_score), True, (255, 255, 255))
        self.screen.blit(player_surf, (self.screen_width // 4 - player_surf.get_width() // 2, 20))
        self.screen.blit(ai_surf, (3 * self.screen_width // 4 - ai_surf.get_width() // 2, 20))

    def check_game_over(self):
        # Call this each frame. If game over, show game over + replay menu.
        if self.player_score >= self.winning_score or self.ai_score >= self.winning_score:
            if self.player_score >= self.winning_score:
                winner_text = "Player Wins!"
            else:
                winner_text = "AI Wins!"
            # Show screen & wait for replay input (blocks until selection)
            self.show_game_over(winner_text)
            return True
        return False

    def show_game_over(self, message):
        """Render the game-over + replay menu and wait for user input."""
        self.game_over = True
        # Draw the message and options
        self.screen.fill((0, 0, 0))
        msg = self.font_large.render(message, True, (255, 255, 255))
        rect = msg.get_rect(center=(self.screen_width // 2, 120))
        self.screen.blit(msg, rect)

        options = [
            "Press 3 for Best of 3 (first to 2)",
            "Press 5 for Best of 5 (first to 3)",
            "Press 7 for Best of 7 (first to 4)",
            "Press ESC to Exit"
        ]
        for i, opt in enumerate(options):
            surf = self.font_small.render(opt, True, (200, 200, 200))
            r = surf.get_rect(center=(self.screen_width // 2, 240 + i * 48))
            self.screen.blit(surf, r)
        pygame.display.flip()

        # Wait for input in a local loop
        self.wait_for_replay_input()

    def wait_for_replay_input(self):
        waiting = True
        clock = pygame.time.Clock()

        while waiting:
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    pygame.quit()
                    sys.exit()

                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_ESCAPE:
                        pygame.quit()
                        sys.exit()
                    elif event.key == pygame.K_3:
                        # Best of 3 -> first to 2
                        self.winning_score = 2
                        waiting = False
                        break
                    elif event.key == pygame.K_5:
                        self.winning_score = 3
                        waiting = False
                        break
                    elif event.key == pygame.K_7:
                        self.winning_score = 4
                        waiting = False
                        break

            clock.tick(30)

        # Reset match for new best-of
        self.reset_match()

    def reset_match(self):
        """Reset scores and ball/paddle positions, keep same winning_score."""
        self.player_score = 0
        self.ai_score = 0
        self.game_over = False

        # Reset paddles to center
        self.left_paddle.y = (self.screen_height - self.left_paddle.height) // 2
        self.left_paddle.rect.topleft = (self.left_paddle.x, self.left_paddle.y)
        self.right_paddle.y = (self.screen_height - self.right_paddle.height) // 2
        self.right_paddle.rect.topleft = (self.right_paddle.x, self.right_paddle.y)

        # Reset ball to center and serve towards the last loser (simple alternate/random)
        self.ball.reset_position(serve_left=False)

        # small pause so user sees the menu vanish and new match begins
        pygame.time.delay(300)
