import json
import random
import tkinter as tk
from pathlib import Path

try:
    from PIL import Image, ImageTk
    PIL_AVAILABLE = True
except ImportError:
    PIL_AVAILABLE = False

SAVE_FILE = 'best_score_2048.json'
# Убедись, что путь к папке правильный
IMAGE_DIR = Path('C:/Users/Ваня/OneDrive/Рабочий стол/2048.files/assets')
TILE_PX = 100  # Размер картинок в пикселях


class Game2048:
    def __init__(self, root):
        self.root = root
        self.root.title('2 0 4 8')
        self.root.resizable(False, False)

        self.grid = [[0] * 4 for _ in range(4)]
        self.score = 0
        self.tiles = []
        self.best_score = self.load_best_score()
        self.game_over = False
        self.overlay = None

        self.tile_images = {}
        self._load_tile_images()

        # --- рамка-контейнер ---
        self.board = tk.Frame(self.root, bg='#BBADA0')
        self.board.pack(expand=True)

        self.score_label = tk.Label(
            self.board,
            text=f'Счёт: 0  Рекорд: {self.best_score}',
            font=('Helvetica', 16, 'bold'),
            bg='#BBADA0',
            fg='white',
            pady=8,
        )
        self.score_label.grid(row=0, column=0, columnspan=4, sticky='ew')

        # --- кнопка перезапуска ---
        self.restart_btn = tk.Button(
            self.board,
            text='Перезапуск',
            font=('Helvetica', 12),
            command=self.restart,
            bg='#8F7A66',
            fg='white',
            relief='flat',
            padx=10,
            pady=4,
        )
        self.restart_btn.grid(row=5, column=0, columnspan=4, pady=(10, 0))

        self.center_window()

    def _load_tile_images(self):
        if not IMAGE_DIR.exists():
            print(f'Папка не найдена: {IMAGE_DIR}')
            return
            
        if not PIL_AVAILABLE:
            print("ВНИМАНИЕ: Pillow не установлен! Картинки не загружены.")
            return

        for path in IMAGE_DIR.glob('*.png'):
            try:
                value = int(path.stem)
            except ValueError:
                continue
            
            try:
                # Используем RGBA для сохранения прозрачности
                img = Image.open(path).convert("RGBA")
                img = img.resize((TILE_PX, TILE_PX), Image.LANCZOS)
                self.tile_images[value] = ImageTk.PhotoImage(img)
                print(f'OK: {value} <- {path.name}')
            except Exception as e:
                print(f'Ошибка загрузки {path.name}: {e}')

        # Создаем пустую картинку для клеток без значений (ключ 0)
        # Используем RGBA, чтобы Tkinter не ругался
        empty_img = Image.new("RGBA", (TILE_PX, TILE_PX), "#CDC1B4")
        self.tile_images[0] = ImageTk.PhotoImage(empty_img)

    def center_window(self):
        """Центрирует окно с учётом реальных размеров контента и рамок Windows."""
        self.root.update_idletasks()

        win_w = self.root.winfo_width()
        win_h = self.root.winfo_height()

        frame_w = self.root.winfo_rootx() - self.root.winfo_x()
        frame_h = self.root.winfo_rooty() - self.root.winfo_y()

        total_w = win_w + 2 * frame_w
        total_h = win_h + frame_h + frame_w

        x = (self.root.winfo_screenwidth() - total_w) // 2
        y = (self.root.winfo_screenheight() - total_h) // 2

        self.root.geometry(f'+{x}+{y}')

    # --- рекорд между запусками ---
    def load_best_score(self):
        try:
            with open(SAVE_FILE, 'r', encoding='utf-8') as f:
                return json.load(f).get('best', 0)
        except (FileNotFoundError, json.JSONDecodeError):
            return 0

    def save_best_score(self):
        with open(SAVE_FILE, 'w', encoding='utf-8') as f:
            json.dump({'best': self.best_score}, f)

    def draw_grid(self):
        for i in range(4):
            row = []
            for j in range(4):
                # Убрали borderwidth и relief
                cell = tk.Label(self.board, text='', font=('Helvetica', 24))
                cell.grid(row=i + 1, column=j, padx=5, pady=5)
                row.append(cell)
            self.tiles.append(row)

    def spawn_tile(self):
        empty = [(i, j) for i in range(4) for j in range(4) if self.grid[i][j] == 0]
        if empty:
            i, j = random.choice(empty)
            self.grid[i][j] = 2 if random.random() < 0.85 else 4
            self.update_tiles()

    def update_tiles(self):
        for i in range(4):
            for j in range(4):
                v = self.grid[i][j]
                cell = self.tiles[i][j]
                
                if v in self.tile_images and v != 0:
                    cell['image'] = self.tile_images[v]
                    cell.image = self.tile_images[v]  
                    cell['text'] = ''
                    # Фон под картинкой делаем цветом доски, чтобы не было серых квадратов
                    cell['background'] = '#BBADA0' 
                else:
                    cell['image'] = self.tile_images[0]
                    cell.image = self.tile_images[0]
                    cell['text'] = str(v) if v > 0 else ''
                    # Для пустых клеток оставляем их стандартный цвет
                    cell['background'] = self.get_tile_color(v)

    def update_score(self):
        if self.score > self.best_score:
            self.best_score = self.score
            self.save_best_score()
        self.score_label['text'] = f'Счёт: {self.score}  Рекорд: {self.best_score}'

    def get_tile_color(self, value):
        colors = {
            0: '#CDC1B4', 2: '#EEE4DA', 4: '#EDE0C8', 8: '#F2B179',
            16: '#F59563', 32: '#F67C5F', 64: '#F65E3B', 128: '#EDCF72',
            256: '#EDCC61', 512: '#EDC850', 1024: '#EDC53F', 2048: '#EDC22E',
        }
        return colors.get(value, '#FF0000')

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
        self.update_tiles()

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
        self.overlay = tk.Frame(self.root, bg='#BBADA0')
        self.overlay.place(x=0, y=0, relwidth=1, relheight=1)

        tk.Label(self.overlay, text='GAME OVER', font=('Helvetica', 32, 'bold'),
                 bg='#BBADA0', fg='white').place(relx=0.5, rely=0.35, anchor='center')
        tk.Label(self.overlay, text=f'Ваш счёт: {self.score}',
                 font=('Helvetica', 18), bg='#BBADA0', fg='white').place(
            relx=0.5, rely=0.5, anchor='center')
        tk.Button(self.overlay, text='Начать заново', font=('Helvetica', 14),
                  command=self.restart, bg='#8F7A66', fg='white').place(
            relx=0.5, rely=0.65, anchor='center')
        self.root.focus_set()

    def restart(self):
        self.grid = [[0] * 4 for _ in range(4)]
        self.score = 0
        self.game_over = False
        if self.overlay is not None:
            self.overlay.destroy()
            self.overlay = None
        self.spawn_tile()
        self.spawn_tile()
        self.update_tiles()
        self.update_score()
        self.root.focus_set()


if __name__ == '__main__':
    root = tk.Tk()
    game = Game2048(root)
    game.draw_grid()
    game.spawn_tile()
    game.spawn_tile()

    game.center_window()

    root.bind('<Key>', game.key_pressed)
    root.focus_force()
    root.mainloop()
