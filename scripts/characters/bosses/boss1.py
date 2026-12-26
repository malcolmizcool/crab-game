from scripts.characters.entities import *
from scripts.characters.projectiles import *

def wait(frames):
    for _ in range(frames):
        yield

class Boss1(Entity):
    def __init__(self, pos, game, screen):
        super().__init__(pos, game, screen, {
            "default": Animation([load_image("entities/slimeboss1/slimeboss1.png")]),
            "hurt": Animation([load_image("entities/slimeboss1/hurt.png")])
        })

        self.phase = 1
        self.attack_cooldown = 0
        self.health = 10000
        self.attack = None


    def update(self, room, player):
        self.player = player
        super().update(room)
        if self.dying:
            return

        self.check_shot_hits(room)
        if self.attack is None:
            self.attack_cooldown -= 1
            if self.attack_cooldown <= 0:
                self.attack = self.attack2()       
        else:
            try:
                next(self.attack)                 
            except StopIteration:               
                self.attack = None
                self.attack_cooldown = 90

        if self.attack_cooldown > 60:
            self.attack2()
            self.attack_cooldown = 0

        self.attack_cooldown += 1


    def current_sprite(self):
        if self.hit_flash > 0 and not self.dying and "hurt" in self.animations:
            return self.animations["hurt"].img()
        return self.animation.img()


    def attack1(self):
        for i in range(12):
            direction = tuple(pygame.Vector2(1, 0).rotate(i * 30))
            shot = Shot(self.center(), "boss", direction, "proj1", self.screen)
            shot.damage = 1
            shot.speed = 1.2
            shot.range = 300
            shot.centre_on(self.center())
            self.room.shots.append(shot)

    def attack2(self):

        for i in range(24):
            direction = tuple(pygame.Vector2(1, 0).rotate(i * 15))
            shot = Shot(self.center(), "boss", direction, "proj1", self.screen)
            shot.centre_on(self.center())
            shot.range = 300
            shot.speed = 3
            self.room.shots.append(shot)
            yield from wait(3)

        self.attack = self.attack1()





