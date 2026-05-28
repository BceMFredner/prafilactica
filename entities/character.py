import pygame
from config.settings import (
    GRAVITY, JUMP_FORCE, GROUND_Y, HITBOX_SIZE, ANIM_OFFSET,
    SHADOW_BASE_WIDTH, SHADOW_MIN_WIDTH, SHADOW_HEIGHT,
    SHADOW_SCALE_FACTOR, SHADOW_Y_OFFSET,
    Colors
)
from typing import Optional, Dict, TYPE_CHECKING

if TYPE_CHECKING:
    from core.animation import Animation, AnimationConfig


class Character:
    """Игровой персонаж с физикой и отрисовкой."""

    def __init__(self, x: int, y: int):
        self.rect = pygame.Rect(x, y, HITBOX_SIZE[0], HITBOX_SIZE[1])
        self.velocity_y: float = 0
        self.on_ground: bool = True
        self.direction: int = 1
        self.last_direction: int = 1  # Последнее направление движения для idle
        self.jump_cooldown: int = 0
        self.color = Colors.BLUE
        self.speed: int = 7

        self.animation_offset_y: int = ANIM_OFFSET

        # Анимации персонажа
        self.animations: Dict[str, 'Animation'] = {}
        self.current_animation: Optional['Animation'] = None
        self.use_texture: bool = False  # Использовать текстуру вместо стандартной отрисовки
        
    def add_animation(self, name: str, animation: 'Animation') -> None:
        """Добавить анимацию персонажу."""
        self.animations[name] = animation
        
    def set_animation(self, name: str, reset: bool = True) -> bool:
        """
        Установить активную анимацию.
        
        Args:
            name: Имя анимации
            reset: Сбросить анимацию в начало
            
        Returns:
            True если анимация найдена и установлена
        """
        if name in self.animations:
            if self.current_animation != self.animations[name]:
                self.current_animation = self.animations[name]
                self.current_animation.play(reset=reset)
            return True
        return False
        
    def get_animation(self, name: str) -> Optional['Animation']:
        """Получить анимацию по имени."""
        return self.animations.get(name)
        
    def load_animation_from_gif(self, gif_path: str, animation_name: str,
                                config: Optional['AnimationConfig'] = None) -> 'Animation':
        """
        Загрузить анимацию из GIF файла.
        
        Args:
            gif_path: Путь к GIF файлу
            animation_name: Имя анимации для хранения
            config: Конфигурация извлечения кадров
            
        Returns:
            Объект Animation
        """
        # Ленивый импорт для избежания циклического импорта
        from core.animation import TextureManager
        animation = TextureManager.load_gif_animation(gif_path, animation_name, config)
        self.add_animation(animation_name, animation)
        return animation
        
    def load_texture(self, texture_path: str, size: Optional[tuple] = None) -> pygame.Surface:
        """Загрузить текстуру для персонажа."""
        from core.animation import TextureManager
        return TextureManager.load_texture(texture_path, size=size)
        
    def set_texture_mode(self, enabled: bool) -> None:
        """Включить/выключить режим использования текстур."""
        self.use_texture = enabled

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
            self.last_direction = self.direction  # Запоминаем последнее направление движения

    def constrain_position(self, min_x: int, max_x: int) -> None:
        """Ограничение позиции в пределах уровня."""
        self.rect.x = max(min_x, min(self.rect.x, max_x - self.rect.width))

    def draw(self, surface: pygame.Surface, offset_x: int = 0) -> None:
        """Отрисовка персонажа."""
        screen_x = self.rect.x + offset_x
        screen_y_base = self.rect.y

        # Если включён режим текстур и есть активная анимация
        if self.use_texture and self.current_animation:
            frame = self.current_animation.get_current_frame()
            if frame:
                # Отражаем по горизонтали если направление влево
                # Для idle используем last_direction, для остальных - direction
                flip_direction = self.last_direction if self.current_animation == self.animations.get('idle') else self.direction

                frame_width = frame.get_width()
                draw_x = screen_x + (self.rect.width - frame_width) // 2

                # Смещаем анимацию по вертикали относительно хитбокса
                draw_y = screen_y_base + self.animation_offset_y

                if flip_direction < 0:
                    flipped_frame = pygame.transform.flip(frame, True, False)
                    surface.blit(flipped_frame, (draw_x, draw_y))
                else:
                    surface.blit(frame, (draw_x, draw_y))
                return
                
        # Стандартная отрисовка (если нет текстуры или режим выключен)
                # Тело - центрируем относительно хитбокса
                body_width = 50
                body_x = screen_x + (self.rect.width - body_width) // 2
                pygame.draw.rect(surface, self.color,
                                 (body_x, screen_y_base, body_width, self.rect.height),
                                 border_radius=10)

                # Голова - по центру хитбокса
                head_radius = 25
                pygame.draw.circle(surface, Colors.SKIN,
                                   (screen_x + self.rect.width // 2, screen_y_base - head_radius), head_radius)

                # Глаз с учётом направления
                eye_offset = 10 if self.direction > 0 else -10
                pygame.draw.circle(surface, Colors.BLACK,
                                   (screen_x + self.rect.width // 2 + eye_offset, screen_y_base - 25), 5)

                # Ноги с анимацией - от низа хитбокса
                leg_offset = self._calculate_leg_offset()
                pygame.draw.line(surface, self.color,
                                 (screen_x + 15, screen_y_base + self.rect.height),
                                 (screen_x + 15, screen_y_base + self.rect.height + 20 + leg_offset), 8)
                pygame.draw.line(surface, self.color,
                                 (screen_x + 35, screen_y_base + self.rect.height),
                                 (screen_x + 35, screen_y_base + self.rect.height + 20 - leg_offset), 8)

    def _calculate_leg_offset(self) -> int:
        """Расчёт смещения ног для анимации."""
        if not self.on_ground:
            return 5
        return 10 if pygame.time.get_ticks() % 500 < 250 else -10

    def draw_shadow(self, surface: pygame.Surface, offset_x: int = 0) -> None:
        """Отрисовка тени под персонажем."""
        # Тень центрируется по горизонтали относительно центра хитбокса
        screen_x = self.rect.x + offset_x
        # Ширина тени зависит от вертикальной скорости (чем выше прыжок, тем меньше тень)
        shadow_width = max(
            SHADOW_MIN_WIDTH,
            SHADOW_BASE_WIDTH - abs(int(self.velocity_y)) * SHADOW_SCALE_FACTOR
        )
        # Центрируем тень по центру хитбокса персонажа
        shadow_x = screen_x + (self.rect.width - shadow_width) // 2
        # Позиция Y с настраиваемым смещением - тень двигается вместе с персонажем по Y
        shadow_y = self.rect.y + self.rect.height - SHADOW_HEIGHT // 2 + SHADOW_Y_OFFSET
        pygame.draw.ellipse(surface, Colors.SHADOW,
                            (shadow_x, shadow_y, shadow_width, SHADOW_HEIGHT))

    @property
    def x(self) -> int:
        return self.rect.x

    @x.setter
    def x(self, value: int) -> None:
        self.rect.x = value

    @property
    def y(self) -> int:
        return self.rect.y

    @y.setter
    def y(self, value: int) -> None:
        self.rect.y = value