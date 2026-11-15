import random
import tkinter as tk 

class Game2048:
    def __init__(self, root):
        self.root = root
        self.root.title('2 0 4 8')
        self.root.geometry('400x450')

        self.grid = [ [ 0 for _ in range(4)] for _ in range (4)]
        self.score = 0
        self.tiles = []
        self.score_label = tk.Label(
            self.root,
            text = 'Счёт: 0',
            font = ('Helvetica', 18, 'bold'),
            bg = '#BBADA0',
            fg = 'white',
            pady = 8
        )
        self.score_label.grid(row = 0, column = 0, columnspan = 4, sticky ='ew')
        self.best_score = 0

    def draw_grid(self): 
        """ создание пользовательского интерфейса"""
        for i in range(4):
            row = []
            for j in range(4):
                cell = tk.Label(self.root, text = '', font = ('Helvetica', 24), width = 5, height = 2, borderwidth = 4, relief = 'ridge')
                cell.grid(row = i+1, column = j, padx = 5, pady= 5)
                row.append(cell)
            self.tiles.append(row)

    def spawn_tile(self):
        """ спавн карточек"""
        empty_cells = [(i,j) for  i in range(4) for j in range(4) if self.grid[i][j]==0] #создание пустого массива (клеток где будут цифры)
        if empty_cells: 
            i, j = random.choice(empty_cells) #выбираем рандомную клетку
            self.grid[i][j] = 2 if random.random() < 0.85 else 4 #спавнится двойка с шансом 0.85, четверка с шансом 0.15
            self.update_tiles()

    def update_tiles(self):
        ''' обновление интерфейса'''
        for i in range(4):
            for j in range(4):
                tile_value = self.grid[i][j]
                self.tiles[i][j]['text'] = str(tile_value) if tile_value > 0 else ''
                self.tiles[i][j]['background'] = self.get_tile_color(tile_value)
    
    def update_score(self):
        if self.score > self.best_score:
            self.best_score = self.score
        self.score_label['text'] = f'Счёт:{self.score}  Рекорд: {self.best_score}'


    def get_tile_color(self, value):
        ''' задача цветов карточек 
        !ПОМЕТКА ДЛЯ НАСТИ! задай цвета самостоятельно, у меня тут по умолчанию '''
        colors = {
            0: '#CDC1B4',
            2: '#EEE4DA',
            4: '#EDE0C8',
            8: '#F2B179',
            16: '#F59563',
            32: '#F67C5F',
            64: '#F65E3B',
            128: '#EDCF72',
            256: '#EDCC61',
            512: '#EDC850',
            1024: '#EDC53F',
            2048: '#EDC22E'
        }
        return colors.get(value, '#FF0000')

    def key_pressed(self, event):
        ''' задача нажатий клавиш'''
        if self.is_game_over():
            return
        
        old_score = self.score
        
        if event.keysym == 'Up':
            self.move('up')
        elif event.keysym == 'Down':
            self.move('down')
        elif event.keysym == 'Left':
            self.move('left')
        elif event.keysym == 'Right':
            self.move('right')
        else:
            return 
        gained = self.score - old_score
        if gained > 0:
            self.score_label['text'] = f'Счёт: {self.score} + {gained}'
        else:
            self.update_score()
        self.spawn_tile()
        self.update_tiles()


    def move(self, direction):
        ''' передвижение карточек '''
        if direction == 'up':
            self.grid = list(map(list, zip(*self.grid)))
            self.move_left()
            self.grid = list(map(list, zip(*self.grid)))
        elif direction == 'down':
            self.grid = list(map(list, zip(*self.grid)))
            self.move_right()
            self.grid = list(map(list, zip(*self.grid)))
        elif direction == 'left':
            self.move_left()
        elif direction == 'right':
            self.move_right()

    def move_left(self):
        for i in range(4):
            row = [value for value in self.grid[i] if value!=0]
            merged = []
            j = 0
            while j<len(row):
                if j+1 < len(row) and row[j] == row[j+1]:
                    merged.append(row[j]*2)
                    self.score+= row[j]*2
                    j+=2
                else:
                    merged.append(row[j])
                    j+=1
            merged += [0]* (4 - len(merged))
            self.grid[i] = merged

    def move_right(self):
        for i in range(4):
            row = [v for v in self.grid[i] if v != 0][::-1]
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
            self.grid[i] = merged[::-1]

    def is_game_over(self):
        ''' проверка на завершение игры'''
        for i in range(4):
            for j in range(4):
                if self.grid[i][j] == 0:
                   return False
                    
        for i in range(4):
            for j in range(3):
                if self.grid[i][j] == self.grid[i][j+1]:
                    return False
        for j in range(4):
            for i in range(3):
                if self.grid[i][j] == self.grid[i+1][j]:
                    return False

        return True

if __name__ == '__main__':
    root = tk.Tk()
    game = Game2048(root)
    game.draw_grid()
    game.spawn_tile()
    game.spawn_tile()
    root.bind('<Key>',game.key_pressed)
    root.focus_force()
    root.mainloop()