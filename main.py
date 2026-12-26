import pygame
import json

from scripts.screens.menu import Menu, PauseMenu
from scripts.screens.editor import LevelEditor
from scripts.screens.gamescene import GameScene
from scripts.screens.gameover import GameOver
from data.constants import *
from scripts.core.saves import *

pygame.init()


class Button:
    def __init__(self, pos, size, text, font, text_colour, screen, game, on_click, selected=False):
        self.rect = pygame.Rect(pos[0], pos[1], size[0], size[1])
        self.text = text
        self.font = font
        self.text_colour = text_colour
        self.game = game
        self.screen = screen
        self.text_surface = self.font.render(self.text, False, self.text_colour)
        self.on_click = on_click
        self.selected = selected

    def draw(self, screen):
        pygame.draw.rect(screen, (255, 255, 255), self.rect)

        if self.selected:
            pygame.draw.rect(screen, (0, 255, 0), self.rect, 1)  
        
        text_rect = self.text_surface.get_rect(center=self.rect.center)
        screen.blit(self.text_surface, text_rect)

    def update(self, events, position):
        if position[0] in range(self.rect.left, self.rect.right) and position[1] in range(self.rect.top, self.rect.bottom):
            self.selected = True
        else:
            self.selected = False
        for event in events:
            if self.selected and event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:

                self.on_click()

                

        self.draw(self.screen)



class Game:
    def __init__(self):
        self.window = pygame.display.set_mode((SCREEN_WIDTH * SCALE, SCREEN_HEIGHT * SCALE), pygame.RESIZABLE)
        self.scale = SCALE
        self.offset = (0, 0)
        self.screen = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT)) 
        self.clock = pygame.time.Clock()
        self.running = True
        self.font = pygame.font.Font("assets/fonts/PixeloidSans.ttf", 9)  
        self.button = Button


        self.screenState = "menu" #default screen state. 
        self.debugState = False 

        self.save = open_save_file()

        self.menu = Menu(self, self.screen)
        self.level_editor = LevelEditor(self, self.screen)
        self.pause = PauseMenu(self, self.screen)
        self.scene = GameScene(self, self.screen)
        self.gameover = GameOver(self, self.screen)





    def run(self):
        while self.running:
            events = pygame.event.get()
            for event in events: #quit event
                if event.type == pygame.QUIT:
                    write_save_file(self.save)

                    self.running = False
                if event.type == pygame.KEYDOWN and event.key == pygame.K_BACKQUOTE:
                    self.debugState = not self.debugState



            if self.screenState == "menu": #the following are all the different game states. switch between to change the functionality of the game/screen
                self.menu.run(events)



            elif self.screenState == "game":
                for event in events:
                    if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                        self.screenState = "pause"
                self.scene.run(events)
                

            elif self.screenState == "gameover":
                self.gameover.run(events)

            elif self.screenState == "settings":
                self.screen.fill((0, 0, 0)) 

            elif self.screenState == "editor":
                self.level_editor.run(events)

            elif self.screenState == "pause":
                for event in events:
                    if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                        self.scene.player.movement = [False, False, False, False]
                        self.screenState = "game"
                self.pause.gui(events)





            self.draw_window()
            pygame.display.flip()
            self.clock.tick(60)


    def draw_window(self):
        #only scale by whole numbers so the pixels stay even, with black bars around the rest
        w, h = self.window.get_size()
        self.scale = max(1, min(w // SCREEN_WIDTH, h // SCREEN_HEIGHT))
        size = (SCREEN_WIDTH * self.scale, SCREEN_HEIGHT * self.scale)
        self.offset = ((w - size[0]) // 2, (h - size[1]) // 2)

        self.window.fill((0, 0, 0))
        self.window.blit(pygame.transform.scale(self.screen, size), self.offset)

    def change_screen_state(self, new_state):
        self.screenState = new_state

    def new_game(self):
        self.scene = GameScene(self, self.screen)
        self.change_screen_state("game")

    def mouse_pos(self):
        x, y = pygame.mouse.get_pos()
        return (x - self.offset[0]) // self.scale, (y - self.offset[1]) // self.scale

    def send_chat(self, text):
        self.scene.chat.send(text)





if __name__ == "__main__":
    game = Game()
    game.run()
    pygame.quit()   

