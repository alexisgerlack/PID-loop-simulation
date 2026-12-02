"""
Contains the Hill class - not changed much from minecraft
"""
import pygame

class Hill(pygame.sprite.Sprite):
    '''
    This class creates the floor of the game
    '''
    def __init__(self,image,position,size):
        '''
        Setting up a hill sprite
        Inputs:
            image - a string representing the path to the .png file
            position - a tuple representing the x and y
              coordinates of the sprite in pixels
            size - size of the .png uploaded
            reversed - boolean logic telling the class to reverse the image
        '''
        super().__init__()
        #loading the image
        img = pygame.image.load(image).convert_alpha()
        #setting up the image according to size
        self.image = pygame.transform.scale(img,size[0],size[1])
        #flipping the image according to boolean reversed logic
        if reversed is True:
            self.image = pygame.transform.flip(self.image, True, False)
        #setting up mask
        self.mask = pygame.mask.from_surface(self.image)
        #setting positional attribute
        self.pos = [position[0],position[1]]
        #setting size attribute
        self.size = [size[0],size[1]]
        #setting it to visible
        self.visible = True