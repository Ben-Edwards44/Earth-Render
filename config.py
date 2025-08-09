from json import loads


DEFAULT_CONFIG = {
    "ray_steps" : 10,
    "samples_per_pixel" : 1,
    "ray_offset_range" : 0.001,
    "show_colour" : True,
    "filename" : "renders/default_render.txt",
    "light_dir" : [0.5, 0, 0.4],
    "earth" : {
        "pos" : [0, 0, 4.5],
        "radius" : 1,
        "height_scale" : 0.2
    },
    "screen" : {
        "width" : 500,
        "height" : 500
    }
}


def read_config(filename):
    if filename is None:
        return DEFAULT_CONFIG

    config_to_use = {}

    with open(filename, "r") as file:
        config_data = file.read()

    config_data = loads(config_data)

    for i in DEFAULT_CONFIG.keys():
        if i in config_data:
            config_to_use[i] = config_data[i]
        else:
            config_to_use[i] = DEFAULT_CONFIG[i]

    return config_to_use