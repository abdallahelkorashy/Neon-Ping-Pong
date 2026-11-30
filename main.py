import pygame
import sys
from pathlib import Path

# -------------------------
# Neon Ping Pong - main.py
# -------------------------

pygame.mixer.pre_init(44100, -16, 2, 512)
pygame.init()

# Window setup
WIDTH, HEIGHT = 1280, 720
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Neon Ping Pong")

# Asset paths
ASSETS_DIR = Path("assets")
BG_IMAGE_PATH = ASSETS_DIR / "neon_bg.png"
HIT_SOUND_PATH = ASSETS_DIR / "pop.mp3"
SCORE_SOUND_PATH = ASSETS_DIR / "score.mp3"

# Colors
WHITE = (255, 255, 255)
BLACK = (10, 10, 12)
NEON_BLUE = (0, 200, 255)
NEON_RED = (255, 80, 120)
NEON_GREEN = (0, 255, 160)
NEON_PURPLE = (150, 50, 255)

# Game settings
PADDLE_W, PADDLE_H = 12, 120
PLAYER_SPEED = 7
AI_SPEED = 5

BALL_SIZE = 10
BALL_SPEED_X = 6
BALL_SPEED_Y = 4

WIN_SCORE = 8

# Fonts
FONT_SMALL = pygame.font.Font(None, 38)
FONT_MED = pygame.font.Font(None, 56)
FONT_BIG = pygame.font.Font(None, 92)

clock = pygame.time.Clock()

# Load background
background_img = None

if BG_IMAGE_PATH.exists():
    try:
        bg_raw = pygame.image.load(str(BG_IMAGE_PATH)).convert()
        background_img = pygame.transform.smoothscale(
            bg_raw, (WIDTH, HEIGHT)
        )
    except pygame.error:
        background_img = None


# Load sounds
def load_sound(path):
    try:
        return pygame.mixer.Sound(str(path)) if path.exists() else None
    except (pygame.error, OSError):
        return None


hit_sound = load_sound(HIT_SOUND_PATH)
score_sound = load_sound(SCORE_SOUND_PATH)


# Game objects
left_paddle = pygame.Rect(
    40, HEIGHT // 2 - PADDLE_H // 2,
    PADDLE_W, PADDLE_H
)

right_paddle = pygame.Rect(
    WIDTH - 40 - PADDLE_W,
    HEIGHT // 2 - PADDLE_H // 2,
    PADDLE_W, PADDLE_H
)

ball = pygame.Rect(
    WIDTH // 2 - BALL_SIZE // 2,
    HEIGHT // 2 - BALL_SIZE // 2,
    BALL_SIZE, BALL_SIZE
)

ball_vx = BALL_SPEED_X
ball_vy = BALL_SPEED_Y

left_score = 0
right_score = 0

game_mode = 0  # 0 = menu, 1 = vs AI, 2 = two players


# -------------------------
# Drawing helpers
# -------------------------

def draw_glow_circle(surface, center, radius, color,
                     layers=6, alpha_step=18):

    for i in range(layers, 0, -1):

        size = radius * i * 2

        glow_s = pygame.Surface(
            (size, size), pygame.SRCALPHA
        )

        alpha = max(10, alpha_step * (layers - i + 1))

        pygame.draw.ellipse(
            glow_s,
            (*color, alpha),
            glow_s.get_rect()
        )

        pos = (
            center[0] - radius * i,
            center[1] - radius * i
        )

        surface.blit(
            glow_s,
            pos,
            special_flags=pygame.BLEND_ADD
        )


def draw_glow_rect(surface, rect, color, thickness=12):

    glow_s = pygame.Surface(
        (rect.width + thickness * 2,
         rect.height + thickness * 2),
        pygame.SRCALPHA
    )

    pygame.draw.rect(
        glow_s,
        (*color, 45),
        glow_s.get_rect(),
        border_radius=12
    )

    surface.blit(
        glow_s,
        (rect.x - thickness, rect.y - thickness),
        special_flags=pygame.BLEND_ADD
    )


# -------------------------
# Game logic
# -------------------------

def reset_paddles():

    left_paddle.centery = HEIGHT // 2
    right_paddle.centery = HEIGHT // 2


def reset_ball(direction=1):

    global ball_vx, ball_vy

    ball.center = (WIDTH // 2, HEIGHT // 2)

    ball_vx = BALL_SPEED_X * direction

    ball_vy = BALL_SPEED_Y * (
        1 if pygame.time.get_ticks() % 2 == 0 else -1
    )


def start_game(mode):

    global game_mode, left_score, right_score

    game_mode = mode

    left_score = 0
    right_score = 0

    reset_paddles()
    reset_ball(1)


def ai_move():

    target_y = ball.centery

    if right_paddle.centery < target_y:
        right_paddle.y += AI_SPEED

    elif right_paddle.centery > target_y:
        right_paddle.y -= AI_SPEED

    right_paddle.clamp_ip(screen.get_rect())


def move_players(keys):

    # Blue player
    if keys[pygame.K_w]:
        left_paddle.y -= PLAYER_SPEED

    if keys[pygame.K_s]:
        left_paddle.y += PLAYER_SPEED

    left_paddle.clamp_ip(screen.get_rect())

    # Red player or AI
    if game_mode == 2:

        if keys[pygame.K_UP]:
            right_paddle.y -= PLAYER_SPEED

        if keys[pygame.K_DOWN]:
            right_paddle.y += PLAYER_SPEED

        right_paddle.clamp_ip(screen.get_rect())

    elif game_mode == 1:
        ai_move()


def move_ball():

    global ball_vx, ball_vy

    ball.x += round(ball_vx)
    ball.y += round(ball_vy)

    # Top and bottom collision
    if ball.top <= 0:
        ball.top = 0
        ball_vy = abs(ball_vy)

    elif ball.bottom >= HEIGHT:
        ball.bottom = HEIGHT
        ball_vy = -abs(ball_vy)

    # Left paddle collision
    if ball_vx < 0 and ball.colliderect(left_paddle):

        ball.left = left_paddle.right

        ball_vx = abs(ball_vx) + 0.3

        offset = (
            ball.centery - left_paddle.centery
        ) / (PADDLE_H / 2)

        ball_vy = BALL_SPEED_Y * offset * 1.5

        if hit_sound:
            hit_sound.play()

    # Right paddle collision
    if ball_vx > 0 and ball.colliderect(right_paddle):

        ball.right = right_paddle.left

        ball_vx = -abs(ball_vx) - 0.3

        offset = (
            ball.centery - right_paddle.centery
        ) / (PADDLE_H / 2)

        ball_vy = BALL_SPEED_Y * offset * 1.5

        if hit_sound:
            hit_sound.play()


# -------------------------
# Menu
# -------------------------

def draw_menu():

    screen.fill(BLACK)

    if background_img:
        screen.blit(background_img, (0, 0))

    title = FONT_BIG.render(
        "NEON PING PONG", True, WHITE
    )

    screen.blit(
        title,
        (WIDTH // 2 - title.get_width() // 2, 90)
    )

    sub = FONT_MED.render(
        "Graphic Design Project - Neon Cyber Modern",
        True, NEON_PURPLE
    )

    screen.blit(
        sub,
        (WIDTH // 2 - sub.get_width() // 2, 190)
    )

    opt1 = FONT_MED.render(
        "Press 1 - Play vs AI", True, NEON_BLUE
    )

    opt2 = FONT_MED.render(
        "Press 2 - Two Players", True, NEON_RED
    )

    opt3 = FONT_SMALL.render(
        "W / S -> Blue (Left)   |   Up / Down -> Red (Right)",
        True, WHITE
    )

    screen.blit(
        opt1,
        (WIDTH // 2 - opt1.get_width() // 2, 320)
    )

    screen.blit(
        opt2,
        (WIDTH // 2 - opt2.get_width() // 2, 380)
    )

    screen.blit(
        opt3,
        (WIDTH // 2 - opt3.get_width() // 2, 460)
    )

    pygame.display.flip()


# -------------------------
# Game screen
# -------------------------

def draw_game():

    screen.fill((8, 8, 10))

    if background_img:
        screen.blit(background_img, (0, 0))

    else:
        for i in range(HEIGHT):

            shade = 12 + int(40 * (i / HEIGHT))

            pygame.draw.line(
                screen,
                (shade, 6, 30),
                (0, i),
                (WIDTH, i)
            )

    # Middle dashed line
    y = 0

    while y < HEIGHT:

        pygame.draw.rect(
            screen,
            (40, 40, 50),
            (WIDTH // 2 - 2, y, 4, 16)
        )

        y += 24

    # Paddles
    draw_glow_rect(
        screen, left_paddle, NEON_BLUE, 18
    )

    draw_glow_rect(
        screen, right_paddle, NEON_RED, 18
    )

    pygame.draw.rect(
        screen, NEON_BLUE,
        left_paddle, border_radius=6
    )

    pygame.draw.rect(
        screen, NEON_RED,
        right_paddle, border_radius=6
    )

    # Ball
    draw_glow_circle(
        screen,
        ball.center,
        BALL_SIZE // 2,
        NEON_GREEN,
        layers=5
    )

    pygame.draw.ellipse(
        screen, NEON_GREEN, ball
    )

    # Scores
    left_text = FONT_MED.render(
        str(left_score), True, NEON_BLUE
    )

    right_text = FONT_MED.render(
        str(right_score), True, NEON_RED
    )

    screen.blit(
        left_text,
        (WIDTH // 2 - 140 - left_text.get_width() // 2, 30)
    )

    screen.blit(
        right_text,
        (WIDTH // 2 + 140 - right_text.get_width() // 2, 30)
    )

    # Footer
    footer = FONT_SMALL.render(
        "Neon Cyber - Graphics Project",
        True, NEON_PURPLE
    )

    screen.blit(
        footer,
        (20, HEIGHT - 40)
    )

    pygame.display.flip()


# -------------------------
# Winner screen
# -------------------------

def show_winner(message):

    if score_sound:
        score_sound.play()

    overlay = pygame.Surface(
        (WIDTH, HEIGHT), pygame.SRCALPHA
    )

    overlay.fill((0, 0, 0, 160))

    screen.blit(overlay, (0, 0))

    msg = FONT_BIG.render(
        message, True, WHITE
    )

    sub = FONT_MED.render(
        "Press any key to return to menu",
        True, WHITE
    )

    screen.blit(
        msg,
        (WIDTH // 2 - msg.get_width() // 2,
         HEIGHT // 2 - 80)
    )

    screen.blit(
        sub,
        (WIDTH // 2 - sub.get_width() // 2,
         HEIGHT // 2 + 40)
    )

    pygame.display.flip()

    waiting = True

    while waiting:

        for event in pygame.event.get():

            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if event.type == pygame.KEYDOWN:
                waiting = False


# -------------------------
# Main loop
# -------------------------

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

    # Events
    for event in pygame.event.get():

        if event.type == pygame.QUIT:
            running = False

    if not running:
        break

    # Player movement
    keys = pygame.key.get_pressed()

    move_players(keys)

    # Ball movement
    move_ball()

    # Scoring
    if ball.left <= 0:

        right_score += 1

        if score_sound:
            score_sound.play()

        reset_ball(1)

    elif ball.right >= WIDTH:

        left_score += 1

        if score_sound:
            score_sound.play()

        reset_ball(-1)

    # Draw
    draw_game()

    clock.tick(60)

    # Winner condition
    if left_score >= WIN_SCORE:

        show_winner("BLUE PLAYER WINS")

        game_mode = 0

    elif right_score >= WIN_SCORE:

        if game_mode == 1:
            show_winner("AI WINS")
        else:
            show_winner("RED PLAYER WINS")

        game_mode = 0


pygame.quit()
sys.exit()
