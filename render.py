import sphere
import vector

import math
from random import uniform


class Ray:
    def __init__(self, start, dir):
        self.start = start
        self.dir = dir

        self.dir.normalise()

    def get_pos(self, t):
        return self.start + self.dir * t
    
    def check_intersect(self, t, sphere):
        pos = self.get_pos(t)
        from_cent = pos - sphere.center

        dist_away = from_cent.mag()
        surface_height = sphere.get_surface_height(pos)

        return dist_away < surface_height
    
    def sphere_intersect(self, sphere):
        a = self.dir.x * self.dir.x + self.dir.y * self.dir.y + self.dir.z * self.dir.z
        b = 2 * (self.start.dot(self.dir) - sphere.center.dot(self.dir))
        c = (
            sphere.center.x * sphere.center.x + sphere.center.y * sphere.center.y + sphere.center.z * sphere.center.z +
            self.start.x * self.start.x + self.start.y * self.start.y + self.start.z * self.start.z -
            2 * (self.start.dot(sphere.center)) - sphere.radius * sphere.radius
        )

        discriminant = b * b - 4 * a * c
        
        if discriminant > 0:
            sqrt = math.sqrt(discriminant)
            t_max = (-b + sqrt) / (2 * a)
            t_min = (-b - sqrt) / (2 * a)

            return True, t_max, t_min
            
        return False, None, None
    

class Camera:
    CAM_POS = (0, 0, 0)
    FOCAL_LENGTH = 1
    FOV = math.radians(60)

    def __init__(self, screen_width, screen_height, ray_offset):
        self.screen_width = screen_width
        self.screen_height = screen_height

        self.ray_offset = ray_offset

        self.pos = vector.Vec3(*Camera.CAM_POS)

        self.viewport_width, self.viewport_height = self.get_viewport_dims()
        self.top_left = self.get_top_left()
        self.u = self.get_u()
        self.v = self.get_v()

    def get_viewport_dims(self):
        height = Camera.FOCAL_LENGTH * math.tan(Camera.FOV / 2)
        width = height * self.screen_width / self.screen_height

        return width, height
    
    def get_top_left(self):
        x_step = self.viewport_width / 2
        y_step = self.viewport_height / 2
        z_step = Camera.FOCAL_LENGTH

        return self.pos + vector.Vec3(-x_step, y_step, z_step)
    
    def get_u(self):
        length = self.viewport_width / self.screen_width

        return vector.Vec3(1, 0, 0) * length
    
    def get_v(self):
        length = self.viewport_height / self.screen_height

        return vector.Vec3(0, -1, 0) * length
    
    def get_ray_to_pixel(self, pixel_x, pixel_y):
        viewport_pos = self.top_left + self.u * pixel_x + self.v * pixel_y

        origin = self.pos + vector.Vec3(uniform(-self.ray_offset, self.ray_offset),
                                        uniform(-self.ray_offset, self.ray_offset),
                                        uniform(-self.ray_offset, self.ray_offset))

        dir = viewport_pos - origin

        return Ray(viewport_pos, dir)


def step_ray(ray, sphere_obj, num_steps):
    hit_bounding, t_max, t_min = ray.sphere_intersect(sphere_obj.bounding_sphere)

    if not hit_bounding:
        return False, None
        
    step_size = (t_max - t_min) / num_steps

    for i in range(num_steps):
        t = t_min + i * step_size

        if ray.check_intersect(t, sphere_obj):
            point = ray.get_pos(t)

            return True, point

    return False, None


def get_pixel_colour(x, y, camera, earth, light_dir, config):
    final_colour = vector.Vec3(0, 0, 0)
    
    for _ in range(config["samples_per_pixel"]):
        ray = camera.get_ray_to_pixel(x, y)
        hit_sphere, point = step_ray(ray, earth, config["ray_steps"])

        if hit_sphere:
            normal = earth.get_surface_normal(point)
            brightness = 1 - (1 + normal.dot(light_dir)) / 2

            if config["show_colour"]:
                lat = earth.get_latitude(point)
                long = earth.get_longitude(point)

                base_colour = sphere.COLOUR_IMAGE.sample_image(lat, long)

                current_colour = vector.Vec3(
                    base_colour[0] * brightness,
                    base_colour[1] * brightness,
                    base_colour[2] * brightness
                )
            else:
                current_colour = vector.Vec3(
                    brightness * 255,
                    brightness * 255,
                    brightness * 255
                )

            final_colour = final_colour + current_colour
        
    average = final_colour / config["samples_per_pixel"]

    return (int(average.x), int(average.y), int(average.z))


def colour_to_int(r, g, b):
    return (r << 16) + (g << 8) + b


def index_to_pixel(inx, screen_width):
    y = inx // screen_width
    x = inx % screen_width

    return x, y


def render(config, screen_array, start_inx, end_inx, t):
    camera = Camera(config["screen"]["width"], config["screen"]["height"], config["ray_offset_range"])
    earth = sphere.Earth(vector.Vec3(*config["earth"]["pos"]), config["earth"]["radius"], config["earth"]["height_scale"])

    light_dir = vector.Vec3(*config["light_dir"])
    light_dir.normalise()

    earth.rotate(t, t, t)

    #NOTE: end_inx is NOT inclusive
    for i in range(start_inx, end_inx):
        x, y = index_to_pixel(i, config["screen"]["width"])
        colour = get_pixel_colour(x, y, camera, earth, light_dir, config)
        encoded_colour = colour_to_int(*colour)

        screen_array[i] = encoded_colour