import render
import multiprocessing


def index_to_pixel(inx, screen_width):
    y = inx // screen_width
    x = inx % screen_width

    return x, y


def unflatten_screen(screen, screen_width, screen_height):
    unflattened_screen = [[None for _ in range(screen_width)] for _ in range(screen_height)]

    for i, x in enumerate(screen):
        screen_x, screen_y = index_to_pixel(i, screen_width)
        unflattened_screen[screen_y][screen_x] = x

    return unflattened_screen


def get_batch_size(screen_width, screen_height, num_processes):
    total = screen_width * screen_height

    return total // num_processes


def parallel_render(config, t):
    screen_width = config["screen"]["width"]
    screen_height = config["screen"]["height"]

    num_processes = multiprocessing.cpu_count()
    batch_size = get_batch_size(screen_width, screen_height, num_processes)

    screen = multiprocessing.Array("i", screen_width * screen_height, lock=False)

    processes = []
    for i in range(num_processes):
        start = i * batch_size
        
        #NOTE: end is NOT inclusive
        if i < num_processes - 1:
            end = start + batch_size
        else:
            end = screen_width * screen_height

        process = multiprocessing.Process(target=render.render, args=(config, screen, start, end, t))
        processes.append(process)
        process.start()

    #block until all processes have finished
    for i in processes:
        i.join()

    unflattened = unflatten_screen(list(screen), screen_width, screen_height)

    return unflattened