#!/usr/bin/env python3
"""经典俄罗斯方块 — 使用 pygame 实现。"""

import random
import sys

import pygame

# 网格与窗口
COLS = 10
ROWS = 20
CELL = 30
SIDEBAR = 160
WIDTH = COLS * CELL + SIDEBAR
HEIGHT = ROWS * CELL
FPS = 60

# 七种方块形状（相对坐标）
SHAPES = {
    "I": [(0, 1), (1, 1), (2, 1), (3, 1)],
    "O": [(1, 0), (2, 0), (1, 1), (2, 1)],
    "T": [(1, 0), (0, 1), (1, 1), (2, 1)],
    "S": [(1, 0), (2, 0), (0, 1), (1, 1)],
    "Z": [(0, 0), (1, 0), (1, 1), (2, 1)],
    "J": [(0, 0), (0, 1), (1, 1), (2, 1)],
    "L": [(2, 0), (0, 1), (1, 1), (2, 1)],
}

COLORS = {
    "I": (0, 240, 240),
    "O": (240, 240, 0),
    "T": (160, 0, 240),
    "S": (0, 240, 0),
    "Z": (240, 0, 0),
    "J": (0, 0, 240),
    "L": (240, 160, 0),
}

# 每消除一行得分
LINE_SCORES = [0, 100, 300, 500, 800]


def rotate_cells(cells):
    """绕包围盒中心顺时针旋转 90°。"""
    xs = [x for x, _ in cells]
    ys = [y for y, _ in cells]
    cx = (min(xs) + max(xs)) / 2
    cy = (min(ys) + max(ys)) / 2
    return [
        (int(round(cx + (y - cy))), int(round(cy - (x - cx))))
        for x, y in cells
    ]


class Piece:
    def __init__(self, kind=None):
        self.kind = kind or random.choice(list(SHAPES.keys()))
        self.cells = list(SHAPES[self.kind])
        self.color = COLORS[self.kind]
        self.x = COLS // 2 - 2
        self.y = 0

    def blocks(self):
        return [(self.x + dx, self.y + dy) for dx, dy in self.cells]

    def rotated(self):
        p = Piece(self.kind)
        p.cells = rotate_cells(self.cells)
        p.x, p.y = self.x, self.y
        return p


class Tetris:
    def __init__(self):
        self.board = [[None] * COLS for _ in range(ROWS)]
        self.score = 0
        self.level = 1
        self.lines_cleared = 0
        self.piece = Piece()
        self.next_piece = Piece()
        self.game_over = False
        self.paused = False
        self.fall_timer = 0.0
        self.fall_speed = 0.8

    def valid(self, blocks):
        for x, y in blocks:
            if x < 0 or x >= COLS or y >= ROWS:
                return False
            if y >= 0 and self.board[y][x] is not None:
                return False
        return True

    def lock_piece(self):
        for x, y in self.piece.blocks():
            if y < 0:
                self.game_over = True
                return
            self.board[y][x] = self.piece.color
        cleared = self.clear_lines()
        if cleared:
            self.lines_cleared += cleared
            self.score += LINE_SCORES[cleared] * self.level
            self.level = 1 + self.lines_cleared // 10
            self.fall_speed = max(0.12, 0.8 - (self.level - 1) * 0.07)
        self.piece = self.next_piece
        self.next_piece = Piece()
        if not self.valid(self.piece.blocks()):
            self.game_over = True

    def clear_lines(self):
        new_board = [row for row in self.board if any(cell is None for cell in row)]
        cleared = ROWS - len(new_board)
        for _ in range(cleared):
            new_board.insert(0, [None] * COLS)
        self.board = new_board
        return cleared

    def try_move(self, dx, dy):
        old_x, old_y = self.piece.x, self.piece.y
        self.piece.x += dx
        self.piece.y += dy
        if not self.valid(self.piece.blocks()):
            self.piece.x, self.piece.y = old_x, old_y
            return False
        return True

    def try_rotate(self):
        rotated = self.piece.rotated()
        old_cells = self.piece.cells
        self.piece.cells = rotated.cells
        if self.valid(self.piece.blocks()):
            return True
        # 简易 wall kick
        for kick in (1, -1, 2, -2):
            self.piece.x += kick
            if self.valid(self.piece.blocks()):
                return True
            self.piece.x -= kick
        self.piece.cells = old_cells
        return False

    def hard_drop(self):
        while self.try_move(0, 1):
            self.score += 2
        self.lock_piece()

    def soft_drop(self):
        if self.try_move(0, 1):
            self.score += 1
            return True
        self.lock_piece()
        return False

    def update(self, dt):
        if self.game_over or self.paused:
            return
        self.fall_timer += dt
        if self.fall_timer >= self.fall_speed:
            self.fall_timer = 0.0
            if not self.try_move(0, 1):
                self.lock_piece()


def draw_cell(surface, x, y, color, offset_x=0, offset_y=0):
    rect = pygame.Rect(
        offset_x + x * CELL + 1,
        offset_y + y * CELL + 1,
        CELL - 2,
        CELL - 2,
    )
    pygame.draw.rect(surface, color, rect, border_radius=3)
    highlight = tuple(min(255, c + 40) for c in color)
    pygame.draw.line(surface, highlight, rect.topleft, rect.topright, 2)


GRID_COLOR = (45, 45, 60)  # 网格线颜色（深灰蓝，不抢眼）


def draw_board(screen, game, font):
    board_surf = pygame.Surface((COLS * CELL, ROWS * CELL))
    board_surf.fill((20, 20, 30))

    # 绘制网格线
    for col in range(COLS + 1):
        pygame.draw.line(board_surf, GRID_COLOR, (col * CELL, 0), (col * CELL, ROWS * CELL))
    for row in range(ROWS + 1):
        pygame.draw.line(board_surf, GRID_COLOR, (0, row * CELL), (COLS * CELL, row * CELL))

    for y in range(ROWS):
        for x in range(COLS):
            if game.board[y][x]:
                draw_cell(board_surf, x, y, game.board[y][x])
    if not game.game_over:
        for x, y in game.piece.blocks():
            if y >= 0:
                draw_cell(board_surf, x, y, game.piece.color)
    screen.blit(board_surf, (0, 0))
    pygame.draw.rect(screen, (80, 80, 100), (0, 0, COLS * CELL, ROWS * CELL), 2)

    # 侧边栏
    sx = COLS * CELL + 16
    labels = [
        ("分数", str(game.score)),
        ("等级", str(game.level)),
        ("行数", str(game.lines_cleared)),
    ]
    for i, (title, value) in enumerate(labels):
        screen.blit(font.render(title, True, (180, 180, 200)), (sx, 24 + i * 56))
        screen.blit(font.render(value, True, (255, 255, 255)), (sx, 48 + i * 56))

    screen.blit(font.render("下一个", True, (180, 180, 200)), (sx, 220))
    preview = pygame.Surface((4 * CELL, 4 * CELL))
    preview.fill((30, 30, 45))
    for dx, dy in game.next_piece.cells:
        draw_cell(preview, dx, dy, game.next_piece.color, offset_x=0, offset_y=CELL)
    screen.blit(preview, (sx, 248))

    help_lines = [
        "← → 移动",
        "↑ 旋转",
        "↓ 软降",
        "空格 硬降",
        "P 暂停",
        "R 重开",
        "Esc 退出",
    ]
    for i, line in enumerate(help_lines):
        screen.blit(font.render(line, True, (140, 140, 160)), (sx, 380 + i * 22))

    if game.paused:
        draw_center_message(screen, "暂停", font)
    if game.game_over:
        draw_center_message(screen, "游戏结束 — 按 R 重开", font)


def draw_center_message(screen, text, font):
    overlay = pygame.Surface((COLS * CELL, ROWS * CELL), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 160))
    screen.blit(overlay, (0, 0))
    surf = font.render(text, True, (255, 255, 255))
    rect = surf.get_rect(center=(COLS * CELL // 2, ROWS * CELL // 2))
    screen.blit(surf, rect)


def main():
    pygame.init()
    pygame.display.set_caption("俄罗斯方块")
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    clock = pygame.time.Clock()
    font = pygame.font.SysFont("pingfang sc,stheiti,arial", 20) or pygame.font.Font(None, 24)

    game = Tetris()

    while True:
        dt = clock.tick(FPS) / 1000.0
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type != pygame.KEYDOWN:
                continue
            if event.key == pygame.K_ESCAPE:
                pygame.quit()
                sys.exit()
            if event.key == pygame.K_r:
                game = Tetris()
                continue
            if game.game_over:
                continue
            if event.key == pygame.K_p:
                game.paused = not game.paused
            if game.paused:
                continue
            if event.key == pygame.K_LEFT:
                game.try_move(-1, 0)
            elif event.key == pygame.K_RIGHT:
                game.try_move(1, 0)
            elif event.key == pygame.K_DOWN:
                game.soft_drop()
            elif event.key == pygame.K_UP:
                game.try_rotate()
            elif event.key == pygame.K_SPACE:
                game.hard_drop()

        keys = pygame.key.get_pressed()
        if keys[pygame.K_DOWN] and not game.paused and not game.game_over:
            if random.random() < 0.15:
                game.soft_drop()

        game.update(dt)
        screen.fill((15, 15, 25))
        draw_board(screen, game, font)
        pygame.display.flip()


if __name__ == "__main__":
    main()
