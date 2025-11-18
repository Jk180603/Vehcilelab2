import pygame
import math

pygame.init()

WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Braitenberg Vehicles - Fast & Safe")

clock = pygame.time.Clock()
fps = 60

# Colors
WHITE = (255, 255, 255)
YELLOW = (255, 255, 0)
LIGHT_YELLOW = (255, 255, 150)
RED = (255, 100, 100)
BLUE = (100, 150, 255)
GREEN = (0, 255, 0)
BLACK = (0, 0, 0)
PURPLE = (200, 100, 255)
ORANGE = (255, 180, 50)

font = pygame.font.SysFont("Arial", 16)


class LightSource:
    def __init__(self, position, radius=40):
        self.position = pygame.math.Vector2(position)
        self.radius = radius

    def draw(self, surface):
        for i in range(3):
            pygame.draw.circle(surface, LIGHT_YELLOW, self.position, self.radius + i * 15, width=1)
        pygame.draw.circle(surface, YELLOW, self.position, self.radius)


class BraitenbergVehicle:
    def __init__(self, position, direction, behavior_type="aggressive", body_color=RED, name=""):
        self.position = pygame.math.Vector2(position)
        self.direction = direction
        self.body_color = body_color
        self.name = name

        self.radius = 18
        self.sensor_distance = 25
        self.sensor_offset_angle = 40
        self.behavior_type = behavior_type
        self.avoid_distance = 45  # Safe distance
        self.max_speed = 4.0      # Increased speed

    def get_sensor_positions(self):
        left_angle = self.direction - self.sensor_offset_angle
        right_angle = self.direction + self.sensor_offset_angle

        left_sensor = self.position + pygame.math.Vector2(0, -self.sensor_distance).rotate(left_angle)
        right_sensor = self.position + pygame.math.Vector2(0, -self.sensor_distance).rotate(right_angle)

        return left_sensor, right_sensor

    def move(self, lights, others):
        left_sensor, right_sensor = self.get_sensor_positions()

        # Closest light source
        closest_light = min(lights, key=lambda light: self.position.distance_to(light.position))
        dist_left = left_sensor.distance_to(closest_light.position)
        dist_right = right_sensor.distance_to(closest_light.position)

        dist_left = max(dist_left, 1)
        dist_right = max(dist_right, 1)

        input_left = 300 / dist_left
        input_right = 300 / dist_right

        if self.behavior_type == "aggressive":
            left_motor = input_left
            right_motor = input_right
        else:  # coward
            left_motor = input_right
            right_motor = input_left

        rotation = (right_motor - left_motor) * 2.5
        self.direction += rotation

        speed = min((left_motor + right_motor) / 2 * 0.8, self.max_speed)
        move_vec = pygame.math.Vector2(0, -speed).rotate(self.direction)

        # Avoid collisions
        for other in others:
            if other is not self:
                dist = self.position.distance_to(other.position)
                if dist < self.avoid_distance:
                    away = self.position - other.position
                    if away.length() > 0:
                        move_vec += away.normalize() * (1.5 * (self.avoid_distance - dist) / self.avoid_distance)

        self.position += move_vec
        self.position.x %= WIDTH
        self.position.y %= HEIGHT

    def draw(self, surface):
        pygame.draw.circle(surface, self.body_color, self.position, self.radius)

        # Direction marker
        front = self.position + pygame.math.Vector2(0, -self.radius).rotate(self.direction)
        pygame.draw.circle(surface, WHITE, front, 4)

        # Sensors
        left_sensor, right_sensor = self.get_sensor_positions()
        pygame.draw.circle(surface, GREEN, left_sensor, 4)
        pygame.draw.circle(surface, GREEN, right_sensor, 4)

        if self.name:
            tag = font.render(self.name, True, WHITE)
            screen.blit(tag, (self.position.x - 20, self.position.y - 30))


# Light sources
lights = [
    LightSource((200, 150)),
    LightSource((600, 450)),
]

# Vehicles
vehicles = [
    BraitenbergVehicle((100, 500), 0, "coward", BLUE, "Coward 1"),
    BraitenbergVehicle((700, 500), 180, "coward", PURPLE, "Coward 2"),
    BraitenbergVehicle((100, 100), 45, "aggressive", RED, "Aggressive 1"),
    BraitenbergVehicle((700, 100), -45, "aggressive", ORANGE, "Aggressive 2"),
]

running = True
while running:
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

    screen.fill(BLACK)

    for light in lights:
        light.draw(screen)

    for vehicle in vehicles:
        vehicle.move(lights, vehicles)
        vehicle.draw(screen)

    pygame.display.flip()
    clock.tick(fps)

pygame.quit()
