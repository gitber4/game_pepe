import pygame

# 1. ИНИЦИАЛИЗАЦИЯ И НАСТРОЙКА ОКТЯБРЯ
pygame.init()
pygame.mixer.init()

WIDTH, HEIGHT = 1200, 800
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("PepeKiller 3000")
clock = pygame.time.Clock()

# Цвета (RGB)
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
PURPLE = (255, 0, 255)
LIGHT_BLUE = (0, 255, 255)
ORANGE = (255, 80, 0)

RAINBOW = [WHITE, RED, GREEN, BLUE, YELLOW, LIGHT_BLUE, PURPLE, ORANGE]

# 2. РЕСУРСЫ (Загружаем ОДИН раз в начале)
font_big = pygame.font.SysFont("Arial", 80)
font_medium = pygame.font.SysFont("Arial", 64)
font_small = pygame.font.SysFont("Arial", 40)

# Загрузка изображений и звука
try:
    ti = pygame.image.load('soy.png').convert_alpha()
    pepe_original = pygame.image.load('pepe.png').convert_alpha()
    pepe = pygame.transform.scale(pepe_original, (100, 100))
    pepe_sd = pygame.mixer.Sound('pepe.mp3')
except Exception as e:
    print(f"Ошибка загрузки файлов: {e}")

# Настройки спрайта
pepe_rect = pepe.get_rect(center=(WIDTH // 2, HEIGHT // 2))
speed_x = 4
speed_y = 4
tile_size = 100
tile_image = pygame.transform.scale(ti, (tile_size, tile_size))

# Состояния и счетчики
frame_count = 0
color_index = 0
lstep = 0
w_offset = 0
q_offset = 0

def move_pepe(rect, spd_x, spd_y):
    """Логика движения и отскока от границ"""
    rect.x += spd_x
    rect.y += spd_y

    if rect.right >= WIDTH or rect.left <= 0:
        spd_x = -spd_x
    if rect.bottom >= HEIGHT or rect.top <= 0:
        spd_y = -spd_y

    return spd_x, spd_y

def draw_background_pattern(frame):
    """Отрисовка динамического фона"""
    anim = (frame // 5) % 100
    pygame.draw.rect(screen, RAINBOW[color_index], (1, 1, WIDTH, HEIGHT))
    
    for y in range(anim - 100, HEIGHT, tile_size):
        for x in range(anim - 150, WIDTH, tile_size):
            screen.blit(tile_image, (x, y))

def draw_menu_button(mouse_pos, current_color):
    """Отрисовка и проверка кнопки меню"""
    button_rect = pygame.Rect(WIDTH // 2 - 125, HEIGHT // 2 - 50, 250, 100)
    is_hovered = button_rect.collidepoint(mouse_pos)
    
    # Цвет кнопки меняется при наведении
    btn_color = BLACK if is_hovered else RED
    pygame.draw.rect(screen, btn_color, button_rect)
    text_color = WHITE if is_hovered else BLACK
    btn_text = font_medium.render("PLAY", True, text_color)
    text_x = button_rect.centerx - btn_text.get_width() // 2
    text_y = button_rect.centery - btn_text.get_height() // 2
    screen.blit(btn_text, (text_x, text_y))
    # --- ДОБАВЛЕНА ОКАНТОВКА ---
    # Выбираем цвет рамки (например, белый, чтобы он контрастировал)
    border_color = WHITE 
    # Рисуем контур поверх кнопки (width=4 — это толщина рамки в пикселях)
    pygame.draw.rect(screen, border_color, button_rect, width=4)
    # ---------------------------

    title = font_medium.render("PEPEKILLER 3000", True, BLACK)
    screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 100))
    
    
    return is_hovered

# 3. ОСНОВНОЙ ИГРОВОЙ ЦИКЛ
running = True
while running:
    mouse_pos = pygame.mouse.get_pos()
    
    # --- ОБРАБОТКА СОБЫТИЙ ---
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
            
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:  # Левая кнопка мыши
                if pepe_rect.collidepoint(event.pos):
                    pepe_sd.play()

    # --- ЛОГИКА / ОБНОВЛЕНИЕ СОСТОЯНИЯ ---
    frame_count += 1
    
    # Расчет цвета радуги
    step = int(frame_count / 70) % 11 * 25
    if step != lstep:
        color_index = (color_index + 1) % len(RAINBOW)
        lstep = step

    # Смещение
    w_offset = (w_offset + 1) % 500
    q_offset = (q_offset + 1) % 500

    # Движение Пепе
    speed_x, speed_y = move_pepe(pepe_rect, speed_x, speed_y)

    # --- ОТРИСОВКА (RENDER) ---
    screen.fill(BLACK)

    # 1. Фон
    draw_background_pattern(frame_count)

    # 2. Спрайт Пепе
    screen.blit(pepe, pepe_rect)

    # 3. Кнопка
    draw_menu_button(mouse_pos, RAINBOW[color_index])

    # 4. Текст UI (FPS и Счётчик)
    fps_text = font_small.render(f"FPS: {round(clock.get_fps())}", True, RED)
    
    
    screen.blit(fps_text, (10, 10))

    # Обновление экрана и ограничение 60 FPS
    pygame.display.flip()
    clock.tick(60)

pygame.quit()
