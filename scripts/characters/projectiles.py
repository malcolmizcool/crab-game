import pygame
import os
from functools import cache
from scripts.core.helpers import *
from data.constants import *


SHOT_PARTICLE_CHANCE = 0.5

@cache
def shot_sprites(type):
    folder = "projectiles/" + type
    sizes = sorted((load_image(folder + "/" + name)
                    for name in os.listdir("assets/" + folder) if name.endswith(".png")),
                   key=lambda img: img.get_width())
    death = load_images(folder + "/" + type + "_death")
    return sizes, death


@cache
def sized_sprites(type, size):
    sizes, death = shot_sprites(type)
    target = sizes[0].get_width() * size
    image = min(sizes, key=lambda img: abs(img.get_width() - target))
    return image, death

class Shot:
    def __init__(self, pos, owner, direction, type, screen):
        self.pos = list(pos)
        self.direction = direction
        self.screen = screen
        self.owner = owner
        self.type = type

        self.speed = 1.5
        self.damage = 3
        self.size = 1
        self.range = 45

        self.time_active = 0
        self.distance = 0

        self.inherited = (0, 0)
        
        
        self.asset, self.death_assets = sized_sprites(self.type, 1)
        
        self.spectral = False
        self.homing = False

        self.alive = True
        self.dying = False
        self.death_frame = 0

        self.modifiers = []

        self.trails = []
        self.trail_chance = SHOT_PARTICLE_CHANCE

    def update(self, solids):
        self.time_active += 1
        self.distance += self.speed

        if self.range <= self.distance:
            self.kill()

        if self.dying:
            self.death_frame += 1
            if self.death_frame >= len(self.death_assets):
                self.alive = False
            return 

        self.pos[0] += self.direction[0] * self.speed + self.inherited[0]
        self.pos[1] += self.direction[1] * self.speed + self.inherited[1]

        if self.pos[0] > SCREEN_WIDTH + 10 or self.pos[0] < -10 or self.pos[1] > SCREEN_HEIGHT + 10 or self.pos[1] < -10:
            self.show_death_animation = True
            self.alive = False

        for modifier in self.modifiers:
            modifier.update(self)

        if not self.spectral:
            for solid in solids:
                if self.hitbox().colliderect(solid):
                    self.kill()
                    break
                        



    def draw(self):
        if self.dying:
            image = self.death_assets[self.death_frame]
        else:
            image = self.asset
        centre = self.hitbox().center
        self.screen.blit(image, image.get_rect(center=centre))

    def kill(self):
        self.dying = True

    def set_size(self, size):
        self.size = size
        self.asset, self.death_assets = sized_sprites(self.type, size)

    def set_type(self, type):
        centre = self.hitbox().center
        self.type = type
        self.asset, self.death_assets = sized_sprites(type, self.size)
        self.centre_on(centre)

    def centre_on(self, point):
        self.pos = [point[0] - self.asset.get_width() / 2,
                    point[1] - self.asset.get_height() / 2]

    def hitbox(self):
        return pygame.Rect(self.pos[0], self.pos[1], self.asset.get_width(), self.asset.get_height())