"""
Main file to run game, handles creating each object
and the logic in the main loop
"""

import pygame_widgets
import pygame
from pygame_widgets.slider import Slider
from pygame_widgets.textbox import TextBox
from hill import Hill
from controller import Controller

from slide import Slide

pygame.init()
VEC = pygame.math.Vector2  # 2 for two dimensional
# setting constants
# setting screensize
HEIGHT = 600
WIDTH = 1000
# setting acceleration of the car as it moves
ACC = 0.8
# setting friction of the car as it moves
FRIC = -0.4
# setting frames per second
FPS = 60
# telling pygame to set the caption to PID Simulation
pygame.display.set_caption("PID Simulation")
# telling pygame to set the mouse to visible
pygame.mouse.set_visible(True)
# telling pygame to set the clock
FramePerSec = pygame.time.Clock()
# telling pygame we want to open a window
# with our set size
displaysurface = pygame.display.set_mode(
    (WIDTH, HEIGHT)
)

FIRST_HILL = Hill("sprites\\platforms\\placeholder_platform.png", (-400,300), (WIDTH,HEIGHT/2))

CAR = Controller((5,50))

#instance slide
p_slide = Slide([50,450])
i_slide = Slide([50,500])
d_slide = Slide([50,550])

#output size x and y
p_slider = Slider(displaysurface, p_slide.bar_x, p_slide.bar_y, p_slide.bar_size_x, p_slide.bar_size_y, min=p_slide.min, max=p_slide.max, step=p_slide.step)
i_slider = Slider(displaysurface, i_slide.bar_x, i_slide.bar_y, i_slide.bar_size_x, i_slide.bar_size_y, min=i_slide.min, max=i_slide.max, step=i_slide.step)
d_slider = Slider(displaysurface, d_slide.bar_x, d_slide.bar_y, d_slide.bar_size_x, d_slide.bar_size_y, min=d_slide.min, max=d_slide.max, step=d_slide.step)

p_output = TextBox(displaysurface, p_slide.out_x, p_slide.out_y, p_slide.out_size_x, p_slide.out_size_y, fontSize=p_slide.font)
i_output = TextBox(displaysurface, i_slide.out_x, i_slide.out_y, i_slide.out_size_x, i_slide.out_size_y, fontSize=i_slide.font)
d_output = TextBox(displaysurface, d_slide.out_x, d_slide.out_y, d_slide.out_size_x, d_slide.out_size_y, fontSize=d_slide.font)

p_output.disable()  # Act as label instead of textbox
i_output.disable()  # Act as label instead of textbox
d_output.disable()  # Act as label instead of textbox

sprites = pygame.sprite.Group()

sprites.add(FIRST_HILL)
sprites.add(CAR)

frame = 0
while True:
    frame += 1
    events = pygame.event.get()
    # main game loop
    # every tick it checks these
    displaysurface.fill((255,255,255))

    scroll_x = int(CAR.pos.x - (WIDTH / 2))
    scroll_y = 0
    if CAR.pos.y > HEIGHT:
        scroll_y = int(CAR.pos.y - (HEIGHT / 2))

    
    for event in events:
        if event.type ==pygame.QUIT:
            pygame.quit()
            run = False
            quit()
    for entity in sprites:   
            draw_pos = (entity.pos[0] - scroll_x, entity.pos[1] - scroll_y)
            displaysurface.blit(
                entity.image, (int(draw_pos[0]), int(draw_pos[1]))
            )
    p_output.setText(str(p_slider.getValue()))
    i_output.setText(str(i_slider.getValue()))
    d_output.setText(str(d_slider.getValue()))
    pygame_widgets.update(events)
    pygame.display.update()
    FramePerSec.tick(FPS)
    