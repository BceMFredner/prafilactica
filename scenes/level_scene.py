import pygame
from typing import List, Optional
from scenes.base_scene import BaseScene
from entities.character import Character
from entities.info_point import InfoPoint
from entities.npc import NPC
from ui.quiz_manager import QuizManager
# Прямой импорт вместо from core.camera import Camera для избежания циклического импорта
import core.camera as camera_module
Camera = camera_module.Camera

from config.settings import (
    VIRTUAL_WIDTH, GROUND_Y, Colors, LEVEL_CONFIGS,
    CAMERA_OFFSET_RATIO, PARALLAX_SPEED, VIRTUAL_HEIGHT, PLAYER_SIZE,
    CHARACTER_BODY_WIDTH, CHARACTER_HEAD_RADIUS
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
        # Дебаг режим для отображения хитбоксов
        self.debug_mode: bool = False

        # NPC персонажи
        self.npcs: List[NPC] = []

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
        
        # Загрузка анимаций из GIF файлов
        from core.animation import AnimationConfig
        
        # === IDLE (бездействие) - 4 кадра ===
        idle_config = AnimationConfig(
            frame_range=(0, 3),        # Кадры с 0 по 3 (всего 4 кадра)
            frame_duration=300,        # 150мс на кадр = медленная анимация
            size=PLAYER_SIZE,           # Размер персонажа 256x256
            skip_frames=0,             # Без пропуска кадров
            loop=True                  # Зациклить
        )
        self.character.load_animation_from_gif(
            "assets/images/pasha_idle.gif",
            "idle",
            idle_config
        )
        
        # === WALK (ходьба) - 6 кадров ===
        walk_config = AnimationConfig(
            frame_range=(0, 5),        # Кадры с 0 по 5 (всего 6 кадров)
            frame_duration=210,        # 100мс на кадр = быстрее чем idle
            size=PLAYER_SIZE,           # Размер персонажа 256x256
            skip_frames=0,             # Без пропуска кадров
            loop=True                  # Зациклить
        )
        self.character.load_animation_from_gif(
            "assets/images/pasha_walk.gif",
            "walk",
            walk_config
        )
        
        # === JUMP (прыжок) - 8 кадров ===
        jump_config = AnimationConfig(
            frame_range=(3, 6),        # Кадры с 0 по 7 (всего 8 кадров)
            frame_duration=250,         # 80мс на кадр = быстрая анимация
            size=PLAYER_SIZE,           # Размер персонажа 256x256
            skip_frames=0,             # Без пропуска кадров
            loop=False                 # НЕ зацикливать (проиграть 1 раз)
        )
        self.character.load_animation_from_gif(
            "assets/images/pasha_jump.gif",
            "jump",
            jump_config
        )
        
        # Установить начальную анимацию и включить режим текстур
        self.character.set_animation("idle")
        self.character.set_texture_mode(True)

        # Камера
        self.camera = Camera(VIRTUAL_WIDTH, self.level_width, CAMERA_OFFSET_RATIO)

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

        # NPC персонажи для уровней
        self._create_npcs()

    def _create_npcs(self) -> None:
        """Создание NPC персонажей для уровня."""
        self.npcs = []

        # Получаем конфигурацию NPC из LEVEL_CONFIGS для текущего уровня
        config = LEVEL_CONFIGS.get(self.level_name, LEVEL_CONFIGS["pellicle"])
        level_npcs = config.get("npc_positions", [])

        for npc_config in level_npcs:
            npc = NPC(
                x=npc_config["x"],
                y=GROUND_Y,
                idle_gif=npc_config["idle"],
                speak_gif=npc_config["speak"],
                scale=npc_config.get("scale", (512, 512))
            )
            if npc.current_animation:
                self.npcs.append(npc)

    def _load_background(self) -> None:
        """Загрузка и подготовка фонового изображения."""
        # Путь указывается относительно IMAGES_DIR (assets/images/)
        self.bg_image = ResourceManager.load_image("background.png", height=VIRTUAL_HEIGHT)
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
                if event.key == pygame.K_F1:
                    self.debug_mode = not self.debug_mode
                    return
                if event.key == pygame.K_SPACE and not self._is_quiz_active():
                    self.character.jump()
                    
                # Обработка взаимодействия с клавиатурой в режиме викторины
                if self._is_quiz_active():
                    key_name = pygame.key.name(event.key)
                    if self.quiz.handle_interaction(self.character.x, self.character.rect.y, key_name):
                        # Ответ выбран
                        pass  # Логика перехода обрабатывается в update через проверку answered

            # Обработка викторины мышью (для обратной совместимости)
            if self._is_quiz_active() and event.type == pygame.MOUSEBUTTONDOWN:
                virtual_pos = self.game.get_virtual_mouse_pos()
                if self.quiz.handle_click(virtual_pos):
                    pass  # Логика перехода обрабатывается в update через проверку answered

    def update(self, dt: float) -> None:
        """Обновление логики уровня."""
        if not self.character:
            return
            
        if self._is_quiz_active():
            # Если викторина активна и ответ дан, обрабатываем переход
            if self.quiz.answered:
                # Ждем немного перед переходом (можно добавить таймер)
                import time
                if not hasattr(self, '_quiz_answer_time'):
                    self._quiz_answer_time = time.time()
                
                if time.time() - self._quiz_answer_time > 1.5:  # 1.5 секунды задержка
                    delattr(self, '_quiz_answer_time')
                    
                    if self.quiz.selected_idx == self.quiz.correct_idx:
                        # Правильный ответ - переходим к следующему вопросу
                        if not self.quiz.next_question():
                            self.game.switch_scene("menu")
                        else:
                            # Сбрасываем состояние для нового вопроса
                            self.quiz.show_question = False
                            self.character.x = 100  # Возвращаем персонажа в начало
                            self.camera.update(self.character.x)
                    else:
                        # Неправильный ответ - сбрасываем для повторной попытки
                        self.quiz.answered = False
                        self.quiz.selected_idx = -1
            return

        # Управление
        keys = pygame.key.get_pressed()
        is_moving = keys[pygame.K_RIGHT] or keys[pygame.K_d] or keys[pygame.K_LEFT] or keys[pygame.K_a]
        
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.character.move(1)
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.character.move(-1)

        # Физика
        self.character.update()
        self.character.constrain_position(0, self.level_width)

        # === Переключение анимаций ===
        if not self.character.on_ground:
            # В воздухе - анимация прыжка
            if self.character.current_animation != self.character.get_animation("jump"):
                self.character.set_animation("jump", reset=True)
        elif is_moving:
            # Движение - анимация ходьбы
            if self.character.current_animation != self.character.get_animation("walk"):
                self.character.set_animation("walk", reset=False)
        else:
            # Стоит на месте - анимация бездействия
            if self.character.current_animation != self.character.get_animation("idle"):
                self.character.set_animation("idle", reset=False)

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

        # Активация инфо-точек (используем центр хитбокса персонажа)
        for point in self.info_points:
            point.check_activation(self.character.x, self.character.rect)

            # Обновление состояния NPC
            for npc in self.npcs:
                # Проверяем, находится ли игрок близко к NPC (в пределах 400 пикселей)
                is_player_near = npc.check_trigger(self.character.x, trigger_radius=350)

                # Включаем speak анимацию только если игрок близко к NPC (< 400px)
                if is_player_near:
                    npc.set_speaking(True)
                else:
                    # Игрок отошел дальше 400px - idle анимация
                    npc.set_speaking(False)

            # Обновление анимаций NPC
            for npc in self.npcs:
                npc.update(dt)


    def draw(self) -> None:
            """Отрисовка уровня."""
            self._draw_background()
            self._draw_info_points()
            self._draw_npcs()
            self._draw_character()
            self._draw_ui()

            if self._is_quiz_active():
                self.quiz.draw(self.screen)

    def _draw_background(self) -> None:
        """Отрисовка циклического фона с параллаксом."""
        # Для режима викторины используем другой фон
        if self.quiz_mode and self._is_quiz_active():
            # Загружаем и рисуем специальный фон для викторины
            from config.settings import IMAGES_DIR
            from pathlib import Path
            
            quiz_bg_path = IMAGES_DIR / "quiz_background.png"
            if quiz_bg_path.exists():
                quiz_bg = pygame.image.load(str(quiz_bg_path)).convert_alpha()
                quiz_bg = pygame.transform.scale(quiz_bg, (VIRTUAL_WIDTH, VIRTUAL_HEIGHT))
                self.screen.blit(quiz_bg, (0, 0))
            else:
                # Резервный вариант - темно-фиолетовый фон
                self.screen.fill((60, 40, 80))
                
                # Рисуем декоративные элементы на фоне (силуэты дверей)
                door_width = 200
                door_height = 350
                door_spacing = 100
                total_width = door_width * 3 + door_spacing * 2
                start_x = (VIRTUAL_WIDTH - total_width) // 2
                door_y = GROUND_Y - door_height
                
                for i in range(3):
                    x = start_x + i * (door_width + door_spacing)
                    # Тень за дверью
                    shadow_rect = pygame.Rect(x + 10, door_y + 10, door_width, door_height)
                    pygame.draw.rect(self.screen, (40, 30, 60), shadow_rect, border_radius=15)
        elif self.bg_image and self.camera:
            # Позиция фона зависит от позиции камеры с эффектом параллакса
            bg_offset = -(self.camera.x * PARALLAX_SPEED) % self.bg_width

            # Рисуем фон циклично: сначала заполняем всю ширину экрана
            x = bg_offset
            while x < VIRTUAL_WIDTH:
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
            point.draw_marker(self.screen, offset, GROUND_Y, self.debug_mode)
            point.draw(self.screen, offset, self.debug_mode)

    def _draw_npcs(self) -> None:
        """Отрисовка NPC персонажей."""
        if not self.camera:
            return

        offset = -self.camera.x
        for npc in self.npcs:
            npc.draw(self.screen, offset)

    def _draw_character(self) -> None:
        """Отрисовка персонажа."""
        if not self.character or not self.camera:
            return

        offset = -self.camera.x
        self.character.draw_shadow(self.screen, offset)
        self.character.draw(self.screen, offset)

        # Отрисовка хитбоксов в дебаг режиме
        if self.debug_mode:
            # Хитбокс персонажа
            debug_rect = pygame.Rect(self.character.rect.x + offset,
                                     self.character.rect.y,
                                     self.character.rect.width,
                                     self.character.rect.height)
            pygame.draw.rect(self.screen, Colors.RED, debug_rect, 2)

            # Линия направления
            center_x = self.character.rect.centerx + offset
            center_y = self.character.rect.centery
            direction_end_x = center_x + (CHARACTER_BODY_WIDTH * self.character.direction)
            pygame.draw.line(self.screen, Colors.GREEN,
                             (center_x, center_y),
                             (direction_end_x, center_y), 3)

            # Хитбокс пола (линия земли)
            ground_y = GROUND_Y
            pygame.draw.line(self.screen, Colors.BLUE,
                             (0, ground_y),
                             (VIRTUAL_WIDTH, ground_y), 3)

            # Подпись для пола
            font = pygame.font.Font(None, 24)
            ground_label = font.render("GROUND HITBOX", True, Colors.BLUE)
            self.screen.blit(ground_label, (10, ground_y - 25))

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
                             (VIRTUAL_WIDTH // 2 - 100, 10, 200, 20))
            pygame.draw.rect(self.screen, Colors.GREEN,
                             (VIRTUAL_WIDTH // 2 - 100, 10, 200 * progress / 100, 20))
            # Индикатор дебаг режима
        debug_text = font.render("DEBUG: ON" if self.debug_mode else "DEBUG: OFF",
                                 True, Colors.RED if self.debug_mode else Colors.GRAY)
        self.screen.blit(debug_text, (VIRTUAL_WIDTH - 150, 10))

        # Отрисовка направления взгляда (используем константы)
        if self.debug_mode and self.character:
            offset = -self.camera.x
            center_x = self.character.rect.centerx + offset
            center_y = self.character.rect.centery
            direction_end_x = center_x + (CHARACTER_BODY_WIDTH * self.character.direction)
            pygame.draw.line(self.screen, Colors.YELLOW,
                             (center_x, center_y),
                             (direction_end_x, center_y), 2)

    def _is_quiz_active(self) -> bool:
        """Проверка активности викторины."""
        return self.quiz_mode and self.quiz and self.quiz.active