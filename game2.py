import pygame
import math
import random

# ===================== ЦВЕТА / РАЗМЕРЫ =====================
BLACK  = (0, 0, 0)
WHITE  = (255, 255, 255)
RED    = (255, 0, 0)
YELLOW = (255, 255, 0)
GRAY   = (90, 90, 90)
DGRAY  = (30, 30, 30)
DARK   = (5, 5, 25)
CYAN   = (0, 200, 255)
ORANGE = (255, 130, 0)

WIDTH, HEIGHT = 1200, 800
FPS = 60

# ===================== СОСТОЯНИЯ / ФАЗЫ =====================
MENU, GAME, WIN, LOSE = 0, 1, 2, 3
PHASE_PEPE, PHASE_TRANSITION, PHASE_ROBOT = "pepe", "transition", "robot"

# ===================== НАСТРОЙКИ =====================
PLAYER_SPEED        = 6
PLAYER_BULLET_SPEED = 14
PLAYER_SHOOT_CD     = 8
PLAYER_DMG          = 10
PLAYER_LIVES        = 6
INVULN_TIME         = 60

PEPE_SIZE           = 150
PEPE_HP             = 8000              # 100% → 75% = фаза 1 (50 урона)
PEPE_SPEED_X        = 3
PEPE_SPEED_Y        = 2
PEPE_SHOOT_CD       = 240              # раз в 4 секунды пускает ядро

CORE_SIZE           = 40               # размер самого ядра
CORE_SPEED          = 3                # скорость ядра
ORBIT_RADIUS        = 90               # радиус орбиты спутников
SATELLITE_SIZE      = 20               # размер спутника
SATELLITE_SPAWN_EV  = 20               # каждые N кадров +2 спутника
CORE_FIRE_THRESHOLD = 20               # со скольки спутников начинают стрелять
CORE_MAX_SAT        = 30               # максимум спутников
CORE_FIRE_EVERY     = 6                # как часто стреляет спутник
CORE_BULLET_SPEED   = 8
CORE_EXPL_RADIUS    = 280              # радиус взрыва ядра
CORE_EXPL_TIME      = 30               # длительность отрисовки взрыва (кадры)

ROBOT_W, ROBOT_H    = 600, 200
ROBOT_HP            = 300
ROBOT_FIRE_CD       = 90               # раз в 1.5 сек пускает ракету
ROBOT_DESCENT       = 3                # скорость спуска робота

ROCKET_SIZE         = 50
ROCKET_HP           = 40
ROCKET_SPEED        = 7
ROCKET_TURN         = 1.25              # градусов за кадр (плавный самонавод)

HELPY_SIZE          = 70
MED_SIZE            = 30
HELPY_SPAWN_MIN     = 400
HELPY_SPAWN_MAX     = 900


# ===================== ЗАГРУЗКА =====================
def load_img(path, size=None):
    img = pygame.image.load(path).convert_alpha()
    if size:
        img = pygame.transform.scale(img, size)
    return img


def load_assets():
    a = {}
    try:
        a["bg"] = pygame.transform.scale(
            pygame.image.load("space.png").convert(), (WIDTH, HEIGHT))
    except Exception:
        a["bg"] = None
    try:
        a["win_bg"] = load_img("win.png", (WIDTH, HEIGHT))
    except Exception:
        a["win_bg"] = None

    a["pepe"]       = load_img("pepe.png",        (PEPE_SIZE, PEPE_SIZE))
    a["player"]     = load_img("player.png",      (80, 80))
    a["bullet"]     = load_img("bullet.png",      (24, 24))
    a["core"]       = load_img("ev_bullet.webp", (CORE_SIZE, CORE_SIZE))
    a["satellite"]  = load_img("ev_bullet.webp", (SATELLITE_SIZE, SATELLITE_SIZE))
    a["core_bullet"] = load_img("ev_bullet.webp", (28, 28))
    a["robot"]      = load_img("robot.png",       (ROBOT_W, ROBOT_H))
    a["rocket"]     = load_img("rocket.png",      (ROCKET_SIZE, ROCKET_SIZE))
    a["helpy"]      = load_img("helpy.webp",       (HELPY_SIZE, HELPY_SIZE))
    a["med"]        = load_img("med.png",         (MED_SIZE, MED_SIZE))

    # Звуки (не критично если нет)
    def _snd(name):
        try:
            return pygame.mixer.Sound(name)
        except Exception:
            return None
    a["shoot_sound"] = _snd("shoot.mp3")
    a["lose_sound"]  = _snd("lose.mp3")
    a["robot_sound"] = _snd("robot.mp3")
    return a


# ===================== СБРОС =====================
def reset_game(state):
    # Игрок
    state["player_pos"]     = pygame.Vector2(WIDTH // 2, HEIGHT - 150)
    state["player_angle"]   = -90
    state["player_lives"]   = PLAYER_LIVES
    state["player_cd"]      = 0
    state["invuln"]         = 0
    state["player_bullets"] = []

    # Пепе
    state["phase"]          = PHASE_PEPE
    state["pepe_pos"]       = pygame.Vector2(WIDTH // 2, 200)
    state["pepe_speed"]     = pygame.Vector2(PEPE_SPEED_X, PEPE_SPEED_Y)
    state["pepe_hp"]        = PEPE_HP
    state["pepe_hp_max"]    = PEPE_HP
    state["pepe_shoot_t"]   = PEPE_SHOOT_CD
    state["pepe_visible"]   = True

    # Ядро и его пули
    state["core"]           = None      # словарь или None
    state["core_bullets"]   = []        # вылетевшие спутники
    state["explosions"]     = []        # текущие вспышки взрыва

    # Робот
    state["robot_pos"]      = None
    state["robot_phase"]    = None      # "descending" / "idle"
    state["robot_fire_t"]   = 0
    state["robot_hp"]       = ROBOT_HP
    state["robot_hp_max"]   = ROBOT_HP
    state["robot_snd_done"] = False

    # Ракеты
    state["rockets"]        = []

    # Хелпи и аптечки
    state["helpy"]          = None
    state["helpy_t"]        = random.randint(HELPY_SPAWN_MIN, HELPY_SPAWN_MAX)
    state["meds"]           = []


# ===================== ИГРОК =====================
def update_player(state, keys, mouse_pos, assets):
    dx = dy = 0
    if keys[pygame.K_a] or keys[pygame.K_LEFT]:  dx -= 1
    if keys[pygame.K_d] or keys[pygame.K_RIGHT]: dx += 1
    if keys[pygame.K_w] or keys[pygame.K_UP]:    dy -= 1
    if keys[pygame.K_s] or keys[pygame.K_DOWN]:  dy += 1
    if dx and dy:
        dx *= 0.7071
        dy *= 0.7071
    state["player_pos"].x += dx * PLAYER_SPEED
    state["player_pos"].y += dy * PLAYER_SPEED
    state["player_pos"].x = max(40, min(WIDTH - 40,  state["player_pos"].x))
    state["player_pos"].y = max(40, min(HEIGHT - 40, state["player_pos"].y))

    # Поворот к курсору
    rx = mouse_pos[0] - state["player_pos"].x
    ry = mouse_pos[1] - state["player_pos"].y
    state["player_angle"] = math.degrees(math.atan2(ry, rx))

    # Стрельба
    state["player_cd"] -= 1
    if keys[pygame.K_SPACE] and state["player_cd"] <= 0:
        ang = math.radians(state["player_angle"])
        d = pygame.Vector2(math.cos(ang), math.sin(ang))
        state["player_bullets"].append({
            "pos": state["player_pos"] + d * 40,
            "vel": d * PLAYER_BULLET_SPEED,
        })
        state["player_cd"] = PLAYER_SHOOT_CD
        if assets["shoot_sound"]:
            assets["shoot_sound"].play()

    if state["invuln"] > 0:
        state["invuln"] -= 1


def update_player_bullets(state):
    out = []
    for b in state["player_bullets"]:
        b["pos"] += b["vel"]
        if -60 < b["pos"].x < WIDTH + 60 and -60 < b["pos"].y < HEIGHT + 60:
            out.append(b)
    state["player_bullets"] = out


# ===================== ПЕПЕ =====================
def update_pepe(state, assets):
    # Полёт и отскок от краёв
    state["pepe_pos"] += state["pepe_speed"]
    half = PEPE_SIZE / 2
    if state["pepe_pos"].x < half:
        state["pepe_pos"].x = half
        state["pepe_speed"].x *= -1
    elif state["pepe_pos"].x > WIDTH - half:
        state["pepe_pos"].x = WIDTH - half
        state["pepe_speed"].x *= -1
    if state["pepe_pos"].y < half:
        state["pepe_pos"].y = half
        state["pepe_speed"].y *= -1
    elif state["pepe_pos"].y > HEIGHT - half:
        state["pepe_pos"].y = HEIGHT - half
        state["pepe_speed"].y *= -1

    # Стрельба ядром (только если ядра нет)
    state["pepe_shoot_t"] -= 1
    if state["pepe_shoot_t"] <= 0 and state["core"] is None:
        state["pepe_shoot_t"] = PEPE_SHOOT_CD
        spawn_core(state)


def spawn_core(state):
    # Случайное направление
    ang = random.uniform(0, 2 * math.pi)
    vel = pygame.Vector2(math.cos(ang), math.sin(ang)) * CORE_SPEED
    state["core"] = {
        "pos": pygame.Vector2(state["pepe_pos"]),
        "vel": vel,
        "orbit_angle": 0.0,          # текущий угол вращения спутников
        "satellites": [],            # список углов спутников
        "spawn_t": SATELLITE_SPAWN_EV,
        "fire_t": CORE_FIRE_EVERY,
        "firing": False,             # начали ли стрелять
    }


def update_core(state):
    c = state["core"]
    if c is None:
        return

    # Радиус отскока зависит от наличия спутников
    if c["satellites"]:
        R = ORBIT_RADIUS + SATELLITE_SIZE
    else:
        R = CORE_SIZE / 2

    # Двигаем ядро и отражаем от краёв
    c["pos"] += c["vel"]
    if c["pos"].x < R:
        c["pos"].x = R
        c["vel"].x *= -1
    elif c["pos"].x > WIDTH - R:
        c["pos"].x = WIDTH - R
        c["vel"].x *= -1
    if c["pos"].y < R:
        c["pos"].y = R
        c["vel"].y *= -1
    elif c["pos"].y > HEIGHT - R:
        c["pos"].y = HEIGHT - R
        c["vel"].y *= -1

    # Вращаем орбиту
    c["orbit_angle"] += 0.025

    # Пока не стреляем — добавляем спутники
    if not c["firing"]:
        c["spawn_t"] -= 1
        if c["spawn_t"] <= 0:
            c["spawn_t"] = SATELLITE_SPAWN_EV
            for _ in range(2):
                if len(c["satellites"]) < CORE_MAX_SAT:
                    # Новый спутник встаёт в ряд по орбите
                    ang = c["orbit_angle"] + len(c["satellites"]) * (2 * math.pi / CORE_MAX_SAT)
                    c["satellites"].append(ang)
            if len(c["satellites"]) >= CORE_FIRE_THRESHOLD:
                c["firing"] = True
    else:
        # Стреляем: раз в N кадров случайный спутник отваливается и летит по прямой
        c["fire_t"] -= 1
        if c["fire_t"] <= 0 and c["satellites"]:
            c["fire_t"] = CORE_FIRE_EVERY
            ang = c["satellites"].pop(random.randrange(len(c["satellites"])))
            # Направление наружу от центра ядра
            dirv = pygame.Vector2(math.cos(ang), math.sin(ang))
            spawn_pos = c["pos"] + dirv * ORBIT_RADIUS
            state["core_bullets"].append({
                "pos": spawn_pos,
                "vel": dirv * CORE_BULLET_SPEED,
            })

    # Все спутники кончились и мы уже стреляли → взрыв
    if c["firing"] and not c["satellites"]:
        state["explosions"].append({
            "pos": pygame.Vector2(c["pos"]),
            "timer": CORE_EXPL_TIME,
            "hit": False,
        })
        # Урон по области сразу при создании
        if (state["player_pos"] - c["pos"]).length() <= CORE_EXPL_RADIUS:
            if state["invuln"] <= 0:
                state["player_lives"] -= 1
                state["invuln"] = INVULN_TIME
        state["core"] = None


def update_core_bullets(state):
    out = []
    for b in state["core_bullets"]:
        b["pos"] += b["vel"]
        if -60 < b["pos"].x < WIDTH + 60 and -60 < b["pos"].y < HEIGHT + 60:
            out.append(b)
    state["core_bullets"] = out


def update_explosions(state):
    for e in state["explosions"][:]:
        e["timer"] -= 1
        if e["timer"] <= 0:
            state["explosions"].remove(e)


# ===================== ПЕРЕХОД =====================
def update_transition(state, assets):
    # Пепе улетает вверх
    state["pepe_pos"].y -= 6

    # Когда улетел — включаем робота
    if state["pepe_pos"].y < -PEPE_SIZE:
        state["pepe_visible"] = False
        if not state["robot_snd_done"]:
            if assets["robot_sound"]:
                assets["robot_sound"].play()
            state["robot_snd_done"] = True
        # Спавним робота над экраном
        if state["robot_pos"] is None:
            state["robot_pos"] = pygame.Vector2((WIDTH - ROBOT_W) // 2, -ROBOT_H)
            state["robot_phase"] = "descending"
        state["phase"] = PHASE_ROBOT


# ===================== РОБОТ =====================
def update_robot(state):
    if state["robot_pos"] is None:
        return

    if state["robot_phase"] == "descending":
        # Спускаемся к верхнему краю
        state["robot_pos"].y += ROBOT_DESCENT
        if state["robot_pos"].y >= 0:
            state["robot_pos"].y = 0
            state["robot_phase"] = "idle"
            state["robot_fire_t"] = 60   # стартовая задержка

    elif state["robot_phase"] == "idle":
        state["robot_fire_t"] -= 1
        if state["robot_fire_t"] <= 0:
            state["robot_fire_t"] = ROBOT_FIRE_CD
            # Точки вылета на спрайте робота (относительно левого-верхнего угла):
            # левая ракетница: квадрат 80x40 от нижнего левого угла → центр (40, 180)
            # правая: x 500-590, высота 28 снизу → центр (545, 186)
            left_muzzle  = (state["robot_pos"].x + 40,  state["robot_pos"].y + 180)
            right_muzzle = (state["robot_pos"].x + 545, state["robot_pos"].y + 186)
            muzzle = random.choice([left_muzzle, right_muzzle])
            spawn_rocket(state, muzzle)


def spawn_rocket(state, muzzle_pos):
    # Ракета летит сначала вниз, потом самонаводится
    state["rockets"].append({
        "pos": pygame.Vector2(muzzle_pos),
        "vel": pygame.Vector2(0, ROCKET_SPEED),
        "angle": 90.0,               # в градусах, 90 = вниз
        "hp": ROCKET_HP,
    })


def update_rockets(state):
    ppos = state["player_pos"]
    out = []
    for r in state["rockets"]:
        # Плавный доворот к игроку
        to_p = ppos - r["pos"]
        if to_p.length_squared() > 0:
            desired = math.degrees(math.atan2(to_p.y, to_p.x))
            diff = (desired - r["angle"] + 180) % 360 - 180
            if diff > ROCKET_TURN:  diff = ROCKET_TURN
            elif diff < -ROCKET_TURN: diff = -ROCKET_TURN
            r["angle"] += diff
        rad = math.radians(r["angle"])
        r["vel"] = pygame.Vector2(math.cos(rad), math.sin(rad)) * ROCKET_SPEED
        r["pos"] += r["vel"]

        # Улетела далеко за экран — убираем
        if -120 < r["pos"].x < WIDTH + 120 and -120 < r["pos"].y < HEIGHT + 120:
            out.append(r)
    state["rockets"] = out


# ===================== ХЕЛПИ =====================
def spawn_helpy(state):
    side = random.choice(["left", "right", "top", "bottom"])
    if side == "left":
        pos = pygame.Vector2(-HELPY_SIZE, random.randint(150, HEIGHT - 150))
        vel = pygame.Vector2(2, 0)
    elif side == "right":
        pos = pygame.Vector2(WIDTH + HELPY_SIZE, random.randint(150, HEIGHT - 150))
        vel = pygame.Vector2(-2, 0)
    elif side == "top":
        pos = pygame.Vector2(random.randint(150, WIDTH - 150), -HELPY_SIZE)
        vel = pygame.Vector2(0, 2)
    else:
        pos = pygame.Vector2(random.randint(150, WIDTH - 150), HEIGHT + HELPY_SIZE)
        vel = pygame.Vector2(0, -2)
    state["helpy"] = {
        "pos": pos, "vel": vel,
        "phase": "entering",  # entering → throwing → leaving
        "t": 0, "thrown": False,
    }


def update_helpy(state):
    # Таймер до появления
    if state["helpy"] is None:
        state["helpy_t"] -= 1
        if state["helpy_t"] <= 0:
            spawn_helpy(state)
            state["helpy_t"] = random.randint(HELPY_SPAWN_MIN, HELPY_SPAWN_MAX)
        return

    h = state["helpy"]
    h["pos"] += h["vel"]
    h["t"] += 1

    if h["phase"] == "entering":
        # Заходим внутрь экрана
        if (0 < h["pos"].x < WIDTH) and (0 < h["pos"].y < HEIGHT):
            h["phase"] = "throwing"
            h["t"] = 0
    elif h["phase"] == "throwing":
        # На 15-м кадре кидаем аптечку
        if not h["thrown"] and h["t"] > 15:
            to_p = state["player_pos"] - h["pos"]
            state["meds"].append({
                "pos": pygame.Vector2(h["pos"]),
                "vx": to_p.x * 0.03,   # горизонтальная составляющая к игроку
                "vy": -7,              # бросок вверх
            })
            h["thrown"] = True
        if h["thrown"] and h["t"] > 60:
            h["phase"] = "leaving"
            h["t"] = 0
    elif h["phase"] == "leaving":
        # Уходим дальше в ту же сторону
        if h["t"] > 40:
            state["helpy"] = None

    # Аптечки: летят по дуге, исчезают за краем или подбираются
    for m in state["meds"][:]:
        m["vy"] += 0.35                  # гравитация
        m["pos"].x += m["vx"]
        m["pos"].y += m["vy"]
        if not (-100 < m["pos"].x < WIDTH + 100 and -100 < m["pos"].y < HEIGHT + 100):
            state["meds"].remove(m)


# ===================== СТОЛКНОВЕНИЯ =====================
def check_collisions(state):
    if state["invuln"] > 0:
        return

    p_rect = pygame.Rect(0, 0, 50, 50)
    p_rect.center = (state["player_pos"].x, state["player_pos"].y)

    # Пули игрока vs Пепе (только фаза Пепе и пока он видим)
    if state["phase"] == PHASE_PEPE and state["pepe_visible"]:
        pepe_rect = pygame.Rect(0, 0, PEPE_SIZE - 40, PEPE_SIZE - 40)
        pepe_rect.center = (state["pepe_pos"].x, state["pepe_pos"].y)
        for b in state["player_bullets"][:]:
            if pepe_rect.collidepoint(b["pos"].x, b["pos"].y):
                state["pepe_hp"] -= PLAYER_DMG
                state["player_bullets"].remove(b)

        # Тело Пепе vs игрок
        if pepe_rect.colliderect(p_rect):
            state["player_lives"] -= 1
            state["invuln"] = INVULN_TIME
            return

    # Пули игрока vs робот
    if state["phase"] == PHASE_ROBOT and state["robot_pos"] is not None:
        robot_rect = pygame.Rect(state["robot_pos"].x, state["robot_pos"].y,
                                 ROBOT_W, ROBOT_H)
        for b in state["player_bullets"][:]:
            if robot_rect.collidepoint(b["pos"].x, b["pos"].y):
                state["robot_hp"] -= PLAYER_DMG
                state["player_bullets"].remove(b)

    # Пули игрока vs ракеты
    for r in state["rockets"][:]:
        r_rect = pygame.Rect(0, 0, ROCKET_SIZE, ROCKET_SIZE)
        r_rect.center = (r["pos"].x, r["pos"].y)
        for b in state["player_bullets"][:]:
            if r_rect.collidepoint(b["pos"].x, b["pos"].y):
                r["hp"] -= PLAYER_DMG
                state["player_bullets"].remove(b)
                if r["hp"] <= 0 and r in state["rockets"]:
                    state["rockets"].remove(r)

    # Ракеты vs игрок
    for r in state["rockets"][:]:
        if p_rect.collidepoint(r["pos"].x, r["pos"].y):
            state["rockets"].remove(r)
            state["player_lives"] -= 1
            state["invuln"] = INVULN_TIME
            return

    # Пули ядра vs игрок
    for b in state["core_bullets"][:]:
        if p_rect.collidepoint(b["pos"].x, b["pos"].y):
            state["core_bullets"].remove(b)
            state["player_lives"] -= 1
            state["invuln"] = INVULN_TIME
            return

    # Аптечка vs игрок
    for m in state["meds"][:]:
        if p_rect.collidepoint(m["pos"].x, m["pos"].y):
            state["meds"].remove(m)
            state["player_lives"] = min(PLAYER_LIVES, state["player_lives"] + 1)


# ===================== ОБНОВЛЕНИЕ БОЯ =====================
def update_game(state, keys, mouse_pos, assets):
    update_player(state, keys, mouse_pos, assets)
    update_player_bullets(state)
    update_core_bullets(state)
    update_explosions(state)
    update_helpy(state)

    if state["phase"] == PHASE_PEPE:
        update_pepe(state, assets)
        update_core(state)
        # Переход на 75% HP
        if state["pepe_hp"] <= state["pepe_hp_max"] * 0.75:
            state["phase"] = PHASE_TRANSITION
            state["core"] = None           # старое ядро убираем

    elif state["phase"] == PHASE_TRANSITION:
        update_transition(state, assets)

    elif state["phase"] == PHASE_ROBOT:
        update_robot(state)
        update_rockets(state)

    check_collisions(state)

    # Победа/поражение
    if state["player_lives"] <= 0:
        return LOSE
    if state["phase"] == PHASE_ROBOT and state["robot_hp"] <= 0:
        return WIN
    return GAME


# ===================== ОТРИСОВКА =====================
def draw_button(screen, font, text, rect, mouse_pos):
    hover = rect.collidepoint(mouse_pos)
    pygame.draw.rect(screen, GRAY if hover else DGRAY, rect, border_radius=10)
    pygame.draw.rect(screen, WHITE, rect, 2, border_radius=10)
    t = font.render(text, True, WHITE)
    screen.blit(t, (rect.centerx - t.get_width() // 2,
                    rect.centery - t.get_height() // 2))


def draw_background(screen, assets):
    if assets["bg"]:
        screen.blit(assets["bg"], (0, 0))
    else:
        screen.fill(DARK)


def draw_game(screen, state, assets, font):
    draw_background(screen, assets)

    # Игрок (мигает при неуязвимости)
    if state["invuln"] <= 0 or (state["invuln"] // 4) % 2 == 0:
        rot = pygame.transform.rotate(assets["player"],
                                      -(state["player_angle"] + 90))
        screen.blit(rot, rot.get_rect(center=(state["player_pos"].x, state["player_pos"].y)))

    # Пепе
    if state["pepe_visible"]:
        to_p = state["player_pos"] - state["pepe_pos"]
        ang = math.degrees(math.atan2(to_p.y, to_p.x))
        rot = pygame.transform.rotate(assets["pepe"], 90 - ang)
        screen.blit(rot, rot.get_rect(center=(state["pepe_pos"].x, state["pepe_pos"].y)))

    # Ядро со спутниками
    c = state["core"]
    if c is not None:
        # Спутники
        for a in c["satellites"]:
            sp = c["pos"] + pygame.Vector2(math.cos(a), math.sin(a)) * ORBIT_RADIUS
            screen.blit(assets["satellite"],
                        assets["satellite"].get_rect(center=(sp.x, sp.y)))
        # Ядро
        screen.blit(assets["core"],
                    assets["core"].get_rect(center=(c["pos"].x, c["pos"].y)))

    # Пули ядра (отвалившиеся спутники)
    for b in state["core_bullets"]:
        screen.blit(assets["core_bullet"],
                    assets["core_bullet"].get_rect(center=(b["pos"].x, b["pos"].y)))

    # Вспышки взрыва
    for e in state["explosions"]:
        k = 1 - e["timer"] / CORE_EXPL_TIME   # 0 → 1
        r = int(CORE_EXPL_RADIUS * k)
        if r > 0:
            s = pygame.Surface((r * 2, r * 2), pygame.SRCALPHA)
            alpha = max(0, 220 - int(220 * k))
            pygame.draw.circle(s, (255, 140, 0, alpha), (r, r), r)
            screen.blit(s, (e["pos"].x - r, e["pos"].y - r))

    # Пули игрока
    for b in state["player_bullets"]:
        screen.blit(assets["bullet"],
                    assets["bullet"].get_rect(center=(b["pos"].x, b["pos"].y)))

    # Робот
    if state["robot_pos"] is not None:
        screen.blit(assets["robot"], (state["robot_pos"].x, state["robot_pos"].y))

    # Ракеты (поворачиваем к углу полёта)
    for r in state["rockets"]:
        rot = pygame.transform.rotate(assets["rocket"], -r["angle"] - 90)
        screen.blit(rot, rot.get_rect(center=(r["pos"].x, r["pos"].y)))

    # Хелпи
    if state["helpy"] is not None:
        screen.blit(assets["helpy"],
                    assets["helpy"].get_rect(center=(state["helpy"]["pos"].x,
                                                     state["helpy"]["pos"].y)))

    # Аптечки
    for m in state["meds"]:
        screen.blit(assets["med"],
                    assets["med"].get_rect(center=(m["pos"].x, m["pos"].y)))

    # Верхняя шкала
    if state["phase"] in (PHASE_PEPE, PHASE_TRANSITION):
        hp_now, hp_max, col = state["pepe_hp"], state["pepe_hp_max"], RED
    else:
        hp_now, hp_max, col = state["robot_hp"], state["robot_hp_max"], CYAN
    bw, bh = 600, 28
    bx, by = (WIDTH - bw) // 2, 20
    pygame.draw.rect(screen, DGRAY, (bx, by, bw, bh), border_radius=8)
    fill = max(0, int(bw * hp_now / hp_max))
    if fill > 0:
        pygame.draw.rect(screen, col, (bx, by, fill, bh), border_radius=8)
    pygame.draw.rect(screen, WHITE, (bx, by, bw, bh), 2, border_radius=8)

    # Жизни
    lives = font.render(f"Жизни: {state['player_lives']}", True, WHITE)
    screen.blit(lives, (20, HEIGHT - 55))


def draw_menu(screen, font_big, font, mouse_pos, b_start, b_quit):
    screen.fill(DARK)
    title = font_big.render("PEPEKILLER 3000", True, WHITE)
    screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 120))
    draw_button(screen, font, "НАЧАТЬ", b_start, mouse_pos)
    draw_button(screen, font, "ВЫЙТИ",  b_quit,  mouse_pos)


def draw_win(screen, font_big, font, mouse_pos, assets, b_restart, b_quit):
    if assets["win_bg"]:
        screen.blit(assets["win_bg"], (0, 0))
    else:
        screen.fill(DARK)
    title = font_big.render("йоу ты крут", True, YELLOW)
    screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 80))
    draw_button(screen, font, "ЗАНОВО", b_restart, mouse_pos)
    draw_button(screen, font, "ВЫЙТИ",  b_quit,    mouse_pos)


# ===================== ГЛАВНЫЙ ЦИКЛ =====================
def main():
    pygame.init()
    pygame.mixer.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    pygame.display.set_caption("PEPEKILLER 3000")
    clock = pygame.time.Clock()

    font_big = pygame.font.SysFont("Arial", 72, bold=True)
    font     = pygame.font.SysFont("Arial", 40)

    assets = load_assets()
    state = {}
    reset_game(state)

    game_state = MENU
    lose_timer = 0

    bw, bh = 300, 80
    b_start   = pygame.Rect(WIDTH // 2 - bw // 2, 350, bw, bh)
    b_quit    = pygame.Rect(WIDTH // 2 - bw // 2, 470, bw, bh)
    b_restart = pygame.Rect(WIDTH // 2 - bw // 2 - 180, 620, bw, bh)
    b_quit2   = pygame.Rect(WIDTH // 2 - bw // 2 + 180, 620, bw, bh)

    running = True
    while running:
        mouse_pos = pygame.mouse.get_pos()

        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                running = False
            elif e.type == pygame.MOUSEBUTTONDOWN and e.button == 1:
                if game_state == MENU:
                    if b_start.collidepoint(e.pos):
                        reset_game(state)
                        game_state = GAME
                    elif b_quit.collidepoint(e.pos):
                        running = False
                elif game_state == WIN:
                    if b_restart.collidepoint(e.pos):
                        reset_game(state)
                        game_state = GAME
                    elif b_quit2.collidepoint(e.pos):
                        running = False

        keys = pygame.key.get_pressed()

        if game_state == MENU:
            draw_menu(screen, font_big, font, mouse_pos, b_start, b_quit)
        elif game_state == GAME:
            result = update_game(state, keys, mouse_pos, assets)
            if result == WIN:
                game_state = WIN
            elif result == LOSE:
                game_state = LOSE
                lose_timer = 90
                if assets["lose_sound"]:
                    assets["lose_sound"].play()
            draw_game(screen, state, assets, font)
        elif game_state == WIN:
            draw_win(screen, font_big, font, mouse_pos, assets, b_restart, b_quit2)
        elif game_state == LOSE:
            screen.fill(BLACK)
            lose_timer -= 1
            if lose_timer <= 0:
                reset_game(state)
                game_state = MENU

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()


if __name__ == "__main__":
    main()
