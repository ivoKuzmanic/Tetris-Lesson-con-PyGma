import pygame,sys
from game import Game
from colors import Colors

pygame.init()
title_font=pygame.font.Font(None,40)
score_surface=title_font.render("Score",True,Colors.white)
next_surface = title_font.render("Next",True,Colors.white)
game_over_surface=title_font.render("GAME OVER",True,Colors.white)

score_rect=pygame.Rect(320,55,170,60)
next_rect=pygame.Rect(320,215,170,180)

screen =pygame.display.set_mode((500,620))
pygame.display.set_caption("Tetris dev 2025 for learning process")

clock=pygame.time.Clock()
print("Tetris dev 2025 for learning process")

## intancia game class
game=Game()

GAMEUPDATE=pygame.USEREVENT
pygame.time.set_timer(GAMEUPDATE, 300)

#grid=game.grid.print_grid()
##loop del juego
while True:
    for event in pygame.event.get():## obtiene los evenos dentro de pygame
            if event.type==pygame.QUIT: ## si el evento es quit , se termina
                  pygame.quit()
                  sys.exit()
            if event.type==pygame.KEYDOWN: #### evalua si al guan tecla esta presionada
                if game.game_over==True:
                     game.game_over=False
                     game.reset()
                if event.key==pygame.K_LEFT and game.game_over==False: ### cual es la tecla presionada
                     game.move_left()
                if event.key==pygame.K_RIGHT and game.game_over==False:
                     game.move_right()
                if event.key==pygame.K_DOWN and game.game_over==False:
                     game.move_down()
                     game.update_score(0,1)
                if event.key==pygame.K_UP and game.game_over==False:
                     game.rotate()
            if event.type==GAMEUPDATE and game.game_over==False:
                game.move_down()
                 
    score_value_surface=title_font.render(str(game.score),True,Colors.white)
    #print(str(game.score) )
    
    screen.fill(Colors.bg_color)
    screen.blit(score_surface,(365,20,50,50))
    screen.blit(next_surface,(370,170,50,50))
    
    if game.game_over==True:# texto se uestra solo si game over
        screen.blit(game_over_surface,(320,420,50,50))
    
    pygame.draw.rect(screen,Colors.light_blue,score_rect,0,5)
    screen.blit(score_value_surface, score_value_surface.get_rect(centerx=score_rect.centerx,centery=score_rect.centery))
    pygame.draw.rect(screen,Colors.light_blue,next_rect,0,5)
    game.draw(screen)

    ##solo para checkear cada vuelta del loop
    #game.grid.print_grid()
    ##print("- - - - - - - - - - ")

    pygame.display.update()# actualiza el canvas
    clock.tick(60) ## FPS