import pygame
import time
import random

# Sudoku çözüm ve board üretme
def pattern(r, c): return (3*(r%3)+r//3+c)%9
def shuffle(s): return random.sample(s,len(s))

def generate_sudoku(empties=45):
    base  = range(9)
    rows  = [g*3 + r for g in shuffle(base) for r in shuffle(base)]
    cols  = [g*3 + c for g in shuffle(base) for c in shuffle(base)]
    nums  = shuffle(range(1,10))
    board = [[nums[pattern(r,c)] for c in cols] for r in rows]
    squares = 81
    for p in random.sample(range(squares), empties):
        board[p//9][p%9] = 0
    return board

# Pygame ayarları
pygame.init()
WIDTH, HEIGHT = 540, 600
WIN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Profesyonel Sudoku")
FONT = pygame.font.SysFont("comicsans", 40)
SMALL_FONT = pygame.font.SysFont("comicsans", 20)
FPS = 60

# Renkler
WHITE = (255,255,255)
BLACK = (0,0,0)
RED = (255,0,0)
BLUE = (0,0,255)
GRAY = (200,200,200)
GREEN = (0,150,0)
YELLOW = (255,200,0)

class SudokuGame:
    def __init__(self, empties=45):
        self.board = generate_sudoku(empties)
        self.selected = None
        self.running = True
        self.start_time = time.time()
        self.finished = False
        self.solved_board = [row[:] for row in self.board]
        self.solve(self.solved_board)
        self.flash_wrong = None  # Yanlış giriş için hücre koordinatları
        self.flash_wrong_timer = 0
        self.flash_wrong_cells = []
        self.history = []  # Geri alma için geçmiş hamleler

    def draw(self):
        WIN.fill(WHITE)
        gap = WIDTH // 9

        # Grid çizgileri
        for i in range(10):
            thick = 4 if i%3==0 else 1
            pygame.draw.line(WIN, BLACK, (0,i*gap), (WIDTH, i*gap), thick)
            pygame.draw.line(WIN, BLACK, (i*gap,0), (i*gap, WIDTH), thick)

        # Sayıları çiz
        for i in range(9):
            for j in range(9):
                num = self.board[i][j]
                if num != 0:
                    if self.flash_wrong == (i,j) or (i,j) in self.flash_wrong_cells:
                        color = RED
                    else:
                        color = BLACK if num == self.solved_board[i][j] else RED
                    text = FONT.render(str(num), 1, color)
                    WIN.blit(text, (j*gap + (gap//2 - text.get_width()//2),
                                    i*gap + (gap//2 - text.get_height()//2)))

        # Seçili hücreyi vurgula
        if self.selected:
            pygame.draw.rect(WIN, BLUE, (self.selected[1]*gap, self.selected[0]*gap, gap, gap), 3)

        # Timer
        elapsed = round(time.time() - self.start_time)
        minutes = elapsed // 60
        seconds = elapsed % 60
        timer_text = SMALL_FONT.render(f"Süre: {minutes}:{seconds:02d}", 1, BLACK)
        WIN.blit(timer_text, (10, WIDTH + 10))

        # Menü
        menu_text = SMALL_FONT.render("R: Yeni Oyun | H: İpucu | S: Hataları Göster | U: Geri Al", 1, BLACK)
        WIN.blit(menu_text, (10, WIDTH + 30))

        pygame.display.update()

    def select(self, row, col):
        self.selected = (row, col)
        self.flash_wrong_cells = []  # Seçim değişince hataları temizle

    def place_number(self, num):
        if self.selected and num in range(1, 10):
            row, col = self.selected
            if self.board[row][col] == 0:
                if self.valid(self.board, num, (row,col)):
                    self.history.append((row,col,self.board[row][col]))  # Hamleyi kaydet
                    self.board[row][col] = num
                    self.flash_wrong = None
                else:
                    self.flash_wrong = (row,col)
                    self.flash_wrong_timer = pygame.time.get_ticks()
            if self.is_sudoku_complete():
                self.finished = True

    def undo(self):
        if self.history:
            row, col, val = self.history.pop()
            self.board[row][col] = val
            self.flash_wrong_cells = []

    def hint(self):
        if self.selected:
            row, col = self.selected
            if self.board[row][col] == 0:
                self.history.append((row,col,self.board[row][col]))
                self.board[row][col] = self.solved_board[row][col]
                self.flash_wrong_cells = []
                self.draw()

    def show_wrong(self):
        wrong_cells = []
        for i in range(9):
            for j in range(9):
                if self.board[i][j] != 0 and self.board[i][j] != self.solved_board[i][j]:
                    wrong_cells.append((i,j))
        self.flash_wrong_cells = wrong_cells
        self.draw()

    def is_sudoku_complete(self):
        # Tüm hücreler dolu mu?
        for i in range(9):
            for j in range(9):
                if self.board[i][j] == 0:
                    return False
                if not self.valid(self.board, self.board[i][j], (i, j)):
                    return False
        return True

    def solve(self, board):
        empty = self.find_empty(board)
        if not empty:
            return True
        row, col = empty
        for i in range(1,10):
            if self.valid(board, i, (row,col)):
                board[row][col] = i
                if self.solve(board):
                    return True
                board[row][col] = 0
        return False

    def valid(self, board, num, pos):
        row, col = pos
        for i in range(9):
            if board[row][i] == num and i != col:
                return False
            if board[i][col] == num and i != row:
                return False
        box_x = col//3
        box_y = row//3
        for i in range(box_y*3, box_y*3+3):
            for j in range(box_x*3, box_x*3+3):
                if board[i][j] == num and (i,j) != pos:
                    return False
        return True

    def find_empty(self, board):
        for i in range(9):
            for j in range(9):
                if board[i][j] == 0:
                    return (i,j)
        return None

def choose_difficulty():
    print("Zorluk seviyesi seçin: 1 = Kolay | 2 = Orta | 3 = Zor")
    while True:
        choice = input("Seçiminiz (1/2/3): ")
        if choice in ['1','2','3']:
            if choice == '1': return 35
            if choice == '2': return 45
            if choice == '3': return 55
        print("Lütfen geçerli bir seçenek girin.")

def main():
    clock = pygame.time.Clock()
    empties = choose_difficulty()
    game = SudokuGame(empties)

    while game.running:
        clock.tick(FPS)
        game.draw()

        # Yanlış animasyonu kontrolü
        if game.flash_wrong:
            if pygame.time.get_ticks() - game.flash_wrong_timer > 1000:
                game.flash_wrong = None

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                game.running = False
            if event.type == pygame.MOUSEBUTTONDOWN:
                x, y = pygame.mouse.get_pos()
                gap = WIDTH // 9
                if y < WIDTH:
                    row = y // gap
                    col = x // gap
                    game.select(row,col)
            if event.type == pygame.KEYDOWN:
                if event.unicode.isdigit() and int(event.unicode) in range(1, 10):
                    game.place_number(int(event.unicode))
                if event.key == pygame.K_r:
                    empties = choose_difficulty()
                    game = SudokuGame(empties)
                if event.key == pygame.K_h:
                    game.hint()
                if event.key == pygame.K_s:
                    game.show_wrong()
                if event.key == pygame.K_u:
                    game.undo()

        if game.finished:
            WIN.fill(WHITE)
            win_text = FONT.render("Tebrikler! Sudoku tamamlandı.", 1, GREEN)
            WIN.blit(win_text, (WIDTH//2 - win_text.get_width()//2, HEIGHT//2 - win_text.get_height()//2))
            pygame.display.update()

    pygame.quit()

if __name__ == "__main__":
    main()
