import pygame
import sys
import math
from settings import WIDTH, HEIGHT, FPS, BG_COLOR, PURPLE, YELLOW, WHITE

pygame.init()

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Simple Arena Physics")

clock = pygame.time.Clock()

font = pygame.font.SysFont(None, 36)
big_font = pygame.font.SysFont(None, 72)

player_x = WIDTH // 2
player_y = HEIGHT // 2
player_radius = 30
player_speed = 5
player_hp = 100

enemy_x = 100
enemy_y = 100
enemy_size = 50
enemy_speed_x = 3
enemy_speed_y = 2
enemy_hp = 100

damage_cooldown = 0

game_over = False
winner_text = ""


def reset_game():
    global player_x, player_y, player_hp
    global enemy_x, enemy_y, enemy_speed_x, enemy_speed_y, enemy_hp
    global damage_cooldown, game_over, winner_text

    player_x = WIDTH // 2
    player_y = HEIGHT // 2
    player_hp = 100

    enemy_x = 100
    enemy_y = 100
    enemy_speed_x = 3
    enemy_speed_y = 2
    enemy_hp = 100

    damage_cooldown = 0
    game_over = False
    winner_text = ""


while True:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_r and game_over:
                reset_game()

    if not game_over:
        player_dx = 0
        player_dy = 0

        keys = pygame.key.get_pressed()

        if keys[pygame.K_w]:
            player_dy -= player_speed
        if keys[pygame.K_s]:
            player_dy += player_speed
        if keys[pygame.K_a]:
            player_dx -= player_speed
        if keys[pygame.K_d]:
            player_dx += player_speed

        player_x += player_dx
        player_y += player_dy

        enemy_x += enemy_speed_x
        enemy_y += enemy_speed_y

        if enemy_x < 0 or enemy_x + enemy_size > WIDTH:
            enemy_speed_x *= -1

        if enemy_y < 0 or enemy_y + enemy_size > HEIGHT:
            enemy_speed_y *= -1

        if player_x - player_radius < 0:
            player_x = player_radius

        if player_x + player_radius > WIDTH:
            player_x = WIDTH - player_radius

        if player_y - player_radius < 0:
            player_y = player_radius

        if player_y + player_radius > HEIGHT:
            player_y = HEIGHT - player_radius

        closest_x = max(enemy_x, min(player_x, enemy_x + enemy_size))
        closest_y = max(enemy_y, min(player_y, enemy_y + enemy_size))

        distance_x = player_x - closest_x
        distance_y = player_y - closest_y

        distance = math.sqrt(distance_x ** 2 + distance_y ** 2)

        if distance < player_radius:
            if distance == 0:
                distance = 1

            push_x = distance_x / distance
            push_y = distance_y / distance

            overlap = player_radius - distance

            player_x += push_x * overlap / 2
            player_y += push_y * overlap / 2

            enemy_x -= push_x * overlap / 2
            enemy_y -= push_y * overlap / 2

            # Новая скорость после удара: враг не "гасится", а продолжает двигаться
            enemy_speed_x = -push_x * 4
            enemy_speed_y = -push_y * 4

            if damage_cooldown == 0:
                player_is_attacking = player_dx != 0 or player_dy != 0

                if player_is_attacking:
                    enemy_hp -= 7
                    player_hp -= 2
                else:
                    player_hp -= 7
                    enemy_hp -= 2

                damage_cooldown = 30

        if enemy_x < 0:
            enemy_x = 0
            enemy_speed_x *= -1

        if enemy_x + enemy_size > WIDTH:
            enemy_x = WIDTH - enemy_size
            enemy_speed_x *= -1

        if enemy_y < 0:
            enemy_y = 0
            enemy_speed_y *= -1

        if enemy_y + enemy_size > HEIGHT:
            enemy_y = HEIGHT - enemy_size
            enemy_speed_y *= -1

        # Защита от залипания/стана: скорость не должна становиться почти нулевой
        if abs(enemy_speed_x) < 1:
            enemy_speed_x = 3

        if abs(enemy_speed_y) < 1:
            enemy_speed_y = 2

        if damage_cooldown > 0:
            damage_cooldown -= 1

        if player_hp <= 0:
            player_hp = 0
            game_over = True
            winner_text = "Enemy wins! Unfortunately..."

        if enemy_hp <= 0:
            enemy_hp = 0
            game_over = True
            winner_text = "Player wins!"

    screen.fill(BG_COLOR)

    player_hp_text = font.render(f"Player HP: {player_hp}", True, PURPLE)
    enemy_hp_text = font.render(f"Enemy HP: {enemy_hp}", True, YELLOW)

    screen.blit(player_hp_text, (20, 20))
    screen.blit(enemy_hp_text, (20, 60))

    pygame.draw.circle(screen, PURPLE, (int(player_x), int(player_y)), player_radius)
    pygame.draw.rect(screen, YELLOW, (int(enemy_x), int(enemy_y), enemy_size, enemy_size))

    if game_over:
        end_text = big_font.render(winner_text, True, WHITE)
        restart_text = font.render("Press R to restart", True, WHITE)

        screen.blit(
            end_text,
            (WIDTH // 2 - end_text.get_width() // 2, HEIGHT // 2 - 60)
        )

        screen.blit(
            restart_text,
            (WIDTH // 2 - restart_text.get_width() // 2, HEIGHT // 2 + 10)
        )

    pygame.display.flip()
    clock.tick(FPS)