# /// script
# dependencies = ["pygame-widgets"]
# ///

"""
Main file to run game, handles creating each object
and the logic in the main loop
"""

import pygame_widgets
import pygame
from pygame_widgets.slider import Slider
from pygame_widgets.textbox import TextBox
from button import MyButton
from controller import Controller
from speedometer import Speedometer
from PID import PID
import math
import asyncio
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
FRIC = -1
# setting frames per second
FPS = 60
#car soze
PX_PER_M = 9.0

P_SCALE = 20
I_SCALE = 100
D_SCALE = 100
FONT_SIZE = 17
font = pygame.font.Font(None, FONT_SIZE + 7)
title_font = pygame.font.Font(None, 175)
GROUND_BASE = 400
#how far the wheels are fom eachother as a fraction of the cars length, idk if this is right
REAR_INSET = 0.33
FRONT_INSET = 0.31
WHEEL_SINK = 2

def ground_y(x, wave_len):
    #height of gnd (sin wave)
    return GROUND_BASE - 100 * math.sin(x / (wave_len+100))


def slope_angle(x, wave_len):
    #slope of gnd
    dy = ground_y(x + 1, wave_len) - ground_y(x, wave_len) 
    return math.atan2(-dy, 1)

def draw_bar(surface, font, label, value, x, y, color, width=150, height=16):
    surface.blit(font.render(label, True, (255, 245, 238)), (x, y - 1))
    bar_x = x + 80
    pygame.draw.rect(surface, (60, 60, 60), (bar_x, y, width, height))
    pygame.draw.rect(surface, color, (bar_x, y, int(width * value), height))
    pygame.draw.rect(surface, (255, 245, 238), (bar_x, y, width, height), 1)
    surface.blit(font.render(f"{value * 100:3.0f}%", True, ((255, 245, 238))),
                 (bar_x + width + 8, y - 1))


def draw_hud(surface, font, target, speed, throttle, brake):
    x, y = 20, 20
    panel1 = pygame.Surface((330, 165), pygame.SRCALPHA)
    panel1.fill((0, 0, 0, 150))
    surface.blit(panel1, (x - 10, y - 10))

    panel2 = pygame.Surface((330, 165), pygame.SRCALPHA)
    panel2.fill((0, 0, 0, 150))
    surface.blit(panel2, (x + 640, y - 10))

    wave_len = wave_slider.getValue() #100-800
    
    kp = p_slider.getValue() / P_SCALE
    ki = i_slider.getValue() / I_SCALE
    kd = d_slider.getValue() / D_SCALE
    ctrl.set_gains(kp, ki, kd)
    
    p_output.setText(f"{kp:.2f}")
    i_output.setText(f"{ki:.2f}")
    d_output.setText(f"{kd:.2f}")

    surface.blit(font.render(f"Target speed:  {target:5.1f} m/s", True,
                             (143, 140, 231)), (x, y))
    surface.blit(font.render(f"Current speed: {speed:5.1f} m/s", True,
                             (143, 140, 231)), (x, y + 18))
    surface.blit(font.render("Hill Wavelength", True,
                             (143, 140, 231)), (x, y + 58))
    draw_bar(surface, font, "Throttle", throttle, x, y + 96, (34, 139, 34))
    draw_bar(surface, font, "Brake", brake, x, y + 124, (201, 111, 82))

    return wave_len

simulation_button = MyButton(400,290,240,60, "Simulate", (143, 140, 231), pygame.font.SysFont(None, 36))
learn_button = MyButton(400,370,240,60, "Derivation", (143, 140, 231), pygame.font.SysFont(None, 36))
pid_button = MyButton(400,450,240,60, "What is PID?", (143, 140, 231), pygame.font.SysFont(None, 36))
menu_button = MyButton(870,545,110,40, "Menu", (143, 140, 231), pygame.font.SysFont(None, 36))

PID_TEXT = (
    "p text1",
    "i text2",
    "d text3",
)
DERIVATION_TEXT = (
    "wow text1",
    "wham text2",
    "pow text3",
)


def start_screen(surface):
    #draw title
    title_surf = title_font.render("PID Simulation", True, (0,0,0))
    surface.blit(title_surf, title_surf.get_rect(center=(WIDTH//2,180)))
    #draw
    for button in (simulation_button, pid_button, learn_button):
        button.draw(surface)

def wrap_text(text, text_font, max_width):
    lines, line = [], ""
    for word in text.split():
        trial = f"{line} {word}".strip()
        if line and text_font.size(trial)[0] > max_width:
            lines.append(line)
            line = word
        else:
            line = trial
    return lines + [line]

def draw_bubble(surface, text):
    lines = wrap_text(text, font, 320)
    height = len(lines) * 20 + 24
    rect = pygame.Rect(15, HEIGHT - height - 15, 350, height)
    pygame.draw.rect(surface, (255, 255, 255), rect, border_radius=14)
    pygame.draw.rect(surface, (143, 140, 231), rect, width=3, border_radius=14)
    for n, line in enumerate(lines):
        surface.blit(font.render(line, True, (0, 0, 0)),
                     (rect.x + 15, rect.y + 13 + n * 20))


def draw_derivation(surface):
    surface.fill((30, 30, 30))
    heading = font.render("Derivation: PID cruise control", True, (143, 140, 231))
    surface.blit(heading, (60, 50))
    body = pygame.font.Font(None, 30)
    for n, line in enumerate(DERIVATION_TEXT):
        surface.blit(body.render(line, True, (255, 245, 238)), (60, 120 + n * 36))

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

CAR = Controller((50,50))
DIAL = Speedometer()

#instance slide
p_slide = Slide([680,20], P_SCALE)
i_slide = Slide([680,70], I_SCALE)
d_slide = Slide([680,120], D_SCALE)

wave_slide = Slide([20,95], 700)

#output size x and y
p_slider = Slider(displaysurface, p_slide.bar_x, p_slide.bar_y, p_slide.bar_size_x, p_slide.bar_size_y, min=p_slide.min, max=p_slide.max, step=p_slide.step, handleColour=(150, 150, 150), valueColour=(34, 139, 34))
i_slider = Slider(displaysurface, i_slide.bar_x, i_slide.bar_y, i_slide.bar_size_x, i_slide.bar_size_y, min=i_slide.min, max=i_slide.max, step=i_slide.step, handleColour=(150, 150, 150), valueColour=(34, 139, 34))
d_slider = Slider(displaysurface, d_slide.bar_x, d_slide.bar_y, d_slide.bar_size_x, d_slide.bar_size_y, min=d_slide.min, max=d_slide.max, step=d_slide.step, handleColour=(150, 150, 150), valueColour=(34, 139, 34))
wave_slider = Slider(displaysurface, wave_slide.bar_x, wave_slide.bar_y, wave_slide.bar_size_x, wave_slide.bar_size_y, min=wave_slide.min, max=wave_slide.max, step=wave_slide.step, handleColour=(150, 150, 150), valueColour=(34, 139, 34))


target_slider = Slider(displaysurface, 20, 58, 290, 10,
                       min=0, max=200, step=1, initial=25,
                       handleColour=(150,150,150), valueColour=(34, 139, 34))

p_output = TextBox(displaysurface, p_slide.out_x, p_slide.out_y,
                   p_slide.out_size_x, p_slide.out_size_y,
                   fontSize=FONT_SIZE, font=font)
i_output = TextBox(displaysurface, i_slide.out_x, i_slide.out_y,
                   i_slide.out_size_x, i_slide.out_size_y,
                   fontSize=FONT_SIZE, font=font)
d_output = TextBox(displaysurface, d_slide.out_x, d_slide.out_y,
                   d_slide.out_size_x, d_slide.out_size_y,
                   fontSize=FONT_SIZE, font=font)

p_output.disable()  # Act as label instead of textbox
i_output.disable()  # Act as label instead of textbox
d_output.disable()  # Act as label instead of textbox4

p_slider.setValue(10)   # kp = 0.5
i_slider.setValue(15)   # ki = 0.15
d_slider.setValue(5)    # kd = 0.05

labels = [
    (p_slide, "P  (kp, proportional)"),
    (i_slide, "I  (ki, integral)"),
    (d_slide, "D  (kd, derivative)"),
]

ctrl = PID()


async def main():
    screen = "menu"
    wave_len = 400
    frame = 0
    while True:
        frame += 1
        events = pygame.event.get()
        # main game loop
        # every tick it checks these
        displaysurface.fill((204,204,255))

        if screen != "menu":
            if any(menu_button.is_clicked(e) or
                   (e.type == pygame.KEYDOWN and e.key == pygame.K_ESCAPE)
                   for e in events):
                screen = "menu"
                continue
        if screen in ("sim","pid"):
            scroll_x = int(CAR.pos.x - (WIDTH / 2))
            theta = slope_angle(CAR.pos.x,wave_len)
            ctrl.TARGET = target_slider.getValue()
            speed = ctrl.update(theta)
            CAR.pos.x += speed * PX_PER_M * math.cos(theta) * ctrl.DT

            #drawing platform
            points = [(sx, ground_y(scroll_x + sx, wave_len)) for sx in range(0, WIDTH + 10, 10)]
            points += [(WIDTH, HEIGHT), (0, HEIGHT)]
            pygame.draw.polygon(displaysurface, (111, 78, 55), points)

            wave_len = draw_hud(displaysurface, font, ctrl.TARGET, ctrl.speed, ctrl.throttle, ctrl.brake)
            for slide, name in labels:
                text = font.render(name, True, (196, 203, 212))
                displaysurface.blit(text, (slide.bar_x,
                slide.bar_y + 8))


            car_w, car_h = CAR.image.get_size()

            rear_local = -car_w / 2 + car_w * REAR_INSET
            front_local = car_w / 2 - car_w * FRONT_INSET
            mid_local = (rear_local + front_local) / 2

            rear_x = CAR.pos.x + rear_local
            front_x = CAR.pos.x + front_local
            rear_y = ground_y(rear_x, wave_len)
            front_y = ground_y(front_x, wave_len)

            angle = math.atan2(rear_y - front_y, front_x - rear_x)

            mid_x = (rear_x + front_x) / 2 - scroll_x
            mid_y = (rear_y + front_y) / 2
            lift = car_h / 2 - WHEEL_SINK
            cx = mid_x - (lift) * math.sin(angle) - mid_local * math.cos(angle)
            cy = mid_y - (lift) * math.cos(angle) + mid_local * math.sin(angle)

            rotated = pygame.transform.rotate(CAR.image, math.degrees(angle))
            displaysurface.blit(rotated, rotated.get_rect(center=(cx, cy)))

            
            for event in events:
                if event.type ==pygame.QUIT:
                    pygame.quit()
                    run = False
                    return

            DIAL.draw_speedometer(displaysurface,speed)
            DIAL.draw_target(displaysurface, ctrl.TARGET)
            pygame_widgets.update(events)
            DIAL.warning(displaysurface)
            pygame.display.update()
            FramePerSec.tick(FPS)
            await asyncio.sleep(0)

            if screen == "pid":
                draw_bubble(displaysurface, PID_TEXT)
        elif screen == "learn":
            draw_derivation(displaysurface)
            menu_button.draw(displaysurface)

            for event in events:
                if event.type ==pygame.QUIT:
                    pygame.quit()
                    run = False
                    return
  
            pygame.display.update()
            FramePerSec.tick(FPS)
            await asyncio.sleep(0)
                
        else:
            start_screen(displaysurface)
            for event in events:
                if event.type == pygame.QUIT:
                    pygame.quit()
                    return
                if simulation_button.is_clicked(event):
                    screen = "sim"
                elif pid_button.is_clicked(event):
                    screen = "pid"
                elif learn_button.is_clicked(event):
                    screen = "learn"
            if screen in ("sim", "pid"):
                # every visit starts from a standstill
                ctrl.reset()
                CAR.pos.x = 75
            pygame.display.update()
            FramePerSec.tick(FPS)
            await asyncio.sleep(0)

asyncio.run(main())
        