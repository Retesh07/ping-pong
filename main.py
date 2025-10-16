import pygame
from game.game_engine import GameEngine

SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60

def main():
    pygame.init()
    # Initialize mixer for sound
    try:
        pygame.mixer.init()
    except Exception as e:
        print("Warning: pygame.mixer.init() failed:", e)

    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Pygame Ping Pong")
    clock = pygame.time.Clock()

    engine = GameEngine(screen, SCREEN_WIDTH, SCREEN_HEIGHT)
    running = True

    while running:
        # Event handling
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        # Basic input for player paddle (W/S or Up/Down alternate)
        keys = pygame.key.get_pressed()
        if keys[pygame.K_w]:
            engine.left_paddle.move_up()
        elif keys[pygame.K_s]:
            engine.left_paddle.move_down()
        else:
            engine.left_paddle.stop()

        # Optionally allow arrow keys to move right paddle for human vs human
        if keys[pygame.K_UP]:
            engine.right_paddle.move_up()
        elif keys[pygame.K_DOWN]:
            engine.right_paddle.move_down()
        else:
            engine.right_paddle.stop()

        # Update game logic
        engine.update()

        # Draw everything
        engine.draw()

        # Check for game over (this will display the game-over screen & handle replay)
        engine.check_game_over()

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()

if __name__ == "__main__":
    main()
