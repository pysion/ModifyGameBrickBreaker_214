import pygame
import sys
import random
import math
from typing import List, Tuple, Optional

# Inisialisasi PyGame
pygame.init()
pygame.font.init()

# Warna tema cream/santai
COLORS = {
    'background': (249, 242, 231),       # Cream muda
    'cream': (212, 184, 150),            # Cream
    'cream_dark': (184, 154, 122),       # Cream tua
    'brown_light': (168, 147, 124),      # Coklat muda
    'brown': (139, 115, 85),             # Coklat
    'brick': (232, 217, 197),            # Warna bata
    'brick_outline': (212, 184, 150),    # Outline bata
    'paddle1': (168, 147, 124),          # Paddle player 1
    'paddle2': (139, 115, 85),           # Paddle player 2
    'text': (139, 115, 85),              # Warna teks
    'white': (255, 255, 255),
    'black': (0, 0, 0),
    'powerup_3x': (255, 216, 166),       # Power-up 3x
    'powerup_slow': (166, 216, 255),     # Power-up slow
    'powerup_fast': (255, 166, 166),     # Power-up fast
}

# Konstanta game
SCREEN_WIDTH = 1000
SCREEN_HEIGHT = 700
FPS = 60

# Ukuran objek
PADDLE_WIDTH = 150
PADDLE_HEIGHT = 15
BALL_RADIUS = 8
BRICK_WIDTH = 70
BRICK_HEIGHT = 25
BRICK_PADDING = 5
POWERUP_SIZE = 30

class Button:
    """Tombol interaktif"""
    def __init__(self, x, y, width, height, text, color=COLORS['cream'], hover_color=COLORS['cream_dark']):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = color
        self.hover_color = hover_color
        self.current_color = color
        self.font = pygame.font.SysFont('segoeui', 24, bold=True)
        
    def draw(self, screen):
        # Efek hover
        mouse_pos = pygame.mouse.get_pos()
        if self.rect.collidepoint(mouse_pos):
            self.current_color = self.hover_color
        else:
            self.current_color = self.color
            
        # Draw button dengan shadow
        pygame.draw.rect(screen, COLORS['brown_light'], 
                        (self.rect.x + 3, self.rect.y + 3, self.rect.width, self.rect.height), 
                        border_radius=10)
        pygame.draw.rect(screen, self.current_color, self.rect, border_radius=10)
        
        # Draw text
        text_surf = self.font.render(self.text, True, COLORS['white'])
        text_rect = text_surf.get_rect(center=self.rect.center)
        screen.blit(text_surf, text_rect)
        
    def is_clicked(self, pos):
        return self.rect.collidepoint(pos)

class Ball:
    """Kelas untuk bola"""
    def __init__(self, x, y, radius=BALL_RADIUS, speed=5):
        self.x = x
        self.y = y
        self.radius = radius
        self.speed = speed
        self.dx = random.choice([-1, 1]) * speed
        self.dy = -speed
        self.active = True
        self.speed_multiplier = 1.0
        self.effect_timer = 0
        
    def update(self):
        # Update posisi dengan efek speed multiplier
        self.x += self.dx * self.speed_multiplier
        self.y += self.dy * self.speed_multiplier
        
        # Update efek timer
        if self.effect_timer > 0:
            self.effect_timer -= 1
            if self.effect_timer == 0:
                self.speed_multiplier = 1.0
                
        # Boundary checking
        if self.x - self.radius <= 0 or self.x + self.radius >= SCREEN_WIDTH:
            self.dx = -self.dx
            
        if self.y - self.radius <= 0:
            self.dy = -self.dy
            
    def draw(self, screen):
        # Draw bola dengan gradient effect
        pygame.draw.circle(screen, COLORS['cream_dark'], 
                          (int(self.x), int(self.y)), self.radius)
        pygame.draw.circle(screen, COLORS['cream'], 
                          (int(self.x), int(self.y)), self.radius - 2)
        
        # Highlight bola
        highlight_pos = (int(self.x - self.radius * 0.3), int(self.y - self.radius * 0.3))
        pygame.draw.circle(screen, COLORS['white'], highlight_pos, self.radius // 3)

class Paddle:
    """Kelas untuk paddle"""
    def __init__(self, x, y, width=PADDLE_WIDTH, height=PADDLE_HEIGHT, color=COLORS['paddle1']):
        self.rect = pygame.Rect(x, y, width, height)
        self.color = color
        self.speed = 8
        self.direction = 0
        
    def update(self):
        self.rect.x += self.direction * self.speed
        self.rect.x = max(0, min(self.rect.x, SCREEN_WIDTH - self.rect.width))
        
    def draw(self, screen):
        # Draw paddle dengan shadow
        pygame.draw.rect(screen, COLORS['brown'], 
                        (self.rect.x + 3, self.rect.y + 3, 
                         self.rect.width, self.rect.height),
                        border_radius=5)
        
        # Main paddle
        pygame.draw.rect(screen, self.color, self.rect, border_radius=5)
        
        # Highlight paddle
        highlight_rect = pygame.Rect(self.rect.x, self.rect.y, 
                                    self.rect.width, self.rect.height // 3)
        pygame.draw.rect(screen, COLORS['white'], highlight_rect, border_radius=5)

class Brick:
    """Kelas untuk bata"""
    def __init__(self, x, y, width=BRICK_WIDTH, height=BRICK_HEIGHT):
        self.rect = pygame.Rect(x, y, width, height)
        self.visible = True
        self.hits_required = random.randint(1, 3)
        self.current_hits = 0
        self.colors = [
            COLORS['brick'],
            (220, 200, 180),
            (200, 180, 160)
        ]
        
    def hit(self):
        self.current_hits += 1
        return self.current_hits >= self.hits_required
        
    def draw(self, screen):
        if not self.visible:
            return
            
        color_index = min(self.current_hits, len(self.colors) - 1)
        
        # Draw brick dengan outline
        pygame.draw.rect(screen, COLORS['brick_outline'], 
                        self.rect, border_radius=3)
        pygame.draw.rect(screen, self.colors[color_index], 
                        self.rect.inflate(-2, -2), border_radius=3)
        
        # Draw hit dots
        dot_radius = 3
        spacing = 8
        start_x = self.rect.x + spacing
        y_center = self.rect.y + self.rect.height // 2
        
        for i in range(self.hits_required):
            dot_color = COLORS['powerup_fast'] if i < self.current_hits else COLORS['powerup_slow']
            pygame.draw.circle(screen, dot_color,
                             (start_x + i * spacing, y_center), dot_radius)

class PowerUp:
    """Kelas untuk power-up"""
    def __init__(self, x, y, power_type):
        self.rect = pygame.Rect(x, y, POWERUP_SIZE, POWERUP_SIZE)
        self.type = power_type  # '3x', 'slow', 'fast'
        self.speed = 3
        self.active = True
        
        # Warna berdasarkan type
        self.colors = {
            '3x': COLORS['powerup_3x'],
            'slow': COLORS['powerup_slow'],
            'fast': COLORS['powerup_fast']
        }
        
        self.symbols = {
            '3x': '3x',
            'slow': '🐌',
            'fast': '⚡'
        }
        
    def update(self):
        self.rect.y += self.speed
        if self.rect.y > SCREEN_HEIGHT:
            self.active = False
            
    def draw(self, screen):
        if not self.active:
            return
            
        # Draw power-up
        pygame.draw.rect(screen, self.colors[self.type], 
                        self.rect, border_radius=8)
        
        # Draw border
        pygame.draw.rect(screen, COLORS['brown'], 
                        self.rect, width=2, border_radius=8)
        
        # Draw symbol
        font = pygame.font.SysFont('segoeui', 20, bold=True)
        symbol = font.render(self.symbols[self.type], True, COLORS['white'])
        symbol_rect = symbol.get_rect(center=self.rect.center)
        screen.blit(symbol, symbol_rect)

class Game:
    """Kelas utama game"""
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Brick Breaker Santai")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.SysFont('segoeui', 24)
        self.title_font = pygame.font.SysFont('segoeui', 72, bold=True)
        self.subtitle_font = pygame.font.SysFont('segoeui', 28, italic=True)
        
        # Game state
        self.game_mode = 1  # 1 = single player, 2 = two players
        self.game_state = "menu"  # menu, playing, game_over, level_complete
        self.level = 1
        self.score = 0
        self.lives = 3
        self.ball_speed = 5
        self.start_time = 0
        self.game_time = 0
        
        # Game objects
        self.paddle1 = None
        self.paddle2 = None
        self.balls = []
        self.bricks = []
        self.powerups = []
        
        # UI buttons
        self.buttons = {
            'start': Button(SCREEN_WIDTH // 2 - 100, 400, 200, 50, "START GAME"),
            'exit': Button(SCREEN_WIDTH // 2 - 100, 470, 200, 50, "EXIT", 
                          COLORS['brick'], COLORS['brick_outline']),
            'single': Button(200, 300, 200, 50, "1 PLAYER"),
            'multi': Button(600, 300, 200, 50, "2 PLAYERS"),
            'next': Button(SCREEN_WIDTH // 2 - 100, 500, 200, 50, "NEXT LEVEL"),
            'retry': Button(SCREEN_WIDTH // 2 - 100, 500, 200, 50, "MAIN LAGI"),
            'menu': Button(SCREEN_WIDTH // 2 - 100, 570, 200, 50, "MENU")
        }
        
        self.init_game()
        
    def init_game(self):
        """Inisialisasi game objects"""
        # Create paddles
        self.paddle1 = Paddle(SCREEN_WIDTH // 2 - PADDLE_WIDTH // 2, 
                             SCREEN_HEIGHT - 50)
        
        if self.game_mode == 2:
            self.paddle2 = Paddle(SCREEN_WIDTH // 2 - PADDLE_WIDTH // 2, 30,
                                 color=COLORS['paddle2'])
        else:
            self.paddle2 = None
            
        # Create ball
        self.balls = [Ball(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)]
        
        # Create bricks
        self.create_bricks()
        
        # Clear powerups
        self.powerups = []
        
        # Reset game time
        self.start_time = pygame.time.get_ticks()
        
    def create_bricks(self):
        """Membuat bata berdasarkan level"""
        self.bricks = []
        
        # Calculate brick layout berdasarkan level
        rows = min(5 + self.level // 2, 8)
        cols = min(8 + self.level // 3, 12)
        
        # Calculate total area untuk bricks
        total_width = cols * (BRICK_WIDTH + BRICK_PADDING) - BRICK_PADDING
        start_x = (SCREEN_WIDTH - total_width) // 2
        
        for row in range(rows):
            for col in range(cols):
                x = start_x + col * (BRICK_WIDTH + BRICK_PADDING)
                y = 100 + row * (BRICK_HEIGHT + BRICK_PADDING)
                self.bricks.append(Brick(x, y))
                
    def handle_events(self):
        """Handle semua event"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
                
            if event.type == pygame.KEYDOWN:
                self.handle_keydown(event)
                
            if event.type == pygame.KEYUP:
                self.handle_keyup(event)
                
            if event.type == pygame.MOUSEBUTTONDOWN:
                self.handle_mouse_click(event.pos)
                
    def handle_keydown(self, event):
        """Handle key press"""
        # Player 1 controls (arrow keys)
        if event.key == pygame.K_LEFT:
            self.paddle1.direction = -1
        elif event.key == pygame.K_RIGHT:
            self.paddle1.direction = 1
            
        # Player 2 controls (A and D)
        if self.game_mode == 2 and self.paddle2:
            if event.key == pygame.K_a:
                self.paddle2.direction = -1
            elif event.key == pygame.K_d:
                self.paddle2.direction = 1
                
    def handle_keyup(self, event):
        """Handle key release"""
        # Player 1 controls
        if event.key in [pygame.K_LEFT, pygame.K_RIGHT]:
            self.paddle1.direction = 0
            
        # Player 2 controls
        if self.game_mode == 2 and self.paddle2:
            if event.key in [pygame.K_a, pygame.K_d]:
                self.paddle2.direction = 0
                
    def handle_mouse_click(self, pos):
        """Handle mouse click untuk buttons"""
        if self.game_state == "menu":
            if self.buttons['single'].is_clicked(pos):
                self.game_mode = 1
                self.buttons['single'].color = COLORS['cream_dark']
                self.buttons['multi'].color = COLORS['cream']
            elif self.buttons['multi'].is_clicked(pos):
                self.game_mode = 2
                self.buttons['single'].color = COLORS['cream']
                self.buttons['multi'].color = COLORS['cream_dark']
            elif self.buttons['start'].is_clicked(pos):
                self.start_game()
            elif self.buttons['exit'].is_clicked(pos):
                pygame.quit()
                sys.exit()
                
        elif self.game_state == "level_complete":
            if self.buttons['next'].is_clicked(pos):
                self.next_level()
            elif self.buttons['menu'].is_clicked(pos):
                self.game_state = "menu"
                
        elif self.game_state == "game_over":
            if self.buttons['retry'].is_clicked(pos):
                self.retry_level()
            elif self.buttons['menu'].is_clicked(pos):
                self.game_state = "menu"
                
    def start_game(self):
        """Memulai game"""
        self.game_state = "playing"
        self.level = 1
        self.score = 0
        self.lives = 3
        self.ball_speed = 5
        self.init_game()
        
    def next_level(self):
        """Lanjut ke level berikutnya"""
        self.level += 1
        self.ball_speed = min(self.ball_speed + 0.5, 10)
        self.lives = 3  # Reset lives setiap level
        self.game_state = "playing"
        self.init_game()
        
    def retry_level(self):
        """Coba level yang sama"""
        self.lives = 3
        self.score = max(0, self.score - 500)  # Penalty
        self.game_state = "playing"
        self.init_game()
        
    def update(self):
        """Update game logic"""
        if self.game_state != "playing":
            return
            
        # Update game time
        self.game_time = (pygame.time.get_ticks() - self.start_time) // 1000
        
        # Update paddles
        self.paddle1.update()
        if self.paddle2:
            self.paddle2.update()
            
        # Update balls
        for ball in self.balls[:]:
            if not ball.active:
                self.balls.remove(ball)
                continue
                
            ball.update()
            
            # Check paddle collision
            self.check_paddle_collision(ball, self.paddle1)
            if self.paddle2:
                self.check_paddle_collision(ball, self.paddle2)
                
            # Check brick collision
            self.check_brick_collision(ball)
            
            # Check jika bola keluar layar
            if ball.y - ball.radius > SCREEN_HEIGHT:
                ball.active = False
                
        # Update powerups
        for powerup in self.powerups[:]:
            if not powerup.active:
                self.powerups.remove(powerup)
                continue
                
            powerup.update()
            
            # Check collision dengan paddle
            if self.check_powerup_collision(powerup, self.paddle1):
                self.apply_powerup(powerup.type)
                powerup.active = False
            elif self.paddle2 and self.check_powerup_collision(powerup, self.paddle2):
                self.apply_powerup(powerup.type)
                powerup.active = False
                
        # Check game conditions
        self.check_game_conditions()
        
    def check_paddle_collision(self, ball, paddle):
        """Check collision antara bola dan paddle"""
        if (ball.x + ball.radius > paddle.rect.left and
            ball.x - ball.radius < paddle.rect.right and
            ball.y + ball.radius > paddle.rect.top and
            ball.y - ball.radius < paddle.rect.bottom):
            
            # Calculate bounce angle
            relative_x = (ball.x - paddle.rect.centerx) / (paddle.rect.width / 2)
            max_bounce_angle = math.pi / 3  # 60 degrees
            bounce_angle = relative_x * max_bounce_angle
            
            # Update ball direction
            ball.dx = math.sin(bounce_angle) * ball.speed
            ball.dy = -abs(math.cos(bounce_angle) * ball.speed)
            
            # Add slight randomness
            ball.dx += (random.random() - 0.5) * 0.5
            
    def check_brick_collision(self, ball):
        """Check collision antara bola dan bata"""
        for brick in self.bricks:
            if not brick.visible:
                continue
                
            if (ball.x + ball.radius > brick.rect.left and
                ball.x - ball.radius < brick.rect.right and
                ball.y + ball.radius > brick.rect.top and
                ball.y - ball.radius < brick.rect.bottom):
                
                # Hit brick
                if brick.hit():
                    brick.visible = False
                    self.score += 100 * self.level
                    
                    # 10% chance untuk spawn power-up
                    if random.random() < 0.1:
                        power_type = random.choice(['3x', 'slow', 'fast'])
                        self.powerups.append(
                            PowerUp(brick.rect.centerx - POWERUP_SIZE // 2,
                                   brick.rect.centery - POWERUP_SIZE // 2,
                                   power_type)
                        )
                
                # Bounce ball
                # Check dari sisi mana collision terjadi
                if (ball.x + ball.radius >= brick.rect.left and 
                    ball.x - ball.radius < brick.rect.left) or \
                   (ball.x - ball.radius <= brick.rect.right and 
                    ball.x + ball.radius > brick.rect.right):
                    ball.dx = -ball.dx
                    
                if (ball.y + ball.radius >= brick.rect.top and 
                    ball.y - ball.radius < brick.rect.top) or \
                   (ball.y - ball.radius <= brick.rect.bottom and 
                    ball.y + ball.radius > brick.rect.bottom):
                    ball.dy = -ball.dy
                    
                # Add slight randomness
                ball.dx += (random.random() - 0.5) * 0.2
                break
                
    def check_powerup_collision(self, powerup, paddle):
        """Check collision antara power-up dan paddle"""
        return powerup.rect.colliderect(paddle.rect)
        
    def apply_powerup(self, power_type):
        """Terapkan efek power-up"""
        if power_type == '3x':
            # Create 2 new balls
            for _ in range(2):
                new_ball = Ball(self.balls[0].x, self.balls[0].y)
                new_ball.dx = (random.random() - 0.5) * self.ball_speed * 2
                new_ball.dy = -abs((random.random() - 0.5) * self.ball_speed * 2)
                self.balls.append(new_ball)
                
        elif power_type == 'slow':
            for ball in self.balls:
                ball.speed_multiplier = 0.7
                ball.effect_timer = 5 * FPS  # 5 seconds
                
        elif power_type == 'fast':
            for ball in self.balls:
                ball.speed_multiplier = 1.3
                ball.effect_timer = 5 * FPS  # 5 seconds
                
    def check_game_conditions(self):
        """Check kondisi game"""
        # Check jika semua bola hilang
        active_balls = [ball for ball in self.balls if ball.active]
        if not active_balls:
            self.lives -= 1
            if self.lives <= 0:
                self.game_over()
            else:
                # Reset ball
                self.balls = [Ball(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)]
                
        # Check jika semua bata hancur
        remaining_bricks = sum(1 for brick in self.bricks if brick.visible)
        if remaining_bricks == 0:
            self.level_complete()
            
    def level_complete(self):
        """Level selesai"""
        self.game_state = "level_complete"
        
        # Calculate bonus score
        time_bonus = max(0, 5000 - self.game_time * 10)
        level_bonus = self.level * 500
        self.score += int(time_bonus + level_bonus)
        
    def game_over(self):
        """Game over"""
        self.game_state = "game_over"
        
    def draw_background(self):
        """Draw background dengan pattern"""
        self.screen.fill(COLORS['background'])
        
        # Draw subtle grid pattern
        for x in range(0, SCREEN_WIDTH, 40):
            pygame.draw.line(self.screen, (216, 199, 176, 50), 
                           (x, 0), (x, SCREEN_HEIGHT), 1)
        for y in range(0, SCREEN_HEIGHT, 40):
            pygame.draw.line(self.screen, (216, 199, 176, 50), 
                           (0, y), (SCREEN_WIDTH, y), 1)
            
    def draw_menu(self):
        """Draw menu screen"""
        self.draw_background()
        
        # Title
        title = self.title_font.render("BRICK BREAKER SANTEI", True, COLORS['cream'])
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, 150))
        self.screen.blit(title, title_rect)
        
        # Subtitle
        subtitle = self.subtitle_font.render("Santai saja, nikmati permainannya...", 
                                           True, COLORS['brown_light'])
        subtitle_rect = subtitle.get_rect(center=(SCREEN_WIDTH // 2, 220))
        self.screen.blit(subtitle, subtitle_rect)
        
        # Mode selection
        mode_text = self.font.render("PILIH MODE PERMAINAN", True, COLORS['brown'])
        mode_rect = mode_text.get_rect(center=(SCREEN_WIDTH // 2, 280))
        self.screen.blit(mode_text, mode_rect)
        
        # Draw mode buttons
        self.buttons['single'].draw(self.screen)
        self.buttons['multi'].draw(self.screen)
        
        # Draw start and exit buttons
        self.buttons['start'].draw(self.screen)
        self.buttons['exit'].draw(self.screen)
        
        # Draw controls info
        controls_y = 550
        controls = [
            "KONTROL:",
            "• Player 1: ← → (panah kiri/kanan)",
            "• Player 2: A D (hanya mode 2 player)"
        ]
        
        for i, text in enumerate(controls):
            control_text = self.font.render(text, True, COLORS['brown_light'])
            self.screen.blit(control_text, (SCREEN_WIDTH // 2 - 200, controls_y + i * 30))
            
    def draw_playing(self):
        """Draw game screen saat bermain"""
        self.draw_background()
        
        # Draw game objects
        self.paddle1.draw(self.screen)
        if self.paddle2:
            self.paddle2.draw(self.screen)
            
        for ball in self.balls:
            ball.draw(self.screen)
            
        for brick in self.bricks:
            brick.draw(self.screen)
            
        for powerup in self.powerups:
            powerup.draw(self.screen)
            
        # Draw HUD
        self.draw_hud()
        
    def draw_hud(self):
        """Draw Heads-Up Display"""
        # Panel info
        panel_rect = pygame.Rect(20, 20, 250, 150)
        pygame.draw.rect(self.screen, COLORS['brick'], panel_rect, border_radius=10)
        pygame.draw.rect(self.screen, COLORS['white'], panel_rect.inflate(-4, -4), border_radius=10)
        
        # Game info
        info = [
            f"Level: {self.level}",
            f"Skor: {self.score}",
            f"Nyawa: {self.lives}",
            f"Bola: {len([b for b in self.balls if b.active])}",
            f"Waktu: {self.game_time}s"
        ]
        
        for i, text in enumerate(info):
            text_surf = self.font.render(text, True, COLORS['brown'])
            self.screen.blit(text_surf, (40, 40 + i * 25))
            
        # Mode indicator
        mode_text = "1 PLAYER" if self.game_mode == 1 else "2 PLAYERS"
        mode_surf = self.font.render(mode_text, True, COLORS['cream_dark'])
        mode_rect = mode_surf.get_rect(topright=(SCREEN_WIDTH - 20, 20))
        self.screen.blit(mode_surf, mode_rect)
        
    def draw_level_complete(self):
        """Draw level complete screen"""
        self.draw_background()
        
        # Message box
        box_width, box_height = 600, 400
        box_rect = pygame.Rect((SCREEN_WIDTH - box_width) // 2,
                              (SCREEN_HEIGHT - box_height) // 2,
                              box_width, box_height)
        
        pygame.draw.rect(self.screen, COLORS['brick'], box_rect, border_radius=20)
        pygame.draw.rect(self.screen, COLORS['white'], box_rect.inflate(-8, -8), border_radius=20)
        
        # Title
        title = self.title_font.render("LEVEL COMPLETE!", True, COLORS['cream_dark'])
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, box_rect.top + 80))
        self.screen.blit(title, title_rect)
        
        # Subtitle
        subtitle = self.subtitle_font.render("Selamat! Level berikutnya menanti...", 
                                           True, COLORS['brown_light'])
        subtitle_rect = subtitle.get_rect(center=(SCREEN_WIDTH // 2, box_rect.top + 140))
        self.screen.blit(subtitle, subtitle_rect)
        
        # Stats
        stats_y = box_rect.top + 200
        stats = [
            f"Level: {self.level}",
            f"Skor: {self.score}",
            f"Waktu: {self.game_time} detik",
            f"Level Berikutnya: {self.level + 1}"
        ]
        
        for i, text in enumerate(stats):
            stat_text = self.font.render(text, True, COLORS['brown'])
            stat_rect = stat_text.get_rect(center=(SCREEN_WIDTH // 2, stats_y + i * 40))
            self.screen.blit(stat_text, stat_rect)
            
        # Buttons
        self.buttons['next'].draw(self.screen)
        self.buttons['menu'].draw(self.screen)
        
    def draw_game_over(self):
        """Draw game over screen"""
        self.draw_background()
        
        # Message box
        box_width, box_height = 600, 400
        box_rect = pygame.Rect((SCREEN_WIDTH - box_width) // 2,
                              (SCREEN_HEIGHT - box_height) // 2,
                              box_width, box_height)
        
        pygame.draw.rect(self.screen, COLORS['brick'], box_rect, border_radius=20)
        pygame.draw.rect(self.screen, COLORS['white'], box_rect.inflate(-8, -8), border_radius=20)
        
        # Title
        title = self.title_font.render("GAME OVER", True, COLORS['powerup_fast'])
        title_rect = title.get_rect(center=(SCREEN_WIDTH // 2, box_rect.top + 80))
        self.screen.blit(title, title_rect)
        
        # Subtitle
        subtitle = self.subtitle_font.render("Coba lagi untuk skor lebih tinggi!", 
                                           True, COLORS['brown_light'])
        subtitle_rect = subtitle.get_rect(center=(SCREEN_WIDTH // 2, box_rect.top + 140))
        self.screen.blit(subtitle, subtitle_rect)
        
        # Stats
        stats_y = box_rect.top + 200
        stats = [
            f"Level Tercapai: {self.level}",
            f"Skor Akhir: {self.score}",
            f"Waktu Bermain: {self.game_time} detik"
        ]
        
        for i, text in enumerate(stats):
            stat_text = self.font.render(text, True, COLORS['brown'])
            stat_rect = stat_text.get_rect(center=(SCREEN_WIDTH // 2, stats_y + i * 40))
            self.screen.blit(stat_text, stat_rect)
            
        # Buttons
        self.buttons['retry'].draw(self.screen)
        self.buttons['menu'].draw(self.screen)
        
    def draw(self):
        """Draw everything berdasarkan game state"""
        if self.game_state == "menu":
            self.draw_menu()
        elif self.game_state == "playing":
            self.draw_playing()
        elif self.game_state == "level_complete":
            self.draw_level_complete()
        elif self.game_state == "game_over":
            self.draw_game_over()
            
        pygame.display.flip()
        
    def run(self):
        """Main game loop"""
        while True:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)

# Jalankan game
if __name__ == "__main__":
    game = Game()
    game.run()