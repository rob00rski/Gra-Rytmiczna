import asyncio
import random
import pygame

pygame.init()
WIDTH, HEIGHT = 600, 700
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("GRA RYTMICZNA")
clock = pygame.time.Clock()

FONT_NAME = "trebuchet ms"
font_big = pygame.font.SysFont(FONT_NAME, 67, bold=False)
font_menu_hs = pygame.font.SysFont(FONT_NAME, 30, bold=False)
font_ui = pygame.font.SysFont(FONT_NAME, 24, bold=True)
font_btn = pygame.font.SysFont(FONT_NAME, 28, bold=True)

KEYS = [pygame.K_d, pygame.K_f, pygame.K_j, pygame.K_k]
LABELS = ["D", "F", "J", "K"]
HIT_Y = 570
SPEED = 0.42
SPAWN_MS = 650
MAX_LIVES = 3

state = "START"
notes = []
spawn_timer = 0
score = 0
high_score = 0
combo = 0
lives = MAX_LIVES

title_y = 225
hs_y = 290
btn_start = pygame.Rect(WIDTH // 2 - 120, 355, 240, 60)

btn_restart = pygame.Rect(WIDTH // 2 - 120, 345, 240, 58)
btn_menu = pygame.Rect(WIDTH // 2 - 120, 420, 240, 58)


def start_game():
    global state, notes, spawn_timer, score, combo, lives
    state = "PLAYING"
    notes = []
    spawn_timer = 0
    score = 0
    combo = 0
    lives = MAX_LIVES


def hit_fail():
    global state, combo, lives
    combo = 0
    lives -= 1
    if lives <= 0:
        lives = 0
        state = "GAME_OVER"


def draw_btn(rect, text, color=(70, 180, 230)):
    pygame.draw.rect(screen, color, rect, border_radius=12)
    txt = font_btn.render(text, True, (18, 20, 28))
    screen.blit(
        txt, (rect.centerx - txt.get_width() // 2, rect.centery - txt.get_height() // 2)
    )


async def main():
    global state, notes, spawn_timer, score, high_score, combo, lives

    running = True
    while running:
        dt = clock.tick(120)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if state == "START" and btn_start.collidepoint(event.pos):
                    start_game()
                elif state == "GAME_OVER":
                    if btn_restart.collidepoint(event.pos):
                        start_game()
                    elif btn_menu.collidepoint(event.pos):
                        state = "START"

            elif state == "PLAYING" and event.type == pygame.KEYDOWN and event.key in KEYS:
                lane = KEYS.index(event.key)
                candidates = [n for n in notes if n["lane"] == lane]
                if not candidates:
                    hit_fail()
                else:
                    note = min(candidates, key=lambda n: abs(n["y"] - HIT_Y))
                    dist = abs(note["y"] - HIT_Y)
                    if dist <= 65:
                        notes.remove(note)
                        combo += 1
                        score += 100
                        high_score = max(high_score, score)
                    else:
                        hit_fail()

        if state == "PLAYING":
            spawn_timer += dt
            if spawn_timer >= SPAWN_MS:
                spawn_timer = 0
                notes.append({"lane": random.randrange(4), "y": -20.0})

            for n in notes[:]:
                n["y"] += SPEED * dt
                if n["y"] > HIT_Y + 70:
                    notes.remove(n)
                    hit_fail()
                    if state == "GAME_OVER":
                        break

        screen.fill((20, 22, 28))

        if state == "START":
            title = font_big.render("GRA RYTMICZNA", True, (240, 245, 250))
            hs = font_menu_hs.render(
                f"Największy wynik: {high_score}", True, (240, 200, 80)
            )
            screen.blit(title, (WIDTH // 2 - title.get_width() // 2, title_y))
            screen.blit(hs, (WIDTH // 2 - hs.get_width() // 2, hs_y))
            draw_btn(btn_start, "START", (70, 180, 230))

        elif state == "PLAYING":
            lane_w = WIDTH // 4
            for i, label in enumerate(LABELS):
                x = i * lane_w
                pygame.draw.rect(
                    screen, (30, 33, 42), (x + 2, 60, lane_w - 4, HEIGHT - 60)
                )
                lbl = font_ui.render(label, True, (180, 185, 200))
                screen.blit(
                    lbl, (x + lane_w // 2 - lbl.get_width() // 2, HIT_Y + 25)
                )

            pygame.draw.line(screen, (90, 180, 240), (0, HIT_Y), (WIDTH, HIT_Y), 3)

            for n in notes:
                x = n["lane"] * lane_w + 14
                pygame.draw.rect(
                    screen, (235, 95, 130), (x, int(n["y"]) - 12, lane_w - 28, 24)
                )

            hud_score = font_ui.render(f"Punkty: {score}", True, (240, 245, 250))
            hud_combo = font_ui.render(f"Combo: {combo}", True, (240, 245, 250))
            hud_lives = font_ui.render(
                f"Życia: {lives}/{MAX_LIVES}", True, (240, 245, 250)
            )
            screen.blit(hud_score, (20, 18))
            screen.blit(hud_combo, (WIDTH // 2 - hud_combo.get_width() // 2, 18))
            screen.blit(hud_lives, (WIDTH - hud_lives.get_width() - 20, 18))

        elif state == "GAME_OVER":
            over = font_big.render("GAME OVER", True, (235, 95, 130))
            final = font_ui.render(f"Punkty: {score}", True, (240, 245, 250))
            hs = font_ui.render(
                f"Największy wynik: {high_score}", True, (240, 200, 80)
            )
            screen.blit(over, (WIDTH // 2 - over.get_width() // 2, 165))
            screen.blit(final, (WIDTH // 2 - final.get_width() // 2, 235))
            screen.blit(hs, (WIDTH // 2 - hs.get_width() // 2, 275))
            draw_btn(btn_restart, "RESTART", (255, 110, 150))
            draw_btn(btn_menu, "MENU", (85, 100, 130))

        pygame.display.flip()
        await asyncio.sleep(0)

    pygame.quit()


asyncio.run(main())