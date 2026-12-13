import pygame
bla =(0,0,0)
whi =(255,255,255)
red =(255,0,0)
gre =(0,255,0)
blu =(0,0,255)
yel =(255,255,0)
pur =(255,0,255)
lbl =(0,255,255)
orn =(255,80,0)
rainbow =[whi,red,gre,blu,yel,lbl,pur,orn]
m = 0
q = 0
w = 0
rect = True
running = True
WIDTH, HEIGHT = 1200, 800
frame_count = 0
pygame.init()
pygame.mixer.init()
screen = pygame.display.set_mode ((WIDTH,HEIGHT))
frame_count = 0
clock = pygame.time.Clock()
ti = pygame.image.load("soy.png").convert_alpha()
pepe_original = pygame.image.load('pepe.png').convert_alpha()
pepe = pygame.transform.scale(pepe_original, (100, 100))
pepe_sd = pygame.mixer.Sound('pepe.mp3')
ts = 100
pepe_rect = pepe.get_rect()
pepe_rect.center = (WIDTH // 2, HEIGHT // 2)
speed_x = 4
speed_y = 4
ti.set_colorkey((255, 255, 255))
tile_image = pygame.transform.scale(ti, (ts, ts))
font = pygame.font.SysFont("Arial", 80)
font1 = pygame.font.SysFont("Arial", 40)
lstep=0


#PEPE
def coolpepeclc(pepe_sd,pepe_rect):
    if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:  # ЛЕВАЯ кнопка мыши
                # Метод collidepoint проверяет, попал ли клик внутрь хитбокса
                if pepe_rect.collidepoint(event.pos):
                    if pepe_sd:
                        pepe_sd.play()
def coolpepemov(speed_x,speed_y,pepe_rect):
    pepe_rect.x += speed_x
    pepe_rect.y += speed_y
    if pepe_rect.x > WIDTH-100:
        speed_x = -speed_x
    elif pepe_rect.x < 0:
        speed_x = -speed_x
    if pepe_rect.y < 0:
        speed_y = -speed_y
    elif pepe_rect.y > HEIGHT-100:
        speed_y = -speed_y
    return speed_x, speed_y
# FONT
def change_color():
    step = int(frame_count / 70) % 11 * 25
    print (step)
    w += 1
    q += 1
    if w >= 500:
        w=0
    if q >= 500:
        q=0
    if step != lstep:
        m += 1
        lstep = step
        if m >= len(rainbow):
            m = 0

#MENU
def show_menu(last_score): #передаем счёт последней игры
    #Создаем шрифты
    menu_font = pygame.font.SysFont("Arial", 48)
    button_font = pygame.font.SysFont("Arial", 36)

    #Создаем надписи
    title_text = menu_font.render("МОРСКИЕ ЗАСРАНЦЫ", True, GREEN)
    score_text = menu_font.render(f"Последний счёт: {last_score}", True, YELLOW)
    
    while True:
        #Обрабатываем события
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False

        #Отрисовываем экран
        screen.fill(BLACK)
        screen.blit(title_text, (WIDTH//2 - title_text.get_width()//2, 100))
        screen.blit(score_text, (WIDTH//2 - score_text.get_width()//2, 200))

        #Создаем кнопки
        if create_button("НАЧАТЬ", WIDTH//2 - 100, 300, 200, 50, button_font, BLUE, GREEN): #если нажата
            return True #возвращаем True (начать игру)
        
        if create_button("ВЫЙТИ", WIDTH//2 - 100, 400, 200, 50, button_font, RED, YELLOW): #если нажата
            return False #возвращаем False (закрыть приложение)
        
        pygame.display.flip()
        #Clock не нужен, так в меню ничего не происходит
        
# OTLADKA (START STOP I TD)
     
#MAIN LOOP
def main():
    while True:
        for event in pygame.event.get():
            if event.type == pygame.QUIT: #если нажали на крестик
                running = False

        show_menu()
main()
pygame.quit()











