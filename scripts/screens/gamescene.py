from scripts.characters.player import *
from scripts.world.floor import *
from scripts.screens.chat import ChatLog
from scripts.core.saves import *
from data.constants import *

class GameScene:
    def __init__(self, game, screen):
        self.game = game
        self.screen = screen
        self.chat = ChatLog(screen)
        self.player = Player(game, screen, self)
        self.floor = Floor(game, screen)
        self.raw_game_timer = 0

    def run(self, events):
        self.screen.fill((54, 60, 66))
        self.raw_game_timer += 1



        room = self.floor.current_room()
        room.update(self.player)
        self.player.update(events, room)

        for direction, door in room.door_hitboxes.items():
            if self.player.hitbox().colliderect(door):
                self.floor.enter_room(direction, self.player)
                break

        self.chat.update()

        self.floor.current_room().draw(self.player)


        self.chat.draw()

