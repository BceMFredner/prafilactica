import pygame
from typing import List, Optional
from scenes.base_scene import BaseScene
from entities.character import Character
from entities.info_point import InfoPoint
from ui.quiz_manager import QuizManager
from core.camera import Camera
from config.settings import (
    SCREEN_WIDTH, GROUND_Y, Colors, LEVEL_CONFIGS,
    CAMERA_OFFSET_RATIO, PARALLAX_SPEED, SCREEN_HEIGHT
)
from utils.resources import ResourceManager


class LevelScene(BaseScene):
    """Сцена игрового уровня."""

    def __init__(self, game):
        super().__init__(game)
        self.character: Optional[Character] = None
        self.info_points: List[InfoPoint] = []
        self.camera: Optional[Camera] = None
        self.quiz: Optional[QuizManager] = None

        self.level_name: str = ""
        self.level_title: str = ""
        self.level_width: int = 4000
        self.quiz_mode: bool = False
        self.quiz_triggers: List[int] = []
        self.current_quiz_idx: int = 0

        self.bg_image: Optional[pygame.Surface] = None
        self.bg_width: int = 0

    def on_enter(self, level_name: str = "pellicle") -> None:
        """Инициализация уровня."""
        self.level_name = level_name
        config = LEVEL_CONFIGS.get(level_name, LEVEL_CONFIGS["pellicle"])

        self.level_title = config["title"]
        self.level_width = config["width"]
        self.quiz_mode = (level_name == "quiz")
        self.quiz_triggers = config.get("quiz_triggers", [])
        self.current_quiz_idx = 0

        # Персонаж
        self.character = Character(100, GROUND_Y - 80)
        
        # Пример загрузки анимации из GIF (раскомментируйте и укажите свой файл)
        # from core.animation import AnimationConfig
        # config_anim = AnimationConfig(
        #     frame_range=(0, 10),      # Использовать кадры с 0 по 10
        #     frame_duration=100,       # Длительность каждого кадра 100мс
        #     size=(50, 80),            # Размер кадров
        #     skip_frames=1,            # Не пропускать кадры
        #     loop=True                 # Зациклить анимацию
        # )
        # self.character.load_animation_from_gif(
        #     "assets/images/character.gif",  # Путь к GIF файлу
        #     "idle",                         # Имя анимации
        #     config_anim                     # Конфигурация
        # )
        # self.character.set_animation("idle")
        # self.character.set_texture_mode(True)  # Включить режим текстур

        # Камера
        self.camera = Camera(SCREEN_WIDTH, self.level_width, CAMERA_OFFSET_RATIO)

        # Информационные точки
        self.info_points = [
            InfoPoint(pt["x"], pt["text"], pt["img"])
            for pt in config.get("info_points", [])
        ]

        # Викторина
        if self.quiz_mode:
            self.quiz = QuizManager()

        # Фон
        self._load_background()

    def _load_background(self) -> None:
        """Загрузка и подготовка фонового изображения."""
        # Путь указывается относительно IMAGES_DIR (assets/images/)
        self.bg_image = ResourceManager.load_image("background.png", height=SCREEN_HEIGHT)
        if self.bg_image:
            self.bg_width = self.bg_image.get_width()

    def handle_events(self, events: List[pygame.event]) -> None:
        """Обработка событий уровня."""
        for event in events:
            if event.type == pygame.QUIT:
                self.game.running = False
                return

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.game.switch_scene("menu")
                    return
                if event.key == pygame.K_SPACE and not self._is_quiz_active():
                    self.character.jump()

            # Обработка викторины
            if self._is_quiz_active() and event.type == pygame.MOUSEBUTTONDOWN:
                if self.quiz.handle_click(event.pos):
                    if not self.quiz.next_question():
                        self.game.switch_scene("menu")

    def update(self, dt: float) -> None:
        """Обновление логики уровня."""
        if not self.character or self._is_quiz_active():
            return

        # Управление
        keys = pygame.key.get_pressed()
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.character.move(1)
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.character.move(-1)

        # Физика
        self.character.update()
        self.character.constrain_position(0, self.level_width)

        # Обновление анимаций (если есть)
        if hasattr(self.character, 'current_animation') and self.character.current_animation:
            self.character.current_animation.update(int(dt * 1000))  # dt в секундах, переводим в мс

        # Проверка триггеров викторины
        if self.quiz_mode and self.current_quiz_idx < len(self.quiz_triggers):
            if self.character.x >= self.quiz_triggers[self.current_quiz_idx]:
                self.character.x = self.quiz_triggers[self.current_quiz_idx]
                self.quiz.start(self.current_quiz_idx)

        # Обновление камеры
        self.camera.update(self.character.x)

        # Активация инфо-точек
        for point in self.info_points:
            point.check_activation(self.character.x)

    def draw(self) -> None:
        """Отрисовка уровня."""
        self._draw_background()
        self._draw_info_points()
        self._draw_character()
        self._draw_ui()

        if self._is_quiz_active():
            self.quiz.draw(self.screen)

    def _draw_background(self) -> None:
        """Отрисовка циклического фона с параллаксом."""
        if self.bg_image and self.camera:
            # Позиция фона зависит от позиции камеры с эффектом параллакса
            bg_offset = -(self.camera.x * PARALLAX_SPEED) % self.bg_width

            # Рисуем фон циклично: сначала заполняем всю ширину экрана
            x = bg_offset
            while x < SCREEN_WIDTH:
                self.screen.blit(self.bg_image, (x, 0))
                x += self.bg_width

            # Если нужно, дорисовываем еще один тайл слева (для плавного перехода)
            if bg_offset > 0:
                self.screen.blit(self.bg_image, (bg_offset - self.bg_width, 0))
        else:
            self.screen.fill(Colors.SKY_BLUE)

    def _draw_info_points(self) -> None:
        """Отрисовка информационных точек."""
        offset = -self.camera.x if self.camera else 0
        for point in self.info_points:
            point.draw_marker(self.screen, offset, GROUND_Y)
            point.draw(self.screen, offset)

    def _draw_character(self) -> None:
        """Отрисовка персонажа."""
        if not self.character or not self.camera:
            return

        offset = -self.camera.x
        self.character.draw_shadow(self.screen, offset)
        self.character.draw(self.screen, offset)

    def _draw_ui(self) -> None:
        """Отрисовка интерфейса."""
        font = pygame.font.Font(None, 36)

        # Заголовок уровня
        title = font.render(self.level_title if not self.quiz_mode else "Забег: Викторина",
                            True, Colors.WHITE)
        pygame.draw.rect(self.screen, Colors.DARK_BLUE, (10, 10, 300, 50), border_radius=10)
        self.screen.blit(title, (20, 20))

        # Прогресс-бар
        if self.character:
            progress = self.character.x / self.level_width * 100
            pygame.draw.rect(self.screen, Colors.DARK_BLUE,
                             (SCREEN_WIDTH // 2 - 100, 10, 200, 20))
            pygame.draw.rect(self.screen, Colors.GREEN,
                             (SCREEN_WIDTH // 2 - 100, 10, 200 * progress / 100, 20))

    def _is_quiz_active(self) -> bool:
        """Проверка активности викторины."""
        return self.quiz_mode and self.quiz and self.quiz.active