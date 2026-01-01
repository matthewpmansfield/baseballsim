# main.py
import pygame, sys
import settings as S
import state as ST
import field
import ui
import sim

def main():
    pygame.init()
    S.init_fonts()

    screen = pygame.display.set_mode((S.WIDTH, S.HEIGHT))
    pygame.display.set_caption("Baseball Diamond")

    ST.init_geometry()

    clock = pygame.time.Clock()
    running = True

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.MOUSEMOTION:
                ui.sim_btn_hover = ui.sim_btn_rect.collidepoint(event.pos)
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if ui.sim_btn_rect.collidepoint(event.pos):
                    if ST.game_over:
                        ST.reset_game()
                    else:
                        sim.simulate_at_bat()

        # Draw everything
        field.draw_field(screen)
        field.draw_infield(screen)
        ui.draw_player_labels(screen)
        ui.draw_ui()
        ui.draw_scorebug(screen)
        ui.draw_sim_button(screen)
        ui.draw_last_play(screen)
        ui.draw_winner_banner(screen)

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
