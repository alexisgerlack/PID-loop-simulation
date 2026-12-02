"""
Contains the Controller class - not changed much from minecraft
"""
import pygame
from pygame.locals import (K_LEFT,K_RIGHT)

VEC = pygame.math.Vector2  # 2 for two dimensional
# setting acceleration of the player as it moves
ACC = 0.8
# setting friction of the player as it moves
FRIC = -0.4
# setting frames per second
FPS = 60


class Controller(pygame.sprite.Sprite):
    """
    Class that determines everything to do with the controller.
    """

    def __init__(self, size):
        """
        Setting up the car sprite
        Inputs:
            size - size of the .png uploaded
        """
        super().__init__()
        self.surf = pygame.Surface((8, 31))
        self.surf.fill((128, 255, 40))
        steve_right = pygame.image.load(
            "sprites\\car\\INSERTCARNAME"
        ).convert_alpha()
        self.imageright = pygame.transform.scale(steve_right, (8, 31))
        self.image = self.imageright
        # loading steves left side image
        steve_left = pygame.image.load(
            "sprites\\player sprites\\Steve_Left.png"
        ).convert_alpha()
        self.imageleft = pygame.transform.scale(steve_left, (8, 31))
        # creating steves mask which determines
        # whether he is overlapping other sprites
        self.mask = pygame.mask.from_surface(self.image)
        # setting the players initial position
        self.pos = VEC(75, 80)
        # setting the players initial velocity
        self.vel = VEC(0, 0)
        # setting the players initial acceleration
        self.acc = VEC(0, 0)
        # setting the players to visible
        self.visible = True
        #initializing cursor location
        self.cursor_pos = pygame.mouse.get_pos()
        #initalizes mouse click
        self.mouse = (False, False)
        # determining whether car is touching a platform
        try:
            self.grounded = self.grounded
        except AttributeError:
            self.grounded = False
        # setting size as an attribute
        self.size = [ size[0], size[1]]

    def change_image(self):
        """
        Changes the car to the braking or accelerating sprite
        """
        # showing which keys are pressed
        pressed_keys = pygame.key.get_pressed()
        # changing image if he is going left
        if pressed_keys[K_LEFT]:
            self.image = self.imageleft
        # changing image if he is going right
        if pressed_keys[K_RIGHT]:
            self.image = self.imageright

    def move(self, hotbar):
        """
        This is the controller. It tells 
        the model what to do when someone 
        presses a key and controlls physics of the player
        as well as the postion of the cursor
        Inputs:
            hotbar - instance of the hotbar class
        """
        # controller
        #obtaining cursor location
        self.cursor_pos = pygame.mouse.get_pos()
        # constantly setting gravity as acceleration downwards
        if not self.grounded:
            self.acc = VEC(0, 0.5)
        else:
            self.acc = VEC(0, 0)
        # storing pressed keys
        pressed_keys = pygame.key.get_pressed()
        #stores whether the mouse was clicked
        mouse_tuple = pygame.mouse.get_pressed()
        self.mouse = (self.mouse[1], mouse_tuple[0])
        # tells the computer to move left
        # and right when keys are pressed
        if pressed_keys[K_RIGHT]:
            self.acc.x = ACC
        # setting acceleration velocity
        # and position using current and set values
        self.acc.x += self.vel.x * FRIC
        self.vel += self.acc
        self.pos += self.vel + 0.5 * self.acc
        # setting steves mask to be at
        # the same position as the image of steve
        self.mask.set_at((0, 0), 1)
        self.mask.set_at(
            (self.surf.get_width() - 1,
            self.surf.get_height() - 1), 1
        )

    def update(self, platforms, interactables, solid_mask):
        """
        This is the update method. It makes it so the 
        player doesnt fall through the floor 
        or pass through entities.
        Inputs:
            platforms - group of all instances in the platform class
            interatables - group of all instances in the interactable class
            solid_mask - function that turns the players collisions on
        """
        # sets the player to be touching the ground by default
        self.grounded = False
        # makes it so you dont fall through the
        # floor by setting every platform to be solid
        for plat in platforms:
            solid_mask(plat, self)
        # makes it so you cant pass through the solid interacables
        for temp_interactable in interactables:
            if temp_interactable.solid is True:
                solid_mask(temp_interactable, self)

    def freeze(self):
        """
        This prevents the car from moving.
        """
        pygame.event.set_blocked([pygame.KEYDOWN, pygame.KEYUP])