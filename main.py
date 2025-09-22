import pygame
import random
import math

pygame.init()

G = 5  # Gravitational constant (adjust for effect)
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)
pygame.display.set_caption("Gravity Simulation with Camera")
simulation_speed = 1  # Speed multiplier

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)


class Camera:
    def __init__(self):
        self.x = 0
        self.y = 0
        self.zoom = 1.0
        self.dragging = False
        self.drag_start = (0, 0)
        self.drag_camera_start = (0, 0)

    def world_to_screen(self, x, y):
        """Convert world coordinates to screen coordinates"""
        screen_x = (x - self.x) * self.zoom + WIDTH / 2
        screen_y = (y - self.y) * self.zoom + HEIGHT / 2
        return screen_x, screen_y

    def screen_to_world(self, screen_x, screen_y):
        """Convert screen coordinates to world coordinates"""
        world_x = (screen_x - WIDTH / 2) / self.zoom + self.x
        world_y = (screen_y - HEIGHT / 2) / self.zoom + self.y
        return world_x, world_y

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:  # Left click - start dragging
                self.dragging = True
                self.drag_start = pygame.mouse.get_pos()
                self.drag_camera_start = (self.x, self.y)
            elif event.button == 4:  # Mouse wheel up - zoom in
                self.zoom *= 1.1
            elif event.button == 5:  # Mouse wheel down - zoom out
                self.zoom /= 1.1
                self.zoom = max(0.1, self.zoom)  # Minimum zoom level

        elif event.type == pygame.MOUSEBUTTONUP:
            if event.button == 1:  # Left click release
                self.dragging = False

        elif event.type == pygame.MOUSEMOTION:
            if self.dragging:
                dx, dy = pygame.mouse.get_pos()
                drag_dx = dx - self.drag_start[0]
                drag_dy = dy - self.drag_start[1]

                # Move camera opposite to mouse movement
                self.x = self.drag_camera_start[0] - drag_dx / self.zoom
                self.y = self.drag_camera_start[1] - drag_dy / self.zoom


class Ball:
    def __init__(self, x, y, radius=5):
        self.x = x
        self.y = y
        self.radius = radius
        self.mass = math.pi * (radius ** 2)  # Mass is proportional to the volume
        self.vx = 0
        self.vy = 0

    def draw(self, surface, camera):
        screen_x, screen_y = camera.world_to_screen(self.x, self.y)
        screen_radius = max(1, int(self.radius * camera.zoom))  # Ensure radius is at least 1 pixel
        pygame.draw.circle(surface, WHITE, (int(screen_x), int(screen_y)), screen_radius)

    def update(self):
        self.x += self.vx
        self.y += self.vy


def calculate_gravity(ball1, ball2):
    dx = ball2.x - ball1.x
    dy = ball2.y - ball1.y
    distance = math.sqrt(dx ** 2 + dy ** 2)

    # Avoid division by zero
    if distance == 0:
        return 0, 0

    force = G * (ball1.mass * ball2.mass) / distance ** 2
    angle = math.atan2(dy, dx)
    fx = math.cos(angle) * force
    fy = math.sin(angle) * force
    return fx, fy


def check_and_merge(ball1, ball2):
    dx = ball2.x - ball1.x
    dy = ball2.y - ball1.y
    distance = math.sqrt(dx ** 2 + dy ** 2)
    if distance < ball1.radius + ball2.radius:  # Collision detected
        if ball1.mass >= ball2.mass:
            # Conservation of momentum
            total_mass = ball1.mass + ball2.mass
            ball1.vx = (ball1.vx * ball1.mass + ball2.vx * ball2.mass) / total_mass
            ball1.vy = (ball1.vy * ball1.mass + ball2.vy * ball2.mass) / total_mass

            # Update mass and radius
            ball1.mass = total_mass
            ball1.radius = int(round((total_mass / math.pi) ** 0.5))
            return ball2  # Mark ball2 for removal
        else:
            # Conservation of momentum
            total_mass = ball1.mass + ball2.mass
            ball2.vx = (ball1.vx * ball1.mass + ball2.vx * ball2.mass) / total_mass
            ball2.vy = (ball1.vy * ball1.mass + ball2.vy * ball2.mass) / total_mass

            # Update mass and radius
            ball2.mass = total_mass
            ball2.radius = int(round((total_mass / math.pi) ** 0.5))
            return ball1
    return None


def leftClickHandler(camera):
    screen_x, screen_y = pygame.mouse.get_pos()
    world_x, world_y = camera.screen_to_world(screen_x, screen_y)
    radius = random.randint(5, 10)
    balls.append(Ball(world_x, world_y, radius))


def keydownHandler(simulation_speed, event):
    if event.key == pygame.K_UP:
        simulation_speed = min(simulation_speed * 1.05, 10)
    elif event.key == pygame.K_DOWN:
        simulation_speed = max(simulation_speed / 1.05, 0.01)
    return simulation_speed


# Initialize camera and balls
camera = Camera()
balls = []
running = True
clock = pygame.time.Clock()

while running:
    screen.fill(BLACK)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.MOUSEBUTTONDOWN:
            if event.button == 1:  # Left click
                leftClickHandler(camera)
            camera.handle_event(event)
        elif event.type == pygame.KEYDOWN:
            simulation_speed = keydownHandler(simulation_speed, event)
        elif event.type == pygame.VIDEORESIZE:
            WIDTH, HEIGHT = event.w, event.h
            screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)
        else:
            camera.handle_event(event)

    # Update positions and apply gravity
    to_remove = set()
    for i, ball in enumerate(balls):
        if ball in to_remove:
            continue

        total_fx, total_fy = 0, 0
        for j, other in enumerate(balls):
            if i != j and other not in to_remove:
                # Check for collisions and merge
                merged_ball = check_and_merge(ball, other)
                if merged_ball:
                    to_remove.add(merged_ball)
                    continue

                # Calculate gravity
                fx, fy = calculate_gravity(ball, other)
                total_fx += fx
                total_fy += fy

        # Update velocity
        ball.vx += (total_fx / ball.mass) * simulation_speed
        ball.vy += (total_fy / ball.mass) * simulation_speed

        # Update position (no boundary checks - balls can move freely)
        ball.update()

        ball.draw(screen, camera)

    # Remove merged balls
    balls = [ball for ball in balls if ball not in to_remove]

    # Display info on screen
    font = pygame.font.SysFont(None, 24)
    speed_text = font.render(f"Speed: {simulation_speed:.1f}x", True, WHITE)
    zoom_text = font.render(f"Zoom: {camera.zoom:.1f}x", True, WHITE)
    ball_count_text = font.render(f"Balls: {len(balls)}", True, WHITE)
    screen.blit(speed_text, (10, 10))
    screen.blit(zoom_text, (10, 40))
    screen.blit(ball_count_text, (10, 70))

    # Display controls help
    controls_text = font.render("Controls: LMB-add ball, Mouse wheel-zoom, Drag-move camera", True, WHITE)
    screen.blit(controls_text, (10, HEIGHT - 30))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()