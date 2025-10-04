"""
现代化霓虹风格贪吃蛇游戏
带有粒子特效、动画和炫酷视觉效果

安装依赖:
    pip install pygame

运行游戏:
    python snake_game.py
"""

import pygame
import random
import math
from dataclasses import dataclass
from typing import List, Tuple
from collections import deque


# ==================== 配置 ====================
WINDOW_WIDTH = 900
WINDOW_HEIGHT = 700
GRID_SIZE = 25
GRID_WIDTH = 30
GRID_HEIGHT = 24
FPS = 60
INITIAL_SPEED = 10  # 每秒移动次数

# 霓虹色彩主题
BG_COLOR = (10, 10, 25)
GRID_COLOR = (30, 30, 60)
NEON_CYAN = (0, 255, 255)
NEON_PINK = (255, 20, 147)
NEON_GREEN = (57, 255, 20)
NEON_PURPLE = (191, 64, 191)
NEON_YELLOW = (255, 255, 0)
NEON_ORANGE = (255, 140, 0)

# 游戏区域偏移（留出UI空间）
OFFSET_X = (WINDOW_WIDTH - GRID_WIDTH * GRID_SIZE) // 2
OFFSET_Y = 80


@dataclass
class Position:
    """位置坐标"""
    x: int
    y: int

    def __eq__(self, other):
        return self.x == other.x and self.y == other.y

    def __hash__(self):
        return hash((self.x, self.y))


class Particle:
    """粒子特效类"""
    def __init__(self, x: float, y: float, color: Tuple[int, int, int]):
        self.x = x
        self.y = y
        self.vx = random.uniform(-3, 3)
        self.vy = random.uniform(-3, 3)
        self.color = color
        self.life = 60
        self.max_life = 60
        self.size = random.uniform(2, 5)

    def update(self):
        self.x += self.vx
        self.y += self.vy
        self.vy += 0.1  # 重力
        self.life -= 1

    def draw(self, screen):
        alpha = int(255 * (self.life / self.max_life))
        size = int(self.size * (self.life / self.max_life))
        if size > 0:
            # 创建带透明度的surface
            surf = pygame.Surface((size * 2, size * 2), pygame.SRCALPHA)
            color_with_alpha = (*self.color, alpha)
            pygame.draw.circle(surf, color_with_alpha, (size, size), size)
            screen.blit(surf, (int(self.x) - size, int(self.y) - size))


class Trail:
    """蛇的轨迹效果"""
    def __init__(self, x: float, y: float, color: Tuple[int, int, int]):
        self.x = x
        self.y = y
        self.color = color
        self.life = 30
        self.size = GRID_SIZE // 2

    def update(self):
        self.life -= 1

    def draw(self, screen):
        alpha = int(100 * (self.life / 30))
        if alpha > 0:
            surf = pygame.Surface((self.size * 2, self.size * 2), pygame.SRCALPHA)
            color_with_alpha = (*self.color, alpha)
            pygame.draw.circle(surf, color_with_alpha, (self.size, self.size), self.size)
            screen.blit(surf, (int(self.x) - self.size, int(self.y) - self.size))


class Snake:
    """蛇类"""
    def __init__(self):
        start_x = GRID_WIDTH // 2
        start_y = GRID_HEIGHT // 2
        self.body = deque([
            Position(start_x, start_y),
            Position(start_x - 1, start_y),
            Position(start_x - 2, start_y)
        ])
        self.direction = Position(1, 0)
        self.next_direction = Position(1, 0)
        self.growing = 0
        self.color = NEON_CYAN

    def change_direction(self, new_dir: Position):
        # 防止反向移动
        if (self.direction.x + new_dir.x != 0 or 
            self.direction.y + new_dir.y != 0):
            self.next_direction = new_dir

    def move(self):
        self.direction = self.next_direction
        head = self.body[0]
        new_head = Position(
            (head.x + self.direction.x) % GRID_WIDTH,
            (head.y + self.direction.y) % GRID_HEIGHT
        )
        self.body.appendleft(new_head)
        
        if self.growing > 0:
            self.growing -= 1
        else:
            self.body.pop()

    def grow(self, amount: int = 1):
        self.growing += amount

    def check_collision(self) -> bool:
        head = self.body[0]
        return head in list(self.body)[1:]

    def get_head_screen_pos(self):
        head = self.body[0]
        return (
            OFFSET_X + head.x * GRID_SIZE + GRID_SIZE // 2,
            OFFSET_Y + head.y * GRID_SIZE + GRID_SIZE // 2
        )


class Food:
    """食物类"""
    def __init__(self):
        self.position = Position(0, 0)
        self.color = NEON_PINK
        self.pulse = 0
        self.respawn()

    def respawn(self):
        self.position = Position(
            random.randint(0, GRID_WIDTH - 1),
            random.randint(0, GRID_HEIGHT - 1)
        )
        # 随机颜色
        self.color = random.choice([NEON_PINK, NEON_YELLOW, NEON_PURPLE, NEON_ORANGE])

    def update(self):
        self.pulse += 0.1

    def draw(self, screen):
        # 脉冲效果
        pulse_size = int(GRID_SIZE * 0.8 + math.sin(self.pulse) * 3)
        x = OFFSET_X + self.position.x * GRID_SIZE + GRID_SIZE // 2
        y = OFFSET_Y + self.position.y * GRID_SIZE + GRID_SIZE // 2
        
        # 外发光
        for i in range(3):
            glow_size = pulse_size + (3 - i) * 5
            alpha = 30 + i * 20
            surf = pygame.Surface((glow_size * 2, glow_size * 2), pygame.SRCALPHA)
            color_with_alpha = (*self.color, alpha)
            pygame.draw.circle(surf, color_with_alpha, (glow_size, glow_size), glow_size)
            screen.blit(surf, (x - glow_size, y - glow_size))
        
        # 食物本体
        pygame.draw.circle(screen, self.color, (x, y), pulse_size // 2)
        pygame.draw.circle(screen, (255, 255, 255), (x, y), pulse_size // 2, 2)


class Game:
    """游戏主类"""
    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
        pygame.display.set_caption("霓虹贪吃蛇 - Neon Snake")
        self.clock = pygame.time.Clock()
        
        # 字体
        self.font_large = pygame.font.Font(None, 56)
        self.font_medium = pygame.font.Font(None, 36)
        self.font_small = pygame.font.Font(None, 24)
        
        # 游戏对象
        self.snake = Snake()
        self.food = Food()
        self.particles: List[Particle] = []
        self.trails: List[Trail] = []
        
        # 游戏状态
        self.score = 0
        self.high_score = 0
        self.game_over = False
        self.paused = False
        self.move_timer = 0
        self.move_delay = FPS // INITIAL_SPEED
        
    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return False
                
                if self.game_over:
                    if event.key == pygame.K_SPACE or event.key == pygame.K_RETURN:
                        self.reset_game()
                else:
                    if event.key == pygame.K_SPACE:
                        self.paused = not self.paused
                    
                    # 方向控制
                    if event.key in (pygame.K_UP, pygame.K_w):
                        self.snake.change_direction(Position(0, -1))
                    elif event.key in (pygame.K_DOWN, pygame.K_s):
                        self.snake.change_direction(Position(0, 1))
                    elif event.key in (pygame.K_LEFT, pygame.K_a):
                        self.snake.change_direction(Position(-1, 0))
                    elif event.key in (pygame.K_RIGHT, pygame.K_d):
                        self.snake.change_direction(Position(1, 0))
        
        return True

    def reset_game(self):
        self.snake = Snake()
        self.food = Food()
        self.particles.clear()
        self.trails.clear()
        self.score = 0
        self.game_over = False
        self.paused = False
        self.move_delay = FPS // INITIAL_SPEED

    def update(self):
        if self.game_over or self.paused:
            return
        
        # 更新食物动画
        self.food.update()
        
        # 移动蛇
        self.move_timer += 1
        if self.move_timer >= self.move_delay:
            self.move_timer = 0
            
            # 添加轨迹效果
            head_x, head_y = self.snake.get_head_screen_pos()
            self.trails.append(Trail(head_x, head_y, self.snake.color))
            
            self.snake.move()
            
            # 检查碰撞
            if self.snake.check_collision():
                self.game_over = True
                self.create_explosion(head_x, head_y, NEON_PINK)
                return
            
            # 检查是否吃到食物
            if self.snake.body[0] == self.food.position:
                self.snake.grow(1)
                self.score += 10
                self.high_score = max(self.high_score, self.score)
                
                # 加速
                if self.move_delay > 2:
                    self.move_delay = max(2, self.move_delay - 1)
                
                # 创建粒子特效
                food_x = OFFSET_X + self.food.position.x * GRID_SIZE + GRID_SIZE // 2
                food_y = OFFSET_Y + self.food.position.y * GRID_SIZE + GRID_SIZE // 2
                self.create_explosion(food_x, food_y, self.food.color)
                
                # 重新生成食物
                while True:
                    self.food.respawn()
                    if self.food.position not in self.snake.body:
                        break
        
        # 更新粒子
        self.particles = [p for p in self.particles if p.life > 0]
        for particle in self.particles:
            particle.update()
        
        # 更新轨迹
        self.trails = [t for t in self.trails if t.life > 0]
        for trail in self.trails:
            trail.update()

    def create_explosion(self, x: float, y: float, color: Tuple[int, int, int]):
        """创建粒子爆炸效果"""
        for _ in range(20):
            self.particles.append(Particle(x, y, color))

    def draw(self):
        # 背景
        self.screen.fill(BG_COLOR)
        
        # 绘制网格
        self.draw_grid()
        
        # 绘制轨迹
        for trail in self.trails:
            trail.draw(self.screen)
        
        # 绘制食物
        self.food.draw(self.screen)
        
        # 绘制蛇
        self.draw_snake()
        
        # 绘制粒子
        for particle in self.particles:
            particle.draw(self.screen)
        
        # 绘制UI
        self.draw_ui()
        
        # 绘制游戏结束画面
        if self.game_over:
            self.draw_game_over()
        
        # 绘制暂停画面
        if self.paused and not self.game_over:
            self.draw_paused()
        
        pygame.display.flip()

    def draw_grid(self):
        """绘制网格"""
        for x in range(GRID_WIDTH + 1):
            start_pos = (OFFSET_X + x * GRID_SIZE, OFFSET_Y)
            end_pos = (OFFSET_X + x * GRID_SIZE, OFFSET_Y + GRID_HEIGHT * GRID_SIZE)
            alpha = 80 if x % 5 == 0 else 40
            color = (*GRID_COLOR, alpha)
            
            surf = pygame.Surface((1, GRID_HEIGHT * GRID_SIZE), pygame.SRCALPHA)
            surf.fill(color)
            self.screen.blit(surf, start_pos)
        
        for y in range(GRID_HEIGHT + 1):
            start_pos = (OFFSET_X, OFFSET_Y + y * GRID_SIZE)
            end_pos = (OFFSET_X + GRID_WIDTH * GRID_SIZE, OFFSET_Y + y * GRID_SIZE)
            alpha = 80 if y % 5 == 0 else 40
            color = (*GRID_COLOR, alpha)
            
            surf = pygame.Surface((GRID_WIDTH * GRID_SIZE, 1), pygame.SRCALPHA)
            surf.fill(color)
            self.screen.blit(surf, start_pos)

    def draw_snake(self):
        """绘制蛇"""
        for i, segment in enumerate(self.snake.body):
            x = OFFSET_X + segment.x * GRID_SIZE
            y = OFFSET_Y + segment.y * GRID_SIZE
            
            # 渐变色彩
            if i == 0:
                color = NEON_CYAN
                size = GRID_SIZE - 4
                # 蛇头发光效果
                for j in range(3):
                    glow_size = size + (3 - j) * 3
                    alpha = 40 + j * 20
                    surf = pygame.Surface((glow_size + 10, glow_size + 10), pygame.SRCALPHA)
                    color_with_alpha = (*color, alpha)
                    pygame.draw.circle(surf, color_with_alpha, 
                                     (glow_size // 2 + 5, glow_size // 2 + 5), glow_size // 2)
                    self.screen.blit(surf, (x + GRID_SIZE // 2 - glow_size // 2 - 5, 
                                           y + GRID_SIZE // 2 - glow_size // 2 - 5))
            else:
                # 身体渐变
                factor = 1 - (i / len(self.snake.body)) * 0.5
                color = tuple(int(c * factor) for c in NEON_GREEN)
                size = GRID_SIZE - 6
            
            # 绘制蛇身
            rect = pygame.Rect(x + 3, y + 3, size, size)
            pygame.draw.rect(self.screen, color, rect, border_radius=8)
            
            # 蛇头眼睛
            if i == 0:
                eye_offset = 6
                eye_size = 3
                center_x = x + GRID_SIZE // 2
                center_y = y + GRID_SIZE // 2
                
                # 根据方向调整眼睛位置
                if self.snake.direction.x != 0:
                    eye1 = (center_x + self.snake.direction.x * 3, center_y - eye_offset)
                    eye2 = (center_x + self.snake.direction.x * 3, center_y + eye_offset)
                else:
                    eye1 = (center_x - eye_offset, center_y + self.snake.direction.y * 3)
                    eye2 = (center_x + eye_offset, center_y + self.snake.direction.y * 3)
                
                pygame.draw.circle(self.screen, (255, 255, 255), eye1, eye_size)
                pygame.draw.circle(self.screen, (255, 255, 255), eye2, eye_size)

    def draw_ui(self):
        """绘制用户界面"""
        # 顶部信息栏
        ui_surf = pygame.Surface((WINDOW_WIDTH, 70), pygame.SRCALPHA)
        ui_surf.fill((20, 20, 40, 200))
        self.screen.blit(ui_surf, (0, 0))
        
        # 分数
        score_text = self.font_large.render(f"{self.score}", True, NEON_CYAN)
        self.screen.blit(score_text, (30, 10))
        
        score_label = self.font_small.render("SCORE", True, (150, 150, 200))
        self.screen.blit(score_label, (30, 50))
        
        # 最高分
        high_text = self.font_medium.render(f"BEST: {self.high_score}", True, NEON_PINK)
        self.screen.blit(high_text, (WINDOW_WIDTH - high_text.get_width() - 30, 20))
        
        # 控制提示
        if not self.game_over:
            hint = self.font_small.render("WASD/方向键移动 | 空格暂停 | ESC退出", True, (120, 120, 180))
            hint_x = (WINDOW_WIDTH - hint.get_width()) // 2
            self.screen.blit(hint, (hint_x, 45))

    def draw_game_over(self):
        """绘制游戏结束画面"""
        # 半透明遮罩
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        self.screen.blit(overlay, (0, 0))
        
        # 游戏结束文本
        game_over_text = self.font_large.render("GAME OVER", True, NEON_PINK)
        text_x = (WINDOW_WIDTH - game_over_text.get_width()) // 2
        self.screen.blit(game_over_text, (text_x, WINDOW_HEIGHT // 2 - 80))
        
        # 最终分数
        final_score = self.font_medium.render(f"最终分数: {self.score}", True, NEON_YELLOW)
        score_x = (WINDOW_WIDTH - final_score.get_width()) // 2
        self.screen.blit(final_score, (score_x, WINDOW_HEIGHT // 2 - 10))
        
        # 重新开始提示
        restart_text = self.font_small.render("按 空格 或 回车 重新开始", True, NEON_GREEN)
        restart_x = (WINDOW_WIDTH - restart_text.get_width()) // 2
        self.screen.blit(restart_text, (restart_x, WINDOW_HEIGHT // 2 + 40))

    def draw_paused(self):
        """绘制暂停画面"""
        overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 120))
        self.screen.blit(overlay, (0, 0))
        
        paused_text = self.font_large.render("PAUSED", True, NEON_YELLOW)
        text_x = (WINDOW_WIDTH - paused_text.get_width()) // 2
        text_y = (WINDOW_HEIGHT - paused_text.get_height()) // 2
        self.screen.blit(paused_text, (text_x, text_y))

    def run(self):
        """游戏主循环"""
        running = True
        while running:
            running = self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)
        
        pygame.quit()


def main():
    game = Game()
    game.run()


if __name__ == "__main__":
    main()
