import pygame
import random
import math

pygame.init()

G = 6  # Gravitational constant (adjust for effect)
WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)
pygame.display.set_caption("Gravity Simulation")
simulation_speed = 1 # Speed multiplier


WHITE = (255, 255, 255)
BLACK = (0, 0, 0)

class Ball:
    def __init__(self, x, y, radius=5):
        self.x = x
        self.y = y
        self.radius = radius
        self.mass = math.pi * (radius**2)  # Mass is proportional to the volume
        self.vx = 0
        self.vy = 0

    def draw(self, surface):
        pygame.draw.circle(surface, WHITE, (int(self.x), int(self.y)), self.radius)

    def update(self):
        self.x += self.vx
        self.y += self.vy

def calculate_gravity(ball1, ball2):
    dx = ball2.x - ball1.x
    dy = ball2.y - ball1.y
    distance = math.sqrt(dx**2 + dy**2)

    force = G * (ball1.mass * ball2.mass) / distance**2
    angle = math.atan2(dy, dx)
    fx = math.cos(angle) * force
    fy = math.sin(angle) * force
    return fx, fy

# return the ball with less mass (to delete this in future)
def check_and_merge(ball1, ball2):
    dx = ball2.x - ball1.x
    dy = ball2.y - ball1.y
    distance = math.sqrt(dx**2 + dy**2)
    if distance < ball1.radius + ball2.radius:  # Collision detected
        if ball1.mass >= ball2.mass:
            combined_mass = ball1.mass + ball2.mass
            ball1.radius = int(round((combined_mass / math.pi)**0.5))
            ball1.mass = combined_mass
            return ball2  # Mark ball2 for removal
        else:
            combined_mass = ball1.mass + ball2.mass
            ball2.radius = int(round((combined_mass / math.pi)**0.5))
            ball2.mass = combined_mass
            return ball1
    return None

def leftClickHandler():
    x, y = pygame.mouse.get_pos()
    radius = random.randint(5, 10)
    balls.append(Ball(x, y, radius))

def keydownHandler(simulation_speed):
    if event.key == pygame.K_UP:
        simulation_speed = min(simulation_speed * 1.05, 10)
    elif event.key == pygame.K_DOWN:
        simulation_speed = max(simulation_speed / 1.05, 0.01)
    return simulation_speed

balls = []
running = True
clock = pygame.time.Clock()


while running:
    screen.fill(BLACK)
    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False
        elif event.type == pygame.MOUSEBUTTONDOWN:
            leftClickHandler()
        elif event.type == pygame.KEYDOWN:
            simulation_speed = keydownHandler(simulation_speed)
        elif event.type == pygame.VIDEORESIZE:
            WIDTH, HEIGHT = event.w, event.h
            screen = pygame.display.set_mode((WIDTH, HEIGHT), pygame.RESIZABLE)

    # Update positions and apply gravity
    to_remove = set()
    for i, ball in enumerate(balls):
        if ball in to_remove:
            continue  # Пропускаем шары, которые уже помечены для удаления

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

        # Update position
        ball.update()

        # Bounce off walls
        if ball.x - ball.radius < 0 or ball.x + ball.radius > WIDTH:
            ball.vx *= -1
        if ball.y - ball.radius < 0 or ball.y + ball.radius > HEIGHT:
            ball.vy *= -1

        ball.x = max(ball.radius, min(WIDTH - ball.radius, ball.x))
        ball.y = max(ball.radius, min(HEIGHT - ball.radius, ball.y))

        ball.draw(screen)

    # Remove merged balls
    balls = [ball for ball in balls if ball not in to_remove]

    # Display speed on screen
    font = pygame.font.SysFont(None, 24)
    speed_text = font.render(f"Speed: {simulation_speed:.1f}x", True, WHITE)
    screen.blit(speed_text, (10, 10))

    pygame.display.flip()
    clock.tick(60)

pygame.quit()
