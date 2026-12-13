import pygame
import math

# ---------- Цвета ----------
BLACK  = (0, 0, 0)
WHITE  = (255, 255, 255)
RED    = (255, 0, 0)
GREEN  = (0, 255, 0)
YELLOW = (255, 255, 0)
GRAY   = (90, 90, 90)
DGRAY  = (30, 30, 30)
DARK   = (5, 5, 25)

# ---------- Размеры ----------
WIDTH, HEIGHT = 1200, 800
FPS = 60

# ---------- Состояния игры ----------
MENU, GAME, WIN, LOSE = 0, 1, 2, 3

# ---------- Настройки геймплея ----------
PLAYER_SPEED        = 6     # скорость игрока
PLAYER_BULLET_SPEED = 14    # скорость пули игрокаimport pygame
import math

# ---------- Цвета ----------
BLACK  = (0, 0, 0)
WHITE  = (255, 255, 255)
RED    = (255, 0, 0)
GREEN  = (0, 255, 0)
YELLOW = (255, 255, 0)
GRAY   = (90, 90, 90)
DGRAY  = (30, 30, 30)
DARK   = (5, 5, 25)

# ---------- Размеры ----------
WIDTH, HEIGHT = 1200, 800
FPS = 60

# ---------- Состояния игры ----------
MENU, GAME, WIN, LOSE = 0, 1, 2, 3

# ---------- Настройки геймплея ----------
PLAYER_SPEED        = 6     # скорость игрока
PLAYER_BULLET_SPEED = 14    # скорость пули игрока
PLAYER_SHOOT_CD     = 5     # кадров между выстрелами игрока
PLAYER_DMG          = 10    # урон одной пули по Пепе
PLAYER_LIVES        = 5     # сколько жизней у игрока
PEPE_HP             = 500   # здоровье Пепе
PEPE_SIZE           = 100   # размер спрайта Пепе (для отскока и хитбокса)
PEPE_SPEED_X        = 4     # скорость Пепе по X
PEPE_SPEED_Y        = 4     # скорость Пепе по Y (чтобы летал как в меню)
PEPE_SHOOT_CD       = 90    # как часто Пепе пускает супер-атаку
SUPER_SPEED         = 5     # скорость супер-пули
SUPER_SPLIT_EVERY   = 30    # каждые N кадров супер-пуля делится
CHILD_SPEED         = 4     # скорость дочерних пуль
CHILD_ANGLE         = 70    # на сколько градусов отклоняются дочерние
INVULN_TIME         = 60    # кадры неуязвимости игрока после попадания
# ---------- Загрузка ассетов ----------
def load_img(path, size=None):
    img = pygame.image.load(path).convert_alpha()  # грузим картинку с альфой
    if size:                                        # если задан размер —
        img = pygame.transform.scale(img, size)     # масштабируем
    return img                                      # возвращаем картинку


def load_assets():
    a = {}  # словарь со всеми ресурсами
    try:
        a["bg"] = pygame.transform.scale(
            pygame.image.load("space.png").convert(), (WIDTH, HEIGHT))
    except Exception:
        a["bg"] = None                              # если нет фона — None
    try:
        a["win_bg"] = load_img("win.jfif", (WIDTH, HEIGHT))
    except Exception:
        a["win_bg"] = None                          # если нет win.png — None
    a["pepe"]   = load_img("pepe.png",   (PEPE_SIZE, PEPE_SIZE))  # обычный спрайт
    a["pepe_uron"] = load_img("pepe_uron.png", (PEPE_SIZE, PEPE_SIZE))  # <-- УБЕДИСЬ, ЧТО ЭТА СТРОКА ТУТ ЕСТЬ
    a["player"] = load_img("player.png", (80, 80))                # спрайт игрока
    a["bullet"] = load_img("bullet.png", (24, 24))                # обычная пуля
    a["super"]  = load_img("ev_bullet.webp", (44, 44))                # супер-пуля Пепе
    try: a["lose_sound"]  = pygame.mixer.Sound("lose.mp3")
    except Exception: a["lose_sound"] = None
    try: a["shoot_sound"] = pygame.mixer.Sound("shoot.mp3")
    except Exception: a["shoot_sound"] = None
    return a


# ---------- Сброс состояния боя ----------
def reset_game(state):
    state["pepe_bullets"]     = []           # список пуль Пепе
    state["pepe_hurt_timer"]  = 0            # <-- ДОБАВИТЬ ЭТУ СТРОЧКУ (таймер урона Пепе)

    state["player_pos"]       = pygame.Vector2(WIDTH // 2, HEIGHT - 150)  # старт игрока
    state["player_angle"]     = -90          # изначально смотрит вверх
    state["player_lives"]     = PLAYER_LIVES # полный запас жизней
    state["player_cd"]        = 0            # кулдаун стрельбы игрока
    state["invuln"]           = 0            # кадры неуязвимости
    state["player_bullets"]   = []           # список пуль игрока

    state["pepe_pos"]         = pygame.Vector2(WIDTH // 2, 200)  # старт Пепе
    state["pepe_speed_x"]     = PEPE_SPEED_X # скорость по X (со знаком)
    state["pepe_speed_y"]     = PEPE_SPEED_Y # скорость по Y (со знаком)
    state["pepe_hp"]          = PEPE_HP      # здоровье Пепе
    state["pepe_hp_max"]      = PEPE_HP      # максимум для отрисовки шкалы
    state["pepe_shoot_timer"] = PEPE_SHOOT_CD  # таймер до следующего выстрела
    state["pepe_bullets"]     = []           # список пуль Пепе


# ---------- Логика игрока ----------
def update_player(state, keys, mouse_pos, assets):
    # WASD + стрелки
    dx = dy = 0                                          # смещение за кадр
    if keys[pygame.K_a] or keys[pygame.K_LEFT]:  dx -= 1
    if keys[pygame.K_d] or keys[pygame.K_RIGHT]: dx += 1
    if keys[pygame.K_w] or keys[pygame.K_UP]:    dy -= 1
    if keys[pygame.K_s] or keys[pygame.K_DOWN]:  dy += 1
    if dx and dy:                                        # по диагонали медленнее
        dx *= 0.7071
        dy *= 0.7071
    state["player_pos"].x += dx * PLAYER_SPEED           # двигаем по X
    state["player_pos"].y += dy * PLAYER_SPEED           # двигаем по Y
    state["player_pos"].x = max(40, min(WIDTH - 40,  state["player_pos"].x))  # не уйти за края
    state["player_pos"].y = max(40, min(HEIGHT - 40, state["player_pos"].y))

    # поворот к курсору мыши
    rel_x = mouse_pos[0] - state["player_pos"].x
    rel_y = mouse_pos[1] - state["player_pos"].y
    state["player_angle"] = math.degrees(math.atan2(rel_y, rel_x))

    # стрельба на пробел с кулдауном
    state["player_cd"] -= 1
    if keys[pygame.K_SPACE] and state["player_cd"] <= 0:
        ang = math.radians(state["player_angle"])        # угол в радианы
        dirv = pygame.Vector2(math.cos(ang), math.sin(ang))  # вектор направления

        # точка вылета = центр + направление * половина высоты спрайта (80/2 = 40)
        muzzle = state["player_pos"] + dirv * 40

        state["player_bullets"].append({
            "pos": muzzle,                              # где появилась пуля
            "vel": dirv * PLAYER_BULLET_SPEED,          # куда и как быстро летит
            "r":   12,                                  # радиус для столкновений
        })
        state["player_cd"] = PLAYER_SHOOT_CD            # сбрасываем кулдаун
        if assets["shoot_sound"]:                       # если звук есть —
            assets["shoot_sound"].play()                # проигрываем

    # неуязвимость после попадания
    if state["invuln"] > 0:
        state["invuln"] -= 1


# ---------- Логика Пепе ----------
def update_pepe(state, assets):
    # Пепе летает по диагонали и отскакивает от ВСЕХ краёв, как в меню
    state["pepe_pos"].x += state["pepe_speed_x"]         # двигаем по X
    state["pepe_pos"].y += state["pepe_speed_y"]         # двигаем по Y

    half = PEPE_SIZE / 2                                 # половина спрайта
    # отскок по X
    if state["pepe_pos"].x < half:
        state["pepe_pos"].x = half                       # выталкиваем внутрь
        state["pepe_speed_x"] = -state["pepe_speed_x"]   # меняем знак
    elif state["pepe_pos"].x > WIDTH - half:
        state["pepe_pos"].x = WIDTH - half
        state["pepe_speed_x"] = -state["pepe_speed_x"]
    # отскок по Y
    if state["pepe_pos"].y < half:
        state["pepe_pos"].y = half
        state["pepe_speed_y"] = -state["pepe_speed_y"]
    elif state["pepe_pos"].y > HEIGHT - half:
        state["pepe_pos"].y = HEIGHT - half
        state["pepe_speed_y"] = -state["pepe_speed_y"]

    # Пепе стреляет супер-атакой
    state["pepe_shoot_timer"] -= 1                       # тикаем таймер
    if state["pepe_shoot_timer"] <= 0:
        state["pepe_shoot_timer"] = PEPE_SHOOT_CD        # сбрасываем таймер

        # направление считаем ОДИН РАЗ в момент выстрела — в сторону игрока
        direction = state["player_pos"] - state["pepe_pos"]
        if direction.length_squared() > 0:               # защита от деления на ноль
            direction = direction.normalize()

        state["pepe_bullets"].append({
            "pos": pygame.Vector2(state["pepe_pos"]) + direction * 70,  # вылет из-под Пепе
            "vel": direction * SUPER_SPEED,              # дальше летит по прямой
            "r":   22,                                   # радиус
            "is_super":  True,                           # это супер-пуля
            "split_t":   SUPER_SPLIT_EVERY,              # счётчик до деления
        })


# ---------- Логика пуль Пепе ----------
def update_pepe_bullets(state):
    out = []                                             # новый список пуль
    for b in state["pepe_bullets"]:
        b["pos"] += b["vel"]                             # двигаем пулю

        # супер-пуля каждые N кадров рождает двух детей
        if b.get("is_super"):
            b["split_t"] -= 1
            if b["split_t"] <= 0:
                b["split_t"] = SUPER_SPLIT_EVERY         # сброс счётчика
                # детей пускаем в стороны от направления полёта супер-пули
                base_ang = math.atan2(b["vel"].y, b["vel"].x)
                for sign in (-1, 1):                     # влево и вправо
                    ang = base_ang + math.radians(sign * CHILD_ANGLE)
                    d = pygame.Vector2(math.cos(ang), math.sin(ang))
                    out.append({
                        "pos": pygame.Vector2(b["pos"]),
                        "vel": d * CHILD_SPEED,
                        "r":   10,
                        "is_super": False,               # дети не делятся
                    })

        # оставляем только те, что ещё на экране
        if -60 < b["pos"].x < WIDTH + 60 and -60 < b["pos"].y < HEIGHT + 60:
            out.append(b)
    state["pepe_bullets"] = out                          # заменяем список


# ---------- Логика пуль игрока ----------
def update_player_bullets(state):
    out = []                                             # новый список
    for b in state["player_bullets"]:
        b["pos"] += b["vel"]                             # двигаем пулю
        if -60 < b["pos"].x < WIDTH + 60 and -60 < b["pos"].y < HEIGHT + 60:
            out.append(b)                                # оставляем живые
    state["player_bullets"] = out                        # заменяем список


# ---------- Столкновения ----------
# ---------- Столкновения ----------
def check_collisions(state):
    # Хитбокс Пепе чуть меньше спрайта
    pepe_rect = pygame.Rect(0, 0, PEPE_SIZE - 40, PEPE_SIZE - 40)
    pepe_rect.center = (state["pepe_pos"].x, state["pepe_pos"].y)
    
    # --- Пули игрока -> Пепе ---
    for b in state["player_bullets"][:]: # Идём по копии списка
        if pepe_rect.collidepoint(b["pos"].x, b["pos"].y):
            state["pepe_hp"] -= PLAYER_DMG               # Снимаем ХП
            state["pepe_hurt_timer"] = 60                # Включаем таймер урона на 1 секунду (60 кадров)
            state["player_bullets"].remove(b)            # Убираем пулю

    # Если игрок в неуязвимости — столкновения с ним игнорируем
    if state["invuln"] > 0:
        return

    # Хитбокс игрока
    player_rect = pygame.Rect(0, 0, 50, 50)
    player_rect.center = (state["player_pos"].x, state["player_pos"].y)

    # --- Столкновение игрока с телом Пепе ---
    if pepe_rect.colliderect(player_rect):
        state["player_lives"] -= 1                       # Минус жизнь
        state["invuln"] = INVULN_TIME                    # Неуязвимость
        return                                           # За кадр не бьём дважды

    # --- Пули Пепе -> Игрок ---
    for b in state["pepe_bullets"][:]:                   # Идём по копии списка
        if player_rect.collidepoint(b["pos"].x, b["pos"].y):
            state["pepe_bullets"].remove(b)              # Убираем пулю
            state["player_lives"] -= 1                   # Минус жизнь
            state["invuln"] = INVULN_TIME                # Даём неуязвимость
            break                                        # За кадр максимум 1 попадание


# ---------- Главный апдейт боя ----------
# ---------- Главный апдейт боя ----------
def update_game(state, keys, mouse_pos, assets):
    # Уменьшаем таймер урона Пепе, если он активен
    if state.get("pepe_hurt_timer", 0) > 0:
        state["pepe_hurt_timer"] -= 1

    update_player(state, keys, mouse_pos, assets)        # логика игрока
    update_pepe(state, assets)                           # логика Пепе
    update_pepe_bullets(state)                           # движение пуль Пепе
    update_player_bullets(state)                         # movement пуль игрока
    
    check_collisions(state)                              # <-- ИСПРАВЛЕНО: убрали assets отсюда

    if state["pepe_hp"] <= 0:                            # Пепе убит —
        return WIN                                       # победа
    if state["player_lives"] <= 0:                       # игрок убит —
        return LOSE                                      # проигрыш
    return GAME                                          # иначе продолжаем

# ---------- Рисование ----------
def draw_button(screen, font, text, rect, mouse_pos):
    hover = rect.collidepoint(mouse_pos)                 # мышь над кнопкой?
    pygame.draw.rect(screen, GRAY if hover else DGRAY, rect, border_radius=10)
    pygame.draw.rect(screen, WHITE, rect, 2, border_radius=10)  # рамка
    t = font.render(text, True, WHITE)                   # текст кнопки
    screen.blit(t, (rect.centerx - t.get_width() // 2,
                    rect.centery - t.get_height() // 2)) # по центру


def draw_game(screen, state, assets, font):
    # фон
    if assets["bg"]:
        screen.blit(assets["bg"], (0, 0))
    else:
        screen.fill(DARK)

    # --- игрок: спрайт нарисован "смотрящим вверх" ---
    # мигаем если в неуязвимости
    if state["invuln"] <= 0 or (state["invuln"] // 4) % 2 == 0:
        rotated_player = pygame.transform.rotate(assets["player"],
                                                 -(state["player_angle"] + 90))
        screen.blit(rotated_player,
                    rotated_player.get_rect(center=(state["player_pos"].x, state["player_pos"].y)))

    # --- Пепе: поворачиваем к игроку ---
    # pepe.png должен быть нарисован "смотрящим вниз".
    # Если он смотрит вправо — формула: 0 - angle_to_player
       # --- Пепе: поворачиваем к игроку ---
    to_player = state["player_pos"] - state["pepe_pos"]
    angle_to_player = math.degrees(math.atan2(to_player.y, to_player.x))
    pepe_rot = 90 - angle_to_player
    
    # ВЫБИРАЕМ КАРТИНКУ: если таймер тикает — берем урон, иначе — обычную
    if state.get("pepe_hurt_timer", 0) > 0:
        current_pepe_img = assets["pepe_uron"]
    else:
        current_pepe_img = assets["pepe"]

    # Крутим и рисуем правильную картинку
    rotated_pepe = pygame.transform.rotate(current_pepe_img, pepe_rot)
    screen.blit(rotated_pepe,
                rotated_pepe.get_rect(center=(state["pepe_pos"].x, state["pepe_pos"].y)))


    # пули игрока
    for b in state["player_bullets"]:
        screen.blit(assets["bullet"],
                    assets["bullet"].get_rect(center=(b["pos"].x, b["pos"].y)))

    # пули Пепе (супер — крупнее)
    for b in state["pepe_bullets"]:
        img = assets["super"] if b.get("is_super") else assets["bullet"]
        screen.blit(img, img.get_rect(center=(b["pos"].x, b["pos"].y)))

    # шкала HP Пепе
    bw, bh = 600, 28                                     # ширина/высота бара
    bx, by = (WIDTH - bw) // 2, 20                       # позиция бара
    pygame.draw.rect(screen, DGRAY, (bx, by, bw, bh), border_radius=8)
    fill = int(bw * state["pepe_hp"] / state["pepe_hp_max"])  # сколько залить
    if fill > 0:
        pygame.draw.rect(screen, RED, (bx, by, fill, bh), border_radius=8)
    pygame.draw.rect(screen, WHITE, (bx, by, bw, bh), 2, border_radius=8)

    # жизни игрока
    lives = font.render(f"Жизни: {state['player_lives']}", True, WHITE)
    screen.blit(lives, (20, HEIGHT - 55))


def draw_menu(screen, font_big, font, mouse_pos, btn_start, btn_quit):
    screen.fill(DARK)                                    # фон меню
    title = font_big.render("PEPEKILLER 3000", True, WHITE)
    screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 120))
    draw_button(screen, font, "НАЧАТЬ", btn_start, mouse_pos)
    draw_button(screen, font, "ВЫЙТИ",  btn_quit,  mouse_pos)


def draw_win(screen, font_big, font, mouse_pos, assets, btn_restart, btn_quit):
    if assets["win_bg"]:
        screen.blit(assets["win_bg"], (0, 0))
    else:
        screen.fill(DARK)
    title = font_big.render("йоу ты крут", True, BLACK)
    screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 80))
    draw_button(screen, font, "ЗАНОВО", btn_restart, mouse_pos)
    draw_button(screen, font, "ВЫЙТИ",  btn_quit,    mouse_pos)


# ---------- Главный цикл ----------
def main():
    pygame.init()                                        # инициализация pygame
    pygame.mixer.init()                                  # инициализация звука
    screen = pygame.display.set_mode((WIDTH, HEIGHT))    # создаём окно
    pygame.display.set_caption("PEPEKILLER 3000")        # заголовок окна
    clock = pygame.time.Clock()                          # часы для FPS

    font_big = pygame.font.SysFont("Arial", 72, bold=True)  # крупный шрифт
    font     = pygame.font.SysFont("Arial", 40)             # обычный шрифт

    assets = load_assets()                               # грузим всё

    state = {}                                           # словарь состояния боя
    reset_game(state)                                    # заполняем значениями

    game_state = MENU                                    # текущий экран
    lose_timer = 0                                       # таймер чёрного экрана

    # кнопки — просто прямоугольники
    bw, bh = 300, 80
    btn_start   = pygame.Rect(WIDTH // 2 - bw // 2, 350, bw, bh)
    btn_quit    = pygame.Rect(WIDTH // 2 - bw // 2, 470, bw, bh)
    btn_restart = pygame.Rect(WIDTH // 2 - bw // 2 - 180, 620, bw, bh)
    btn_quit2   = pygame.Rect(WIDTH // 2 - bw // 2 + 180, 620, bw, bh)

    running = True                                       # пока True — играем
    while running:
        mouse_pos = pygame.mouse.get_pos()               # позиция мыши

        # --- события ---
        for e in pygame.event.get():
            if e.type == pygame.QUIT:                    # крестик окна
                running = False
            elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:  # ЛКМ
                if game_state == MENU:
                    if btn_start.collidepoint(e.pos):    # старт
                        reset_game(state)
                        game_state = GAME
                    elif btn_quit.collidepoint(e.pos):   # выход
                        running = False
                elif game_state == WIN:
                    if btn_restart.collidepoint(e.pos):  # заново
                        reset_game(state)
                        game_state = GAME
                    elif btn_quit2.collidepoint(e.pos):  # выход
                        running = False

        keys = pygame.key.get_pressed()                  # состояние клавиш

        # --- логика и отрисовка по состояниям ---
        if game_state == MENU:
            draw_menu(screen, font_big, font, mouse_pos, btn_start, btn_quit)

        elif game_state == GAME:
            result = update_game(state, keys, mouse_pos, assets)  # тик боя
            if result == WIN:                            # победили
                game_state = WIN
            elif result == LOSE:                         # проиграли
                game_state = LOSE
                lose_timer = 90                          # 1.5 сек чёрного экрана
                if assets["lose_sound"]:
                    assets["lose_sound"].play()
            draw_game(screen, state, assets, font)       # рисуем бой

        elif game_state == WIN:
            draw_win(screen, font_big, font, mouse_pos, assets, btn_restart, btn_quit2)

        elif game_state == LOSE:
            screen.fill(BLACK)                           # чёрный экран
            lose_timer -= 1                              # тикаем таймер
            if lose_timer <= 0:                          # после паузы —
                reset_game(state)                        # сбрасываем бой
                game_state = MENU                        # и идём в меню

        pygame.display.flip()                            # показываем кадр
        clock.tick(FPS)                                  # держим FPS

    pygame.quit()                                        # выходим из pygame


if __name__ == "__main__":                               # если файл запущен —
    main()                                               # стартуем

PLAYER_SHOOT_CD     = 5     # кадров между выстрелами игрока
PLAYER_DMG          = 10    # урон одной пули по Пепе
PLAYER_LIVES        = 5     # сколько жизней у игрока
PEPE_HP             = 500   # здоровье Пепе
PEPE_SIZE           = 100   # размер спрайта Пепе (для отскока и хитбокса)
PEPE_SPEED_X        = 8     # скорость Пепе по X
PEPE_SPEED_Y        = 8     # скорость Пепе по Y (чтобы летал как в меню)
PEPE_SHOOT_CD       = 90    # как часто Пепе пускает супер-атаку
SUPER_SPEED         = 5     # скорость супер-пули
SUPER_SPLIT_EVERY   = 30    # каждые N кадров супер-пуля делится
CHILD_SPEED         = 4     # скорость дочерних пуль
CHILD_ANGLE         = 70    # на сколько градусов отклоняются дочерние
INVULN_TIME         = 60    # кадры неуязвимости игрока после попадания
pepe_uron = pygame.image.load("pepe_uron.png")
pepe_sprite = pepe_uron
# ---------- Загрузка ассетов ----------
def load_img(path, size=None):
    img = pygame.image.load(path).convert_alpha()  # грузим картинку с альфой
    if size:                                        # если задан размер —
        img = pygame.transform.scale(img, size)     # масштабируем
    return img                                      # возвращаем картинку


def load_assets():
    a = {}  # словарь со всеми ресурсами
    try:
        a["bg"] = pygame.transform.scale(
            pygame.image.load("space.png").convert(), (WIDTH, HEIGHT))
    except Exception:
        a["bg"] = None                              # если нет фона — None
    try:
        a["win_bg"] = load_img("win.jfif", (WIDTH, HEIGHT))
    except Exception:
        a["win_bg"] = None                          # если нет win.png — None
   
    a["pepe_uron"] = load_img("pepe_uron.png", (PEPE_SIZE, PEPE_SIZE))  # <-- ДОБАВИТЬ ЭТО

    a["pepe"]   = load_img("pepe.png",   (PEPE_SIZE, PEPE_SIZE))  # спрайт Пепе
    a["player"] = load_img("player.png", (80, 80))                # спрайт игрока
    a["bullet"] = load_img("bullet.png", (24, 24))                # обычная пуля
    a["super"]  = load_img("ev_bullet.webp", (44, 44))                # супер-пуля Пепе
    try: a["lose_sound"]  = pygame.mixer.Sound("lose.mp3")
    except Exception: a["lose_sound"] = None
    try: a["shoot_sound"] = pygame.mixer.Sound("shoot.mp3")
    except Exception: a["shoot_sound"] = None
    return a


# ---------- Сброс состояния боя ----------
def reset_game(state):
    state["player_pos"]       = pygame.Vector2(WIDTH // 2, HEIGHT - 150)  # старт игрока
    state["player_angle"]     = -90          # изначально смотрит вверх
    state["player_lives"]     = PLAYER_LIVES # полный запас жизней
    state["player_cd"]        = 0            # кулдаун стрельбы игрока
    state["invuln"]           = 0            # кадры неуязвимости
    state["player_bullets"]   = []           # список пуль игрока

    state["pepe_pos"]         = pygame.Vector2(WIDTH // 2, 200)  # старт Пепе
    state["pepe_speed_x"]     = PEPE_SPEED_X # скорость по X (со знаком)
    state["pepe_speed_y"]     = PEPE_SPEED_Y # скорость по Y (со знаком)
    state["pepe_hp"]          = PEPE_HP      # здоровье Пепе
    state["pepe_hp_max"]      = PEPE_HP      # максимум для отрисовки шкалы
    state["pepe_shoot_timer"] = PEPE_SHOOT_CD  # таймер до следующего выстрела
    state["pepe_bullets"]     = []           # список пуль Пепе


# ---------- Логика игрока ----------
def update_player(state, keys, mouse_pos, assets):
    # WASD + стрелки
    dx = dy = 0                                          # смещение за кадр
    if keys[pygame.K_a] or keys[pygame.K_LEFT]:  dx -= 1
    if keys[pygame.K_d] or keys[pygame.K_RIGHT]: dx += 1
    if keys[pygame.K_w] or keys[pygame.K_UP]:    dy -= 1
    if keys[pygame.K_s] or keys[pygame.K_DOWN]:  dy += 1
    if dx and dy:                                        # по диагонали медленнее
        dx *= 0.7071
        dy *= 0.7071
    state["player_pos"].x += dx * PLAYER_SPEED           # двигаем по X
    state["player_pos"].y += dy * PLAYER_SPEED           # двигаем по Y
    state["player_pos"].x = max(40, min(WIDTH - 40,  state["player_pos"].x))  # не уйти за края
    state["player_pos"].y = max(40, min(HEIGHT - 40, state["player_pos"].y))

    # поворот к курсору мыши
    rel_x = mouse_pos[0] - state["player_pos"].x
    rel_y = mouse_pos[1] - state["player_pos"].y
    state["player_angle"] = math.degrees(math.atan2(rel_y, rel_x))

    # стрельба на пробел с кулдауном
    state["player_cd"] -= 1
    if keys[pygame.K_SPACE] and state["player_cd"] <= 0:
        ang = math.radians(state["player_angle"])        # угол в радианы
        dirv = pygame.Vector2(math.cos(ang), math.sin(ang))  # вектор направления

        # точка вылета = центр + направление * половина высоты спрайта (80/2 = 40)
        muzzle = state["player_pos"] + dirv * 40

        state["player_bullets"].append({
            "pos": muzzle,                              # где появилась пуля
            "vel": dirv * PLAYER_BULLET_SPEED,          # куда и как быстро летит
            "r":   12,                                  # радиус для столкновений
        })
        state["player_cd"] = PLAYER_SHOOT_CD            # сбрасываем кулдаун
        if assets["shoot_sound"]:                       # если звук есть —
            assets["shoot_sound"].play()                # проигрываем

    # неуязвимость после попадания
    if state["invuln"] > 0:
        state["invuln"] -= 1


# ---------- Логика Пепе ----------
def update_pepe(state, assets):
    # Пепе летает по диагонали и отскакивает от ВСЕХ краёв, как в меню
    state["pepe_pos"].x += state["pepe_speed_x"]         # двигаем по X
    state["pepe_pos"].y += state["pepe_speed_y"]         # двигаем по Y

    half = PEPE_SIZE / 2                                 # половина спрайта
    # отскок по X
    if state["pepe_pos"].x < half:
        state["pepe_pos"].x = half                       # выталкиваем внутрь
        state["pepe_speed_x"] = -state["pepe_speed_x"]   # меняем знак
    elif state["pepe_pos"].x > WIDTH - half:
        state["pepe_pos"].x = WIDTH - half
        state["pepe_speed_x"] = -state["pepe_speed_x"]
    # отскок по Y
    if state["pepe_pos"].y < half:
        state["pepe_pos"].y = half
        state["pepe_speed_y"] = -state["pepe_speed_y"]
    elif state["pepe_pos"].y > HEIGHT - half:
        state["pepe_pos"].y = HEIGHT - half
        state["pepe_speed_y"] = -state["pepe_speed_y"]

    # Пепе стреляет супер-атакой
    state["pepe_shoot_timer"] -= 1                       # тикаем таймер
    if state["pepe_shoot_timer"] <= 0:
        state["pepe_shoot_timer"] = PEPE_SHOOT_CD        # сбрасываем таймер

        # направление считаем ОДИН РАЗ в момент выстрела — в сторону игрока
        direction = state["player_pos"] - state["pepe_pos"]
        if direction.length_squared() > 0:               # защита от деления на ноль
            direction = direction.normalize()

        state["pepe_bullets"].append({
            "pos": pygame.Vector2(state["pepe_pos"]) + direction * 70,  # вылет из-под Пепе
            "vel": direction * SUPER_SPEED,              # дальше летит по прямой
            "r":   22,                                   # радиус
            "is_super":  True,                           # это супер-пуля
            "split_t":   SUPER_SPLIT_EVERY,              # счётчик до деления
        })


# ---------- Логика пуль Пепе ----------
def update_pepe_bullets(state):
    out = []                                             # новый список пуль
    for b in state["pepe_bullets"]:
        b["pos"] += b["vel"]                             # двигаем пулю

        # супер-пуля каждые N кадров рождает двух детей
        if b.get("is_super"):
            b["split_t"] -= 1
            if b["split_t"] <= 0:
                b["split_t"] = SUPER_SPLIT_EVERY         # сброс счётчика
                # детей пускаем в стороны от направления полёта супер-пули
                base_ang = math.atan2(b["vel"].y, b["vel"].x)
                for sign in (-1, 1):                     # влево и вправо
                    ang = base_ang + math.radians(sign * CHILD_ANGLE)
                    d = pygame.Vector2(math.cos(ang), math.sin(ang))
                    out.append({
                        "pos": pygame.Vector2(b["pos"]),
                        "vel": d * CHILD_SPEED,
                        "r":   10,
                        "is_super": False,               # дети не делятся
                    })

        # оставляем только те, что ещё на экране
        if -60 < b["pos"].x < WIDTH + 60 and -60 < b["pos"].y < HEIGHT + 60:
            out.append(b)
    state["pepe_bullets"] = out                          # заменяем список


# ---------- Логика пуль игрока ----------
def update_player_bullets(state):
    out = []                                             # новый список
    for b in state["player_bullets"]:
        b["pos"] += b["vel"]                             # двигаем пулю
        if -60 < b["pos"].x < WIDTH + 60 and -60 < b["pos"].y < HEIGHT + 60:
            out.append(b)                                # оставляем живые
    state["player_bullets"] = out                        # заменяем список


# ---------- Столкновения ----------
def check_collisions(state, assets):
    # пули игрока -> Пепе
    pepe_rect = pygame.Rect(0, 0, PEPE_SIZE - 40, PEPE_SIZE - 40)
    pepe_rect.center = (state["pepe_pos"].x, state["pepe_pos"].y)
    
    for b in state["player_bullets"][:]:
        if pepe_rect.collidepoint(b["pos"].x, b["pos"].y):
            state["pepe_hp"] -= PLAYER_DMG
            pepe_sprite = pepe_uron # <-- МЕНЯЕМ НА СПРАЙТ УРОНА ПРИ ПОПАДАНИИ
            state["player_bullets"].remove(b)
    pepe_rect = pygame.Rect(0, 0, PEPE_SIZE - 40, PEPE_SIZE - 40)  # хитбокс чуть меньше спрайта
    pepe_rect.center = (state["pepe_pos"].x, state["pepe_pos"].y)
    for b in state["player_bullets"][:]:                 # идём по копии списка
        if pepe_rect.collidepoint(b["pos"].x, b["pos"].y):
            state["pepe_hp"] -= PLAYER_DMG               # снимаем ХП
            state["player_bullets"].remove(b)            # убираем пулю

    # если игрок в неуязвимости — столкновения с ним игнорируем
    if state["invuln"] > 0:
        return

    # хитбокс игрока
    player_rect = pygame.Rect(0, 0, 50, 50)
    player_rect.center = (state["player_pos"].x, state["player_pos"].y)

    # --- столкновение игрока с телом Пепе ---
    if pepe_rect.colliderect(player_rect):
        state["player_lives"] -= 1                       # минус жизнь
        state["invuln"] = INVULN_TIME                    # неуязвимость
        return                                           # за кадр не бьём дважды

    # --- пули Пепе -> игрок ---
    for b in state["pepe_bullets"][:]:                   # идём по копии списка
        if player_rect.collidepoint(b["pos"].x, b["pos"].y):
            state["pepe_bullets"].remove(b)              # убираем пулю
            state["player_lives"] -= 1                   # минус жизнь
            state["invuln"] = INVULN_TIME                # даём неуязвимость
            break                                        # за кадр максимум 1 попадание


# ---------- Главный апдейт боя ----------
def update_game(state, keys, mouse_pos, assets):
    update_player(state, keys, mouse_pos, assets)        # логика игрока
    update_pepe(state, assets)                           # логика Пепе
    update_pepe_bullets(state)                           # движение пуль Пепе
    update_player_bullets(state)                         # движение пуль игрока
    check_collisions(state)                              # столкновения


    if state["pepe_hurt_timer"] > 0:
        state["pepe_hurt_timer"] -= 1

    update_player(state, keys, mouse_pos, assets)
    update_pepe(state, assets)




    if state["pepe_hp"] <= 0:                            # Пепе убит —
        return WIN                                       # победа
    if state["player_lives"] <= 0:                       # игрок убит —
        return LOSE                                      # проигрыш
    return GAME                                          # иначе продолжаем


# ---------- Рисование ----------
def draw_button(screen, font, text, rect, mouse_pos):
    hover = rect.collidepoint(mouse_pos)                 # мышь над кнопкой?
    pygame.draw.rect(screen, GRAY if hover else DGRAY, rect, border_radius=10)
    pygame.draw.rect(screen, WHITE, rect, 2, border_radius=10)  # рамка
    t = font.render(text, True, WHITE)                   # текст кнопки
    screen.blit(t, (rect.centerx - t.get_width() // 2,
                    rect.centery - t.get_height() // 2)) # по центру


def draw_game(screen, state, assets, font):
    # фон
    if assets["bg"]:
        screen.blit(assets["bg"], (0, 0))
    else:
        screen.fill(DARK)

    # --- игрок: спрайт нарисован "смотрящим вверх" ---
    # мигаем если в неуязвимости
    if state["invuln"] <= 0 or (state["invuln"] // 4) % 2 == 0:
        rotated_player = pygame.transform.rotate(assets["player"],
                                                 -(state["player_angle"] + 90))
        screen.blit(rotated_player,
                    rotated_player.get_rect(center=(state["player_pos"].x, state["player_pos"].y)))

    # --- Пепе: поворачиваем к игроку ---
    # pepe.png должен быть нарисован "смотрящим вниз".
    # Если он смотрит вправо — формула: 0 - angle_to_player
    to_player = state["player_pos"] - state["pepe_pos"]
    angle_to_player = math.degrees(math.atan2(to_player.y, to_player.x))
    pepe_rot = 90 - angle_to_player
     # Выбираем, какой спрайт крутить и рисовать: обычный или урон
    current_pepe_img = assets["pepe_uron"] if state["pepe_hurt_timer"] > 0 else assets["pepe"]
    
    rotated_pepe = pygame.transform.rotate(current_pepe_img, pepe_rot)
    screen.blit(rotated_pepe,
                rotated_pepe.get_rect(center=(state["pepe_pos"].x, state["pepe_pos"].y)))
    screen.blit(rotated_pepe,
                rotated_pepe.get_rect(center=(state["pepe_pos"].x, state["pepe_pos"].y)))

    # пули игрока
    for b in state["player_bullets"]:
        screen.blit(assets["bullet"],
                    assets["bullet"].get_rect(center=(b["pos"].x, b["pos"].y)))

    # пули Пепе (супер — крупнее)
    for b in state["pepe_bullets"]:
        img = assets["super"] if b.get("is_super") else assets["bullet"]
        screen.blit(img, img.get_rect(center=(b["pos"].x, b["pos"].y)))

    # шкала HP Пепе
    bw, bh = 600, 28                                     # ширина/высота бара
    bx, by = (WIDTH - bw) // 2, 20                       # позиция бара
    pygame.draw.rect(screen, DGRAY, (bx, by, bw, bh), border_radius=8)
    fill = int(bw * state["pepe_hp"] / state["pepe_hp_max"])  # сколько залить
    if fill > 0:
        pygame.draw.rect(screen, RED, (bx, by, fill, bh), border_radius=8)
    pygame.draw.rect(screen, WHITE, (bx, by, bw, bh), 2, border_radius=8)

    # жизни игрока
    lives = font.render(f"Жизни: {state['player_lives']}", True, WHITE)
    screen.blit(lives, (20, HEIGHT - 55))


def draw_menu(screen, font_big, font, mouse_pos, btn_start, btn_quit):
    screen.fill(DARK)                                    # фон меню
    title = font_big.render("PEPEKILLER 3000", True, WHITE)
    screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 120))
    draw_button(screen, font, "НАЧАТЬ", btn_start, mouse_pos)
    draw_button(screen, font, "ВЫЙТИ",  btn_quit,  mouse_pos)


def draw_win(screen, font_big, font, mouse_pos, assets, btn_restart, btn_quit):
    if assets["win_bg"]:
        screen.blit(assets["win_bg"], (0, 0))
    else:
        screen.fill(DARK)
    title = font_big.render("йоу ты крут", True, BLACK)
    screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 80))
    draw_button(screen, font, "ЗАНОВО", btn_restart, mouse_pos)
    draw_button(screen, font, "ВЫЙТИ",  btn_quit,    mouse_pos)


# ---------- Главный цикл ----------
def main():
    pygame.init()                                        # инициализация pygame
    pygame.mixer.init()                                  # инициализация звука
    screen = pygame.display.set_mode((WIDTH, HEIGHT))    # создаём окно
    pygame.display.set_caption("PEPEKILLER 3000")        # заголовок окна
    clock = pygame.time.Clock()                          # часы для FPS

    font_big = pygame.font.SysFont("Arial", 72, bold=True)  # крупный шрифт
    font     = pygame.font.SysFont("Arial", 40)             # обычный шрифт

    assets = load_assets()                               # грузим всё

    state = {}                                           # словарь состояния боя
    reset_game(state)                                    # заполняем значениями

    game_state = MENU                                    # текущий экран
    lose_timer = 0                                       # таймер чёрного экрана

    # кнопки — просто прямоугольники
    bw, bh = 300, 80
    btn_start   = pygame.Rect(WIDTH // 2 - bw // 2, 350, bw, bh)
    btn_quit    = pygame.Rect(WIDTH // 2 - bw // 2, 470, bw, bh)
    btn_restart = pygame.Rect(WIDTH // 2 - bw // 2 - 180, 620, bw, bh)
    btn_quit2   = pygame.Rect(WIDTH // 2 - bw // 2 + 180, 620, bw, bh)

    running = True                                       # пока True — играем
    while running:
        mouse_pos = pygame.mouse.get_pos()               # позиция мыши

        # --- события ---
        for e in pygame.event.get():
            if e.type == pygame.QUIT:                    # крестик окна
                running = False
            elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:  # ЛКМ
                if game_state == MENU:
                    if btn_start.collidepoint(e.pos):    # старт
                        reset_game(state)
                        game_state = GAME
                    elif btn_quit.collidepoint(e.pos):   # выход
                        running = False
                elif game_state == WIN:
                    if btn_restart.collidepoint(e.pos):  # заново
                        reset_game(state)
                        game_state = GAME
                    elif btn_quit2.collidepoint(e.pos):  # выход
                        running = False

        keys = pygame.key.get_pressed()                  # состояние клавиш

        # --- логика и отрисовка по состояниям ---
        if game_state == MENU:
            draw_menu(screen, font_big, font, mouse_pos, btn_start, btn_quit)

        elif game_state == GAME:
            result = update_game(state, keys, mouse_pos, assets)  # тик боя
            if result == WIN:                            # победили
                game_state = WIN
            elif result == LOSE:                         # проиграли
                game_state = LOSE
                lose_timer = 90                          # 1.5 сек чёрного экрана
                if assets["lose_sound"]:
                    assets["lose_sound"].play()
            draw_game(screen, state, assets, font)       # рисуем бой

        elif game_state == WIN:
            draw_win(screen, font_big, font, mouse_pos, assets, btn_restart, btn_quit2)

        elif game_state == LOSE:
            screen.fill(BLACK)                           # чёрный экран
            lose_timer -= 1                              # тикаем таймер
            if lose_timer <= 0:                          # после паузы —
                reset_game(state)                        # сбрасываем бой
                game_state = MENU                        # и идём в меню

        pygame.display.flip()                            # показываем кадр
        clock.tick(FPS)                                  # держим FPS

    pygame.quit()                                        # выходим из pygame


if __name__ == "__main__":                               # если файл запущен —
    main()                                               # стартуем
