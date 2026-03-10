"""
Tetris Game in Python using Pygame
"""
import pygame
import random
import os

# Game configuration
SCREEN_WIDTH = 300
SCREEN_HEIGHT = 600
BLOCK_SIZE = 20
COLUMNS = SCREEN_WIDTH // BLOCK_SIZE
ROWS = SCREEN_HEIGHT // BLOCK_SIZE
FPS = 60
 
# Tetromino shapes
SHAPES = [
    [[1, 1, 1, 1]],  # I
    [[1, 1], [1, 1]],  # O
    [[0, 1, 0], [1, 1, 1]],  # T
    [[1, 0, 0], [1, 1, 1]],  # J
    [[0, 0, 1], [1, 1, 1]],  # L
    [[1, 1, 0], [0, 1, 1]],  # S
    [[0, 1, 1], [1, 1, 0]],  # Z
]
COLORS = [
    (0, 255, 255), (255, 255, 0), (128, 0, 128),
    (0, 0, 255), (255, 165, 0), (0, 255, 0), (255, 0, 0)
]

def rotate(shape):
    return [list(row) for row in zip(*shape[::-1])]

class Tetromino:
    def __init__(self, x, y, shape, color):
        self.x = x
        self.y = y
        self.shape = shape
        self.color = color

    def rotate(self):
        self.shape = rotate(self.shape)

class Tetris:
    def __init__(self):
        self.board = [[(0, (0, 0, 0)) for _ in range(COLUMNS)] for _ in range(ROWS)]
        self.score = 0
        self.game_over = False
        self.spawn()

    def spawn(self):
        idx = random.randint(0, len(SHAPES) - 1)
        shape = SHAPES[idx]
        color = COLORS[idx]
        self.current = Tetromino(COLUMNS // 2 - len(shape[0]) // 2, 0, shape, color)
        if self.collision(self.current, dx=0, dy=0):
            self.game_over = True

    def collision(self, tetro, dx, dy, shape=None):
        shape = shape or tetro.shape
        for y, row in enumerate(shape):
            for x, cell in enumerate(row):
                if cell:
                    nx, ny = tetro.x + x + dx, tetro.y + y + dy
                    if nx < 0 or nx >= COLUMNS or ny >= ROWS:
                        return True
                    if ny >= 0 and self.board[ny][nx][0]:
                        return True
        return False

    def clear_lines(self, screen=None):
        # Find completed lines
        completed = [i for i, row in enumerate(self.board) if all(cell[0] for cell in row)]
        if completed and screen is not None:
            # Animate flashing lines
            for _ in range(4):
                for i in completed:
                    for x in range(COLUMNS):
                        pygame.draw.rect(screen, (255, 255, 255), (x * BLOCK_SIZE, i * BLOCK_SIZE, BLOCK_SIZE, BLOCK_SIZE))
                pygame.display.flip()
                pygame.time.wait(80)
                for i in completed:
                    for x in range(COLUMNS):
                        pygame.draw.rect(screen, (0, 0, 0), (x * BLOCK_SIZE, i * BLOCK_SIZE, BLOCK_SIZE, BLOCK_SIZE))
                pygame.display.flip()
                pygame.time.wait(80)
        # Remove completed lines
        new_board = [row for row in self.board if not all(cell[0] for cell in row)]
        lines_cleared = ROWS - len(new_board)
        self.score += lines_cleared * 100
        for _ in range(lines_cleared):
            new_board.insert(0, [(0, (0, 0, 0)) for _ in range(COLUMNS)])
        self.board = new_board

    def freeze(self, screen=None):
        for y, row in enumerate(self.current.shape):
            for x, cell in enumerate(row):
                if cell:
                    nx, ny = self.current.x + x, self.current.y + y
                    if 0 <= ny < ROWS and 0 <= nx < COLUMNS:
                        self.board[ny][nx] = (1, self.current.color)
        self.clear_lines(screen)
        self.spawn()

    def drop(self, screen=None):
        while self.move(0, 1):
            pass
        self.freeze(screen)

    def step(self, screen=None):
        if not self.move(0, 1):
            self.freeze(screen)

    def move(self, dx, dy):
        if not self.collision(self.current, dx, dy):
            self.current.x += dx
            self.current.y += dy
            return True
        return False

    def rotate(self):
        new_shape = rotate(self.current.shape)
        if not self.collision(self.current, 0, 0, new_shape):
            self.current.shape = new_shape

    def draw(self, screen):
        screen.fill((0, 0, 0))
        # Draw board
        for y, row in enumerate(self.board):
            for x, (filled, color) in enumerate(row):
                if filled:
                    pygame.draw.rect(screen, color, (x * BLOCK_SIZE, y * BLOCK_SIZE, BLOCK_SIZE, BLOCK_SIZE))
        # Draw current tetromino
        for y, row in enumerate(self.current.shape):
            for x, cell in enumerate(row):
                if cell:
                    nx, ny = self.current.x + x, self.current.y + y
                    if ny >= 0:
                        pygame.draw.rect(screen, self.current.color, (nx * BLOCK_SIZE, ny * BLOCK_SIZE, BLOCK_SIZE, BLOCK_SIZE))
        # Draw grid
        for x in range(COLUMNS):
            pygame.draw.line(screen, (40, 40, 40), (x * BLOCK_SIZE, 0), (x * BLOCK_SIZE, SCREEN_HEIGHT))
        for y in range(ROWS):
            pygame.draw.line(screen, (40, 40, 40), (0, y * BLOCK_SIZE), (SCREEN_WIDTH, y * BLOCK_SIZE))
        # Draw score
        font = pygame.font.SysFont('Arial', 24)
        score_surf = font.render(f'Score: {self.score}', True, (255, 255, 255))
        screen.blit(score_surf, (10, 10))
        if self.game_over:
            go_surf = font.render('GAME OVER', True, (255, 0, 0))
            screen.blit(go_surf, (SCREEN_WIDTH // 2 - go_surf.get_width() // 2, SCREEN_HEIGHT // 2))

def get_music_files():
    # Return a list of mp3 files in the root directory
    return [f for f in os.listdir('.') if f.lower().endswith('.mp3')]

def main():
    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption('Tetris')
    clock = pygame.time.Clock()
    game = Tetris()
    fall_event = pygame.USEREVENT + 1
    pygame.time.set_timer(fall_event, 500)

    # Load and play all mp3 files in a loop
    try:
        pygame.mixer.init()
        music_files = get_music_files()
        if music_files:
            current_track = 0
            pygame.mixer.music.load(music_files[current_track])
            pygame.mixer.music.play()
        else:
            print("No mp3 files found in the root folder.")
    except Exception as e:
        print("Music could not be loaded:", e)

    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                if not game.game_over:
                    if event.key == pygame.K_LEFT:
                        game.move(-1, 0)
                    elif event.key == pygame.K_RIGHT:
                        game.move(1, 0)
                    elif event.key == pygame.K_DOWN:
                        game.move(0, 1)
                    elif event.key == pygame.K_UP:
                        game.rotate()
                    elif event.key == pygame.K_SPACE:
                        game.drop(screen)
                else:
                    if event.key == pygame.K_r:
                        game.__init__()
            elif event.type == fall_event and not game.game_over:
                game.step(screen)
        # Check if music finished and play next
        if pygame.mixer.get_init() and not pygame.mixer.music.get_busy() and 'music_files' in locals() and music_files:
            current_track = (current_track + 1) % len(music_files)
            pygame.mixer.music.load(music_files[current_track])
            pygame.mixer.music.play()
        game.draw(screen)
        pygame.display.flip()
        clock.tick(FPS)
    pygame.quit()

if __name__ == '__main__':
    main()
