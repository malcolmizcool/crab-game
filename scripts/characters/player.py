import pygame
from scripts.core.helpers import *
from scripts.characters.projectiles import *
from scripts.characters.entities import *
from  scripts.items.item_script import *
from scripts.characters.bosses import *

SHOOT_DIRECTIONS = {
    pygame.K_UP: (0, -1),
    pygame.K_RIGHT: (1, 0),
    pygame.K_DOWN: (0, 1),
    pygame.K_LEFT: (-1, 0),
}


BASE_DAMAGE = 3            
SIZE_PER_DAMAGE = 0.1 
MIN_SHOT_SIZE = 0.75
MAX_SHOT_SIZE = 3           
SIZE_STEP = 0.25           

STAT_LIMITS = {
    "fire_rate": (5, None),
    "shot_speed": (0.5, 8),
    "speed": (0.25, 3),
    "damage": (0.5, None),
    "range": (15, None)
}

class Player(Entity):
    def __init__(self, game, screen, scene):
        super().__init__([SCREEN_WIDTH - 50, SCREEN_HEIGHT // 2], game, screen, {
            "default": Animation([load_image("player/char_default.png")]),
            "left": Animation([load_image("player/char_left.png")]),
            "right":   Animation([load_image("player/char_right.png")]),
            "up":      Animation([load_image("player/char_up.png")]),
            "death":   Animation(load_images("player/char_death"), img_dur=ANIMATION_SPEED, loop=False),
        })

        self.scene = scene

        self.player = True
        self.enemy_type = None

        self.items = []
        self.hitbox_offset = (2, 4, 2, 1)
        self.stats = {
            "velocity": [0, 0],
            "speed": 1,
            "damage": 3,
            "fire_rate": 5,
            "shot_speed": 2,
            "range": 300,
            "coins": 0,
        }
        self.health = 6
        self.invincibility_time = 60
        self.movement = [False, False, False, False]


        self.shot_cooldown = 0



    def on_death_finished(self):
        self.game.screenState = "gameover"





    def update(self, events, room):
        super().update(room)
        if self.dying:
            return

        for item in self.items:
            item.update(self, room)     

#----------------------------------------------------------
        for event in events:                                   #movement logic etc etc
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_w:
                    self.movement[0] = True
                if event.key == pygame.K_d:
                    self.movement[1] = True
                if event.key == pygame.K_s:
                    self.movement[2] = True
                if event.key == pygame.K_a:
                    self.movement[3] = True


            if event.type == pygame.KEYUP:
                if event.key == pygame.K_w:
                    self.movement[0] = False
                if event.key == pygame.K_d:
                    self.movement[1] = False
                if event.key == pygame.K_s:
                    self.movement[2] = False
                if event.key == pygame.K_a:
                    self.movement[3] = False



        x_input = self.movement[1] - self.movement[3]
        y_input = self.movement[2] - self.movement[0]
        self.frame_movement = (x_input * self.stat("speed") + self.stats["velocity"][0],
                          y_input * self.stat("speed") + self.stats["velocity"][1])


        
#---------------------------------------------------------------------------------

        if self.shot_cooldown > 0:                              #shot logic etc etc
            self.shot_cooldown -= 1

        keys = pygame.key.get_pressed()
        for key, direction in SHOOT_DIRECTIONS.items():
            if keys[key] and self.shot_cooldown == 0:
                self.shoot(direction, room)
                self.shot_cooldown = self.stat("fire_rate")
                break

#-------------------------------------------------------------------- 
# collision logic

#tiles
        self.move(self.frame_movement[0], self.frame_movement[1], room)
        if self.movement[0]:
            self.facing = "up"
        elif self.movement[1]:
            self.facing = "right"
        elif self.movement[3]:
            self.facing = "left"
        else:
            self.facing = "default"
# other projectiles

        for shot in room.shots:
            if shot.owner == "player" or shot.dying or not shot.alive:
                continue 
            shot_rect = shot.hitbox()
            player_rect = self.hitbox()

            if player_rect.colliderect(shot_rect):
                if any(item.on_hit(self, shot) for item in self.items):
                    continue        
                self.take_damage(shot.damage)
                if self.dying:
                    modify_enemy_data(self.game.save, shot.owner, "deaths")
                    self.game.save["total_deaths"] += 1
                shot.kill()

# items 
        for pickup in room.pickups:
            if pickup.alive and self.hitbox().colliderect(pickup.hitbox()):
                pickup.collect(self)
        room.pickups = [p for p in room.pickups if p.alive]



#--------------------------------------------------------------------------
#other
        for event in events:
            if event.type == pygame.KEYDOWN and event.key == pygame.K_p:
                room.spawn_enemies()

            if event.type == pygame.KEYDOWN and event.key == pygame.K_i:
                room.add_pickup(ItemPickup("luminiferous_aether", (SCREEN_WIDTH  // 2 + 32, SCREEN_HEIGHT // 2), self.game, self.screen))


            if event.type == pygame.KEYDOWN and event.key == pygame.K_y:
                room.add_pickup(ItemPickup("receipt", (SCREEN_WIDTH  // 2, SCREEN_HEIGHT // 2), self.game, self.screen))


            if event.type == pygame.KEYDOWN and event.key == pygame.K_u:
                room.add_pickup(ItemPickup("sour_grapes", (SCREEN_WIDTH  // 2 - 32, SCREEN_HEIGHT // 2), self.game, self.screen))

            if event.type == pygame.KEYDOWN and event.key == pygame.K_m:
                room.add_pickup(ItemPickup("new_moon", (SCREEN_WIDTH  // 2 - 64, SCREEN_HEIGHT // 2), self.game, self.screen))

            if event.type == pygame.KEYDOWN and event.key == pygame.K_h:
                self.scene.chat.send("hello, world!")

            if event.type == pygame.KEYDOWN and event.key == pygame.K_q:
                boss = BOSSES["boss1"]((SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2), self.game, self.screen)
                room.add_enemy(boss)

                


#---------------------------------------------------------------------------

    def shoot(self, direction, room):
        shot = Shot(self.center(), "player", direction, "proj1", self.screen)
        shot.damage = self.stat("damage")
        shot.speed = self.stat("shot_speed")
        shot.range = self.stat("range")

        size = 1 + (shot.damage - BASE_DAMAGE) * SIZE_PER_DAMAGE
        size = max(MIN_SHOT_SIZE, min(size, MAX_SHOT_SIZE))
        size = round(size / SIZE_STEP) * SIZE_STEP
        if size != 1:
            shot.set_size(size)
        shot.centre_on(self.center())
        shot.inherited = (self.frame_movement[0] * 0.5,
                          self.frame_movement[1] * 0.5)
        for item in self.items:
            item.on_shoot(self, shot)
        room.shots.append(shot)



    def add_item(self, item):
        self.items.append(item)
        item.on_pickup(self)

    def stat(self, name):
        value = self.stats[name]
        low, high = STAT_LIMITS.get(name, (None, None))
        if low is not None:
            value = max(low, value)
        if high is not None:
            value = min(high, value)
        return value






    
