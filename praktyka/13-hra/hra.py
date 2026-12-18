"""Робота 13: гра Catch the Coin."""
import pygame
import random

SHYRYNA, VYSOTA = 640, 480

pygame.init()
ekran = pygame.display.set_mode((SHYRYNA, VYSOTA))
pygame.display.set_caption("Catch the Coin")
hodynnyk = pygame.time.Clock()
shryft = pygame.font.SysFont("arial", 24)

hravets = pygame.Rect(300, 400, 40, 40)
shvydkist_hravtsia = 5

monetka = pygame.Rect(320, 0, 25, 25)
shvydkist_monetky = 4

rakhunok = 0


def nova_monetka():
    monetka.x = random.randint(0, SHYRYNA - monetka.width)
    monetka.y = 0


pratsiuie = True
while pratsiuie:
    # 1. Ввід
    for podiia in pygame.event.get():
        if podiia.type == pygame.QUIT:
            pratsiuie = False

    klavishi = pygame.key.get_pressed()

    if klavishi[pygame.K_LEFT]:
        hravets.x -= shvydkist_hravtsia
    if klavishi[pygame.K_RIGHT]:
        hravets.x += shvydkist_hravtsia
    if klavishi[pygame.K_UP]:
        hravets.y -= shvydkist_hravtsia
    if klavishi[pygame.K_DOWN]:
        hravets.y += shvydkist_hravtsia

    # 2. Оновлення стану
    hravets.clamp_ip(ekran.get_rect())

    monetka.y += shvydkist_monetky

    if hravets.colliderect(monetka):
        rakhunok += 1
        nova_monetka()

    if monetka.top >= VYSOTA:
        nova_monetka()

    # 3. Малювання кадру
    ekran.fill((30, 30, 40))

    pygame.draw.rect(ekran, (96, 165, 250), hravets)

    pygame.draw.ellipse(ekran, (255, 215, 0), monetka)
    pygame.draw.ellipse(ekran, (210, 165, 0), monetka, 3)

    tekst = shryft.render(f"Score: {rakhunok}", True, (255, 255, 255))
    ekran.blit(tekst, (10, 10))

    pygame.display.flip()

    # 4. Темп
    hodynnyk.tick(60)

pygame.quit()