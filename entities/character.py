import pygame
from config.settings import (
    GRAVITY, JUMP_FORCE, GROUND_Y, CHAR_WIDTH, CHAR_HEIGHT,
    Colors
)


class Character:
    """Игровой персонаж с физикой и отрисовкой."""

    def __init__(self, x: int, y: int):
        self.rect = pygame.Rect(x, y, CHAR_WIDTH, CHAR_HEIGHT)
        self.velocity_y: float = 0
        self.on_ground: bool = True
        self.direction: int = 1
        self.jump_cooldown: int = 0
        self.color = Colors.BLUE
        self.speed: int = 5

    def update(self) -> None:
        """Обновление физики персонажа."""
        if not self.on_ground:
            self.velocity_y += GRAVITY
        self.velocity_y = min(self.velocity_y, 15)

        self.rect.y += int(self.velocity_y)

        if self.rect.bottom >= GROUND_Y:
            self.rect.bottom = GROUND_Y
            self.velocity_y = 0
            self.on_ground = True

        if self.jump_cooldown > 0:
            self.jump_cooldown -= 1

    def jump(self) -> bool:
        """Прыжок. Возвращает True если успешно."""
        if self.on_ground and self.jump_cooldown == 0:
            self.velocity_y = JUMP_FORCE
            self.on_ground = False
            self.jump_cooldown = 10
            return True
        return False

    def move(self, dx: int) -> None:
        """Перемещение по горизонтали."""
        self.rect.x += dx * self.speed
        if dx != 0:
            self.direction = 1 if dx > 0 else -1

    def constrain_position(self, min_x: int, max_x: int) -> None:
        """Ограничение позиции в пределах уровня."""
        self.rect.x = max(min_x, min(self.rect.x, max_x - self.rect.width))

    def draw(self, surface: pygame.Surface, offset_x: int = 0) -> None:
        """Отрисовка персонажа."""
        screen_x = self.rect.x + offset_x
        screen_y = self.rect.y

        # Тело
        pygame.draw.rect(surface, self.color,
                         (screen_x, screen_y, self.rect.width, self.rect.height),
                         border_radius=10)

        # Голова
        pygame.draw.circle(surface, Colors.SKIN,
                           (screen_x + self.rect.width // 2, screen_y - 20), 25)

        # Глаз с учётом направления
        eye_offset = 10 if self.direction > 0 else -10
        pygame.draw.circle(surface, Colors.BLACK,
                           (screen_x + self.rect.width // 2 + eye_offset, screen_y - 25), 5)

        # Ноги с анимацией
        leg_offset = self._calculate_leg_offset()
        pygame.draw.line(surface, self.color,
                         (screen_x + 15, screen_y + self.rect.height),
                         (screen_x + 15, screen_y + self.rect.height + 20 + leg_offset), 8)
        pygame.draw.line(surface, self.color,
                         (screen_x + 35, screen_y + self.rect.height),
                         (screen_x + 35, screen_y + self.rect.height + 20 - leg_offset), 8)

    def _calculate_leg_offset(self) -> int:
        """Расчёт смещения ног для анимации."""
        if not self.on_ground:
            return 5
        return 10 if pygame.time.get_ticks() % 500 < 250 else -10

    def draw_shadow(self, surface: pygame.Surface, offset_x: int = 0) -> None:
        """Отрисовка тени под персонажем."""
        screen_x = self.rect.x + offset_x
        shadow_width = max(20, 40 - abs(int(self.velocity_y)) * 2)
        pygame.draw.ellipse(surface, Colors.SHADOW,
                            (screen_x + 5, GROUND_Y - 5, shadow_width, 10))

    @property
    def x(self) -> int:
        return self.rect.x

    @x.setter
    def x(self, value: int) -> None:
        self.rect.x = value

    @property
    def y(self) -> int:
        return self.rect.y