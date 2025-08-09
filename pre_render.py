import config
import parallel

import re
from math import pi


RENDER_CONFIG_FILE = "render_configs/example_render.json"
NUM_FRAMES = 100


def write(filename, screen_data):
    string = "\n"

    for row in screen_data:
        for pixel in row:
            string += f"{pixel},"

    string = string[:-1]  #remove final comma

    with open(filename, "a") as file:
        file.write(string)


def setup_file(filename, screen_width, screen_height):
    with open(filename, "w") as file:
        file.write(f"width={screen_width},height={screen_height}")


def write_render(config_filename, num_frames):
    config_data = config.read_config(config_filename)

    setup_file(config_data["filename"], config_data["screen"]["width"], config_data["screen"]["height"])

    print("Rendering...")
    for i in range(num_frames):
        print(f"Rendering frame {i}/{num_frames} ({i / num_frames * 100 :.2f}%)", end="\r")

        t = i * (2 * pi / num_frames)
        screen = parallel.parallel_render(config_data, t)

        write(config_data["filename"], screen)

    print("\nDone!")


def read(filename):
    with open(filename, "r") as file:
        data = file.read()

    return data


def extract_nums(string):
    nums = re.findall("[0-9]+", string)

    return [int(i) for i in nums]


def read_render(filename):
    lines = read(filename).splitlines()
    dimensions = lines[0]
    width, height = extract_nums(dimensions)

    frames = lines[1:]
    parsed_frames = []
    for screen in frames:
        screen = screen.split(",")

        parsed_screen = []

        for x in range(width):
            parsed_screen.append([])

            for y in range(height):
                colour = int(screen[x * width + y])
                parsed_screen[-1].append(colour)

        parsed_frames.append(parsed_screen)

    return parsed_frames


if __name__ == "__main__":
    write_render(RENDER_CONFIG_FILE, NUM_FRAMES)