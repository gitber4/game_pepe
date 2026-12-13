import pygame
import random
#=======================colors==============
bla =(0,0,0)
whi =(255,255,255)
red =(255,0,0)
gre =(0,255,0)
blu =(0,0,255)
yel =(255,255,0)
pur =(255,0,255)
lbl =(0,255,255)
orn =(255,80,0)
spec_red =(138, 0, 0)
biruzovii =(0, 112, 75)
rainbow =[whi,red,gre,blu,yel,lbl,pur,orn]
m = 0
q = 0
w = 0
#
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
state = "menu"
pepe_zlo = pygame.transform.scale(pepe_original, (150, 150))
if state == 'game':
    pepe_rect = pepe_zlo.get_rect()
    pepe_rect.center = (WIDTH // 2, HEIGHT // 2)
def zlopepestrel():
    shttimer = random.randint(1,5)
    
#####ФФФФУУУУУУУУ нищета воняет сделано крч
def coolpepemov(speed_x,speed_y,pepe_rect):
    pepe_rect.x += speed_x
    pepe_rect.y += speed_y
    global state
    if state == 'menu':
        if pepe_rect.x > WIDTH-100:
            speed_x = -speed_x
        elif pepe_rect.x < 0:
            speed_x = -speed_x
        if pepe_rect.y < 0:
            speed_y = -speed_y
        elif pepe_rect.y > HEIGHT-100:
            speed_y = -speed_y
    elif state == 'game':
        if pepe_rect.x > WIDTH-150:
            speed_x = -speed_x
        elif pepe_rect.x < 0:
            speed_x = -speed_x
        if pepe_rect.y < 0:
            speed_y = -speed_y
        elif pepe_rect.y > HEIGHT-150:
            speed_y = -speed_y
    return speed_x, speed_y
'''
    if pepe_rect.left <= 0:
        pepe_rect.left = 0
        speed_x = -speed_x
    elif pepe_rect.right >= WIDTH:
        pepe_rect.right = WIDTH
        speed_x = -speed_x
    if pepe_rect.top <= 0:
        pepe_rect.top = 0
        speed_y = -speed_y
    elif pepe_rect.bottom >= HEIGHT:
        pepe_rect.bottom = HEIGHT
        speed_y = -speed_y
'''
    
def coolpepeclc(pepe_sd,pepe_rect):
    if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:  # ЛЕВАЯ кнопка мыши
                # Метод collidepoint проверяет, попал ли клик внутрь хитбокса
                if pepe_rect.collidepoint(event.pos):
                    if pepe_sd:
                        pepe_sd.play()
def draw_font(color):
    anim=(frame_count//5)%100
    if 1 == 1:
        pygame.draw.rect(screen,color,(1,1,1200,800))
    for y in range (anim-100,HEIGHT,ts):
        for x in range (anim-150,WIDTH,ts):
            screen.blit(tile_image, (x, y))
def draw_menu(frame_count,x_offset,y_offset,color):
    global state
    mouse_pos = pygame.mouse.get_pos() #получаем координаты мыши
    #Создаем шрифты
    font_big = pygame.font.SysFont("Arial", 64) 
    font_small = pygame.font.SysFont("Arial", 36)
    mouse_pos = pygame.mouse.get_pos() #получаем координаты мыши
    button_rect = pygame.Rect((WIDTH / 2)-125 ,HEIGHT / 2 , 250, 100) #создаем прямоугольник по нашим переданным значениям
    start = font_big.render("НАЧАТЬ", True, bla)
    screen.blit(start, (WIDTH//2 - start.get_width()//2, 400))
    if button_rect.collidepoint(mouse_pos): #проверяем, что прямоугольник касается курсор мыши
        pygame.draw.rect(screen, bla, button_rect)
        start = font_big.render("НАЧАТЬ", True, spec_red)#рисуем прямоугольник с особым цветом
        if pygame.mouse.get_pressed()[0]: #если нажата левая кнопка мыши
            state = 'game' #возвращаем True (кнопка нажата)
    else:
        pygame.draw.rect(screen, spec_red, button_rect) #рисуем прямоугольник с обычным цветом
    screen.blit(start, (WIDTH//2 - start.get_width()//2, 415))
    title = font_big.render("PEPEKILLER 3000", True, biruzovii)
    screen.blit(title, (WIDTH//2 - title.get_width()//2, 100))
def change_color(rainbow,frame_count):
    global m
    global q
    global w
    global lstep
    step = int(frame_count / 70) % 80 * 25
    print (f'w = {w} q = {q} m = {m}')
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

            
#MAIN LOOP
while running:
    for event in pygame.event.get():
            if event.type == pygame.QUIT: #если нажали на крестик
                running = False
    screen.fill(bla)
    frame_count += 1
    
    if state == 'menu':
        text = font.render(f"CHICKENBURGERS: -{frame_count}", True, red)
        fps = font1.render(f"{round(clock.get_fps())}", True, red)
        coolpepeclc(pepe_sd,pepe_rect)
        change_color(rainbow[m],frame_count)
        speed_x, speed_y = coolpepemov(speed_x,speed_y,pepe_rect)
        color = rainbow[m]
        draw_font(color = rainbow[m])
        screen.blit(pepe, pepe_rect)
        #screen.blit(text, (200, 400))
        draw_menu(frame_count,x_offset=w,y_offset=q,color = rainbow[m])
        screen.blit(fps, (0, 0))
    if state == 'game':
        print('igra idet')
        speed_x, speed_y = coolpepemov(speed_x,speed_y,pepe_rect)
        screen.blit(pepe_zlo, pepe_rect)
    pygame.display.flip()
    clock.tick(60) 
pygame.quit()
