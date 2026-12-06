"""
Contains the Controller class - not changed much from minecraft
"""
import pygame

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
        car = pygame.image.load(
            "sprites\\cars\\placeholder_car.png"
        ).convert_alpha()
        self.image = pygame.transform.scale(car, (8, 31))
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
        # changing image if car is braking

        #changing car image if accelerating

    def move(self):
        """
        This is the controller. It tells 
        the model what to do when someone 
        presses a key and controlls physics of the player
        as well as the postion of the cursor
        """
        # controller
        #obtaining cursor location
        self.cursor_pos = pygame.mouse.get_pos()
        # constantly setting gravity as acceleration downwards
        if not self.grounded:
            self.acc = VEC(0, 0.5)
        else:
            self.acc = VEC(0, 0)
        #stores whether the mouse was clicked for changes
        mouse_tuple = pygame.mouse.get_pressed()
        self.mouse = (self.mouse[1], mouse_tuple[0])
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

    def update(self, platforms, solid_mask):
        """
        This is the update method. It makes it so the 
        player doesnt fall through the floor 
        or pass through entities.
        Inputs:
            platforms - group of all instances in the platform class
            solid_mask - function that turns the players collisions on
        """
        # sets the player to be touching the ground by default
        self.grounded = False
        # makes it so you dont fall through the
        # floor by setting every platform to be solid
        for plat in platforms:
            solid_mask(plat, self)

    def freeze(self):
        """
        This prevents the car from moving.
        """
        pygame.event.set_blocked([pygame.KEYDOWN, pygame.KEYUP])