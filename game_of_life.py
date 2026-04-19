#!/usr/bin/env python3
"""
Игра "Жизнь" Конвея (Conway's Game of Life)
Классическая клеточная автоматика, созданная Джоном Конвеем.

Правила:
1. Любая живая клетка, окруженная менее чем двумя живыми клетками, умирает (одиночество).
2. Любая живая клетка, окруженная более чем тремя живыми клетками, умирает (перенаселение).
3. Любая живая клетка, окруженная двумя или тремя живыми клетками, выживает.
4. Любая мёртвая клетка, окруженная ровно тремя живыми клетками, становится живой (рождение).
"""

import curses
import random
import time
from typing import List, Tuple


class GameOfLife:
    def __init__(self, width: int = 80, height: int = 24, initial_density: float = 0.3):
        self.width = width
        self.height = height
        self.grid = [[0 for _ in range(width)] for _ in range(height)]
        self.randomize(initial_density)

    def randomize(self, density: float = 0.3):
        """Заполняет поле случайными клетками с заданной плотностью."""
        for y in range(self.height):
            for x in range(self.width):
                self.grid[y][x] = 1 if random.random() < density else 0

    def count_neighbors(self, x: int, y: int) -> int:
        """Подсчитывает количество живых соседей вокруг клетки."""
        count = 0
        for dy in [-1, 0, 1]:
            for dx in [-1, 0, 1]:
                if dy == 0 and dx == 0:
                    continue
                nx = (x + dx) % self.width  # Тороидальное поле (замкнутое)
                ny = (y + dy) % self.height
                count += self.grid[ny][nx]
        return count

    def update(self):
        """Вычисляет следующее поколение."""
        new_grid = [[0 for _ in range(self.width)] for _ in range(self.height)]
        
        for y in range(self.height):
            for x in range(self.width):
                neighbors = self.count_neighbors(x, y)
                cell = self.grid[y][x]
                
                # Применяем правила игры
                if cell == 1:
                    if neighbors < 2 or neighbors > 3:
                        new_grid[y][x] = 0  # Умирает
                    else:
                        new_grid[y][x] = 1  # Выживает
                else:
                    if neighbors == 3:
                        new_grid[y][x] = 1  # Рождается
                    else:
                        new_grid[y][x] = 0  # Остается мертвой
        
        self.grid = new_grid

    def get_population(self) -> int:
        """Возвращает текущее количество живых клеток."""
        return sum(sum(row) for row in self.grid)


def draw_game(stdscr, game: GameOfLife, generation: int, fps: float):
    """Отрисовывает игровое поле в терминале."""
    stdscr.clear()
    
    # Заголовок
    title = "=== ИГРА 'ЖИЗНЬ' КОНВЕЯ ==="
    stdscr.addstr(0, (game.width - len(title)) // 2, title, curses.A_BOLD)
    
    # Статистика
    stats = f"Поколение: {generation} | Популяция: {game.get_population()} | FPS: {fps:.1f}"
    stdscr.addstr(1, (game.width - len(stats)) // 2, stats)
    
    # Подсказки
    controls = "Q-выход | P-пауза | R-сброс | +/- скорость"
    stdscr.addstr(2, (game.width - len(controls)) // 2, controls, curses.A_DIM)
    
    # Игровое поле
    for y in range(game.height):
        for x in range(game.width):
            if game.grid[y][x]:
                stdscr.addch(y + 4, x, '█', curses.color_pair(1))
            else:
                stdscr.addch(y + 4, x, '·')
    
    stdscr.refresh()


def main(stdscr):
    """Основной цикл игры."""
    # Настройка curses
    curses.curs_set(0)  # Скрыть курсор
    stdscr.nodelay(1)   # Неблокирующий ввод
    stdscr.timeout(50)  # Таймаут для ввода (мс)
    
    # Инициализация цветов
    curses.start_color()
    curses.init_pair(1, curses.COLOR_GREEN, curses.COLOR_BLACK)
    
    # Получаем размеры терминала
    height, width = stdscr.getmaxyx()
    game_width = min(80, width - 2)
    game_height = min(24, height - 8)
    
    # Создаем игру
    game = GameOfLife(game_width, game_height)
    generation = 0
    paused = False
    delay = 100  # мс между кадрами
    last_time = time.time()
    fps = 0.0
    
    while True:
        # Обработка ввода
        key = stdscr.getch()
        
        if key == ord('q') or key == ord('Q'):
            break
        elif key == ord('p') or key == ord('P'):
            paused = not paused
        elif key == ord('r') or key == ord('R'):
            game.randomize()
            generation = 0
        elif key == ord('+') or key == ord('='):
            delay = max(10, delay - 10)
        elif key == ord('-') or key == ord('_'):
            delay = min(500, delay + 10)
        
        # Обновление игры
        if not paused:
            game.update()
            generation += 1
        
        # Расчет FPS
        current_time = time.time()
        fps = 1.0 / (current_time - last_time) if current_time != last_time else 0
        last_time = current_time
        
        # Отрисовка
        draw_game(stdscr, game, generation, fps)
        
        # Контроль скорости
        time.sleep(delay / 1000.0)


if __name__ == "__main__":
    print("Запуск игры 'Жизнь' Конвея...")
    print("Управление:")
    print("  Q - Выход")
    print("  P - Пауза/Продолжить")
    print("  R - Сброс к случайному состоянию")
    print("  + - Увеличить скорость")
    print("  - - Уменьшить скорость")
    print()
    input("Нажмите Enter для запуска...")
    
    try:
        curses.wrapper(main)
    except KeyboardInterrupt:
        pass
    finally:
        print("\nСпасибо за игру!")
