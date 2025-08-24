import pygame
import time
import random
import copy

# ---------------- Sudoku Üretimi ----------------
def pattern(r, c):
    return (3*(r%3) + r//3 + c) % 9

def shuffle(s):
    return random.sample(s, len(s))

def generate_solved_board():
    base = range(3)
    rows = [g*3 + r for g in shuffle(base) for r in shuffle(base)]
    cols = [g*3 + c for g in shuffle(base) for c in shuffle(base)]
    nums = shuffle(range(1,10))
    board = [[nums[pattern(r,c)] for c in cols] for r in rows]
    return board

def valid(board, num, pos):
    row, col = pos
    for i in range(9):
        if board[row][i] == num and i != col: return False
        if board[i][col] == num and i != row: return False
    box_x = col // 3
    box_y = row // 3
    for i in range(box_y*3, box_y*3+3):
        for j in range(box_x*3, box_x*3+3):
            if board[i][j] == num and (i,j) != pos: return False
    # Satırda üçlü tekrar
    for i in range(max(0, col-2), min(7, col+1)):
        if board[row][i:i+3] == [num]*3: return False
    # Sütunda üçlü tekrar
    for i in range(max(0, row-2), min(7, row+1)):
        if board[i][col] == board[i+1][col] == board[i+2][col] == num: return False
    return True

def find_empty(board):
    for i in range(9):
        for j in range(9):
            if board[i][j] == 0:
                return (i,j)
    return None

def solve_board(board):
    empty = find_empty(board)
    if not empty:
        return True
    row, col = empty
    for i in range(1,10):
        if valid(board, i, (row,col)):
            board[row][col] = i
            if solve_board(board):
                return True
            board[row][col] = 0
    return False

def generate_sudoku():
    board = generate_solved_board()
    solved = copy.deepcopy(board)
    empties = random.randint(40,50)
    attempts = 0
    while empties > 0 and attempts < 200:
        i, j = random.randint(0,8), random.randint(0,8)
        if board[i][j] != 0:
            backup = board[i][j]
            board[i][j] = 0
            temp = copy.deepcopy(board)
            if not solve_board(temp):
                board[i][j] = backup
            else:
                empties -= 1
        attempts += 1
    return board, solved

# ---------------- Pygame Ayarları ----------------
pygame.init()
WIDTH, HEIGHT = 540, 600
WIN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Profesyonel Sudoku")
FONT = pygame.font.SysFont("comicsans", 40)
SMALL_FONT = pygame.font.SysFont("comicsans", 20)
FPS = 60

WHITE = (255,255,255)
BLACK = (0,0,0)
RED = (255,0,0)
BLUE = (0,0,255)
GREEN = (0,150,0)

# ---------------- Sudoku Oyunu ----------------
class SudokuGame:
    def __init__(self, empties=45):
        self.board, self.solved_board = generate_sudoku()
        self.user_inputs = set()
        self.selected = None
        self.running = True
        self.start_time = time.time()
        self.finished = False
        self.flash_wrong = None
        self.flash_wrong_timer = 0
        self.flash_wrong_cells = []
        self.history = []

    def draw(self):
        WIN.fill(WHITE)
        gap = WIDTH // 9
        # Grid çizgileri
        for i in range(10):
            thick = 4 if i % 3 == 0 else 1
            pygame.draw.line(WIN, BLACK, (0, i*gap), (WIDTH, i*gap), thick)
            pygame.draw.line(WIN, BLACK, (i*gap, 0), (i*gap, WIDTH), thick)

        # Sayıları çiz
        for i in range(9):
            for j in range(9):
                num = self.board[i][j]
                if num != 0:
                    if (i,j) in self.user_inputs or self.flash_wrong == (i,j) or (i,j) in self.flash_wrong_cells:
                        color = RED
                    else:
                        color = BLACK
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
        self.flash_wrong_cells = []

    def place_number(self, num):
        if self.selected and num in range(1, 10):
            row, col = self.selected
            self.history.append((row,col,self.board[row][col]))
            self.board[row][col] = num
            self.user_inputs.add((row,col))
            if not valid(self.board, num, (row, col)):
                if (row, col) not in self.flash_wrong_cells:
                    self.flash_wrong_cells.append((row, col))
            else:
                if (row, col) in self.flash_wrong_cells:
                    self.flash_wrong_cells.remove((row, col))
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
            self.history.append((row,col,self.board[row][col]))
            self.board[row][col] = self.solved_board[row][col]
            if (row,col) in self.user_inputs:
                self.user_inputs.remove((row,col))
            self.flash_wrong_cells = []

    def show_wrong(self):
        wrong_cells = []
        for i in range(9):
            for j in range(9):
                if self.board[i][j]!=0 and self.board[i][j]!=self.solved_board[i][j]:
                    wrong_cells.append((i,j))
        self.flash_wrong_cells = wrong_cells

    def is_sudoku_complete(self):
        for i in range(9):
            for j in range(9):
                if self.board[i][j] == 0 or not valid(self.board, self.board[i][j], (i,j)):
                    return False
        return True

# ---------------- Zorluk Seçimi ----------------
def choose_difficulty():
    print("Zorluk seviyesi seçin: 1 = Kolay | 2 = Orta | 3 = Zor")
    while True:
        choice = input("Seçiminiz (1/2/3): ")
        if choice in ['1','2','3']:
            if choice == '1': return 35
            if choice == '2': return 45
            if choice == '3': return 55
        print("Lütfen geçerli bir seçenek girin.")

# ---------------- Main Döngü ----------------
def main():
    clock = pygame.time.Clock()
    empties = choose_difficulty()
    game = SudokuGame(empties)

    while game.running:
        clock.tick(FPS)
        game.draw()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                game.running = False
            if event.type == pygame.MOUSEBUTTONDOWN:
                x, y = pygame.mouse.get_pos()
                if y < WIDTH:
                    row, col = y // (WIDTH//9), x // (WIDTH//9)
                    game.select(row, col)
            if event.type == pygame.KEYDOWN:
                if event.unicode.isdigit() and int(event.unicode) in range(1,10):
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

if __name__=="__main__":
    main()
