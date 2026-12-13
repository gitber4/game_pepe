import pygame  # подключаем библиотеку pygame

BLACK = (0, 0, 0)  # чёрный цвет
WHITE = (255, 255, 255)  # белый цвет
RED = (255, 0, 0)  # красный цвет
GREEN = (0, 255, 0)  # зелёный цвет
BLUE = (0, 0, 255)  # синий цвет
YELLOW = (255, 255, 0)  # жёлтый цвет
CYAN = (0, 255, 255)  # голубой цвет
MAGENTA = (255, 0, 255)  # розовый/пурпурный цвет
ORANGE = (255, 80, 0)  # оранжевый цвет

RAINBOW = [WHITE, RED, GREEN, BLUE, YELLOW, CYAN, MAGENTA, ORANGE]  # список цветов для смены фона

WIDTH, HEIGHT = 1200, 800  # ширина и высота окна
TILE_SIZE = 100  # размер одного тайла фона
PEPE_SIZE = 100  # размер Pepe
FPS = 60  # ограничение кадров в секунду


class Game:  # класс игры, чтобы не держать всё в глобальных переменных
    def __init__(self):  # конструктор игры
        pygame.init()  # инициализируем pygame
        pygame.mixer.init()  # инициализируем звук
        self.screen = pygame.display.set_mode((WIDTH, HEIGHT))  # создаём окно
        pygame.display.set_caption("PEPEKILLER 3000")  # ставим заголовок окна
        self.clock = pygame.time.Clock()  # создаём часы для контроля FPS

        self.running = True  # флаг: пока True — игра работает
        self.frame_count = 0  # счётчик кадров
        self.color_index = 0  # индекс текущего цвета в RAINBOW
        self.last_step = 0  # предыдущее значение step для смены цвета

        self.tile_image = self.load_tile()  # загружаем тайл фона
        self.pepe = self.load_pepe()  # загружаем Pepe
        self.pepe_rect = self.pepe.get_rect()  # получаем прямоугольник Pepe
        self.pepe_rect.center = (WIDTH // 2, HEIGHT // 2)  # ставим Pepe в центр экрана

        self.speed_x = 4  # скорость Pepe по X
        self.speed_y = 4  # скорость Pepe по Y
        self.pepe_sound = pygame.mixer.Sound("pepe.mp3")  # загружаем звук клика

        self.font_fps = pygame.font.SysFont("Arial", 40)  # шрифт для FPS
        self.font_menu = pygame.font.SysFont("Arial", 64)  # шрифт заголовка меню
        self.button_rect = pygame.Rect(WIDTH // 2, HEIGHT // 2, 250, 100)  # кнопка как в оригинале

    def load_tile(self):  # метод загрузки тайла
        image = pygame.image.load("soy.png").convert_alpha()  # загружаем soy.png
        image.set_colorkey((255, 255, 255))  # белый цвет делаем прозрачным
        return pygame.transform.scale(image, (TILE_SIZE, TILE_SIZE))  # возвращаем тайл нужного размера

    def load_pepe(self):  # метод загрузки Pepe
        image = pygame.image.load("pepe.png").convert_alpha()  # загружаем pepe.png
        return pygame.transform.scale(image, (PEPE_SIZE, PEPE_SIZE))  # возвращаем Pepe нужного размера

    def run(self):  # главный цикл игры
        while self.running:  # пока игра запущена
            self.handle_events()  # обрабатываем события
            self.update()  # обновляем логику
            self.draw()  # рисуем кадр
            self.clock.tick(FPS)  # ограничиваем скорость до FPS
        pygame.quit()  # выключаем pygame после выхода

    def handle_events(self):  # обработка событий
        for event in pygame.event.get():  # получаем все события
            if event.type == pygame.QUIT:  # если нажали крестик
                self.running = False  # останавливаем игру
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:  # если нажата левая кнопка мыши
                if self.pepe_rect.collidepoint(event.pos):  # если клик попал по Pepe
                    self.pepe_sound.play()  # проигрываем звук

    def update(self):  # обновление игровой логики
        self.frame_count += 1  # увеличиваем счётчик кадров

        step = int(self.frame_count / 70) % 11 * 25  # вычисляем step как в оригинале
        if step != self.last_step:  # если step изменился
            self.color_index = (self.color_index + 1) % len(RAINBOW)  # меняем цвет
            self.last_step = step  # запоминаем новый step

        self.speed_x, self.speed_y = self.move_pepe(self.speed_x, self.speed_y)  # двигаем Pepe

    def move_pepe(self, speed_x, speed_y):  # движение Pepe и отскок от краёв
        self.pepe_rect.x += speed_x  # двигаем Pepe по X
        self.pepe_rect.y += speed_y  # двигаем Pepe по Y

        if self.pepe_rect.x > WIDTH - PEPE_SIZE:  # если Pepe ушёл за правый край
            speed_x = -speed_x  # меняем направление по X
        elif self.pepe_rect.x < 0:  # если Pepe ушёл за левый край
            speed_x = -speed_x  # меняем направление по X

        if self.pepe_rect.y < 0:  # если Pepe ушёл за верхний край
            speed_y = -speed_y  # меняем направление по Y
        elif self.pepe_rect.y > HEIGHT - PEPE_SIZE:  # если Pepe ушёл за нижний край
            speed_y = -speed_y  # меняем направление по Y

        return speed_x, speed_y  # возвращаем новые скорости

    def draw(self):  # отрисовка кадра
        color = RAINBOW[self.color_index]  # берём текущий цвет
        self.draw_background(color)  # рисуем фон
        self.screen.blit(self.pepe, self.pepe_rect)  # рисуем Pepe
        self.draw_menu()  # рисуем меню

        fps_text = self.font_fps.render(f"{round(self.clock.get_fps())}", True, RED)  # делаем текст FPS
        self.screen.blit(fps_text, (0, 0))  # рисуем FPS в левом верхнем углу

        pygame.display.flip()  # показываем нарисованный кадр

    def draw_background(self, color):  # рисование фона
        self.screen.fill(BLACK)  # заливаем экран чёрным
        pygame.draw.rect(self.screen, color, (1, 1, WIDTH, HEIGHT))  # рисуем цветной прямоугольник как в оригинале

        anim = (self.frame_count // 5) % 100  # вычисляем смещение анимации тайлов
        for y in range(anim - 100, HEIGHT, TILE_SIZE):  # проходим по Y
            for x in range(anim - 150, WIDTH, TILE_SIZE):  # проходим по X
                self.screen.blit(self.tile_image, (x, y))  # рисуем тайл

    def draw_menu(self):  # рисование меню
        mouse_pos = pygame.mouse.get_pos()  # получаем позицию мыши

        if self.button_rect.collidepoint(mouse_pos):  # если мышь над кнопкой
            pygame.draw.rect(self.screen, BLACK, self.button_rect)  # рисуем кнопку чёрной
            if pygame.mouse.get_pressed()[0]:  # если нажата левая кнопка мыши
                pass  # здесь можно было бы обработать нажатие, но в оригинале результат не использовался
        else:  # если мышь не над кнопкой
            pygame.draw.rect(self.screen, RED, self.button_rect)  # рисуем кнопку красной

        title = self.font_menu.render("PEPEKILLER 3000", True, BLACK)  # делаем заголовок
        self.screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 100))  # рисуем заголовок сверху по центру


if __name__ == "__main__":  # если файл запущен напрямую
    Game().run()  # создаём игру и запускаем
