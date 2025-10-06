import pygame
import sys
import random
import math
from typing import List, Tuple, Optional

# Инициализация Pygame
pygame.init()

# Константы
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
FPS = 60

# Цвета
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
RED = (255, 0, 0)
GREEN = (0, 255, 0)
BLUE = (0, 0, 255)
YELLOW = (255, 255, 0)
ORANGE = (255, 165, 0)
PURPLE = (128, 0, 128)
GRAY = (128, 128, 128)
LIGHT_BLUE = (173, 216, 230)

class Paddle:
    """Класс для ракетки игрока"""
    
    def __init__(self, x: int, y: int):
        self.rect = pygame.Rect(x, y, 100, 20)
        self.speed = 8
        self.color = GREEN
        self.lives = 3
        self.score = 0
    
    def move(self, direction: int) -> None:
        """Перемещение ракетки"""
        self.rect.x += direction * self.speed
        
        # Ограничение движения в пределах экрана
        if self.rect.left < 0:
            self.rect.left = 0
        if self.rect.right > SCREEN_WIDTH:
            self.rect.right = SCREEN_WIDTH
    
    def draw(self, screen: pygame.Surface) -> None:
        """Отрисовка ракетки"""
        pygame.draw.rect(screen, self.color, self.rect)
        pygame.draw.rect(screen, WHITE, self.rect, 2)
    
    def shrink(self) -> None:
        """Уменьшение размера ракетки"""
        if self.rect.width > 50:
            old_center = self.rect.center
            self.rect.width -= 10
            self.rect.center = old_center
    
    def grow(self) -> None:
        """Увеличение размера ракетки"""
        if self.rect.width < 150:
            old_center = self.rect.center
            self.rect.width += 10
            self.rect.center = old_center

class Ball:
    """Класс для мяча"""
    
    def __init__(self, x: int, y: int):
        self.rect = pygame.Rect(x, y, 15, 15)
        self.base_speed = 5  # Базовая скорость для расчета
        self.speed_x = 5 * random.choice([-1, 1])
        self.speed_y = -5
        self.color = WHITE
        self.active = True
        self.sticky = False  # Мяч прилипает к ракетке
        self.power_ball = False  # Мяч разрушает блоки за один удар
        self.speed_multiplier = 1.0  # Множитель скорости
    
    def set_speed_multiplier(self, multiplier: float) -> None:
        """Установка множителя скорости"""
        self.speed_multiplier = multiplier
        self._update_speed()
    
    def _update_speed(self) -> None:
        """Обновление скорости на основе множителя"""
        current_speed = math.sqrt(self.speed_x**2 + self.speed_y**2)
        if current_speed > 0:
            # Нормализуем и применяем множитель
            factor = (self.base_speed * self.speed_multiplier) / current_speed
            self.speed_x *= factor
            self.speed_y *= factor
    
    def increase_speed(self, factor: float = 1.1) -> None:
        """Увеличение скорости мяча"""
        self.speed_multiplier *= factor
        self._update_speed()
    
    def decrease_speed(self, factor: float = 0.9) -> None:
        """Уменьшение скорости мяча"""
        self.speed_multiplier *= factor
        self.speed_multiplier = max(0.3, self.speed_multiplier)  # Минимальная скорость
        self._update_speed()
    
    def reset_speed(self) -> None:
        """Сброс скорости к стандартной"""
        self.speed_multiplier = 1.0
        self._update_speed()
    
    def get_speed_level(self) -> str:
        """Получение текстового описания текущей скорости"""
        if self.speed_multiplier < 0.7:
            return "Очень медленно"
        elif self.speed_multiplier < 0.9:
            return "Медленно"
        elif self.speed_multiplier < 1.1:
            return "Нормально"
        elif self.speed_multiplier < 1.3:
            return "Быстро"
        else:
            return "Очень быстро"
    
    def move(self) -> None:
        """Перемещение мяча"""
        if self.active and not self.sticky:
            self.rect.x += self.speed_x * self.speed_multiplier
            self.rect.y += self.speed_y * self.speed_multiplier
            
            # Отскок от стен
            if self.rect.left <= 0 or self.rect.right >= SCREEN_WIDTH:
                self.speed_x *= -1
            if self.rect.top <= 0:
                self.speed_y *= -1
            
            # Проверка выхода за нижнюю границу
            if self.rect.top > SCREEN_HEIGHT:
                self.active = False
    
    def draw(self, screen: pygame.Surface) -> None:
        """Отрисовка мяча"""
        if self.active:
            color = YELLOW if self.power_ball else self.color
            
            # Изменение цвета в зависимости от скорости
            if self.speed_multiplier > 1.2:
                color = ORANGE
            elif self.speed_multiplier > 1.0:
                color = LIGHT_BLUE
            
            pygame.draw.ellipse(screen, color, self.rect)
            pygame.draw.ellipse(screen, WHITE, self.rect, 2)
    
    def reset(self, paddle: Paddle) -> None:
        """Сброс мяча на ракетку"""
        self.rect.centerx = paddle.rect.centerx
        self.rect.bottom = paddle.rect.top - 5
        self.speed_x = 5 * random.choice([-1, 1])
        self.speed_y = -5
        self.active = True
        self.sticky = True
        self.power_ball = False
        # Сохраняем текущий множитель скорости при сбросе
    
    def launch(self) -> None:
        """Запуск мяча с ракетки"""
        if self.sticky:
            self.sticky = False
    
    def check_collision(self, paddle: Paddle) -> bool:
        """Проверка столкновения с ракеткой"""
        if (self.active and not self.sticky and 
            self.rect.colliderect(paddle.rect) and self.speed_y > 0):
            
            # Расчет угла отскока в зависимости от места попадания
            relative_intersect_x = paddle.rect.centerx - self.rect.centerx
            normalized_intersect_x = relative_intersect_x / (paddle.rect.width / 2)
            bounce_angle = normalized_intersect_x * (math.pi / 3)  # Макс угол 60 градусов
            
            self.speed_y = -abs(self.speed_y)
            self.speed_x = -math.sin(bounce_angle) * 7
            
            # Ограничение скорости
            max_speed = 10 * self.speed_multiplier
            self.speed_x = max(min(self.speed_x, max_speed), -max_speed)
            
            return True
        return False

class Brick:
    """Класс для кирпича"""
    
    def __init__(self, x: int, y: int, color: Tuple[int, int, int], health: int = 1):
        self.rect = pygame.Rect(x, y, 75, 30)
        self.color = color
        self.health = health
        self.max_health = health
        self.power_up_chance = 0.2  # 20% шанс выпадения бонуса
    
    def draw(self, screen: pygame.Surface) -> None:
        """Отрисовка кирпича"""
        if self.health > 0:
            pygame.draw.rect(screen, self.color, self.rect)
            
            # Рисуем трещины для поврежденных кирпичей
            if self.health < self.max_health:
                crack_color = (max(0, self.color[0] - 50), 
                             max(0, self.color[1] - 50), 
                             max(0, self.color[2] - 50))
                pygame.draw.line(screen, crack_color, 
                               self.rect.topleft, self.rect.bottomright, 2)
                pygame.draw.line(screen, crack_color, 
                               self.rect.topright, self.rect.bottomleft, 2)
            
            pygame.draw.rect(screen, WHITE, self.rect, 2)
    
    def hit(self) -> Tuple[bool, Optional[str]]:
        """Обработка попадания по кирпичу"""
        self.health -= 1
        destroyed = self.health <= 0
        
        # Проверка на выпадение бонуса
        power_up = None
        if destroyed and random.random() < self.power_up_chance:
            power_up = random.choice(["expand", "shrink", "life", "power_ball", "speed_up", "speed_down"])
        
        return destroyed, power_up

class PowerUp:
    """Класс для бонусов"""
    
    def __init__(self, x: int, y: int, type: str):
        self.rect = pygame.Rect(x, y, 30, 30)
        self.type = type
        self.speed = 3
        self.active = True
        
        # Цвета для разных типов бонусов
        self.colors = {
            "expand": GREEN,
            "shrink": RED,
            "life": YELLOW,
            "power_ball": ORANGE,
            "speed_up": LIGHT_BLUE,
            "speed_down": PURPLE
        }
    
    def move(self) -> None:
        """Перемещение бонуса"""
        self.rect.y += self.speed
        if self.rect.top > SCREEN_HEIGHT:
            self.active = False
    
    def draw(self, screen: pygame.Surface) -> None:
        """Отрисовка бонуса"""
        if self.active:
            pygame.draw.rect(screen, self.colors[self.type], self.rect)
            pygame.draw.rect(screen, WHITE, self.rect, 2)
            
            # Рисуем символ бонуса
            font = pygame.font.Font(None, 20)
            symbols = {
                "expand": "+",
                "shrink": "-",
                "life": "♥",
                "power_ball": "★",
                "speed_up": "↑",
                "speed_down": "↓"
            }
            text = font.render(symbols[self.type], True, WHITE)
            text_rect = text.get_rect(center=self.rect.center)
            screen.blit(text, text_rect)
    
    def apply(self, paddle: Paddle, ball: Ball) -> None:
        """Применение эффекта бонуса"""
        if self.type == "expand":
            paddle.grow()
        elif self.type == "shrink":
            paddle.shrink()
        elif self.type == "life":
            paddle.lives += 1
        elif self.type == "power_ball":
            ball.power_ball = True
        elif self.type == "speed_up":
            ball.increase_speed(1.2)
        elif self.type == "speed_down":
            ball.decrease_speed(0.8)

class Particle:
    """Класс для частиц эффектов"""
    
    def __init__(self, x: int, y: int, color: Tuple[int, int, int]):
        self.x = x
        self.y = y
        self.color = color
        self.size = random.randint(2, 5)
        self.speed_x = random.uniform(-3, 3)
        self.speed_y = random.uniform(-3, 3)
        self.life = random.randint(20, 40)
    
    def update(self) -> bool:
        """Обновление состояния частицы"""
        self.x += self.speed_x
        self.y += self.speed_y
        self.life -= 1
        self.size = max(0, self.size - 0.1)
        return self.life > 0 and self.size > 0
    
    def draw(self, screen: pygame.Surface) -> None:
        """Отрисовка частицы"""
        if self.life > 0:
            alpha = min(255, self.life * 6)
            color_with_alpha = (*self.color, alpha)
            
            # Создаем поверхность с альфа-каналом
            particle_surface = pygame.Surface((int(self.size * 2), int(self.size * 2)), pygame.SRCALPHA)
            pygame.draw.circle(particle_surface, color_with_alpha, 
                             (int(self.size), int(self.size)), int(self.size))
            screen.blit(particle_surface, (int(self.x - self.size), int(self.y - self.size)))

class SpeedSelector:
    """Класс для выбора скорости в меню"""
    
    def __init__(self, x: int, y: int, width: int, height: int):
        self.rect = pygame.Rect(x, y, width, height)
        self.options = [
            {"name": "Очень медленно", "multiplier": 0.5},
            {"name": "Медленно", "multiplier": 0.75},
            {"name": "Нормально", "multiplier": 1.0},
            {"name": "Быстро", "multiplier": 1.25},
            {"name": "Очень быстро", "multiplier": 1.5}
        ]
        self.selected_index = 2  # По умолчанию "Нормально"
        self.visible = False
        self.button_height = 40
        self.spacing = 5
    
    def draw(self, screen: pygame.Surface) -> None:
        """Отрисовка селектора скорости"""
        if not self.visible:
            return
        
        # Фон
        pygame.draw.rect(screen, (50, 50, 50), self.rect)
        pygame.draw.rect(screen, WHITE, self.rect, 2)
        
        # Заголовок
        font = pygame.font.Font(None, 28)
        title = font.render("Выбор скорости мяча", True, WHITE)
        title_rect = title.get_rect(center=(self.rect.centerx, self.rect.top + 20))
        screen.blit(title, title_rect)
        
        # Кнопки выбора
        for i, option in enumerate(self.options):
            button_rect = pygame.Rect(
                self.rect.x + 10,
                self.rect.top + 50 + i * (self.button_height + self.spacing),
                self.rect.width - 20,
                self.button_height
            )
            
            # Цвет кнопки
            color = LIGHT_BLUE if i == self.selected_index else GRAY
            
            pygame.draw.rect(screen, color, button_rect)
            pygame.draw.rect(screen, WHITE, button_rect, 2)
            
            text = font.render(option["name"], True, BLACK if i == self.selected_index else WHITE)
            text_rect = text.get_rect(center=button_rect.center)
            screen.blit(text, text_rect)
    
    def handle_click(self, pos: Tuple[int, int]) -> Optional[float]:
        """Обработка клика по селектору"""
        if not self.visible:
            return None
        
        for i, option in enumerate(self.options):
            button_rect = pygame.Rect(
                self.rect.x + 10,
                self.rect.top + 50 + i * (self.button_height + self.spacing),
                self.rect.width - 20,
                self.button_height
            )
            
            if button_rect.collidepoint(pos):
                self.selected_index = i
                self.visible = False
                return option["multiplier"]
        
        return None
    
    def show(self) -> None:
        """Показать селектор"""
        self.visible = True
    
    def hide(self) -> None:
        """Скрыть селектор"""
        self.visible = False
    
    def get_selected_speed(self) -> float:
        """Получить выбранную скорость"""
        return self.options[self.selected_index]["multiplier"]

class Game:
    """Основной класс игры"""
    
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Арканоид - Управление скоростью")
        self.clock = pygame.time.Clock()
        self.font = pygame.font.Font(None, 36)
        self.small_font = pygame.font.Font(None, 24)
        
        self.speed_selector = SpeedSelector(200, 150, 400, 300)
        self.reset_game()
    
    def reset_game(self) -> None:
        """Сброс состояния игры"""
        self.paddle = Paddle(SCREEN_WIDTH // 2 - 50, SCREEN_HEIGHT - 50)
        self.ball = Ball(self.paddle.rect.centerx, self.paddle.rect.top - 10)
        self.ball.sticky = True
        
        # Установка скорости из селектора
        self.ball.set_speed_multiplier(self.speed_selector.get_selected_speed())
        
        self.bricks: List[Brick] = []
        self.power_ups: List[PowerUp] = []
        self.particles: List[Particle] = []
        
        self.level = 1
        self.game_state = "playing"  # "playing", "game_over", "level_complete", "menu"
        self.create_level()
    
    def create_level(self) -> None:
        """Создание уровня с кирпичами"""
        self.bricks.clear()
        
        brick_colors = [
            (RED, 1), (ORANGE, 1), (YELLOW, 1), 
            (GREEN, 2), (BLUE, 2), (PURPLE, 3)
        ]
        
        for row in range(6):
            color, health = brick_colors[row]
            for col in range(10):
                brick_x = col * 80 + 15
                brick_y = row * 40 + 50
                self.bricks.append(Brick(brick_x, brick_y, color, health + self.level - 1))
    
    def spawn_particles(self, x: int, y: int, color: Tuple[int, int, int], count: int = 10) -> None:
        """Создание частиц эффектов"""
        for _ in range(count):
            self.particles.append(Particle(x, y, color))
    
    def handle_events(self) -> None:
        """Обработка событий"""
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE and self.ball.sticky and self.game_state == "playing":
                    self.ball.launch()
                elif event.key == pygame.K_r and self.game_state != "playing":
                    self.reset_game()
                elif event.key == pygame.K_v and self.game_state == "playing":
                    # Переключение видимости селектора скорости
                    if self.speed_selector.visible:
                        self.speed_selector.hide()
                    else:
                        self.speed_selector.show()
                elif event.key == pygame.K_1 and self.game_state == "playing":
                    self.ball.decrease_speed(0.8)
                elif event.key == pygame.K_2 and self.game_state == "playing":
                    self.ball.increase_speed(1.2)
                elif event.key == pygame.K_0 and self.game_state == "playing":
                    self.ball.reset_speed()
            
            if event.type == pygame.MOUSEBUTTONDOWN:
                if self.speed_selector.visible:
                    # Обработка выбора скорости
                    selected_speed = self.speed_selector.handle_click(event.pos)
                    if selected_speed is not None and self.game_state == "playing":
                        self.ball.set_speed_multiplier(selected_speed)
                elif self.ball.sticky and self.game_state == "playing":
                    self.ball.launch()
    
    def update(self) -> None:
        """Обновление состояния игры"""
        if self.game_state != "playing" or self.speed_selector.visible:
            return
        
        # Управление ракеткой
        keys = pygame.key.get_pressed()
        if keys[pygame.K_LEFT]:
            self.paddle.move(-1)
        if keys[pygame.K_RIGHT]:
            self.paddle.move(1)
        
        # Если мяч прилип, двигаем его вместе с ракеткой
        if self.ball.sticky:
            self.ball.reset(self.paddle)
        
        # Обновление мяча
        self.ball.move()
        
        # Проверка столкновения мяча с ракеткой
        self.ball.check_collision(self.paddle)
        
        # Проверка столкновения мяча с кирпичами
        for brick in self.bricks[:]:
            if self.ball.active and self.ball.rect.colliderect(brick.rect):
                destroyed, power_up_type = brick.hit()
                
                if destroyed:
                    self.bricks.remove(brick)
                    self.paddle.score += brick.max_health * 10
                    
                    # Создание эффекта разрушения
                    self.spawn_particles(brick.rect.centerx, brick.rect.centery, brick.color, 15)
                    
                    # Создание бонуса
                    if power_up_type:
                        self.power_ups.append(
                            PowerUp(brick.rect.centerx - 15, brick.rect.centery, power_up_type)
                        )
                
                # Отскок мяча
                self.ball.speed_y *= -1
                break
        
        # Обновление бонусов
        for power_up in self.power_ups[:]:
            power_up.move()
            
            if not power_up.active:
                self.power_ups.remove(power_up)
            elif power_up.rect.colliderect(self.paddle.rect):
                power_up.apply(self.paddle, self.ball)
                self.power_ups.remove(power_up)
                
                # Эффект подбора бонуса
                self.spawn_particles(power_up.rect.centerx, power_up.rect.centery, 
                                   power_up.colors[power_up.type], 8)
        
        # Обновление частиц
        for particle in self.particles[:]:
            if not particle.update():
                self.particles.remove(particle)
        
        # Проверка условий завершения уровня
        if not self.bricks:
            self.level += 1
            self.ball.reset(self.paddle)
            self.create_level()
        
        # Проверка потери мяча
        if not self.ball.active:
            self.paddle.lives -= 1
            if self.paddle.lives <= 0:
                self.game_state = "game_over"
            else:
                self.ball.reset(self.paddle)
    
    def draw(self) -> None:
        """Отрисовка игры"""
        self.screen.fill(BLACK)
        
        # Отрисовка игровых объектов
        self.paddle.draw(self.screen)
        self.ball.draw(self.screen)
        
        for brick in self.bricks:
            brick.draw(self.screen)
        
        for power_up in self.power_ups:
            power_up.draw(self.screen)
        
        for particle in self.particles:
            particle.draw(self.screen)
        
        # Отрисовка интерфейса
        score_text = self.font.render(f"Счет: {self.paddle.score}", True, WHITE)
        lives_text = self.font.render(f"Жизни: {self.paddle.lives}", True, WHITE)
        level_text = self.font.render(f"Уровень: {self.level}", True, WHITE)
        speed_text = self.small_font.render(f"Скорость: {self.ball.get_speed_level()}", True, LIGHT_BLUE)
        
        self.screen.blit(score_text, (10, 10))
        self.screen.blit(lives_text, (SCREEN_WIDTH - 150, 10))
        self.screen.blit(level_text, (SCREEN_WIDTH // 2 - 60, 10))
        self.screen.blit(speed_text, (10, SCREEN_HEIGHT - 60))
        
        # Сообщения управления
        if self.ball.sticky and self.game_state == "playing":
            message = self.small_font.render("Нажмите ПРОБЕЛ или ЛКМ для запуска мяча", True, YELLOW)
            self.screen.blit(message, (SCREEN_WIDTH // 2 - 180, SCREEN_HEIGHT - 30))
        
        controls_text = [
            "V - Выбор скорости",
            "1 - Медленнее",
            "2 - Быстрее", 
            "0 - Сброс скорости"
        ]
        
        for i, text in enumerate(controls_text):
            control = self.small_font.render(text, True, GRAY)
            self.screen.blit(control, (SCREEN_WIDTH - 200, SCREEN_HEIGHT - 120 + i * 25))
        
        if self.game_state == "game_over":
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT))
            overlay.set_alpha(180)
            overlay.fill(BLACK)
            self.screen.blit(overlay, (0, 0))
            
            game_over_text = self.font.render("ИГРА ОКОНЧЕНА", True, RED)
            score_text = self.font.render(f"Финальный счет: {self.paddle.score}", True, WHITE)
            restart_text = self.small_font.render("Нажмите R для перезапуска", True, YELLOW)
            
            self.screen.blit(game_over_text, (SCREEN_WIDTH // 2 - 100, SCREEN_HEIGHT // 2 - 50))
            self.screen.blit(score_text, (SCREEN_WIDTH // 2 - 120, SCREEN_HEIGHT // 2))
            self.screen.blit(restart_text, (SCREEN_WIDTH // 2 - 120, SCREEN_HEIGHT // 2 + 50))
        
        # Отрисовка селектора скорости
        self.speed_selector.draw(self.screen)
        
        pygame.display.flip()
    
    def run(self) -> None:
        """Главный игровой цикл"""
        while True:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)

# Запуск игры
if __name__ == "__main__":
    game = Game()
    game.run()