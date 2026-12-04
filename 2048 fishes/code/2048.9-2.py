import json
import random
import tkinter as tk
from pathlib import Path

SAVE_FILE = 'best_score_2048.json'
BASE_DIR = Path(__file__).resolve().parent
IMAGE_DIR = BASE_DIR.parent / 'assets'
# Значение, на котором выводится экран победы
WIN_CODE = 2048

TILE_PX = 100
PADDING = 5

ANIM_STEPS = 6
ANIM_DELAY = 15


class Game2048:
    def __init__(self, root):
        self.root = root
        self.root.title('2 0 4 8')
        self.root.resizable(False, False)
        self.root.geometry('500x684')

        self.cell_step = TILE_PX + PADDING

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

        self.best_label = tk.Label(self.root,
                                   text='Рекорд: 0',
                                   font=('Courier New', 12, 'bold'), bg='#fffcc7', fg='#8F7A66')
        self.best_label.place(x=100, y=45, anchor='center')

        self.score_label = tk.Label(self.root, text='Счёт: 0',
                                    font=('Courier New', 12, 'bold'), bg='#fffcc7', fg='#8F7A66')
        self.score_label.place(x=400, y=45, anchor='center')

        self.hint_label = tk.Label(
            self.root,
            text='   Накорми кота как можно большим количеством рыбок!   ',
            font=('Courier New', 11, 'bold'), fg='#8F7A66', bg='#FFDEB6',
        )
        self.hint_label.place(x=250, y=100, anchor='center')

        self.grid = [[0] * 4 for _ in range(4)]
        self.score = 0
        self.best_score = self.load_best_score()
        self.game_over = False
        self.win_shown = False
        self.overlay = None
        self.tiles = []
        self.tile_images = {}
        self.tile_items = {}
        self.animating = False
        self._anim_token = 0
        self._load_tile_images()

        self.board_size = (TILE_PX * 4) + (PADDING * 5)
        self.canvas = tk.Canvas(self.root, width=self.board_size, height=self.board_size,
                                bg='#F5C585', highlightthickness=0)
        self.canvas.place(x=250, y=340, anchor='center')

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
            except Exception:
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
        self.update_tiles()

    def spawn_tile(self):
        empty = [(i, j) for i in range(4) for j in range(4) if self.grid[i][j] == 0]
        if empty:
            i, j = random.choice(empty)
            self.grid[i][j] = 2 if random.random() < 0.85 else 4
            self.update_tiles()

    def update_tiles(self):
        self.canvas.delete('all')
        self.tile_items = {}
        for i in range(4):
            for j in range(4):
                v = self.grid[i][j]
                if v == 0:
                    continue
                x = j * self.cell_step + PADDING
                y = i * self.cell_step + PADDING
                tag = f'tile_{i}_{j}'
                if v in self.tile_images:
                    self.canvas.create_image(x, y, anchor='nw',
                                             image=self.tile_images[v], tags=tag)
                else:
                    self.canvas.create_rectangle(x, y, x + TILE_PX, y + TILE_PX,
                                                 fill='#F5C585', outline='', tags=tag)
                    if v > 0:
                        self.canvas.create_text(x + TILE_PX / 2, y + TILE_PX / 2,
                                                text=str(v), font=('Courier New', 24, 'bold'),
                                                fill='white', tags=tag)
                self.tile_items[(i, j)] = tag


    def _slide(self, values):
        nonzero = [(idx, v) for idx, v in enumerate(values) if v != 0]
        new_values = [0] * len(values)
        moves = []
        out = 0
        k = 0
        while k < len(nonzero):
            idx, v = nonzero[k]
            if k + 1 < len(nonzero) and nonzero[k + 1][1] == v:
                new_values[out] = v * 2
                self.score += v * 2
                moves.append((idx, out, True))
                moves.append((nonzero[k + 1][0], out, True))
                k += 2
            else:
                new_values[out] = v
                moves.append((idx, out, False))
                k += 1
            out += 1
        return new_values, moves

    def _lines(self, direction):
        if direction == 'left':
            return [[(i, j) for j in range(4)] for i in range(4)]
        if direction == 'right':
            return [[(i, j) for j in range(3, -1, -1)] for i in range(4)]
        if direction == 'up':
            return [[(i, j) for i in range(4)] for j in range(4)]
        return [[(i, j) for i in range(3, -1, -1)] for j in range(4)]  # down

    def compute_move(self, direction):
        new_grid = [row[:] for row in self.grid]
        animations = []
        moved = False
        for line in self._lines(direction):
            values = [self.grid[i][j] for i, j in line]
            new_values, moves = self._slide(values)
            if new_values != values:
                moved = True
            for from_idx, to_idx, _merged in moves:
                fi, fj = line[from_idx]
                ti, tj = line[to_idx]
                if (fi, fj) != (ti, tj):
                    animations.append(((fi, fj), (ti, tj)))
            for idx, (i, j) in enumerate(line):
                new_grid[i][j] = new_values[idx]
        return new_grid, moved, animations

    def _run_animation(self, animations, callback):
        token = self._anim_token
        moves = []
        for (fi, fj), (ti, tj) in animations:
            tag = self.tile_items.get((fi, fj))
            if tag is None:
                continue
            dx = (tj - fj) * self.cell_step
            dy = (ti - fi) * self.cell_step
            moves.append((tag, dx, dy))
        if not moves:
            callback()
            return

        self.animating = True
        step = 0

        def do_step():
            nonlocal step
            if self._anim_token != token:
                self.animating = False
                return
            step += 1
            for tag, dx, dy in moves:
                self.canvas.move(tag, dx / ANIM_STEPS, dy / ANIM_STEPS)
            if step < ANIM_STEPS:
                self.root.after(ANIM_DELAY, do_step)
            else:
                self.animating = False
                callback()

        do_step()

    def _after_move(self):
        self.spawn_tile()
        self.update_score()

        # Победа: собрана плитка 2048
        if not self.win_shown and any(v >= WIN_CODE for row in self.grid for v in row):
            self.show_game_win()
            return

        if self.is_game_over():
            self.show_game_over()

    def update_score(self):
        if self.score > self.best_score:
            self.best_score = self.score
            self.save_best_score()

        self.score_label['text'] = f'Счёт: {self.score}'
        self.best_label['text'] = f'Рекорд: {self.best_score}'

    def key_pressed(self, event):
        if self.animating:
            return
        if event.keysym.lower() == 'r':
            self.restart()
            return
        if self.game_over:
            return
        direction = {'Up': 'up', 'Down': 'down',
                     'Left': 'left', 'Right': 'right'}.get(event.keysym)
        if not direction:
            return
        new_grid, moved, animations = self.compute_move(direction)
        if not moved:
            return
        self.grid = new_grid
        self._run_animation(animations, self._after_move)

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

        self.overlay = tk.Canvas(self.root, width=500, height=684, bg='#F5C585', highlightthickness=0)
        self.overlay.place(x=0, y=0)

        if self.game_over_image:
            self.overlay.create_image(250, 250, image=self.game_over_image)
        else:
            self.overlay.create_text(250, 250, text='GAME OVER',
                                     font=('Courier New', 40, 'bold'), fill='white')

        self.overlay.create_text(250, 430, text=f'Ваш счёт: {self.score}',
                                 font=('Courier New', 24, 'bold'), fill='white')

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

        if getattr(self, 'game_win_image', None):
            self.overlay.create_image(250, 250, image=self.game_win_image)
        else:
            self.overlay.create_text(250, 250, text='ПОБЕДА!',
                                     font=('Courier New', 40, 'bold'), fill='#8F7A66')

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
        self._anim_token += 1
        self.animating = False

        self.grid = [[0] * 4 for _ in range(4)]
        self.score = 0
        self.game_over = False
        self.win_shown = False

        if self.overlay is not None:
            self.overlay.destroy()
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