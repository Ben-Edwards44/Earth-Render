import math


class Matrix:
    def __init__(self, items):
        self.items = items

    def __mul__(self, other_matrix):
        new_items = []
        for row in range(len(self.items)):
            new_items.append([])

            for col in range(len(other_matrix.items[0])):
                weighted_sum = 0
                for i in range(len(self.items[0])):
                    weighted_sum += self.items[row][i] * other_matrix.items[i][col]

                new_items[-1].append(weighted_sum)

        return Matrix(new_items)


class Vec3:
    def __init__(self, x, y, z):
        self.x = x
        self.y = y
        self.z = z

    def __repr__(self):
        return f"({self.x},{self.y},{self.z})"

    def __add__(self, other_vec):
        return Vec3(self.x + other_vec.x, self.y + other_vec.y, self.z + other_vec.z)
    
    def __sub__(self, other_vec):
        return Vec3(self.x - other_vec.x, self.y - other_vec.y, self.z - other_vec.z)
    
    def __mul__(self, scalar):
        return Vec3(self.x * scalar, self.y * scalar, self.z * scalar)
    
    def __truediv__(self, scalar):
        return Vec3(self.x / scalar, self.y / scalar, self.z / scalar)
    
    def dot(self, other_vec):
        return self.x * other_vec.x + self.y * other_vec.y + self.z * other_vec.z
    
    def cross(self, other_vec):
        return Vec3(self.y * other_vec.z - self.z * other_vec.y, self.z * other_vec.x - self.x * other_vec.z, self.x * other_vec.y - self.y * other_vec.x)
    
    def mag(self):
        return math.sqrt(self.x * self.x + self.y * self.y + self.z * self.z)
    
    def signed_mag(self, reference_vector):
        #if this vector is in the opposite direction to the reference vector, its magnitude should be negative
        same_dir = self.dot(reference_vector) > 0
        
        if same_dir:
            return self.mag()
        else:
            return -self.mag()
    
    def normalise(self):
        m = self.mag()

        self.x /= m
        self.y /= m
        self.z /= m

    def apply_rot(self, rot_matrix):
        vector_matrix = Matrix([
            [self.x],
            [self.y],
            [self.z]
        ])

        rotated_matrix = rot_matrix * vector_matrix

        self.x = rotated_matrix.items[0][0]
        self.y = rotated_matrix.items[1][0]
        self.z = rotated_matrix.items[2][0]

    def rot_x(self, angle):
        c = math.cos(angle)
        s = math.sin(angle)

        rot_matrix = Matrix([
            [1, 0, 0],
            [0, c, -s],
            [0, s, c]
        ])

        self.apply_rot(rot_matrix)

    def rot_y(self, angle):
        c = math.cos(angle)
        s = math.sin(angle)

        rot_matrix = Matrix([
            [c, 0, s],
            [0, 1, 0],
            [-s, 0, c]
        ])

        self.apply_rot(rot_matrix)

    def rot_z(self, angle):
        c = math.cos(angle)
        s = math.sin(angle)

        rot_matrix = Matrix([
            [c, -s, 0],
            [s, c, 0],
            [0, 0, 1]
        ])

        self.apply_rot(rot_matrix)

    def rotate(self, angle_x, angle_y, angle_z):
        self.rot_x(angle_x)
        self.rot_y(angle_y)
        self.rot_z(angle_z)