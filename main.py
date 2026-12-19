import os
import sys
import pygame

def res(name):
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, name)

pygame.init()

WIDTH = 800
HEIGHT = 600

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("pinpong")
clock = pygame.time.Clock()

bg = pygame.image.load(res("fon.png")).convert()
bg = pygame.transform.smoothscale(bg, (WIDTH, HEIGHT))

class Player(pygame.sprite.Sprite):
    def __init__(self, x, y, width, height, img_path, speed=5):
        super().__init__()
        raw_img = pygame.image.load(res(img_path)).convert_alpha()
        self.image = pygame.transform.smoothscale(raw_img, (width, height))
        self.rect = self.image.get_rect(topleft=(x, y))
        self.speed = speed
        self.dy = 0

    def update(self):
        self.rect.y += self.dy
        if self.rect.top < 0:
            self.rect.top = 0
        if self.rect.bottom > HEIGHT:
            self.rect.bottom = HEIGHT

class Ball(pygame.sprite.Sprite):
    def __init__(self, x, y, radius, speed_x=4, speed_y=4):
        super().__init__()
        self.r = radius
        size = (radius * 2, radius * 2)

        # Загрузка и масштабирование картинок
        self.img_red = pygame.transform.smoothscale(pygame.image.load(res("ball_red.png")).convert_alpha(), size)
        self.img_blue = pygame.transform.smoothscale(pygame.image.load(res("ball_blue.png")).convert_alpha(), size)

        self.image = self.img_red
        self.rect = self.image.get_rect(center=(x, y))

        # Координаты и скорость
        self.x, self.y = float(x), float(y)
        self.sx, self.sy = speed_x, speed_y

        self.timer = pygame.time.get_ticks()
        self.gravity = 0.0  # 0.0 — полет по прямой, > 0 — парабола

    def switch_mode(self):
        # Переключаем гравитацию и цвет
        if self.gravity == 0.0:
            self.gravity = 0.25  # Включаем параболу (силу притяжения)
            self.image = self.img_blue
        else:
            self.gravity = 0.0   # Возвращаем прямой полет
            self.image = self.img_red
            self.sy = 4 if self.sy >= 0 else -4  # Выравниваем скорость

    def update(self, p1, p2):
        # 1. Смена режима каждые 3 секунды
        now = pygame.time.get_ticks()
        if now - self.timer >= 3000:
            self.switch_mode()
            self.timer = now

        # 2. Движение (гравитация сама изогнёт траекторию в параболу)
        self.sy += self.gravity
        self.x += self.sx
        self.y += self.sy

        # 3. Отскок от потолка и пола (работает одинаково в обоих режимах)
        if self.y - self.r <= 0:
            self.y = float(self.r)
            self.sy = abs(self.sy)
        elif self.y + self.r >= HEIGHT:
            self.y = float(HEIGHT - self.r)
            self.sy = -abs(self.sy)

        self.rect.center = (int(self.x), int(self.y))

        # 4. Отскок от ракеток
        if self.rect.colliderect(p1.rect) and self.sx < 0:
            self.sx = abs(self.sx)
        if self.rect.colliderect(p2.rect) and self.sx > 0:
            self.sx = -abs(self.sx)

        # 5. Гол (сброс в центр)
        if self.rect.left <= 0 or self.rect.right >= WIDTH:
            self.x, self.y = float(WIDTH // 2), float(HEIGHT // 2)
            self.sx *= -1
            self.sy = 4
            self.gravity = 0.0
            self.image = self.img_red
            self.timer = now


player_1 = Player(30, 200, 30, 200, "platform.png")
player_2 = Player(740, 200, 30, 200, "platform.png")
ball = Ball(WIDTH // 2, HEIGHT // 2, 15)

run = True

while run:
    for e in pygame.event.get():
        if e.type == pygame.QUIT:
            run = False
        elif e.type == pygame.KEYDOWN:
            if e.scancode == pygame.KSCAN_W:
                player_1.dy = -player_1.speed
            elif e.scancode == pygame.KSCAN_S:
                player_1.dy = player_1.speed
            elif e.scancode == pygame.KSCAN_UP:
                player_2.dy = -player_2.speed
            elif e.scancode == pygame.KSCAN_DOWN:
                player_2.dy = player_2.speed
        elif e.type == pygame.KEYUP:
            if e.scancode in (pygame.KSCAN_W, pygame.KSCAN_S):
                player_1.dy = 0
            elif e.scancode in (pygame.KSCAN_UP, pygame.KSCAN_DOWN):
                player_2.dy = 0

    player_1.update()
    player_2.update()
    ball.update(player_1, player_2)

    screen.blit(bg, (0, 0))
    screen.blit(player_1.image, player_1.rect)
    screen.blit(player_2.image, player_2.rect)
    screen.blit(ball.image, ball.rect)

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
