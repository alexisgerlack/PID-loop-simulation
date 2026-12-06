"""
Contains the Slider class
"""
import pygame

class Slide(pygame.sprite.Sprite):
    '''
    This class creates the slider instances
    '''
    def __init__(self, position, scale, size=(200,10),out_size=(50, 30)):
        '''
        Setting up a slider
        Inputs:
            position - a tuple representing the x and y of the bar
            size - tuple size of the bar (x and y)
        '''
        super().__init__()
        #setting bar attribute
        self.bar_x = position[0]
        self.bar_y = position[1]
        #setting size attribute
        self.bar_size_x = size[0]
        self.bar_size_y = size[1]
        #setting it to visible
        self.visible = True

        self.step = 1
        self.min = 0
        self.max = scale
        self.font =17

        #setting output attributes
        self.out_size_x = out_size[0]
        self.out_size_y = out_size[1]
        #setting size attribute
        self.out_x = position[0] + size[0] // 2 - out_size[0] // 2
        self.out_y = position[1] + size[1] + 10