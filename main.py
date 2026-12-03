import sys
import pygame
from pathlib import Path

pygame.mixer.pre_init(44100, -16, 2, 512)
pygame.init()

WIDTH, HEIGHT = 1280, 720
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Neon Ping Pong")
clock = pygame.time.Clock()

# Colors
WHITE, BLACK = (255, 255, 255), (10, 10, 12)
NEON_BLUE, NEON_RED = (0, 200, 255), (255, 80, 120)
NEON_GREEN, NEON_PURPLE = (0, 255, 160), (150, 50, 255)

# Game settings
PADDLE_W, PADDLE_H = 12, 120
PLAYER_SPEED, AI_SPEED = 7, 5
BALL_SIZE, BALL_SPEED_X, BALL_SPEED_Y = 10, 6, 4
WIN_SCORE = 8

FONT_SMALL, FONT_MED, FONT_BIG = (pygame.font.Font(None, s) for s in (38, 56, 92))


# Assets
def load_asset(name, loader):
    path = Path("assets") / name
    try:
        return loader(str(path)) if path.exists() else None
    except (pygame.error, OSError):
        return None


background_img = load_asset(
    "neon_bg.png",
    lambda p: pygame.transform.smoothscale(
        pygame.image.load(p).convert(), (WIDTH, HEIGHT)),
)
hit_sound = load_asset("pop.mp3", pygame.mixer.Sound)
score_sound = load_asset("score.mp3", pygame.mixer.Sound)


def play(sound):
    if sound:
        sound.play()


# Game objects
left_paddle = pygame.Rect(40, HEIGHT // 2 - PADDLE_H // 2, PADDLE_W, PADDLE_H)
right_paddle = pygame.Rect(WIDTH - 40 - PADDLE_W, HEIGHT // 2 - PADDLE_H // 2,
                           PADDLE_W, PADDLE_H)
ball = pygame.Rect(WIDTH // 2 - BALL_SIZE // 2, HEIGHT // 2 - BALL_SIZE // 2,
                   BALL_SIZE, BALL_SIZE)

ball_vx, ball_vy = BALL_SPEED_X, BALL_SPEED_Y
left_score = right_score = 0
game_mode = 0  # 0 = menu, 1 = vs AI, 2 = two players


# Drawing helpers
def text(msg, font, color, y, cx=WIDTH // 2):
    img = font.render(msg, True, color)
    screen.blit(img, (cx - img.get_width() // 2, y))


def draw_glow_circle(surface, center, radius, color, layers=6, alpha_step=18):
    for i in range(layers, 0, -1):
        size = radius * i * 2
        glow = pygame.Surface((size, size), pygame.SRCALPHA)
        alpha = max(10, alpha_step * (layers - i + 1))
        pygame.draw.ellipse(glow, (*color, alpha), glow.get_rect())
        surface.blit(glow, (center[0] - radius * i, center[1] - radius * i),
                     special_flags=pygame.BLEND_ADD)


def draw_glow_rect(surface, rect, color, thickness=12):
    glow = pygame.Surface((rect.width + thickness * 2,
                           rect.height + thickness * 2), pygame.SRCALPHA)
    pygame.draw.rect(glow, (*color, 45), glow.get_rect(), border_radius=12)
    surface.blit(glow, (rect.x - thickness, rect.y - thickness),
                 special_flags=pygame.BLEND_ADD)


# Game logic
def reset_ball(direction=1):
    global ball_vx, ball_vy
    ball.center = (WIDTH // 2, HEIGHT // 2)
    ball_vx = BALL_SPEED_X * direction
    ball_vy = BALL_SPEED_Y * (1 if pygame.time.get_ticks() % 2 == 0 else -1)


def start_game(mode):
    global game_mode, left_score, right_score
    game_mode = mode
    left_score = right_score = 0
    left_paddle.centery = right_paddle.centery = HEIGHT // 2
    reset_ball(1)


def move_players(keys):
    left_paddle.y += (keys[pygame.K_s] - keys[pygame.K_w]) * PLAYER_SPEED

    if game_mode == 2:
        right_paddle.y += (keys[pygame.K_DOWN] - keys[pygame.K_UP]) * PLAYER_SPEED
    elif game_mode == 1:
        if right_paddle.centery < ball.centery:
            right_paddle.y += AI_SPEED
        elif right_paddle.centery > ball.centery:
            right_paddle.y -= AI_SPEED

    left_paddle.clamp_ip(screen.get_rect())
    right_paddle.clamp_ip(screen.get_rect())


def move_ball():
    global ball_vx, ball_vy
    ball.x += round(ball_vx)
    ball.y += round(ball_vy)

    if ball.top <= 0:
        ball.top = 0
        ball_vy = abs(ball_vy)
    elif ball.bottom >= HEIGHT:
        ball.bottom = HEIGHT
        ball_vy = -abs(ball_vy)

    for paddle, d in ((left_paddle, 1), (right_paddle, -1)):
        if ball_vx * d < 0 and ball.colliderect(paddle):
            if d == 1:
                ball.left = paddle.right
            else:
                ball.right = paddle.left
            ball_vx = d * (abs(ball_vx) + 0.3)
            offset = (ball.centery - paddle.centery) / (PADDLE_H / 2)
            ball_vy = BALL_SPEED_Y * offset * 1.5
            play(hit_sound)


# Screens
def draw_menu():
    screen.fill(BLACK)
    if background_img:
        screen.blit(background_img, (0, 0))

    text("NEON PING PONG", FONT_BIG, WHITE, 90)
    text("Graphic Design Project - Neon Cyber Modern", FONT_MED, NEON_PURPLE, 190)
    text("Press 1 - Play vs AI", FONT_MED, NEON_BLUE, 320)
    text("Press 2 - Two Players", FONT_MED, NEON_RED, 380)
    text("W / S -> Blue (Left)   |   Up / Down -> Red (Right)",
         FONT_SMALL, WHITE, 460)
    pygame.display.flip()


def draw_game():
    screen.fill((8, 8, 10))
    if background_img:
        screen.blit(background_img, (0, 0))
    else:
        for i in range(HEIGHT):
            shade = 12 + int(40 * (i / HEIGHT))
            pygame.draw.line(screen, (shade, 6, 30), (0, i), (WIDTH, i))

    # Middle dashed line
    for y in range(0, HEIGHT, 24):
        pygame.draw.rect(screen, (40, 40, 50), (WIDTH // 2 - 2, y, 4, 16))

    # Paddles
    for paddle, color in ((left_paddle, NEON_BLUE), (right_paddle, NEON_RED)):
        draw_glow_rect(screen, paddle, color, 18)
        pygame.draw.rect(screen, color, paddle, border_radius=6)

    # Ball
    draw_glow_circle(screen, ball.center, BALL_SIZE // 2, NEON_GREEN, layers=5)
    pygame.draw.ellipse(screen, NEON_GREEN, ball)

    # Scores and footer
    text(str(left_score), FONT_MED, NEON_BLUE, 30, WIDTH // 2 - 140)
    text(str(right_score), FONT_MED, NEON_RED, 30, WIDTH // 2 + 140)
    screen.blit(FONT_SMALL.render("Neon Cyber - Graphics Project", True,
                                  NEON_PURPLE), (20, HEIGHT - 40))
    pygame.display.flip()


def show_winner(message):
    play(score_sound)
    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 160))
    screen.blit(overlay, (0, 0))

    text(message, FONT_BIG, WHITE, HEIGHT // 2 - 80)
    text("Press any key to return to menu", FONT_MED, WHITE, HEIGHT // 2 + 40)
    pygame.display.flip()

    waiting = True
    while waiting:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                waiting = False


# Main loop
running = True

while running:

    # Main menu
    while game_mode == 0 and running:
        draw_menu()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_1:
                    start_game(1)
                elif event.key == pygame.K_2:
                    start_game(2)
        clock.tick(60)

    if not running:
        break

    if any(e.type == pygame.QUIT for e in pygame.event.get()):
        break

    move_players(pygame.key.get_pressed())
    move_ball()

    # Scoring
    if ball.left <= 0:
        right_score += 1
        play(score_sound)
        reset_ball(1)
    elif ball.right >= WIDTH:
        left_score += 1
        play(score_sound)
        reset_ball(-1)

    draw_game()
    clock.tick(60)

    # Winner condition
    if left_score >= WIN_SCORE:
        show_winner("BLUE PLAYER WINS")
        game_mode = 0
    elif right_score >= WIN_SCORE:
        show_winner("AI WINS" if game_mode == 1 else "RED PLAYER WINS")
        game_mode = 0

pygame.quit()
sys.exit()
