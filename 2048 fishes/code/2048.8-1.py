import json
import random
import tkinter as tk
from pathlib import Path

SAVE_FILE = 'best_score_2048.json'
BASE_DIR = Path(__file__).resolve().parent
IMAGE_DIR = BASE_DIR.parent / 'assets'
# Значение, на котором выводится экран победы
WIN_CODE = 2048

# Размер плитки (картинки в assets должны быть 100х100)
TILE_PX = 100
PADDING = 5 # Отступ между плитками

class Game2048:
    def __init__(self, root):
        self.root = root
        self.root.title('2 0 4 8')
        self.root.resizable(False, False)
        # Фиксируем окно ровно 500x684
        self.root.geometry('500x684')

        # --- 1. ЗАДНИЙ ФОН ---
        self.bg_image = None
        bg_path = None
        if IMAGE_DIR.exists():
            for f in IMAGE_DIR.iterdir():
                if f.is_file() and 'background' in f.name.lower() and f.suffix.lower() == '.png':
                    bg_path = f
                    break
        if bg_path:
            try:
                self.bg_image = tk.PhotoImage(file=str(bg_path))
                self.bg_label = tk.Label(self.root, image=self.bg_image)
                self.bg_label.place(x=0, y=0) 
            except Exception as e:
                print(f"Ошибка фона: {e}")
                self.root.configure(bg='#F5C585')
        else:
            self.root.configure(bg='#F5C585')

        # --- 2. ТЕКСТ В ЖЁЛТЫХ ОКОШКАХ ---
        # y=60 поднимает текст ровно в середину жёлтого прямоугольника
        self.best_label = tk.Label(self.root, text=f'Рекорд: {self.best_score if hasattr(self, "best_score") else self.load_best_score()}',
                                   font=('Courier New', 12, 'bold'), bg='#fffcc7', fg='#8F7A66')
        self.best_label.place(x=100, y=45, anchor='center')

        self.score_label = tk.Label(self.root, text='Счёт: 0',
                                    font=('Courier New', 12, 'bold'), bg='#fffcc7', fg='#8F7A66')
        self.score_label.place(x=400, y=45, anchor='center')

        self.hint_label = tk.Label(
            self.root,
            text='   Накорми кота как можно большим количеством рыбок!    ',
            font=('Courier New', 11, 'bold'), fg='#8F7A66', bg='#FFDEB6',
        )
        self.hint_label.place(x=250, y=100, anchor='center')

        # --- 3. ИГРОВАЯ ЛОГИКА ---
        self.grid = [[0] * 4 for _ in range(4)]
        self.score = 0
        self.best_score = self.load_best_score()
        self.game_over = False
        self.win_shown = False
        self.overlay = None
        self.tiles = []
        self.tile_images = {}
        self._load_tile_images()

        # --- 4. ХОЛСТ ДЛЯ СЕТКИ ---
        # Размер холста: 4 плитки по 80 + 5 отступов * 5 = 320 + 25 = 345
        self.board_size = (TILE_PX * 4) + (PADDING * 5)
        self.canvas = tk.Canvas(self.root, width=self.board_size, height=self.board_size,
                                bg='#F5C585', highlightthickness=0)
        # Размещаем по центру экрана
        self.canvas.place(x=250, y=340, anchor='center')

        # --- 5. КНОПКА ПЕРЕЗАПУСКА ---
        self.restart_btn = tk.Button(
            self.root, text='Перезапуск', font=('Courier New', 12, 'bold'),
            command=self.restart, bg='#F5C585', fg='white',
            relief='flat', padx=15, pady=5,
        )
        self.restart_btn.place(x=250, y=640, anchor='center')

    def _load_tile_images(self):
        win_path = IMAGE_DIR / 'gamewinTrue.png'
        if win_path.exists():
            self.game_win_image = tk.PhotoImage(file=str(win_path))
        if not IMAGE_DIR.exists():
            return
        for path in IMAGE_DIR.glob('*.png'):
            try:
                value = int(path.stem)
            except ValueError:
                continue
            try:
                img = tk.PhotoImage(file=str(path))
                self.tile_images[value] = img
            except Exception as e:
                pass
        go_path = IMAGE_DIR / 'gameover.png'
        if go_path.exists():
            self.game_over_image = tk.PhotoImage(file=str(go_path))

            if getattr(self, 'game_win_image', None) and self.game_win_image.width() > 0:
                z = max(1, round(self.game_over_image.width() / self.game_win_image.width()))
                self.game_win_image = self.game_win_image.zoom(z, z)

    def load_best_score(self):
        try:
            save_path = BASE_DIR / SAVE_FILE
            with open(save_path, 'r', encoding='utf-8') as f:
                return json.load(f).get('best', 0)
        except (FileNotFoundError, json.JSONDecodeError):
            return 0

    def save_best_score(self):
        save_path = BASE_DIR / SAVE_FILE
        with open(save_path, 'w', encoding='utf-8') as f:
            json.dump({'best': self.best_score}, f)

    def draw_grid(self):
        """Рисуем плитки на холсте (вызывается один раз)"""
        self.update_tiles()

    def spawn_tile(self):
        empty = [(i, j) for i in range(4) for j in range(4) if self.grid[i][j] == 0]
        if empty:
            i, j = random.choice(empty)
            self.grid[i][j] = 2 if random.random() < 0.85 else 4
            self.update_tiles()

    def update_tiles(self):
        """Перерисовываем холст с новыми плитками"""
        self.canvas.delete("all") # Очищаем холст
        
        for i in range(4):
            for j in range(4):
                v = self.grid[i][j]
                x = j * (TILE_PX + PADDING) + PADDING
                y = i * (TILE_PX + PADDING) + PADDING
                
                if v in self.tile_images:
                    # Рисуем картинку
                    self.canvas.create_image(x, y, anchor='nw', image=self.tile_images[v])
                else:
                    # Рисуем цветной квадрат с цифрой (если картинки нет)
                    self.canvas.create_rectangle(x, y, x + TILE_PX, y + TILE_PX, 
                                                 fill='#F5C585', outline='')
                    if v > 0:
                        self.canvas.create_text(x + TILE_PX/2, y + TILE_PX/2, 
                                                text=str(v), font=('Courier New', 24, 'bold'), fill='white')

    def update_score(self):
        if self.score > self.best_score:
            self.best_score = self.score
            self.save_best_score()
        
        self.score_label['text'] = f'Счёт: {self.score}'
        self.best_label['text'] = f'Рекорд: {self.best_score}'

    def key_pressed(self, event):
        if event.keysym.lower() == 'r':
            self.restart()
            return
        if self.game_over:
            return
        direction = {'Up': 'up', 'Down': 'down',
                     'Left': 'left', 'Right': 'right'}.get(event.keysym)
        if not direction:
            return
        changed = self.move(direction)
        if not changed:
            return
        self.spawn_tile()
        self.update_score()

        # Победа: собрана плитка 2048
        if not self.win_shown and any(v >= WIN_CODE for row in self.grid for v in row):
            self.show_game_win()
            return

        if self.is_game_over():
            self.show_game_over()

    def move(self, direction):
        if direction in ('up', 'down'):
            self.grid = list(map(list, zip(*self.grid)))
        changed = self.move_left() if direction in ('up', 'left') else self.move_right()
        if direction in ('up', 'down'):
            self.grid = list(map(list, zip(*self.grid)))
        return changed

    def move_left(self):
        moved = False
        for i in range(4):
            old = self.grid[i]
            row = [v for v in old if v != 0]
            merged = []
            j = 0
            while j < len(row):
                if j + 1 < len(row) and row[j] == row[j + 1]:
                    merged.append(row[j] * 2)
                    self.score += row[j] * 2
                    j += 2
                else:
                    merged.append(row[j])
                    j += 1
            merged += [0] * (4 - len(merged))
            if merged != old:
                moved = True
            self.grid[i] = merged
        return moved

    def move_right(self):
        moved = False
        for i in range(4):
            old = self.grid[i]
            row = [v for v in old if v != 0][::-1]
            merged = []
            j = 0
            while j < len(row):
                if j + 1 < len(row) and row[j] == row[j + 1]:
                    merged.append(row[j] * 2)
                    self.score += row[j] * 2
                    j += 2
                else:
                    merged.append(row[j])
                    j += 1
            merged += [0] * (4 - len(merged))
            merged = merged[::-1]
            if merged != old:
                moved = True
            self.grid[i] = merged
        return moved

    def is_game_over(self):
        for i in range(4):
            for j in range(4):
                if self.grid[i][j] == 0:
                    return False
        for i in range(4):
            for j in range(3):
                if self.grid[i][j] == self.grid[i][j + 1]:
                    return False
        for j in range(4):
            for i in range(3):
                if self.grid[i][j] == self.grid[i + 1][j]:
                    return False
        return True

    def show_game_over(self):
        self.game_over = True
        
        # Создаем Canvas на весь экран (размер окна)
        self.overlay = tk.Canvas(self.root, width=500, height=684, bg='#F5C585', highlightthickness=0)
        self.overlay.place(x=0, y=0)

        # 1. Рисуем картинку Game Over (по центру, чуть выше середины)
        if self.game_over_image:
            # Координаты (250, 250) - это центр картинки по X и Y
            self.overlay.create_image(250, 250, image=self.game_over_image)
        else:
            # Если картинки нет, просто пишем текст
            self.overlay.create_text(250, 250, text='GAME OVER', font=('Courier New', 40, 'bold'), fill='white')

        # 2. Пишем текст со счётом (ПОВЕРХ картинки)
        self.overlay.create_text(250, 430, text=f'Ваш счёт: {self.score}', 
                                 font=('Courier New', 24, 'bold'), fill='white')

        # 3. Ставим кнопку перезапуска (ПОВЕРХ картинки)
        # В Canvas нельзя просто положить кнопку, поэтому мы создаем её поверх Canvas через place
        self.overlay_btn = tk.Button(
            self.overlay, text='Начать заново', font=('Courier New', 16, 'bold'),
            command=self.restart, bg='#FDF1CC', fg='#8F7A66', relief='flat',
            padx=20, pady=10
        )
        self.overlay_btn.place(x=250, y=520, anchor='center')

        self.root.focus_set()

    def show_game_win(self):
        self.win_shown = True
        self.game_over = True

        self.overlay = tk.Canvas(self.root, width=500, height=684, bg='#F5C585', highlightthickness=0)
        self.overlay.place(x=0, y=0)

        # Картинка победы по центру
        if getattr(self, 'game_win_image', None):
            self.overlay.create_image(250, 250, image=self.game_win_image)
        else:
            self.overlay.create_text(250, 250, text='ПОБЕДА!',
                                     font=('Courier New', 40, 'bold'), fill='white')

        self.overlay.create_text(250, 430, text='Поздравляем! Вы выиграли!',
                                 font=('Courier New', 24, 'bold'), fill='#8F7A66')
        self.overlay.create_text(250, 470, text=f'Ваш счёт: {self.score}',
                                 font=('Courier New', 24, 'bold'), fill='#8F7A66')

        self.overlay_btn = tk.Button(
            self.overlay, text='Начать заново', font=('Courier New', 16, 'bold'),
            command=self.restart, bg='#FDF1CC', fg='#8F7A66', relief='flat',
            padx=20, pady=10
        )
        self.overlay_btn.place(x=250, y=520, anchor='center')

        self.root.focus_set()

    def restart(self):
        self.grid = [[0] * 4 for _ in range(4)]
        self.score = 0
        self.game_over = False
        self.win_shown = False
        
        # Уничтожаем оверлей и кнопку, если они есть
        if self.overlay is not None:
            self.overlay.destroy() # <--- Вот это удаляет холст с экрана
            self.overlay = None
            
        if hasattr(self, 'overlay_btn') and self.overlay_btn is not None:
            self.overlay_btn.destroy()
            self.overlay_btn = None

        self.spawn_tile()
        self.spawn_tile()
        self.update_score()


if __name__ == '__main__':
    root = tk.Tk()
    game = Game2048(root)
    game.draw_grid()
    game.spawn_tile()
    game.spawn_tile()
    root.bind('<Key>', game.key_pressed)
    root.focus_force()
    root.mainloop()