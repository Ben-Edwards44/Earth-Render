import config
import parallel
import pre_render

import pygame
from time import sleep
from numpy import array


SCREEN_WIDTH = 500
SCREEN_HEIGHT = 500

REALTIME_RENDER = False

PRE_RENDER_DURATION = 4
PRE_RENDER_FILENAME = "renders/example_render.txt"


pygame.init()
window = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))


def draw_screen(screen):
    np_array = array(screen)
    np_array = np_array.transpose()

    pygame.surfarray.blit_array(window, np_array)
    pygame.display.update()


def realtime_render():
    t = 0

    config_data = config.read_config(None)
    screen = parallel.parallel_render(config_data, t)
        
    draw_screen(screen)

    while True:
        t += 0.1
        screen = parallel.parallel_render(config_data, t)
        draw_screen(screen)

        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                quit()


def display_pre_render(filename):
    frames = pre_render.read_render(filename)
    num_frames = len(frames)

    wait_time = PRE_RENDER_DURATION / num_frames

    frame_inx = 0
    while True:
        screen = frames[frame_inx % num_frames]
        frame_inx += 1

        draw_screen(screen)
        sleep(wait_time)

        for e in pygame.event.get():
            if e.type == pygame.QUIT:
                quit()


def main():
    if REALTIME_RENDER:
        realtime_render()
    else:
        display_pre_render(PRE_RENDER_FILENAME)


if __name__ == "__main__":
    main()