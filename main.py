import pygame
import random
import math

# --- Pygame Initialization ---
pygame.init()

# --- Constants ---
# Screen Dimensions
SCREEN_WIDTH = 1200
SCREEN_HEIGHT = 800
SCREEN_SIZE = (SCREEN_WIDTH, SCREEN_HEIGHT)
CAPTION = "Brain Rot Spreader: Hall Monitor Strategy Game"
BG_COLOR = (240, 240, 240) # Light grey for the school floor

# Student (Particle) Constants
STUDENT_SIZE = 5
MAX_SPEED = 1.5
BOUNDS_PADDING = 10

# Hall Monitor (Player) Constants
MONITOR_SIZE = 15
MONITOR_SPEED = 3

# Color Palette for Brain Rot
COLOR_HEALTHY = (0, 100, 0)       # Deep Green (Normal Student)
COLOR_INFECTED = (255, 69, 0)     # Orange-Red (Brain Rotted!)
COLOR_RECOVERED = (0, 0, 139)     # Dark Blue (Immune/Salty)
COLOR_VACCINATED = (100, 149, 237) # Cornflower Blue (Vaxxed/Resistant)
COLOR_MONITOR = (255, 215, 0)      # Gold (Hall Monitor)

# --- Global Simulation Parameters (Editable via UI) ---
POPULATION_SIZE = 150
INITIAL_INFECTED = 5
INFECTION_RATE = 0.05  # Probability of transmission (0.0 to 1.0)
VACCINATION_RATE = 0.10 # Fraction of population that is 'Vaxxed' (Resistant)
NATURAL_IMMUNITY_RATE = 0.05 # Fraction of population naturally 'Immune'
SUPER_SPREADERS = 1     # Number of super-spreaders in the population

# --- Game Variables ---
SCORE = 0
GAME_STATE = "RUNNING" # RUNNING, WON, LOST
WIN_THRESHOLD_HEALTHY = 0.95 # Win if 95% of population is Healthy/Immune
LOSE_THRESHOLD_INFECTED = 0.50 # Lose if 50% of population is Infected

# Helper function to convert 0-1.0 float to a readable percentage string
def rate_to_percent(rate):
    return f"{rate * 100:.1f}%"

# --- Hall Monitor Class (The Player) ---
class HallMonitor(pygame.sprite.Sprite):
    def __init__(self):
        super().__init__()
        self.image = pygame.Surface([MONITOR_SIZE, MONITOR_SIZE])
        self.image.fill(COLOR_MONITOR)
        self.rect = self.image.get_rect()
        self.rect.center = (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
        self.speed = MONITOR_SPEED
        self.cooldown = 0
        self.action_range = 30 # Radius for effect

    def update(self, all_students):
        # Handle player input for movement
        keys = pygame.key.get_pressed()
        new_x, new_y = self.rect.x, self.rect.y
        
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            new_x -= self.speed
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            new_x += self.speed
        if keys[pygame.K_UP] or keys[pygame.K_w]:
            new_y -= self.speed
        if keys[pygame.K_DOWN] or keys[pygame.K_s]:
            new_y += self.speed
        
        # Clamp movement to the school area (above the UI)
        max_y = SCREEN_HEIGHT - 100 - self.rect.height
        self.rect.x = max(BOUNDS_PADDING, min(new_x, SCREEN_WIDTH - BOUNDS_PADDING - self.rect.width))
        self.rect.y = max(BOUNDS_PADDING, min(new_y, max_y))

        # Handle player action (Isolation/Vaccination)
        if self.cooldown > 0:
            self.cooldown -= 1
            
        if (keys[pygame.K_SPACE] or keys[pygame.K_RETURN]) and self.cooldown == 0:
            self.cooldown = 60 # 1 second cooldown (60 frames)
            self.apply_action(all_students)

    def apply_action(self, all_students):
        """Action: The Hall Monitor isolates/vaccinates students in range."""
        global SCORE
        
        # Check for students within action range
        students_in_range = [
            s for s in all_students 
            if math.hypot(self.rect.centerx - s.rect.centerx, self.rect.centery - s.rect.centery) < self.action_range
        ]
        
        for student in students_in_range:
            if student.status == 'Infected':
                # Isolation: Infected student is instantly 'Recovered' (removed from spread)
                student.status = 'Recovered'
                student.image.fill(COLOR_RECOVERED)
                SCORE += 10 # Reward for successful isolation
            elif student.status == 'Healthy':
                # Vaccination: Healthy student becomes 'Vaccinated'
                student.status = 'Vaccinated'
                student.image.fill(COLOR_VACCINATED)
                SCORE += 5 # Reward for prevention

# --- Student Class (The Swarm Particle) ---
# (Keep the original Student class structure from the prompt's code)
class Student(pygame.sprite.Sprite):
    def __init__(self, status, is_super_spreader=False):
        super().__init__()
        self.status = status 
        self.is_super_spreader = is_super_spreader
        self.image = pygame.Surface([STUDENT_SIZE, STUDENT_SIZE])
        self.image.fill(self._get_color())
        self.rect = self.image.get_rect()
        self.rect.x = random.randint(BOUNDS_PADDING, SCREEN_WIDTH - BOUNDS_PADDING)
        self.rect.y = random.randint(BOUNDS_PADDING, SCREEN_HEIGHT - 100 - BOUNDS_PADDING)
        self.velocity = [random.uniform(-MAX_SPEED, MAX_SPEED), random.uniform(-MAX_SPEED, MAX_SPEED)]
        self.infection_timer = 0
        self.brain_rot_duration = random.randint(300, 700) 

    def _get_color(self):
        if self.status == 'Infected': return COLOR_INFECTED
        elif self.status == 'Recovered': return COLOR_RECOVERED
        elif self.status == 'Vaccinated': return COLOR_VACCINATED
        else: return COLOR_HEALTHY

    def update(self, all_students):
        # Movement and Boundary Check (Original code retained)
        self.rect.x += self.velocity[0]
        self.rect.y += self.velocity[1]
        if self.rect.left < BOUNDS_PADDING or self.rect.right > SCREEN_WIDTH - BOUNDS_PADDING: self.velocity[0] *= -1
        if self.rect.top < BOUNDS_PADDING or self.rect.bottom > SCREEN_HEIGHT - 100 - BOUNDS_PADDING: self.velocity[1] *= -1
        self.velocity[0] += random.uniform(-0.1, 0.1)
        self.velocity[1] += random.uniform(-0.1, 0.1)
        speed = math.hypot(self.velocity[0], self.velocity[1])
        if speed > MAX_SPEED:
            scale = MAX_SPEED / speed
            self.velocity[0] *= scale
            self.velocity[1] *= scale

        # State Transition (Original code retained)
        if self.status == 'Infected':
            self.infection_timer += 1
            if self.infection_timer >= self.brain_rot_duration:
                self.status = 'Recovered'
                self.image.fill(self._get_color()) 

        # Collision and Infection Logic (Original code retained)
        if self.status == 'Infected':
            temp_rect = self.rect.copy()
            for other in all_students:
                if other != self and temp_rect.colliderect(other.rect):
                    self.attempt_infect(other)

    def attempt_infect(self, other):
        # (Original attempt_infect function retained - needs global vars)
        global INFECTION_RATE # Need to re-declare as global if running as part of a larger script where it wasn't defined in the function's scope
        
        if other.status in ['Healthy', 'Vaccinated']:
            base_rate = INFECTION_RATE
            if self.is_super_spreader:
                base_rate *= 3
            
            resistance_multiplier = 1.0
            if other.status == 'Vaccinated':
                resistance_multiplier = 0.3
                
            infection_chance = base_rate * resistance_multiplier
            
            if random.random() < infection_chance:
                other.status = 'Infected'
                other.infection_timer = 0
                other.image.fill(COLOR_INFECTED)
# End of Student class (mostly original)

# --- UI Element Classes (Retained) ---
class Button:
    # ... (Button code remains the same) ...
    def __init__(self, x, y, w, h, text, action):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = text
        self.action = action
        self.color = (150, 150, 150)
        self.font = pygame.font.Font(None, 24)

    def draw(self, screen):
        pygame.draw.rect(screen, self.color, self.rect)
        text_surf = self.font.render(self.text, True, (0, 0, 0))
        text_rect = text_surf.get_rect(center=self.rect.center)
        screen.blit(text_surf, text_rect)

    def handle_event(self, event):
        if event.type == pygame.MOUSEBUTTONDOWN:
            if self.rect.collidepoint(event.pos):
                self.action()

class Slider:
    # ... (Slider code remains the same, handles global variables) ...
    def __init__(self, x, y, w, h, label, min_val, max_val, initial_val, step, target_var_name):
        self.rect = pygame.Rect(x, y, w, h)
        self.label = label
        self.min_val = min_val
        self.max_val = max_val
        self.value = initial_val
        self.step = step
        self.target_var_name = target_var_name
        self.dragging = False
        self.font = pygame.font.Font(None, 24)

    def draw(self, screen):
        pygame.draw.line(screen, (100, 100, 100), (self.rect.x, self.rect.centery), (self.rect.right, self.rect.centery), 4)
        ratio = (self.value - self.min_val) / (self.max_val - self.min_val)
        knob_x = self.rect.x + int(ratio * self.rect.width)
        pygame.draw.circle(screen, (0, 0, 0), (knob_x, self.rect.centery), 8)
        value_display = self.value
        if self.max_val <= 1.0:
            value_display = rate_to_percent(self.value)
        label_surf = self.font.render(f"{self.label}: {value_display}", True, (0, 0, 0))
        screen.blit(label_surf, (self.rect.x, self.rect.y - 25))

    def handle_event(self, event):
        global POPULATION_SIZE, INITIAL_INFECTED, INFECTION_RATE, VACCINATION_RATE, NATURAL_IMMUNITY_RATE, SUPER_SPREADERS
        
        if event.type == pygame.MOUSEBUTTONDOWN:
            if abs(event.pos[1] - self.rect.centery) < 15:
                ratio = (event.pos[0] - self.rect.x) / self.rect.width
                if 0 <= ratio <= 1:
                    self.dragging = True
        elif event.type == pygame.MOUSEBUTTONUP:
            self.dragging = False
        
        if self.dragging and event.type == pygame.MOUSEMOTION:
            mouse_x = event.pos[0]
            if mouse_x < self.rect.x: mouse_x = self.rect.x
            if mouse_x > self.rect.right: mouse_x = self.rect.right
            
            ratio = (mouse_x - self.rect.x) / self.rect.width
            new_val = self.min_val + ratio * (self.max_val - self.min_val)
            
            new_val = round(new_val / self.step) * self.step
            self.value = max(self.min_val, min(self.max_val, new_val))
            
            if self.target_var_name == "POPULATION_SIZE": POPULATION_SIZE = int(self.value)
            elif self.target_var_name == "INITIAL_INFECTED": INITIAL_INFECTED = int(self.value)
            elif self.target_var_name == "INFECTION_RATE": INFECTION_RATE = self.value
            elif self.target_var_name == "VACCINATION_RATE": VACCINATION_RATE = self.value
            elif self.target_var_name == "NATURAL_IMMUNITY_RATE": NATURAL_IMMUNITY_RATE = self.value
            elif self.target_var_name == "SUPER_SPREADERS": SUPER_SPREADERS = int(self.value)
            
            if self.target_var_name == "POPULATION_SIZE":
                global INITIAL_INFECTED
                INITIAL_INFECTED = min(POPULATION_SIZE, INITIAL_INFECTED)

# --- Main Simulation/Game Control ---

def create_students():
    # ... (create_students function remains the same, ensures initial population balance) ...
    """Generates the initial swarm based on current global parameters."""
    global POPULATION_SIZE, INITIAL_INFECTED, VACCINATION_RATE, NATURAL_IMMUNITY_RATE, SUPER_SPREADERS
    students = pygame.sprite.Group()
    
    num_vaccinated = int(POPULATION_SIZE * VACCINATION_RATE)
    num_naturally_immune = int(POPULATION_SIZE * NATURAL_IMMUNITY_RATE)
    
    if num_vaccinated + num_naturally_immune + INITIAL_INFECTED >= POPULATION_SIZE:
        num_vaccinated = int(POPULATION_SIZE * 0.1)
        num_naturally_immune = int(POPULATION_SIZE * 0.05)
        INITIAL_INFECTED = min(5, POPULATION_SIZE - num_vaccinated - num_naturally_immune)

    num_healthy = POPULATION_SIZE - INITIAL_INFECTED - num_vaccinated - num_naturally_immune
    
    # 1. Infected (Initial Spreaders)
    for i in range(INITIAL_INFECTED):
        is_ss = i < SUPER_SPREADERS
        students.add(Student('Infected', is_super_spreader=is_ss))
        
    # 2. Vaccinated
    for _ in range(num_vaccinated):
        students.add(Student('Vaccinated'))
        
    # 3. Naturally Immune
    for _ in range(num_naturally_immune):
        s = Student('Healthy')
        s.status = 'Recovered'
        students.add(s)

    # 4. Healthy
    for _ in range(num_healthy):
        students.add(Student('Healthy'))

    return students

def setup_ui(reset_func):
    # ... (setup_ui function remains the same) ...
    """Creates the buttons and sliders for the control panel."""
    global POPULATION_SIZE, INITIAL_INFECTED, INFECTION_RATE, VACCINATION_RATE, NATURAL_IMMUNITY_RATE, SUPER_SPREADERS
    
    ui_elements = []
    control_start_x = 20
    control_start_y = SCREEN_HEIGHT - 90
    spacing = 150
    
    ui_elements.append(Slider(control_start_x + spacing * 0, control_start_y, 120, 20, "Pop Size", 50, 500, POPULATION_SIZE, 10, "POPULATION_SIZE"))
    ui_elements.append(Slider(control_start_x + spacing * 1, control_start_y, 120, 20, "Initial Infected", 1, 50, INITIAL_INFECTED, 1, "INITIAL_INFECTED"))
    ui_elements.append(Slider(control_start_x + spacing * 2, control_start_y, 120, 20, "Super Spreaders", 0, 10, SUPER_SPREADERS, 1, "SUPER_SPREADERS"))
    
    control_start_y_2 = SCREEN_HEIGHT - 40
    ui_elements.append(Slider(control_start_x + spacing * 0, control_start_y_2, 120, 20, "Infection Rate", 0.01, 0.2, INFECTION_RATE, 0.01, "INFECTION_RATE"))
    ui_elements.append(Slider(control_start_x + spacing * 1, control_start_y_2, 120, 20, "Vaccination %", 0.0, 0.5, VACCINATION_RATE, 0.05, "VACCINATION_RATE"))
    ui_elements.append(Slider(control_start_x + spacing * 2, control_start_y_2, 120, 20, "Natural Imm. %", 0.0, 0.5, NATURAL_IMMUNITY_RATE, 0.05, "NATURAL_IMMUNITY_RATE"))
    
    ui_elements.append(Button(control_start_x + spacing * 3 + 40, SCREEN_HEIGHT - 65, 100, 50, "Reset Game", reset_func))

    return ui_elements

# --- Main Game Loop ---

def main():
    global POPULATION_SIZE, GAME_STATE, SCORE
    
    screen = pygame.display.set_mode(SCREEN_SIZE)
    pygame.display.set_caption(CAPTION)
    clock = pygame.time.Clock()
    running = True

    # --- Game Setup Functions ---
    def reset_game():
        nonlocal all_students, player
        global GAME_STATE, SCORE
        
        all_students = create_students()
        player = HallMonitor()
        GAME_STATE = "RUNNING"
        SCORE = 0

    # Initial setup
    all_students = create_students()
    player = HallMonitor()
    
    # UI Setup
    ui_elements = setup_ui(reset_game)
    
    font_large = pygame.font.Font(None, 36)
    font_small = pygame.font.Font(None, 24)
    font_game_over = pygame.font.Font(None, 100)

    # Main loop
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            
            # Handle UI events only if game is not active (i.e., paused or just checking parameters)
            if GAME_STATE == "RUNNING":
                pass # Only handle inputs for the Hall Monitor
            else:
                # Still allow reset button even after win/loss
                for element in ui_elements:
                    element.handle_event(event)


        # --- Update ---
        if GAME_STATE == "RUNNING":
            # Simulation Updates
            all_students.update(all_students.sprites()) 
            # Player Update
            player.update(all_students)

            # --- Win/Loss Check (Game Logic) ---
            infected_count = sum(1 for s in all_students if s.status == 'Infected')
            healthy_immune_count = sum(1 for s in all_students if s.status in ['Healthy', 'Recovered', 'Vaccinated'])
            
            # Lose Condition: Brain Rot takes over!
            if infected_count / POPULATION_SIZE >= LOSE_THRESHOLD_INFECTED:
                GAME_STATE = "LOST"
                
            # Win Condition: Brain Rot is contained!
            elif healthy_immune_count / POPULATION_SIZE >= WIN_THRESHOLD_HEALTHY:
                GAME_STATE = "WON"


        # --- Drawing ---
        screen.fill(BG_COLOR)
        
        # 1. Draw Students and Monitor
        all_students.draw(screen)
        player.draw(screen)
        
        # Draw Hall Monitor's action range (for visual feedback)
        if player.cooldown == 0:
            pygame.draw.circle(screen, (255, 215, 0, 50), player.rect.center, player.action_range, 1)

        # 2. Draw Separator line for UI
        pygame.draw.line(screen, (150, 150, 150), (0, SCREEN_HEIGHT - 100), (SCREEN_WIDTH, SCREEN_HEIGHT - 100), 2)
        
        # 3. Draw UI Elements
        for element in ui_elements:
            element.draw(screen)

        # 4. Draw Statistics & Legend (The Educational Part)
        infected_count = sum(1 for s in all_students if s.status == 'Infected')
        healthy_count = sum(1 for s in all_students if s.status == 'Healthy')
        recovered_count = sum(1 for s in all_students if s.status == 'Recovered')
        vaccinated_count = sum(1 for s in all_students if s.status == 'Vaccinated')
        
        stats_text = f"Brain Rotted: {infected_count} | Healthy (Normal): {healthy_count} | Immune (Salty/Vaxxed): {recovered_count + vaccinated_count} | SCORE: {SCORE}"
        stats_surf = font_large.render(stats_text, True, (0, 0, 0))
        screen.blit(stats_surf, (SCREEN_WIDTH // 2 - stats_surf.get_width() // 2, 5))
        
        # Legend
        legend_y = SCREEN_HEIGHT - 90
        legend_x = SCREEN_WIDTH - 250
        legend_items = [
            (COLOR_INFECTED, "Brain Rotted (The Swarm)"),
            (COLOR_HEALTHY, "Healthy (No Rot)"),
            (COLOR_MONITOR, "YOU (Hall Monitor)"),
            (COLOR_VACCINATED, "Vaxxed (Resistant)")
        ]
        
        for i, (color, text) in enumerate(legend_items):
            pygame.draw.circle(screen, color, (legend_x, legend_y + i * 20), STUDENT_SIZE // 2 + 3 if color == COLOR_MONITOR else STUDENT_SIZE // 2)
            text_surf = font_small.render(text, True, (0, 0, 0))
            screen.blit(text_surf, (legend_x + 10, legend_y + i * 20 - 7))
            
        # 5. Draw Game Over Screens
        if GAME_STATE == "LOST":
            text_surf = font_game_over.render("BRAIN ROT APOCALYPSE!", True, COLOR_INFECTED)
            screen.blit(text_surf, (SCREEN_WIDTH // 2 - text_surf.get_width() // 2, SCREEN_HEIGHT // 2 - 100))
            text_surf_sub = font_large.render(f"Final Score: {SCORE}. Adjust settings and Reset Game.", True, (0, 0, 0))
            screen.blit(text_surf_sub, (SCREEN_WIDTH // 2 - text_surf_sub.get_width() // 2, SCREEN_HEIGHT // 2))
        elif GAME_STATE == "WON":
            text_surf = font_game_over.render("BRAIN ROT CONTAINED!", True, COLOR_HEALTHY)
            screen.blit(text_surf, (SCREEN_WIDTH // 2 - text_surf.get_width() // 2, SCREEN_HEIGHT // 2 - 100))
            text_surf_sub = font_large.render(f"Final Score: {SCORE}. Try harder settings!", True, (0, 0, 0))
            screen.blit(text_surf_sub, (SCREEN_WIDTH // 2 - text_surf_sub.get_width() // 2, SCREEN_HEIGHT // 2))

        pygame.display.flip()
        clock.tick(60) # Limit the frame rate to 60 FPS

    pygame.quit()

if __name__ == '__main__':
    main()
