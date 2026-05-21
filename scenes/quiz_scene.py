import pygame
from typing import List, Optional, Tuple
from scenes.base_scene import BaseScene
from entities.character import Character
from core.camera import Camera
from core.animation import Animation, AnimationConfig, TextureManager
from config.settings import (
    VIRTUAL_WIDTH, VIRTUAL_HEIGHT, GROUND_Y, Colors, 
    QUIZ_QUESTIONS, PLAYER_SIZE, LEVEL_CONFIGS
)
from utils.resources import ResourceManager
import random
import time


class QuizDoor:
    """Дверь с вариантом ответа."""
    
    def __init__(self, x: int, y: int, width: int, height: int, answer_index: int):
        self.rect = pygame.Rect(x, y, width, height)
        self.answer_index = answer_index
        self.interaction_rect = pygame.Rect(
            x - 50, y, width + 100, height
        )
        self.text_visible = False
        
    def draw(self, surface: pygame.Surface, is_correct: bool = False, is_wrong: bool = False) -> None:
        """Отрисовка двери."""
        if is_correct:
            color = Colors.GREEN
        elif is_wrong:
            color = Colors.RED
        else:
            color = Colors.DARK_BLUE
            
        pygame.draw.rect(surface, color, self.rect, border_radius=15)
        pygame.draw.rect(surface, Colors.WHITE, self.rect, 3, border_radius=15)
        
        handle_x = self.rect.right - 20 if self.answer_index % 2 == 0 else self.rect.left + 20
        handle_y = self.rect.centery
        pygame.draw.circle(surface, Colors.GOLD, (handle_x, handle_y), 8)
        
    def can_interact(self, player_x: int) -> bool:
        """Проверка возможности взаимодействия."""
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
        """Отрисовка NPC."""
        if self.texture_mode and self.animation:
            frame = self.animation.get_current_frame()
            if frame:
                frame_x = self.x - frame.get_width() // 2
                frame_y = self.y - frame.get_height()
                surface.blit(frame, (frame_x, frame_y))
        else:
            body_rect = pygame.Rect(self.x - 40, self.y - 150, 80, 150)
            pygame.draw.rect(surface, Colors.PURPLE, body_rect, border_radius=20)
            head_pos = (self.x, self.y - 170)
            pygame.draw.circle(surface, Colors.SKIN, head_pos, 30)
            pygame.draw.circle(surface, Colors.BLACK, (self.x - 10, self.y - 175), 5)
            pygame.draw.circle(surface, Colors.BLACK, (self.x + 10, self.y - 175), 5)
        
        font = pygame.font.Font(None, 28)
        text = font.render("[E] Говорить", True, Colors.WHITE)
        text_bg = pygame.Surface((text.get_width() + 20, text.get_height() + 10), pygame.SRCALPHA)
        text_bg.fill((0, 0, 0, 150))
        surface.blit(text_bg, (self.x - text.get_width() // 2 - 10, self.y - 540))
        surface.blit(text, (self.x - text.get_width() // 2, self.y - 535))
        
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
        
        # Элементы викторины
        self.npc: Optional[QuizNPC] = None
        self.doors: List[QuizDoor] = []
        
        # Состояние викторины
        self.questions = QUIZ_QUESTIONS
        self.current_idx: int = 0
        self.active: bool = False
        self.answered: bool = False
        self.selected_idx: int = -1
        self.correct_idx: int = -1
        
        self.show_question: bool = False
        self.question_text: str = ""
        self.door_answers: List[int] = []
        
        self._quiz_answer_time: float = 0

    def on_enter(self, level_name: str = "quiz") -> None:
        """Инициализация сцены викторины."""
        config = LEVEL_CONFIGS.get(level_name, LEVEL_CONFIGS["quiz"])
        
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
        
        # Камера
        self.camera = Camera(VIRTUAL_WIDTH, config["width"], 0.3)
        
        # Загрузка фона викторины
        self._load_background()
        
        # Создание NPC
        self.npc = QuizNPC(960, GROUND_Y)
        self.npc.load_animation("assets/images/ktoto_idle.gif")
        
        # Создание дверей
        self._create_doors()
        
        # Инициализация первого вопроса
        self.active = True
        self._start_question(0)

    def _load_background(self) -> None:
        """Загрузка фона викторины."""
        from pathlib import Path
        from config.settings import IMAGES_DIR
        
        quiz_bg_path = IMAGES_DIR / "backgroundquiz.png"
        if quiz_bg_path.exists():
            self.bg_image = pygame.image.load(str(quiz_bg_path)).convert()
            # Растягиваем по высоте, сохраняем пропорции для ширины
            original_width = self.bg_image.get_width()
            original_height = self.bg_image.get_height()

            # Масштабируем по высоте до VIRTUAL_HEIGHT
            scale_factor = VIRTUAL_HEIGHT / original_height
            new_width = int(original_width * scale_factor)
            new_height = VIRTUAL_HEIGHT

            self.bg_image = pygame.transform.scale(self.bg_image, (new_width, new_height))
            self.bg_width = new_width
        else:
            self.bg_image = None
            self.bg_width = 0

    def _create_doors(self) -> None:
        """Создание 3 дверей на сцене."""
        door_width = 200
        door_height = 350
        door_spacing = 100
        total_width = door_width * 3 + door_spacing * 2
        start_x = (VIRTUAL_WIDTH - total_width) // 2
        door_y = GROUND_Y - door_height
        
        self.doors = []
        for i in range(3):
            x = start_x + i * (door_width + door_spacing)
            self.doors.append(QuizDoor(x, door_y, door_width, door_height, i))

    def _start_question(self, idx: int) -> None:
        """Начало нового вопроса."""
        self.current_idx = idx
        self.answered = False
        self.selected_idx = -1
        self.correct_idx = self.questions[idx]["ans"]
        self.show_question = False
        self._quiz_answer_time = 0
        
        # Сброс видимости текстов
        for door in self.doors:
            door.text_visible = False
        
        # Распределение ответов по дверям (3 из 4 вариантов)
        all_indices = [0, 1, 2, 3]
        self.door_answers = random.sample(all_indices, 3)
        
        for i, door in enumerate(self.doors):
            door.answer_index = self.door_answers[i]

    def handle_events(self, events: List[pygame.event]) -> None:
        """Обработка событий."""
        for event in events:
            if event.type == pygame.QUIT:
                self.game.running = False
                return

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.game.switch_scene("menu")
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
        
        # Взаимодействие с дверями
        if self.show_question and not self.answered:
            for door in self.doors:
                if key == 'e' and door.can_interact(player_x):
                    self.selected_idx = door.answer_index
                    self.answered = True
                    self._quiz_answer_time = time.time()

    def update(self, dt: float) -> None:
        """Обновление логики сцены."""
        if not self.character:
            return
        
        # Обновление анимации NPC
        if self.npc:
            self.npc.update_animation(dt)
        
        # Управление персонажем
        keys = pygame.key.get_pressed()
        is_moving = keys[pygame.K_RIGHT] or keys[pygame.K_d] or keys[pygame.K_LEFT] or keys[pygame.K_a]
        
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            self.character.move(1)
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            self.character.move(-1)

        # Физика
        self.character.update()
        self.character.constrain_position(0, VIRTUAL_WIDTH)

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

        # Обработка ответа
        if self.answered and self._quiz_answer_time > 0:
            if time.time() - self._quiz_answer_time > 1.5:
                self._quiz_answer_time = 0
                
                if self.selected_idx == self.correct_idx:
                    # Правильный ответ - следующий вопрос
                    next_idx = self.current_idx + 1
                    if next_idx >= len(self.questions):
                        self.game.switch_scene("menu")
                    else:
                        self._start_question(next_idx)
                        self.character.x = 100
                        self.camera.update(self.character.x)
                else:
                    # Неправильный ответ - сброс
                    self.answered = False
                    self.selected_idx = -1

        # Обновление камеры
        self.camera.update(self.character.x)

    def draw(self) -> None:
        """Отрисовка сцены."""
        # Фон с возможностью прокрутки влево-вправо
        if self.bg_image and self.bg_width > 0:
            # Позиция фона зависит от позиции камеры
            bg_offset = -(self.camera.x * 1) % self.bg_width

            # Рисуем фон циклично
            x = bg_offset
            while x < VIRTUAL_WIDTH:
                self.screen.blit(self.bg_image, (x, 0))
                x += self.bg_width

            # Если нужно, дорисовываем еще один тайл слева
            if bg_offset > 0:
                self.screen.blit(self.bg_image, (bg_offset - self.bg_width, 0))
        else:
            self.screen.fill((60, 40, 80))
        
        # Двери (рисуем всегда)
        for i, door in enumerate(self.doors):
            is_correct = self.answered and door.answer_index == self.correct_idx
            is_wrong = self.answered and door.answer_index == self.selected_idx and door.answer_index != self.correct_idx
            door.draw(self.screen, is_correct, is_wrong)
            
            # Текст ответа над дверью
            if self.show_question and door.text_visible:
                q = self.questions[self.current_idx]
                answer_text = q['opts'][door.answer_index]
                font = pygame.font.Font(None, 32)
                text = font.render(answer_text, True, Colors.WHITE)
                text_bg = pygame.Surface((text.get_width() + 20, text.get_height() + 10), pygame.SRCALPHA)
                text_bg.fill((0, 0, 0, 150))
                self.screen.blit(text_bg, (door.rect.centerx - text.get_width() // 2 - 10, door.rect.top - 40))
                self.screen.blit(text, (door.rect.centerx - text.get_width() // 2, door.rect.top - 35))
        
        # NPC
        if self.npc:
            self.npc.draw(self.screen)
        
        # Вопрос внизу экрана
        if self.show_question:
            self._draw_question_ui()
        
        # Отрисовка персонажа
        offset = -self.camera.x if self.camera else 0
        self.character.draw_shadow(self.screen, offset)
        self.character.draw(self.screen, offset)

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
        
        if not self.answered:
            hint_font = pygame.font.Font(None, 32)
            hint = hint_font.render("Подойди к двери и нажми [E]", True, Colors.GRAY)
            self.screen.blit(hint, (VIRTUAL_WIDTH // 2 - hint.get_width() // 2, 
                                    VIRTUAL_HEIGHT - 40))
        else:
            result_font = pygame.font.Font(None, 36)
            if self.selected_idx == self.correct_idx:
                result = result_font.render("Правильно! Следующий вопрос...", True, Colors.GREEN)
            else:
                result = result_font.render("Неправильно! Попробуй еще раз.", True, Colors.RED)
            self.screen.blit(result, (VIRTUAL_WIDTH // 2 - result.get_width() // 2, 
                                      VIRTUAL_HEIGHT - 120))
