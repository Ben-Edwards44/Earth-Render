import vector

import math
from PIL import Image


class Sphere:
    def __init__(self, center, radius):
        self.center = center
        self.radius = radius
    

class Earth(Sphere):
    def __init__(self, center, radius, height_scale):
        super().__init__(center, radius)

        self.height_scale = height_scale

        self.x = vector.Vec3(1, 0, 0)
        self.y = vector.Vec3(0, 1, 0)
        self.z = vector.Vec3(0, 0, -1)

        self.bounding_sphere = self.get_bounding_sphere()

    def get_latitude(self, point):
        vector_to_surface = point - self.center
        y_component = self.y * self.y.dot(vector_to_surface)

        latitude = math.asin(y_component.signed_mag(self.y) / vector_to_surface.mag())

        return latitude
    
    def get_longitude(self, point):
        vector_to_surface = point - self.center

        x_component = self.x * self.x.dot(vector_to_surface)
        z_component = self.z * self.z.dot(vector_to_surface)

        longitude = math.atan2(z_component.signed_mag(self.z), x_component.signed_mag(self.x))

        return longitude
    
    def lat_long_to_point(self, heightmap_pixel, lat, long):
        vector_length = self.radius + self.pixel_to_height(heightmap_pixel)

        mult = vector_length * math.cos(lat)

        y_component = self.y * (vector_length * math.sin(lat))
        x_component = self.x * (mult * math.cos(long))
        z_component = self.z * (mult * math.sin(long))

        return self.center + x_component + y_component + z_component
    
    def pixel_to_height(self, heightmap_pixel):
        return heightmap_pixel / 255 * self.height_scale
    
    def get_surface_height(self, point):
        latitude = self.get_latitude(point)
        longitude = self.get_longitude(point)

        heightmap_pixel = HEIGHTMAP_IMAGE.sample_image(latitude, longitude)
        height = self.pixel_to_height(heightmap_pixel)

        return height + self.radius
    
    def get_surface_normal(self, point):
        lat = self.get_latitude(point)
        long = self.get_longitude(point)

        current, adjacent1, adjacent2 = HEIGHTMAP_IMAGE.sample_for_normal(lat, long)

        point1 = self.lat_long_to_point(*current)
        point2 = self.lat_long_to_point(*adjacent1)
        point3 = self.lat_long_to_point(*adjacent2)

        v1 = point2 - point1
        v2 = point3 - point1

        normal = v1.cross(v2)
        normal.normalise()

        if normal.dot(point1 - self.center) < 0:
            normal = normal * -1

        return normal

    def rotate(self, angle_x, angle_y, angle_z):
        self.x.rotate(angle_x, angle_y, angle_z)
        self.y.rotate(angle_x, angle_y, angle_z)
        self.z.rotate(angle_x, angle_y, angle_z)

    def get_bounding_sphere(self):
        #get the sphere that completely surrounds all the mountains
        max_height = self.pixel_to_height(HEIGHTMAP_IMAGE.get_max_height())
        radius = self.radius + max_height

        return Sphere(self.center, radius)


class Img:
    NORMAL_OFFSET = 4

    def __init__(self, filename, grayscale):
        self.img = self.open_image(filename, grayscale)
        self.width, self.height = self.img.size

        self.pixels = self.extract_pixels()

    def open_image(self, filename, grayscale):
        if grayscale:
            mode = "L"
        else:
            mode = "RGB"

        return Image.open(filename).convert(mode)

    def extract_pixels(self):
        pixels = []

        for x in range(self.width):
            pixels.append([])

            for y in range(self.height):
                pixels[-1].append(self.img.getpixel((x, y)))

        return pixels
    
    def get_max_height(self):
        max_height = self.pixels[0][0]
        for i in self.pixels:
            for x in i:
                if x > max_height:
                    max_height = x

        return max_height
    
    def sphere_to_image(self, lat, long):
        x = int((long + math.pi) * self.width / (2 * math.pi))
        y = int(self.height - (lat + math.pi / 2) * self.height / math.pi)

        return x, y

    def image_to_sphere(self, x, y):
        long = x * (2 * math.pi) / self.width - math.pi
        lat = y * math.pi / self.height - math.pi / 2

        return lat, long
    
    def get_sample_around_points(self, x, y):
        Img.NORMAL_OFFSET = 2

        if x >= self.width - Img.NORMAL_OFFSET:
            new_x = x - Img.NORMAL_OFFSET
        else:
            new_x = x + Img.NORMAL_OFFSET

        if y >= self.height - Img.NORMAL_OFFSET:
            new_y = y - Img.NORMAL_OFFSET
        else:
            new_y = y + Img.NORMAL_OFFSET

        return new_x, new_y

    def sample_image(self, lat, long):
        x, y = self.sphere_to_image(lat, long)

        return self.pixels[x][y]
    
    def sample_for_normal(self, lat, long):
        x, y = self.sphere_to_image(lat, long)
        new_x, new_y = self.get_sample_around_points(x, y)
        new_lat, new_long = self.image_to_sphere(new_x, new_y)

        current_sample = (self.pixels[x][y], lat, long)
        adjacent1 = (self.pixels[new_x][y], lat, new_long)
        adjacent2 = (self.pixels[x][new_y], new_lat, long)

        return current_sample, adjacent1, adjacent2


COLOUR_IMAGE = Img("images/colour.jpg", False)
HEIGHTMAP_IMAGE = Img("images/heightmap.png", True)