import pygame
import math
import time

class Speedometer(pygame.sprite.Sprite):
    def __init__(self):
        self.CENTER = (500,100)
        self.RADIUS = 75
        self.START_ANGLE = 135
        self.SWEEP = 270 #270 deg

        self.speed = 0.0 #1-100
        self.MAX_SPD = 100.0

        self.font = pygame.font.SysFont("Arial", 32)
        self.text_surface = self.font.render("WARNING!", True, (255,255,255))
        self.text_rect = self.text_surface.get_rect(center=(500, 205))

    def polar_to_cart(self, center,radius,angle):
        angle_rad = math.radians(angle)
        x = center[0] + radius * math.cos(angle_rad)
        y = center[1] + radius * math.sin(angle_rad)
        return (x,y)

    def draw_speedometer(self, surface, current_speed):
        self.current_speed = current_speed
        pygame.draw.circle(surface, (35,39,46), self.CENTER, self.RADIUS)
        pygame.draw.circle(surface, (200,200,200), self.CENTER, self.RADIUS, width=4)

        num_ticks = 11
        for i in range(num_ticks):
            ratio = i/(num_ticks -1)
            tick_angle = self.START_ANGLE + ratio * self.SWEEP

            inner = self.polar_to_cart(self.CENTER, self.RADIUS - 25, tick_angle)
            outer = self.polar_to_cart(self.CENTER, self.RADIUS - 8, tick_angle)
            pygame.draw.line(surface, (180, 180, 180), inner, outer, width=3)
        v_ratio = max(0.0, min(self.current_speed/self.MAX_SPD, 1.0))
        angle = self.START_ANGLE + v_ratio * self.SWEEP
        point = self.polar_to_cart(self.CENTER, self.RADIUS - 20, angle)
        pygame.draw.circle(surface, (220, 220, 220), self.CENTER, 12)
        pygame.draw.line(surface, (201, 111, 82), self.CENTER, point, width=5)

    def draw_target(self, surface, target):
        self.target = target
        v_ratio = max(0.0, min(self.target/self.MAX_SPD, 1.0))
        angle = self.START_ANGLE + v_ratio * self.SWEEP
        point = self.polar_to_cart(self.CENTER, self.RADIUS - 45, angle)
        pygame.draw.line(surface, (142, 130, 254), self.CENTER, point, width=5)

    def warning(self, surface):
        if ((self.current_speed - self.target) >= 5)|((self.current_speed - self.target) <= -5):
                banner = self.text_rect.inflate(30, 14)
                pygame.draw.rect(surface, (221, 111, 82), banner, border_radius=8)
                surface.blit(self.text_surface, self.text_rect)

