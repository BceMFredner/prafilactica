import pygame


class NPC:
    """Статический персонаж (NPC) с анимацией idle/speak."""

    def __init__(self, x: int, y: int,
                 idle_gif: str, speak_gif: str,
                 scale: tuple = (256, 256)):
        """
        Инициализация NPC.

        Args:
            x: Позиция X на уровне
            y: Позиция Y на уровне (GROUND_Y по умолчанию)
            idle_gif: Путь к GIF анимации бездействия
            speak_gif: Путь к GIF анимации разговора
            scale: Размер для масштабирования анимации (width, height)
        """
        self.x = x
        self.y = y
        self.scale = scale
        self.is_speaking = False

        # Загрузка анимаций
        self.idle_animation = None
        self.speak_animation = None
        self.current_animation = None

        self._load_animations(idle_gif, speak_gif)

    def _load_animations(self, idle_gif: str, speak_gif: str) -> None:
        """Загрузка анимаций из GIF файлов."""
        from core.animation import AnimationConfig, TextureManager

        config = AnimationConfig(
            frame_range=(0, 100),  # Все кадры (большое число)
            frame_duration=200,      # 200мс на кадр
            size=self.scale,         # Масштабирование
            skip_frames=1,
            loop=True
        )

        try:
            self.idle_animation = TextureManager.load_gif_animation(
                idle_gif, f"idle_{self.x}", config
            )

            self.speak_animation = TextureManager.load_gif_animation(
                speak_gif, f"speak_{self.x}", config
            )

            # Установить idle анимацию по умолчанию
            self.current_animation = self.idle_animation
            if self.current_animation:
                self.current_animation.play()
        except Exception as e:
            print(f"Ошибка загрузки анимации NPC: {e}")
            import traceback
            traceback.print_exc()

    def set_speaking(self, speaking: bool) -> None:
        """Установить режим разговора."""
        if speaking != self.is_speaking:
            self.is_speaking = speaking

            if speaking:
                self.current_animation = self.speak_animation
            else:
                self.current_animation = self.idle_animation

            if self.current_animation:
                self.current_animation.play(reset=True)

    def update(self, dt: float) -> None:
        """Обновление анимации."""
        if self.current_animation:
            self.current_animation.update(int(dt * 1000))

    def draw(self, surface: pygame.Surface, offset_x: int) -> None:
        """Отрисовка NPC."""
        if not self.current_animation:
            return

        frame = self.current_animation.get_current_frame()
        if not frame:
            return

        screen_x = self.x + offset_x
        frame_width = frame.get_width()
        frame_height = frame.get_height()
        draw_x = screen_x - (frame_width // 2)
        draw_y = self.y - frame_height  # Рисуем от земли вверх

        surface.blit(frame, (draw_x, draw_y))

    def check_trigger(self, char_x: int, trigger_radius: int = 50) -> bool:
        """
        Проверка активации триггера персонажем.

        Args:
            char_x: Позиция X персонажа
            trigger_radius: Радиус активации

        Returns:
            True если персонаж в радиусе активации
        """
        return abs(char_x - self.x) < trigger_radius