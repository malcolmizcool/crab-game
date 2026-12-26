import random
import pygame

from scripts.core.helpers import load_image
from data.constants import SCREEN_HEIGHT, SCREEN_WIDTH


class Effect:

    def on_shoot(self, player, shot):
        pass

    def on_hit(self, player, shot):
        return False

    def on_update(self, player, room):
        pass

    def draw(self, screen):
        pass




class Rebound(Effect):

    CHANCE = 0.1    

    def on_hit(self, player, shot):
        if random.random() >= self.CHANCE:
            return False                    

       
        shot.direction = (-shot.direction[0], -shot.direction[1])
        shot.inherited = (-shot.inherited[0], -shot.inherited[1])

        shot.owner = "player"
        shot.damage = player.stat("damage") * 2
        shot.time_active = 0   
        shot.distance = 0            
        return True


class WideShot(Effect):

    SPREAD = 15

    def on_shoot(self, player, shot):
        angle = random.uniform(- self.SPREAD, self.SPREAD)
        shot.direction = tuple(pygame.Vector2(shot.direction).rotate(angle))

class Glow(Effect):
    def on_shoot(self, player, shot):
        shot.trails.append("aether_glow")

class Moon:
    SPEED = 0.75
    G = 15
    MAX_A = 1


    def __init__(self, pos):
        self.sprite_offset = 3
        self.image = load_image("items/moon.png")
        self.pos = pygame.Vector2(pos)
        self.vel = pygame.Vector2(self.SPEED, 0).rotate(random.choice([45, 135, 225, 315]))


    def update(self, room):
        self.pos += self.vel
        rect = self.image.get_rect(center=self.pos)
        if rect.left < 0 + self.sprite_offset or rect.right > SCREEN_WIDTH - self.sprite_offset:
            self.vel.x *= -1
        if rect.top < 0 + self.sprite_offset or rect.bottom > SCREEN_HEIGHT - self.sprite_offset:
            self.vel.y *= -1


        for shot in room.shots:
            if shot.dying:
                continue

            to_moon = self.pos - pygame.Vector2(shot.hitbox().center)
            dist = to_moon.length()
            if dist == 0:
                continue
            accel = min(self.G / (dist * dist), self.MAX_A)
            accel *= max(1, (shot.speed / 2) ** 1.5)
            vel = pygame.Vector2(shot.direction) * shot.speed + to_moon.normalize() * accel
            if vel.length() == 0:
                continue
            shot.speed = vel.length()
            shot.direction = tuple(vel.normalize())

    def draw(self, screen):
        screen.blit(self.image, self.image.get_rect(center=self.pos))

class NewMoon(Effect):
    def __init__(self):
        self.moon = None

    def on_update(self, player, room):
        if self.moon is None:
            self.moon = Moon(player.center())
        self.moon.update(room)

    def draw(self, screen):
        if self.moon:
            self.moon.draw(screen)


EFFECTS = {
    "rebound": Rebound,
    "wide_shot": WideShot,
    "glow": Glow,
    "new_moon": NewMoon
}

