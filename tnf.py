import pygame
import sys
import random
import math
import array

# --- CONSTANTS & CONFIGURATION ---
SCREEN_WIDTH = 840
SCREEN_HEIGHT = 576
# Original Apple II resolution approx 280x192, scaled 3x
NATIVE_W = 280
NATIVE_H = 192

# Apple II High-Res Palette
COLOR_BLACK  = (0, 0, 0)
COLOR_WHITE  = (255, 255, 255)
COLOR_GREEN  = (0, 208, 40)   # Phosphor green
COLOR_VIOLET = (208, 68, 255)
COLOR_ORANGE = (255, 100, 0)
COLOR_BLUE   = (20, 168, 255)

FPS = 30

# --- SOUND GENERATION ---
# Generates retro square wave sounds in memory to keep the file self-contained.
def generate_sound(frequency=440, duration=0.1, volume=0.5):
    sample_rate = 44100
    n_samples = int(sample_rate * duration)
    # 16-bit signed integer buffer
    buf = array.array('h', [0] * n_samples)
    amplitude = int(32767 * volume)
    period = sample_rate // frequency if frequency > 0 else 1

    for i in range(n_samples):
        # Square wave logic
        if (i // (period // 2)) % 2:
            buf[i] = amplitude
        else:
            buf[i] = -amplitude

    return pygame.mixer.Sound(buf)

# --- TEXT & GRAPHICS HELPERS ---
def draw_scanlines(surface):
    """Draws horizontal black lines to simulate CRT scanlines."""
    for y in range(0, SCREEN_HEIGHT, 3):
        pygame.draw.line(surface, (0, 0, 0), (0, y), (SCREEN_WIDTH, y), 1)

def render_text_centered(surface, text, font, color, y_offset=0):
    txt_surf = font.render(text, False, color)
    rect = txt_surf.get_rect(center=(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 + y_offset))
    surface.blit(txt_surf, rect)

def render_text(surface, text, font, color, x, y):
    txt_surf = font.render(text, False, color)
    surface.blit(txt_surf, (x, y))

# --- GAME CLASSES ---

class Playbook:
    # Play Types
    RUN = "RUN"
    PASS = "PASS"
    KICK = "KICK"

    # Formations
    PRO_SET = "PRO SET"
    I_FORM = "I FORM"
    SHOTGUN = "SHOTGUN"
    PUNT_FORM = "PUNT"
    FG_FORM = "FIELD GOAL"

    OFFENSIVE_PLAYS = {
        1: {"name": "PRO SET - SWEEP R", "type": RUN, "risk": 2, "potential": 15},
        2: {"name": "PRO SET - DIVE",   "type": RUN, "risk": 1, "potential": 6},
        3: {"name": "PRO SET - QUICK PASS", "type": PASS, "risk": 3, "potential": 12},
        4: {"name": "I FORM - OFF TACKLE","type": RUN, "risk": 2, "potential": 8},
        5: {"name": "I FORM - SCREEN",    "type": PASS, "risk": 3, "potential": 15},
        6: {"name": "I FORM - PLAY ACTION","type": PASS, "risk": 5, "potential": 30},
        7: {"name": "SHOTGUN - DRAW",     "type": RUN, "risk": 3, "potential": 12},
        8: {"name": "SHOTGUN - DEEP POST","type": PASS, "risk": 7, "potential": 50},
        9: {"name": "FIELD GOAL / PUNT",  "type": KICK, "risk": 0, "potential": 0}
    }

class KickPractice:
    def __init__(self, font, sounds):
        self.font = font
        self.sounds = sounds
        self.state = "AIM" # AIM, POWER, RESULT
        self.aim_pos = 0
        self.aim_dir = 1
        self.power_pos = 0
        self.power_dir = 1
        self.result_message = ""
        self.active = True

    def update(self):
        keys = pygame.key.get_pressed()

        if self.state == "AIM":
            self.aim_pos += self.aim_dir * 2
            if self.aim_pos > 100 or self.aim_pos < -100:
                self.aim_dir *= -1

        elif self.state == "POWER":
            self.power_pos += self.power_dir * 3
            if self.power_pos > 100:
                self.power_pos = 100
                self.power_dir = -1
            if self.power_pos < 0:
                self.power_pos = 0
                self.power_dir = 1

    def handle_input(self, event):
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_SPACE:
                self.sounds['snap'].play()
                if self.state == "AIM":
                    self.state = "POWER"
                elif self.state == "POWER":
                    self.calculate_kick()
                    self.state = "RESULT"
                elif self.state == "RESULT":
                    self.reset()
            elif event.key == pygame.K_ESCAPE:
                self.active = False

    def calculate_kick(self):
        # Perfect aim is 0. Perfect power is 90-100.
        accuracy = 100 - abs(self.aim_pos)
        distance = self.power_pos

        if distance < 50:
            self.result_message = "KICK TOO SHORT!"
            self.sounds['fumble'].play()
        elif abs(self.aim_pos) > 40:
            self.result_message = "WIDE LEFT!" if self.aim_pos < 0 else "WIDE RIGHT!"
            self.sounds['fumble'].play()
        else:
            self.result_message = "IT'S GOOD! DISTANCE: " + str(distance // 2 + 20) + " YARDS"
            self.sounds['td'].play()

    def reset(self):
        self.state = "AIM"
        self.aim_pos = 0
        self.power_pos = 0
        self.result_message = ""

    def draw(self, screen):
        screen.fill(COLOR_BLACK)

        # Header
        render_text_centered(screen, "** TNFB KICK PRACTICE **", self.font, COLOR_ORANGE, -200)

        # Goal Posts
        center_x = SCREEN_WIDTH // 2
        post_color = COLOR_WHITE
        pygame.draw.line(screen, post_color, (center_x, 400), (center_x, 300), 5) # Base
        pygame.draw.line(screen, post_color, (center_x - 60, 300), (center_x + 60, 300), 5) # Crossbar
        pygame.draw.line(screen, post_color, (center_x - 60, 300), (center_x - 60, 150), 5) # Left upright
        pygame.draw.line(screen, post_color, (center_x + 60, 300), (center_x + 60, 150), 5) # Right upright

        # Aim Meter
        render_text(screen, "ACCURACY", self.font, COLOR_VIOLET, 100, 450)
        pygame.draw.rect(screen, COLOR_WHITE, (250, 450, 400, 20), 2)
        pygame.draw.line(screen, COLOR_GREEN, (450, 445), (450, 475), 2) # Center marker
        # Cursor
        cursor_x = 450 + (self.aim_pos * 2)
        pygame.draw.circle(screen, COLOR_ORANGE, (int(cursor_x), 460), 8)

        # Power Meter
        render_text(screen, "POWER", self.font, COLOR_VIOLET, 100, 500)
        pygame.draw.rect(screen, COLOR_WHITE, (250, 500, 400, 20), 2)
        # Fill
        fill_width = (self.power_pos / 100) * 400
        pygame.draw.rect(screen, COLOR_BLUE, (250, 502, fill_width, 16))

        # Instructions / Result
        if self.state == "RESULT":
            render_text_centered(screen, self.result_message, self.font, COLOR_GREEN, 0)
            render_text_centered(screen, "PRESS SPACE TO KICK AGAIN", self.font, COLOR_WHITE, 50)
        else:
            msg = "PRESS SPACE TO LOCK AIM" if self.state == "AIM" else "PRESS SPACE FOR POWER"
            render_text_centered(screen, msg, self.font, COLOR_WHITE, 100)

class Game:
    def __init__(self):
        pygame.init()
        pygame.mixer.init(frequency=44100, size=-16, channels=1, buffer=1024)

        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("TUESDAY NIGHT FOOTBALL - SHOESTRING SOFTWARE (1980)")
        self.clock = pygame.time.Clock()

        # Load Fonts
        try:
            # Try to find a retro font, fallback to default
            self.font = pygame.font.SysFont('couriernew', 24, bold=True)
            self.small_font = pygame.font.SysFont('couriernew', 18, bold=True)
            self.header_font = pygame.font.SysFont('couriernew', 40, bold=True)
        except:
            self.font = pygame.font.Font(None, 30)

        # Generate Sounds
        self.sounds = {
            'blip': generate_sound(880, 0.05, 0.3),
            'select': generate_sound(1200, 0.1, 0.3),
            'snap': generate_sound(150, 0.2, 0.5),
            'whistle': generate_sound(2000, 0.3, 0.4),
            'td': generate_sound(600, 0.5, 0.5), # Simple celebration
            'fumble': generate_sound(100, 0.4, 0.6)
        }

        # Game State
        self.state = "MENU"
        self.kick_practice = None
        self.play_result_text = []

        # Football Stats
        self.down = 1
        self.to_go = 10
        self.ball_on = 20 # 0-100 scale. 0 is own endzone, 100 is opp endzone
        self.score_player = 0
        self.score_cpu = 0
        self.quarter = 1
        self.time_left = 15 * 60 # Seconds
        self.selected_play = None
        self.visual_play_timer = 0

    def reset_game(self):
        self.down = 1
        self.to_go = 10
        self.ball_on = 20
        self.score_player = 0
        self.score_cpu = 0
        self.quarter = 1
        self.time_left = 15 * 60

    def run(self):
        while True:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()

            if self.state == "MENU":
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_1:
                        self.sounds['select'].play()
                        self.reset_game()
                        self.state = "PLAY_CALL"
                    elif event.key == pygame.K_2:
                        self.sounds['select'].play()
                        self.kick_practice = KickPractice(self.font, self.sounds)
                        self.state = "KICK_PRACTICE"
                    elif event.key == pygame.K_3:
                        pygame.quit()
                        sys.exit()

            elif self.state == "KICK_PRACTICE":
                if self.kick_practice:
                    self.kick_practice.handle_input(event)
                    if not self.kick_practice.active:
                        self.state = "MENU"

            elif self.state == "PLAY_CALL":
                if event.type == pygame.KEYDOWN:
                    # Number keys 1-9
                    if event.key >= pygame.K_1 and event.key <= pygame.K_9:
                        idx = event.key - pygame.K_0
                        self.selected_play = Playbook.OFFENSIVE_PLAYS[idx]
                        self.sounds['select'].play()
                        self.state = "SIMULATION"
                        self.visual_play_timer = 0

            elif self.state == "RESULT":
                if event.type == pygame.KEYDOWN:
                    if event.key == pygame.K_SPACE:
                        self.check_downs()

            elif self.state == "GAME_OVER":
                if event.type == pygame.KEYDOWN:
                    self.state = "MENU"

    def update(self):
        if self.state == "KICK_PRACTICE":
            self.kick_practice.update()
        elif self.state == "SIMULATION":
            self.visual_play_timer += 1
            if self.visual_play_timer > 60: # 2 seconds of visual "thinking"
                self.resolve_play()
                self.state = "RESULT"

    def resolve_play(self):
        play = self.selected_play
        self.play_result_text = []

        # Simple AI Defense selection logic
        def_type = "NORMAL"
        if self.down == 3 and self.to_go > 5:
            def_type = "PASS_PREVENT"
        elif self.to_go < 2:
            def_type = "GOAL_LINE"

        gain = 0
        outcome = ""

        if play['type'] == Playbook.KICK:
            # Simple kick logic
            if self.ball_on > 55: # Field Goal Range
                success = random.randint(0, 100) > (30 + (100 - self.ball_on))
                if success:
                    outcome = "FIELD GOAL IS GOOD!"
                    self.score_player += 3
                    self.play_result_text = [outcome, "3 POINTS"]
                    self.sounds['td'].play()
                    self.ball_on = 20 # Reset
                    self.down = 1
                    self.to_go = 10
                    return
                else:
                    outcome = "KICK IS NO GOOD."
                    self.sounds['fumble'].play()
            else:
                outcome = "PUNTED."
                dist = random.randint(30, 50)
                self.ball_on += dist # Actually goes to other team, simulated by flip later if we had full turns
                # For this simplified version, we just reset possession essentially
                self.play_result_text = ["PUNTED " + str(dist) + " YARDS", "OPPONENT TAKES OVER"]
                self.switch_possession()
                return

        elif play['type'] == Playbook.RUN:
            base = random.randint(-2, 8)
            bonus = random.randint(0, play['potential']) if random.randint(0, 10) > play['risk'] else -2
            if def_type == "GOAL_LINE": base -= 2
            gain = base + bonus
            if gain < -5: gain = -5 # Cap loss

        elif play['type'] == Playbook.PASS:
            # Pass logic
            roll = random.randint(0, 20)
            if roll < play['risk']:
                outcome = "INTERCEPTION!"
                self.sounds['fumble'].play()
                self.play_result_text = ["PASS INTERCEPTED!", "TURNOVER"]
                self.switch_possession()
                return
            elif roll < 8:
                outcome = "INCOMPLETE"
                gain = 0
            else:
                base = random.randint(5, 15)
                bonus = random.randint(0, play['potential'])
                gain = base + bonus
                outcome = "COMPLETED PASS"

        # Apply gain
        self.ball_on += gain
        self.to_go -= gain
        self.play_result_text.append(f"PLAY: {play['name']}")
        if outcome: self.play_result_text.append(outcome)
        self.play_result_text.append(f"GAIN OF {gain} YARDS")

        self.sounds['whistle'].play()

        # Check Score
        if self.ball_on >= 100:
            self.score_player += 7
            self.play_result_text.append("*** TOUCHDOWN! ***")
            self.sounds['td'].play()
            self.ball_on = 20
            self.down = 1
            self.to_go = 10
        elif self.ball_on <= 0:
            self.score_player -= 2 # Safety (simplified)
            self.play_result_text.append("SAFETY! (2 PTS CPU)")
            self.switch_possession()

    def check_downs(self):
        if self.to_go <= 0:
            self.down = 1
            self.to_go = 10
            self.play_result_text = ["FIRST DOWN!"]
        else:
            self.down += 1

        if self.down > 4:
            self.play_result_text = ["TURNOVER ON DOWNS"]
            self.switch_possession()
        else:
            self.state = "PLAY_CALL"

    def switch_possession(self):
        # Simplified: Reset to 20 yard line, add score to CPU if "simulated" drive happens
        cpu_score_chance = random.randint(0, 10)
        if cpu_score_chance > 7:
            self.score_cpu += 7
        elif cpu_score_chance > 5:
            self.score_cpu += 3

        self.ball_on = 20
        self.down = 1
        self.to_go = 10
        self.state = "PLAY_CALL"

    def draw(self):
        self.screen.fill(COLOR_BLACK)
        draw_scanlines(self.screen)

        if self.state == "MENU":
            self.draw_menu()
        elif self.state == "KICK_PRACTICE":
            self.kick_practice.draw(self.screen)
        elif self.state == "PLAY_CALL":
            self.draw_scoreboard()
            self.draw_play_select()
        elif self.state == "SIMULATION":
            self.draw_scoreboard()
            self.draw_field_sim()
        elif self.state == "RESULT":
            self.draw_scoreboard()
            self.draw_result()
        elif self.state == "GAME_OVER":
            self.draw_game_over()

        pygame.display.flip()

    def draw_menu(self):
        y = 100
        render_text_centered(self.screen, "TUESDAY NIGHT FOOTBALL", self.header_font, COLOR_ORANGE, -150)
        render_text_centered(self.screen, "SHOESTRING SOFTWARE (C) 1980", self.font, COLOR_VIOLET, -100)

        options = [
            "1. PLAY TUESDAY NIGHT FOOTBALL",
            "2. KICK PRACTICE MODE",
            "3. QUIT TO DOS"
        ]

        for i, opt in enumerate(options):
            render_text_centered(self.screen, opt, self.font, COLOR_GREEN, i * 50)

    def draw_scoreboard(self):
        # Top Bar
        pygame.draw.rect(self.screen, COLOR_BLUE, (0, 0, SCREEN_WIDTH, 60))
        text = f"HOME: {self.score_player}   VISITOR: {self.score_cpu}   Q: {self.quarter}   TIME: {int(self.time_left/60)}:00"
        render_text_centered(self.screen, text, self.font, COLOR_WHITE, -SCREEN_HEIGHT//2 + 30)

        # Status Bar
        status = f"DOWN: {self.down}   TO GO: {self.to_go}   BALL ON: {self.ball_on}"
        render_text_centered(self.screen, status, self.font, COLOR_ORANGE, -SCREEN_HEIGHT//2 + 80)

    def draw_play_select(self):
        render_text(self.screen, "SELECT OFFENSIVE PLAY:", self.font, COLOR_WHITE, 50, 150)

        y = 200
        for k, v in Playbook.OFFENSIVE_PLAYS.items():
            color = COLOR_GREEN
            if v['type'] == Playbook.PASS: color = COLOR_VIOLET
            if v['type'] == Playbook.KICK: color = COLOR_ORANGE

            text = f"{k}. {v['name']}"
            render_text(self.screen, text, self.font, color, 80, y)
            y += 35

    def draw_field_sim(self):
        # Draw a simple field view
        field_rect = (100, 200, 640, 300)
        pygame.draw.rect(self.screen, COLOR_GREEN, field_rect, 2)

        # Yard lines
        for i in range(1, 10):
            x = 100 + (i * 64)
            pygame.draw.line(self.screen, COLOR_GREEN, (x, 200), (x, 500), 1)

        # Ball Position (Visual approximation)
        ball_x = 100 + (self.ball_on / 100) * 640
        pygame.draw.circle(self.screen, COLOR_ORANGE, (int(ball_x), 350), 8)

        # Players (Random movement effect)
        offset = math.sin(pygame.time.get_ticks() * 0.01) * 10
        render_text(self.screen, "X", self.font, COLOR_VIOLET, int(ball_x + 20 + offset), 340)
        render_text(self.screen, "O", self.font, COLOR_BLUE, int(ball_x - 20 - offset), 340)

        render_text_centered(self.screen, "EXECUTING PLAY...", self.header_font, COLOR_WHITE, 200)

    def draw_result(self):
        pygame.draw.rect(self.screen, COLOR_BLACK, (200, 200, 440, 200))
        pygame.draw.rect(self.screen, COLOR_WHITE, (200, 200, 440, 200), 4)

        y = 50
        for line in self.play_result_text:
            render_text_centered(self.screen, line, self.font, COLOR_GREEN, y)
            y += 40

        render_text_centered(self.screen, "PRESS SPACE", self.small_font, COLOR_WHITE, 150)

    def draw_game_over(self):
        self.screen.fill(COLOR_BLACK)
        msg = "YOU WIN!" if self.score_player > self.score_cpu else "GAME OVER"
        render_text_centered(self.screen, msg, self.header_font, COLOR_VIOLET, 0)

if __name__ == "__main__":
    game = Game()
    game.run()