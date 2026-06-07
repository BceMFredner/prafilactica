import pygame
from typing import List, Optional
from scenes.base_scene import BaseScene
from entities.character import Character
from core.camera import Camera
from core.animation import Animation, AnimationConfig, TextureManager
from config.settings import (
    VIRTUAL_WIDTH, VIRTUAL_HEIGHT, GROUND_Y, Colors,
    QUIZ_QUESTIONS, PLAYER_SIZE, LEVEL_CONFIGS
)
import random
import time


class QuizDoor:
    """Дверь с вариантом ответа."""

    def __init__(self, x: int, y: int, width: int, height: int, answer_index: int):
        self.x = x  # Позиция в мире
        self.y = y
        self.rect = pygame.Rect(x, y, width, height)
        self.answer_index = answer_index
        self.interaction_rect = pygame.Rect(
            x, y, width, height+200
        )
        self.text_visible = False
        self.door_texture: Optional[pygame.Surface] = None
        self.visible = True  # Видима ли дверь (для анимации открытия)
        # Невидимый прямоугольник над дверью для эффекта вхождения персонажа
        self.occluder_rect = pygame.Rect(x, y - 200, width, 200)  # Над дверью

    def load_texture(self, texture_path: str) -> None:
        """Загрузка текстуры двери."""
        try:
            self.door_texture = TextureManager.load_texture(texture_path, size=(self.rect.width, self.rect.height))
        except Exception as e:
            print(f"Не удалось загрузить текстуру двери: {e}")
            self.door_texture = None

    def draw(self, surface: pygame.Surface, is_correct: bool = False, is_wrong: bool = False) -> None:
        """Отрисовка двери без смещения (для UI)."""
        self._draw_internal(surface, self.rect, is_correct, is_wrong)

    def draw_with_offset(self, surface: pygame.Surface, offset: int, is_correct: bool = False, is_wrong: bool = False) -> None:
        """Отрисовка двери со смещением камеры (привязка к миру)."""
        if not self.visible:
            return
        offset_rect = pygame.Rect(
            self.rect.x + offset,
            self.rect.y,
            self.rect.width,
            self.rect.height
        )
        self._draw_internal(surface, offset_rect, is_correct, is_wrong)

    def _draw_internal(self, surface: pygame.Surface, rect: pygame.Rect, is_correct: bool, is_wrong: bool) -> None:
        """Внутренний метод отрисовки."""
        if self.door_texture:
            # Рисуем текстуру двери
            surface.blit(self.door_texture, (rect.x, rect.y))

            # Подсветка для правильного/неправильного варианта
            if is_correct:
                overlay = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
                overlay.fill((46, 204, 113, 100))  # Зеленый полупрозрачный
                surface.blit(overlay, (rect.x, rect.y))
            elif is_wrong:
                overlay = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
                overlay.fill((231, 76, 60, 100))  # Красный полупрозрачный
                surface.blit(overlay, (rect.x, rect.y))

        else:
            # Fallback если текстура не загружена
            if is_correct:
                color = Colors.GREEN
            elif is_wrong:
                color = Colors.RED
            else:
                color = Colors.DARK_BLUE

            pygame.draw.rect(surface, color, rect, border_radius=15)
            pygame.draw.rect(surface, Colors.WHITE, rect, 3, border_radius=15)


    def can_interact(self, player_x: int) -> bool:
        """Проверка возможности взаимодействия (использует мировые координаты)."""
        return self.interaction_rect.collidepoint(player_x, GROUND_Y - 100)


class QuizNPC:
    """NPC который задает вопросы с GIF анимацией."""

    def __init__(self, x: int, y: int):
        self.x = x
        self.y = y
        self.rect = pygame.Rect(x - 128, y - 512, 256, 512)
        self.interaction_radius = 200
        self.animation: Optional[Animation] = None
        self.texture_mode = False

    def load_animation(self, gif_path: str) -> None:
        """Загрузка GIF анимации для NPC."""
        try:
            anim_config = AnimationConfig(
                frame_range=(0, 7),
                frame_duration=200,
                size=(512, 512),
                skip_frames=0,
                loop=True
            )
            self.animation = TextureManager.load_gif_animation(gif_path, "ktoto_idle", anim_config)
            self.animation.play(reset=True)
            self.texture_mode = True
        except Exception as e:
            print(f"Не удалось загрузить анимацию NPC: {e}")
            self.texture_mode = False

    def update_animation(self, dt: float) -> None:
        """Обновление анимации."""
        if self.animation and self.texture_mode:
            self.animation.update(int(dt * 1000))

    def draw(self, surface: pygame.Surface) -> None:
        """Отрисовка NPC без смещения."""
        self._draw_internal(surface, self.x, self.y)

    def draw_with_offset(self, surface: pygame.Surface, offset: int) -> None:
        """Отрисовка NPC со смещением камеры (привязка к миру)."""
        world_x = self.x + offset
        self._draw_internal(surface, world_x, self.y)

    def _draw_internal(self, surface: pygame.Surface, draw_x: int, draw_y: int) -> None:
        """Внутренний метод отрисовки NPC."""
        if self.texture_mode and self.animation:
            frame = self.animation.get_current_frame()
            if frame:
                frame_x = draw_x - frame.get_width() // 2
                frame_y = draw_y - frame.get_height()
                surface.blit(frame, (frame_x, frame_y))
        else:
            body_rect = pygame.Rect(draw_x - 40, draw_y - 150, 80, 150)
            pygame.draw.rect(surface, Colors.PURPLE, body_rect, border_radius=20)
            head_pos = (draw_x, draw_y - 170)
            pygame.draw.circle(surface, Colors.SKIN, head_pos, 30)
            pygame.draw.circle(surface, Colors.BLACK, (draw_x - 10, draw_y - 175), 5)
            pygame.draw.circle(surface, Colors.BLACK, (draw_x + 10, draw_y - 175), 5)

        font = pygame.font.Font(None, 28)
        text = font.render("[E] Говорить", True, Colors.WHITE)
        text_bg = pygame.Surface((text.get_width() + 20, text.get_height() + 10), pygame.SRCALPHA)
        text_bg.fill((0, 0, 0, 150))
        surface.blit(text_bg, (draw_x - text.get_width() // 2 - 10, draw_y - 540))
        surface.blit(text, (draw_x - text.get_width() // 2, draw_y - 535))

    def can_interact(self, player_x: int, player_y: int) -> bool:
        """Проверка расстояния для взаимодействия."""
        distance = abs(player_x - self.x)
        return distance < self.interaction_radius


class QuizScene(BaseScene):
    """Отдельная сцена для викторины."""

    def __init__(self, game):
        super().__init__(game)

        self.character: Optional[Character] = None
        self.camera: Optional[Camera] = None
        self.bg_image: Optional[pygame.Surface] = None
        self.bg_width: int = 0
        self.level_width: int = 0

        # Элементы викторины
        self.npc: Optional[QuizNPC] = None
        self.doors: List[QuizDoor] = []

        # Состояние викторины
        import random
        self.questions = random.sample(QUIZ_QUESTIONS, 10)
        print("Выбранные вопросы:")
        for i, q in enumerate(self.questions):
            print(f"{i + 1}. {q['q'][:50]}...")
        self.current_idx = 0
        self.current_idx: int = 0
        self.active: bool = False
        self.answered: bool = False
        self.selected_idx: int = -1
        self.correct_idx: int = -1
        self.selected_door: Optional[QuizDoor] = None

        self.show_question: bool = False
        self.question_text: str = ""
        self.door_answers: List[int] = []

        self._quiz_answer_time: float = 0

        # Жизни игрока
        self.lives: int = 3
        self.max_lives: int = 3
        self.lives_trigger: bool = False
        # Текстуры сердец для отображения жизней
        self.heart_full: Optional[pygame.Surface] = None
        self.heart_empty: Optional[pygame.Surface] = None
        self._load_heart_textures()

        # Анимации взаимодействия с дверью
        self.door_interaction_state: str = "none"  # none, approaching, interacting, entering, exiting, walking_in, bumping, blinking
        self._interaction_timer: float = 0
        self._door_animation_start_x: int = 0
        self._camera_transition: bool = False
        self._camera_target_x: float = 0
        self._camera_transition_progress: float = 0
        self._exit_door_x: int = 0  # X позиция двери для выхода
        
        # Анимации для взаимодействия
        self.walk_up_anim: Optional[Animation] = None
        self.interact_anim: Optional[Animation] = None
        self.bump_anim: Optional[Animation] = None
        self.blink_anim: Optional[Animation] = None
        self._blink_timer: float = 0
        self._bump_hold_timer: float = 0  # Таймер удержания последнего кадра bump
        self._blink_state: int = 0  # Счётчик циклов моргания (0-7: 4 цикла вкл/выкл)
        self._blink_visible: bool = True  # Видимость персонажа при моргании
        
        # Параметры для анимации перехода через дверь (уменьшение персонажа)
        self._transition_scale: float = 1.0
        self._transition_y_offset: float = 0.0

        self.debug_mode: bool = False
        # Для управления озвучкой вопросов (отдельно от фоновой музыки)
        self._active_quiz_sound: Optional[pygame.mixer.Sound] = None
        self._sound_end_timer: Optional[int] = None

    def on_enter(self, level_name: str = "quiz") -> None:
        """Инициализация сцены викторины."""
        config = LEVEL_CONFIGS.get(level_name, LEVEL_CONFIGS["quiz"])
        self.lives = 3
        self.level_width = config["width"]

        # Персонаж игрока
        self.character = Character(100, GROUND_Y - 80)

        # Загрузка анимаций игрока
        idle_config = AnimationConfig(
            frame_range=(0, 3),
            frame_duration=300,
            size=PLAYER_SIZE,
            skip_frames=0,
            loop=True
        )
        self.character.load_animation_from_gif(
            "assets/images/pasha_idle.gif",
            "idle",
            idle_config
        )

        walk_config = AnimationConfig(
            frame_range=(0, 5),
            frame_duration=210,
            size=PLAYER_SIZE,
            skip_frames=0,
            loop=True
        )
        self.character.load_animation_from_gif(
            "assets/images/pasha_walk.gif",
            "walk",
            walk_config
        )

        jump_config = AnimationConfig(
            frame_range=(3, 6),
            frame_duration=250,
            size=PLAYER_SIZE,
            skip_frames=0,
            loop=False
        )
        self.character.load_animation_from_gif(
            "assets/images/pasha_jump.gif",
            "jump",
            jump_config
        )

        self.character.set_animation("idle")
        self.character.set_texture_mode(True)

        # Загрузка анимаций для взаимодействия с дверью
        walk_up_config = AnimationConfig(
            frame_range=(0, 5),
            frame_duration=80,
            size=PLAYER_SIZE,
            skip_frames=0,
            loop=True
        )
        self.walk_up_anim = TextureManager.load_gif_animation(
            "assets/images/pasha_walk_up.gif",
            "walk_up",
            walk_up_config
        )

        interact_config = AnimationConfig(
            frame_range=(0, 8),
            frame_duration=200,
            size=PLAYER_SIZE,
            skip_frames=0,
            loop=False
        )
        self.interact_anim = TextureManager.load_gif_animation(
            "assets/images/pasha_interact.gif",
            "interact",
            interact_config
        )

        bump_config = AnimationConfig(
            frame_range=(0, 16),
            frame_duration=150,
            size=PLAYER_SIZE,
            skip_frames=0,
            loop=False
        )
        self.bump_anim = TextureManager.load_gif_animation(
            "assets/images/pasha_bump.gif",
            "bump",
            bump_config
        )

        # Анимация моргания (урон) - используем idle как базу
        blink_config = AnimationConfig(
            frame_range=(0, 3),
            frame_duration=300,
            size=PLAYER_SIZE,
            skip_frames=0,
            loop=True
        )
        self.blink_anim = TextureManager.load_gif_animation(
            "assets/images/pasha_idle.gif",
            "blink",
            blink_config
        )

        # Камера - ограничиваем уровнем ширины фона
        self.camera = Camera(VIRTUAL_WIDTH, self.level_width, 0.3)

        # Загрузка фона викторины
        self._load_background()

        # Создание NPC
        self.npc = QuizNPC(500, GROUND_Y)
        self.npc.load_animation("assets/images/ktoto_idle.gif")

        # Создание дверей
        self._create_doors()

        # Инициализация первого вопроса
        self.active = True
        self._start_question(0)

    def _load_heart_textures(self) -> None:
        """Загрузка текстур сердец для отображения жизней."""
        try:
            self.heart_full = TextureManager.load_texture("assets/images/heart_full.png", size=(64, 64))
            self.heart_empty = TextureManager.load_texture("assets/images/heart_empty.png", size=(64, 64))
        except Exception as e:
            print(f"Не удалось загрузить текстуры сердец: {e}")
            self.heart_full = None
            self.heart_empty = None

    def _load_background(self) -> None:
        """Загрузка фона викторины - одно фото, масштабированное только по высоте."""
        from config.settings import IMAGES_DIR

        quiz_bg_path = IMAGES_DIR / "backgroundquiz_nodoors.png"
        if quiz_bg_path.exists():
            original_bg = pygame.image.load(str(quiz_bg_path)).convert()
            # Масштабируем ТОЛЬКО по высоте до VIRTUAL_HEIGHT, сохраняя пропорции
            scale_factor = VIRTUAL_HEIGHT / original_bg.get_height()
            new_width = int(original_bg.get_width() * scale_factor)
            self.bg_image = pygame.transform.scale(original_bg, (new_width, VIRTUAL_HEIGHT))
            self.bg_width = new_width
            # Уровень равен ширине масштабированного фона - камера не уходит за границы
            self.level_width = self.bg_width
        else:
            self.bg_image = None
            self.bg_width = VIRTUAL_WIDTH
            self.level_width = VIRTUAL_WIDTH

    def _create_doors(self) -> None:
        """Создание 3 дверей на сцене."""
        door_width = 270
        door_height = door_width*2 - 12
        door_spacing = 100
        total_width = door_width * 3 + door_spacing * 2
        start_x = 1094
        door_y = GROUND_Y - 638

        self.doors = []
        for i in range(3):
            x = start_x + i * (door_width + door_spacing)
            if i==1:
                door = QuizDoor(x+4, door_y, door_width, door_height, i)
            else:
                door = QuizDoor(x, door_y, door_width, door_height, i)
            door.load_texture("assets/images/door.png")
            # Обновляем позицию occluder после создания двери
            door.occluder_rect = pygame.Rect(door.x, door_y - 200, door_width, 200)
            self.doors.append(door)

    def _start_question(self, idx: int) -> None:
        # Останавливаем предыдущий звук
        self._stop_quiz_sound()
        """Начало нового вопроса."""
        self.current_idx = idx
        self.answered = False
        self.selected_idx = -1
        self.correct_idx = self.questions[idx]["ans"]
        self.show_question = False
        self._quiz_answer_time = 0
        self.selected_door = None
        self.door_interaction_state = "none"
        # Сброс параметров камеры и перехода
        self._camera_transition = False
        self._camera_target_x = 0
        self._exit_door_x = 0
        self._transition_scale = 1.0
        self._transition_y_offset = 0.0

        # Восстанавливаем видимость всех дверей
        for door in self.doors:
            door.text_visible = False
            door.visible = True

        # Возвращаем персонажа на стартовую позицию
        if self.character:
            self.character.rect.x = 100
            self.character.rect.y = GROUND_Y - 80
            self.camera.x = 0

        # Распределение ответов по дверям (3 из вариантов)
        # Гарантируем что правильный ответ всегда есть среди дверей
        all_indices = list(range(len(self.questions[idx]["opts"])))
        correct = self.correct_idx

        # Сначала добавляем правильный ответ, потом добиваем случайными
        door_answers = [correct]
        remaining = [i for i in all_indices if i != correct]
        random.shuffle(remaining)
        door_answers.extend(remaining[:min(2, len(remaining))])

        # Перемешиваем чтобы правильный ответ был на случайной двери
        random.shuffle(door_answers)

        self.door_answers = door_answers

        for i, door in enumerate(self.doors):
            if i < len(self.door_answers):
                door.answer_index = self.door_answers[i]
                door.visible = True
            else:
                door.visible = False  # Скрываем лишние двери если вариантов меньше 3
                door.answer_index = -1  # Сбрасываем индекс чтобы избежать ошибок

    def handle_events(self, events: List[pygame.event]) -> None:
        """Обработка событий."""
        for event in events:
            if event.type == pygame.QUIT:
                self.game.running = False
                return

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self._stop_quiz_sound()
                    self.game.switch_scene("menu")
                    return

                # Дебаг режим (F1) как в level_scene
                if event.key == pygame.K_F1:
                    self.debug_mode = not self.debug_mode
                    return

                if event.key == pygame.K_SPACE:
                    self.character.jump()

                # Обработка взаимодействия
                if event.key == pygame.K_e:
                    self._handle_interaction('e')

    def _handle_interaction(self, key: str) -> None:
        """Обработка взаимодействия с NPC и дверями."""
        player_x = self.character.x
        player_y = self.character.rect.y

        # Взаимодействие с NPC
        if key == 'e' and self.npc and self.npc.can_interact(player_x, player_y):
            if not self.show_question:
                self.show_question = True
                q = self.questions[self.current_idx]
                self.question_text = q['q']
                for door in self.doors:
                    door.text_visible = True
                # Проигрываем звук
                self._play_quiz_sound(q)

        # Взаимодействие с дверями - запуск анимации
        if self.show_question and not self.answered and self.door_interaction_state == "none":
            for door in self.doors:
                if key == 'e' and door.visible and door.can_interact(player_x):
                    self.selected_idx = door.answer_index
                    self.selected_door = door
                    self.answered = True
                    self._interaction_timer = time.time()

                    # Определяем правильность выбора и запускаем соответствующую анимацию
                    if self.selected_idx == self.correct_idx:
                        # Правильный выбор - начинаем подход к двери
                        self.door_interaction_state = "approaching"
                        self._door_animation_start_x = self.character.x
                    else:
                        # Неправильный выбор - отнимаем жизнь и запускаем анимацию врезания
                        self.door_interaction_state = "bumping"
                        self._door_animation_start_x = self.character.x
                        self.lives -= 1

    def _play_quiz_sound(self, question) -> None:
        """Воспроизведение звука вопроса с учётом громкости и таймингов."""
        if "sound" not in question or not question["sound"]:
            return

        try:
            # Останавливаем предыдущий звук вопроса
            self._stop_quiz_sound()

            # Загружаем звук как Sound (отдельный канал)
            sound = pygame.mixer.Sound(question["sound"])

            # Применяем громкость голоса из настроек
            voice_volume = getattr(self.game, 'voice_volume', 0.7)
            sound.set_volume(voice_volume)

            # Получаем тайминги
            start_time = question.get("sound_start", 0.0)
            end_time = question.get("sound_end", None)

            # Воспроизводим
            if start_time > 0:
                # play(start=...) поддерживается в pygame 2.0+
                sound.play(start=start_time)
            else:
                sound.play()

            # Сохраняем ссылку и планируем остановку
            self._active_quiz_sound = sound

            if end_time is not None and end_time > start_time:
                duration_ms = int((end_time - start_time) * 1000)
                self._sound_end_timer = pygame.time.get_ticks() + duration_ms
            else:
                self._sound_end_timer = None

        except Exception as e:
            print(f"Ошибка воспроизведения озвучки: {e}")
            self._active_quiz_sound = None
            self._sound_end_timer = None

    def _stop_quiz_sound(self) -> None:
        """Остановка текущего звука вопроса."""
        if hasattr(self, '_active_quiz_sound') and self._active_quiz_sound:
            self._active_quiz_sound.stop()
            self._active_quiz_sound = None
            self._sound_end_timer = None





    def update(self, dt: float) -> None:
        """Обновление логики сцены."""
        if not self.character:
            return

        # Обновление анимации NPC
        if self.npc:
            self.npc.update_animation(dt)


        # Управление персонажем - блокируем во время анимации взаимодействия
        if self.door_interaction_state == "none":
            keys = pygame.key.get_pressed()
            is_moving = keys[pygame.K_RIGHT] or keys[pygame.K_d] or keys[pygame.K_LEFT] or keys[pygame.K_a]

            if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
                self.character.move(1)
            if keys[pygame.K_LEFT] or keys[pygame.K_a]:
                self.character.move(-1)

            # Физика
            self.character.update()
            # Ограничиваем персонажа пределами уровня (ширина фона)
            self.character.constrain_position(0, self.level_width)

            # Переключение анимаций игрока
            if not self.character.on_ground:
                if self.character.current_animation != self.character.get_animation("jump"):
                    self.character.set_animation("jump", reset=True)
            elif is_moving:
                if self.character.current_animation != self.character.get_animation("walk"):
                    self.character.set_animation("walk", reset=False)
            else:
                if self.character.current_animation != self.character.get_animation("idle"):
                    self.character.set_animation("idle", reset=False)

            # Обновление анимации игрока
            if hasattr(self.character, 'current_animation') and self.character.current_animation:
                self.character.current_animation.update(int(dt * 1000))

        # Проверка окончания звука по таймеру
        if hasattr(self, '_sound_end_timer') and self._sound_end_timer:
            if pygame.time.get_ticks() >= self._sound_end_timer:
                self._stop_quiz_sound()

        # Обработка анимации взаимодействия с дверью
        self._update_door_interaction(dt)

        # Обновление камеры
        if not self._camera_transition:
            self.camera.update(self.character.x)
        else:
            # Плавный переход камеры
            self._camera_transition_progress += dt * 2  # 2 секунды на переход
            if self._camera_transition_progress >= 1:
                self._camera_transition_progress = 1
                self._camera_transition = False
                self.camera.x = int(self._camera_target_x)
            else:
                # Интерполяция позиции камеры
                start_cam_x = self.camera.x
                self.camera.x = int(start_cam_x + (self._camera_target_x - start_cam_x) * self._camera_transition_progress)

    def _update_door_interaction(self, dt: float) -> None:
        """Обновление состояния взаимодействия с дверью."""
        if self.door_interaction_state == "none" or not self.selected_door:
            return

        elapsed = time.time() - self._interaction_timer

        if self.door_interaction_state == "approaching":
            # Правильный выбор: сначала идем к двери с анимацией walk_up
            if elapsed < 0.5:
                progress = elapsed / 0.5
                target_x = self.selected_door.rect.centerx
                self.character.x = int(self._door_animation_start_x + (target_x - self._door_animation_start_x) * progress)
                # Запускаем анимацию walk_up если еще не запущена
                if self.character.current_animation != self.walk_up_anim:
                    self.walk_up_anim.play(reset=True)
                # Обновляем анимацию
                self.walk_up_anim.update(int(dt))
                self.character.current_animation = self.walk_up_anim
            else:
                # Дошел до двери - переключаемся на анимацию interact
                self.character.x = self.selected_door.rect.centerx - self.character.rect.width // 2
                self.door_interaction_state = "interacting"
                self._interaction_timer = time.time()
                self.interact_anim.play(reset=True)

        elif self.door_interaction_state == "interacting":
            # Проигрываем анимацию взаимодействия
            self.interact_anim.update(int(dt * 1000))
            self.character.current_animation = self.interact_anim

            # Проверяем, закончилась ли анимация
            if not self.interact_anim.is_playing and self.interact_anim.current_frame >= len(self.interact_anim.frames) - 1:
                # Дверь исчезает сразу после завершения анимации взаимодействия
                self.selected_door.visible = False
                # Переходим к вхождению в дверь
                self.door_interaction_state = "entering"
                self._interaction_timer = time.time()
                # Возвращаем анимацию walk_up для входа в дверь
                self.walk_up_anim.play(reset=True)

        elif self.door_interaction_state == "entering":
            # Персонаж заходит в дверь (поднимается вверх и исчезает за невидимым прямоугольником)
            # Дверь уже скрыта, просто поднимаем персонажа
            door_top_y = self.selected_door.rect.top
            character_bottom_y = GROUND_Y  # Начальная позиция ног персонажа

            # Вычисляем расстояние до верха двери
            distance_to_door_top = character_bottom_y - door_top_y -300

            if elapsed < 0.8:
                progress = elapsed
                # Двигаем персонажа вверх по Y (визуально поднимается)
                self.character.rect.y = int((GROUND_Y-370) - (120 * progress))
                # Обновляем анимацию walk_up
                self.walk_up_anim.update(int(dt * 1000))
                self.character.current_animation = self.walk_up_anim
            else:
                # Персонаж достиг верха двери - начинаем выход (уменьшение)
                self.door_interaction_state = "exiting"
                self._interaction_timer = time.time()
                self.walk_up_anim.play(reset=True)

        elif self.door_interaction_state == "exiting":
            # Правильный ответ: дверь исчезла, персонаж уменьшается и камера возвращается на старт
            if not self._camera_transition:
                self._camera_transition = True
                self._camera_target_x = 100  # Позиция старта
                self._camera_transition_progress = 0
                # Сохраняем X позицию двери для начала выхода снизу
                self._exit_door_x = self.selected_door.rect.x

            # Обновляем камеру - плавное движение к стартовой точке
            cam_elapsed = dt
            cam_speed = 300  # пикселей в секунду
            current_cam_x = self.camera.x
            if abs(current_cam_x - self._camera_target_x) > cam_speed * dt:
                if current_cam_x > self._camera_target_x:
                    self.camera.x -= int(cam_speed * dt)
                else:
                    self.camera.x += int(cam_speed * dt)
            else:
                self.camera.x = int(self._camera_target_x)

            # Анимация уменьшения персонажа и тени за 1.5 секунды
            transition_duration = 1.5
            if elapsed < transition_duration:
                progress = elapsed / transition_duration
                # Масштаб от 1.0 до 0.0
                scale = 1.0 - progress

                # Подъем по Y на 200 пикселей во время уменьшения
                y_offset = progress * 80

                # Сохраняем параметры для отрисовки
                self._transition_scale = scale
                self._transition_y_offset = y_offset

                # Обновляем анимацию walk_up
                self.walk_up_anim.update(int(dt * 1000))
                self.character.current_animation = self.walk_up_anim
            else:
                # Анимация уменьшения завершена - теперь персонаж выходит снизу экрана на стартовой позиции
                self.character.rect.y=GROUND_Y + 200
                # Сбрасываем параметры перехода
                self._transition_scale = 1.0
                self._transition_y_offset = 0.0
                # Устанавливаем позицию персонажа на стартовую точку уровня (снизу экрана)
                self.character.rect.x = 100  # Стартовая X позиция
                self.character.rect.y = GROUND_Y - 80  # Нормальная Y позиция
                self.door_interaction_state = "walking_in"
                self._interaction_timer = time.time()
                self.walk_up_anim.play(reset=True)

        elif self.door_interaction_state == "walking_in":
            # Персонаж выходит снизу экрана на стартовой позиции с анимацией walk_up
            # Камера уже на стартовой позиции, персонаж идет снизу вверх к центральной позиции
            target_y = GROUND_Y -250 # Конечная Y позиция
            start_y = GROUND_Y + 200  # Начинаем ниже экрана

            walk_in_duration = 0.8
            if elapsed < walk_in_duration:
                progress = elapsed / walk_in_duration
                # Двигаем персонажа снизу вверх к целевой позиции
                self.character.rect.y = int(start_y - (start_y - target_y) * progress)
                # Обновляем анимацию walk_up
                self.walk_up_anim.update(int(dt * 1000))
                self.character.current_animation = self.walk_up_anim
            else:
                # Персонаж достиг стартовой позиции - начинаем следующий вопрос
                self.character.rect.y = target_y
                next_idx = self.current_idx + 1
                if next_idx >= len(self.questions):
                    self._stop_quiz_sound()
                    # Подсчитываем количество ошибок (3 - оставшиеся жизни)
                    # Делаем скриншот текущего виртуального экрана
                    screenshot = self.game.virtual_screen.copy()
                    errors = 3 - self.lives
                    self.game.switch_scene("game_win", errors_count=errors, screenshot=screenshot)
                    return
                else:
                    self._start_question(next_idx)

        elif self.door_interaction_state == "bumping":
            # Неправильный выбор: сначала идем к двери с анимацией walk_up
            target_x = self.selected_door.rect.x - self.character.rect.width - 10

            # Сохраняем нормальную Y позицию для возврата после анимации
            normal_y = GROUND_Y-360

            # Фаза 1: подход к двери
            if elapsed < 0.5:
                progress = elapsed / 0.5
                self.character.x = int(self._door_animation_start_x + (target_x - self._door_animation_start_x+200) * progress)
                self.character.rect.y = int(normal_y - (120*progress))
                # Запускаем анимацию walk_up если еще не запущена
                if self.character.current_animation != self.walk_up_anim:
                    self.walk_up_anim.play(reset=True)
                # Обновляем анимацию - используем dt * 1000 как в других состояниях
                self.walk_up_anim.update(int(dt * 1000))
                self.character.current_animation = self.walk_up_anim
            else:
                # Дошел до двери - переключаемся на анимацию bump
                self.character.x = target_x+200
                self.character.rect.y = normal_y - 120  # Держим Y позицию на уровне двери
                self.door_interaction_state = "bump_impact"
                self._interaction_timer = time.time()
                self.bump_anim.play(reset=True)

        elif self.door_interaction_state == "bump_impact":
            # Проигрываем анимацию удара
            self.bump_anim.update(int(dt * 1000))
            self.character.current_animation = self.bump_anim

            # Проверяем, достигли ли последнего кадра
            last_frame_idx = len(self.bump_anim.frames) - 1
            if self.bump_anim.current_frame >= last_frame_idx:
                # Последний кадр - держим его 0.5 секунды
                if self._bump_hold_timer == 0:
                    self._bump_hold_timer = time.time()

                hold_elapsed = time.time() - self._bump_hold_timer


                if hold_elapsed >= 0.7:
                    self.lives_trigger=True
                    # Проверяем проигрыш сразу после получения урона - перед морганием
                    if self.lives <= 0:
                        self._stop_quiz_sound()
                        # Делаем скриншот текущего виртуального экрана
                        screenshot = self.game.virtual_screen.copy()
                        self.game.switch_scene("game_over", quiz_completed=False, screenshot=screenshot)
                        return
                        self.lives = 3
                        self.lives_trigger = False
                        return
                    # Закончили держать последний кадр - переходим к морганию
                    self.door_interaction_state = "blinking"
                    self._interaction_timer = time.time()
                    self._bump_hold_timer = 0
                    self.blink_anim.play(reset=True)




        elif self.door_interaction_state == "blinking":
            # Персонаж моргает после получения урона - эффект прозрачности 70%
            blink_elapsed = time.time() - self._interaction_timer
            # Моргание: 4 цикла по 0.3 секунды (вкл/выкл по 0.15с) = 1.2 секунды всего
            cycle_duration = 0.3  # 0.15с видим + 0.15с невидим
            self._blink_state = int(blink_elapsed / cycle_duration)
            # Чередование видимости: чётные циклы - видим, нечётные - невидим
            self._blink_visible = (self._blink_state % 2 == 0)
            # Обновляем анимацию idle пока моргаем
            if self.character.animations and "idle" in self.character.animations:
                idle_anim = self.character.animations["idle"]
                idle_anim.update(int(dt * 1000))
                self.character.current_animation = idle_anim
            # Моргание длится 1.2 секунды (4 цикла)
            if blink_elapsed >= 1.2:
                # Возврат в нормальное состояние
                self.door_interaction_state = "none"
                self.answered = False
                self.selected_idx = -1
                self.selected_door = None
                self._blink_timer = 0
                self._blink_visible = True

    def draw(self) -> None:
        """Отрисовка сцены."""
        # Смещение для отрисовки объектов мира (фон, двери, NPC привязаны к миру)
        offset = -self.camera.x if self.camera else 0

        # Фон - одно изображение без цикличности, двигается вместе с камерой
        if self.bg_image:
            # Рисуем фон со смещением камеры (привязан к миру, двигается влево когда игрок идет вправо)
            self.screen.blit(self.bg_image, (offset, 0))
        else:
            self.screen.fill((60, 40, 80))

        # Двери (рисуем со смещением камеры, привязаны к фону)
        for i, door in enumerate(self.doors):
            if not door.visible:
                continue  # Пропускаем невидимые двери

            is_correct = self.answered and door.answer_index == self.correct_idx
            is_wrong = self.answered and door.answer_index == self.selected_idx and door.answer_index != self.correct_idx
            # Создаем временный rect со смещением для отрисовки
            door.draw_with_offset(self.screen, offset, is_correct, is_wrong)

            # Текст ответа над дверью
            if self.show_question and door.text_visible and door.answer_index >= 0:
                q = self.questions[self.current_idx]
                answer_text = q['opts'][door.answer_index]
                font = pygame.font.Font(None, 32)
                max_width = 250  # <-- Задайте максимальную ширину текстового блока

                # 1. Разбиение текста на строки (Word Wrap)
                words = answer_text.split(' ')
                lines_text = []
                current_line = ""

                for word in words:
                    test_line = current_line + (" " if current_line else "") + word
                    if font.size(test_line)[0] <= max_width:
                        current_line = test_line
                    else:
                        if current_line:
                            lines_text.append(current_line)
                        current_line = word
                if current_line:
                    lines_text.append(current_line)

                # 2. Рендеринг строк
                rendered_lines = [font.render(line, True, Colors.WHITE) for line in lines_text]

                if rendered_lines:
                    line_height = font.get_linesize()
                    total_height = len(rendered_lines) * line_height
                    max_line_width = max(line.get_width() for line in rendered_lines)

                    # 3. Создание фона с учетом новой высоты
                    text_bg = pygame.Surface((max_line_width + 20, total_height + 10), pygame.SRCALPHA)
                    text_bg.fill((0, 0, 0, 150))

                    door_center_x = door.rect.centerx + offset
                    bg_x = door_center_x - (max_line_width + 20) // 2
                    # Сдвигаем фон выше, чтобы многострочный текст не налезал на дверь
                    bg_y = door.rect.top - total_height - 40

                    self.screen.blit(text_bg, (bg_x, bg_y))

                    # 4. Отрисовка каждой строки по центру
                    for i, text_surface in enumerate(rendered_lines):
                        line_x = door_center_x - text_surface.get_width() // 2
                        line_y = bg_y + 5 + i * line_height
                        self.screen.blit(text_surface, (line_x, line_y))

        # NPC
        if self.npc:
            self.npc.draw_with_offset(self.screen, offset)

        # Вопрос внизу экрана
        if self.show_question:
            self._draw_question_ui()

        # Отрисовка персонажа - проверяем моргание при состоянии blinking
        if self.door_interaction_state == "blinking" and not self._blink_visible:
            # Не рисуем персонажа в невидимой фазе моргания
            pass
        elif self.door_interaction_state in ("exiting", "walking_in"):
            # Отрисовка персонажа с уменьшением во время перехода через дверь или выходом снизу
            self._draw_character_with_transition(offset)
        else:
            self.character.draw_shadow(self.screen, offset)

            # Проверяем, находится ли персонаж в зоне occluder (над дверью)
            character_rect_with_offset = pygame.Rect(
                self.character.rect.x + offset,
                self.character.rect.y,
                self.character.rect.width,
                self.character.rect.height
            )

            # Рисуем только ту часть персонажа которая НЕ перекрыта occluder
            # Для этого используем clipping area
            should_clip = False
            clip_rect = None

            for door in self.doors:
                if door.visible:
                    occluder_with_offset = pygame.Rect(
                        door.occluder_rect.x + offset,
                        door.occluder_rect.y,
                        door.occluder_rect.width,
                        door.occluder_rect.height
                    )

                    # Если персонаж пересекается с occluder
                    if character_rect_with_offset.colliderect(occluder_with_offset):
                        should_clip = True
                        # Создаем область отсечения - вырезаем часть персонажа за occluder
                        # Рисуем только нижнюю часть персонажа (ниже occluder)
                        clip_rect = pygame.Rect(
                            character_rect_with_offset.x,
                            occluder_with_offset.bottom,
                            character_rect_with_offset.width,
                            character_rect_with_offset.bottom - occluder_with_offset.bottom
                        )
                        break

            if should_clip and clip_rect:
                # Создаем временную поверхность для персонажа
                temp_surface = pygame.Surface((self.character.rect.width, self.character.rect.height),
                                              pygame.SRCALPHA)
                # Рисуем персонажа на временной поверхности
                self.character.draw(temp_surface, 0)
                # Обрезаем и рисуем только видимую часть
                clipped_surface = pygame.Surface((clip_rect.width, clip_rect.height), pygame.SRCALPHA)
                src_area = pygame.Rect(
                    0,
                    clip_rect.top - character_rect_with_offset.top,
                    clip_rect.width,
                    clip_rect.height
                )
                clipped_surface.blit(temp_surface, (0, 0), src_area)
                self.screen.blit(clipped_surface, (clip_rect.x, clip_rect.y))
            else:
                # Нет перекрытия - рисуем как обычно
                self.character.draw(self.screen, offset)

        if self.debug_mode:
            self._draw_debug()

    def _draw_debug(self) -> None:
        """Отрисовка дебаг информации (хитбоксы, границы)."""
        offset = -self.camera.x if self.camera else 0

        # Хитбокс персонажа
        debug_rect = pygame.Rect(self.character.rect.x + offset,
                                 self.character.rect.y,
                                 self.character.rect.width,
                                 self.character.rect.height)
        pygame.draw.rect(self.screen, Colors.RED, debug_rect, 2)

        # Линия направления взгляда
        from config.settings import CHARACTER_BODY_WIDTH
        center_x = self.character.rect.centerx + offset
        center_y = self.character.rect.centery
        direction_end_x = center_x + (CHARACTER_BODY_WIDTH * self.character.direction)
        pygame.draw.line(self.screen, Colors.GREEN,
                         (center_x, center_y),
                         (direction_end_x, center_y), 3)

        # Хитбокс пола (линия земли)
        pygame.draw.line(self.screen, Colors.BLUE,
                         (0, GROUND_Y),
                         (VIRTUAL_WIDTH, GROUND_Y), 3)

        # Подпись для пола
        font = pygame.font.Font(None, 24)
        ground_label = font.render("GROUND HITBOX", True, Colors.BLUE)
        self.screen.blit(ground_label, (10, GROUND_Y - 25))

        # Границы уровня
        left_boundary = pygame.Rect(0 + offset, 0, 5, VIRTUAL_HEIGHT)
        right_boundary = pygame.Rect(self.level_width + offset, 0, 5, VIRTUAL_HEIGHT)
        pygame.draw.rect(self.screen, Colors.YELLOW, left_boundary)
        pygame.draw.rect(self.screen, Colors.YELLOW, right_boundary)

        # Инфо о позиции
        pos_text = font.render(f"Player: {self.character.x} | Cam: {int(self.camera.x)} | Level: {self.level_width}",
                               True, Colors.WHITE)
        self.screen.blit(pos_text, (10, 10))

        # Хитбоксы дверей
        for door in self.doors:
            door_rect = pygame.Rect(door.rect.x + offset, door.rect.y, door.rect.width, door.rect.height)
            pygame.draw.rect(self.screen, Colors.PURPLE, door_rect, 2)

            interaction_rect = pygame.Rect(door.interaction_rect.x + offset, door.interaction_rect.y,
                                           door.interaction_rect.width, door.interaction_rect.height)
            pygame.draw.rect(self.screen, Colors.ORANGE, interaction_rect, 1)

            # Рисуем occluder (невидимый прямоугольник над дверью) в режиме отладки
            occluder_rect = pygame.Rect(door.occluder_rect.x + offset, door.occluder_rect.y,
                                        door.occluder_rect.width, door.occluder_rect.height)
            pygame.draw.rect(self.screen, Colors.BLUE, occluder_rect, 2)

        # Хитбокс NPC
        if self.npc:
            npc_rect = pygame.Rect(self.npc.rect.x + offset, self.npc.rect.y,
                                   self.npc.rect.width, self.npc.rect.height)
            pygame.draw.rect(self.screen, Colors.PURPLE, npc_rect, 2)

        # Показываем правильный ответ в режиме отладки
        if not self.answered and self.show_question:
            # Находим на какой двери находится правильный ответ
            correct_font = pygame.font.Font(None, 36)
            correct_door_num = -1
            for i, door in enumerate(self.doors):
                if door.visible and door.answer_index == self.correct_idx:
                    correct_door_num = i + 1  # Номер двери (1, 2 или 3)
                    break

            if correct_door_num != -1:
                correct_text = correct_font.render(f"Правильный ответ: дверь #{correct_door_num}",
                                                   True, Colors.GREEN)
            else:
                correct_text = correct_font.render(f"Правильный индекс: {self.correct_idx}",
                                                   True, Colors.GREEN)
            self.screen.blit(correct_text, (VIRTUAL_WIDTH // 2 - correct_text.get_width() // 2,
                                            VIRTUAL_HEIGHT - 200))

    def _draw_character_with_transition(self, offset: int) -> None:
        """Отрисовка персонажа с уменьшением во время перехода через дверь."""
        scale = self._transition_scale
        y_offset = self._transition_y_offset
        
        if scale <= 0.0:
            # Персонаж полностью исчез
            return
        
        # Вычисляем позицию персонажа с учетом смещения камеры и подъема по Y
        char_x = self.character.rect.x + offset
        char_y = self.character.rect.y - y_offset
        
        # Получаем текущий кадр анимации
        if hasattr(self.character, 'current_animation') and self.character.current_animation:
            frame = self.character.current_animation.get_current_frame()
            if frame:
                # Масштабируем кадр
                new_width = int(frame.get_width() * scale)
                new_height = int(frame.get_height() * scale)
                scaled_frame = pygame.transform.scale(frame, (new_width, new_height))
                
                # Центрируем масштабированный кадр относительно оригинальной позиции
                frame_x = char_x + (self.character.rect.width - new_width) // 2
                frame_y = char_y + (self.character.rect.height - new_height)
                
                # Рисуем масштабированного персонажа
                self.screen.blit(scaled_frame, (frame_x, frame_y))
                
                # Рисуем тень с тем же масштабом
                self._draw_shadow_with_scale(char_x, char_y, scale)

    def _draw_shadow_with_scale(self, char_x: int, char_y: int, scale: float) -> None:
        """Отрисовка тени персонажа с масштабированием."""
        shadow_color = (0, 0, 0, 50)  # Полупрозрачный черный
        shadow_width = int(80 * scale)
        shadow_height = int(20 * scale)
        
        # Тень рисуется на уровне земли (GROUND_Y), но с учетом масштаба
        shadow_x = char_x + (self.character.rect.width - shadow_width) // 2
        shadow_y = GROUND_Y - shadow_height
        
        shadow_surface = pygame.Surface((shadow_width, shadow_height), pygame.SRCALPHA)
        pygame.draw.ellipse(shadow_surface, shadow_color, (0, 0, shadow_width, shadow_height))
        self.screen.blit(shadow_surface, (shadow_x, shadow_y))

    def _draw_question_ui(self) -> None:
        """Отрисовка интерфейса вопроса."""
        q_font = pygame.font.Font(None, 48)
        q_text = q_font.render(self.question_text, True, Colors.WHITE)

        bg_height = 100
        bg_rect = pygame.Rect(0, VIRTUAL_HEIGHT - bg_height - 20, VIRTUAL_WIDTH, bg_height)
        pygame.draw.rect(self.screen, Colors.DARK_BLUE, bg_rect, border_radius=15)
        pygame.draw.rect(self.screen, Colors.WHITE, bg_rect, 3, border_radius=15)

        self.screen.blit(q_text, (VIRTUAL_WIDTH // 2 - q_text.get_width() // 2,
                                  VIRTUAL_HEIGHT - bg_height + 10))

        # Отрисовка жизней с использованием текстур сердец
        heart_spacing = 55
        start_x = 20
        heart_y = VIRTUAL_HEIGHT - bg_height - 40

        for i in range(self.max_lives):
            if i < self.lives:
                # Полное сердце
                if self.heart_full:
                    self.screen.blit(self.heart_full, (start_x + i * heart_spacing, heart_y))
                else:
                    # Fallback на символ если текстура не загружена
                    heart_text = pygame.font.Font(None, 36).render("❤", True, Colors.RED)
                    self.screen.blit(heart_text, (start_x + i * heart_spacing, heart_y))
            else:
                # Пустое сердце
                if self.heart_empty:
                    self.screen.blit(self.heart_empty, (start_x + i * heart_spacing, heart_y))
                else:
                    # Fallback на символ если текстура не загружена
                    heart_text = pygame.font.Font(None, 36).render("♡", True, Colors.RED)
                    self.screen.blit(heart_text, (start_x + i * heart_spacing, heart_y))

        if not self.answered:
            hint_font = pygame.font.Font(None, 32)
            hint = hint_font.render("Подойди к двери и нажми [E]", True, Colors.GRAY)
            self.screen.blit(hint, (VIRTUAL_WIDTH // 2 - hint.get_width() // 2,
                                    VIRTUAL_HEIGHT - 40))
        else:
            result_font = pygame.font.Font(None, 36)
            if self.door_interaction_state == "bumping":
                result = result_font.render("Неправильно! -1 жизнь", True, Colors.RED)
            elif self.selected_idx == self.correct_idx and self.door_interaction_state != "none":
                result = result_font.render("Правильно! Переход на следующий уровень...", True, Colors.GREEN)
            else:
                result = result_font.render("Обработка...", True, Colors.GRAY)
            self.screen.blit(result, (VIRTUAL_WIDTH // 2 - result.get_width() // 2,
                                      VIRTUAL_HEIGHT - 120))

        # Индикатор дебаг режима
        font = pygame.font.Font(None, 36)
        debug_text = font.render("DEBUG: ON" if self.debug_mode else "DEBUG: OFF",
                                 True, Colors.RED if self.debug_mode else Colors.GRAY)
        self.screen.blit(debug_text, (VIRTUAL_WIDTH - 150, 10))