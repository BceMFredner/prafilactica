import pygame
import os
from typing import List, Dict, Optional, Tuple
from config.settings import QuizConfig, Colors, QUIZ_QUESTIONS, GROUND_Y, VIRTUAL_WIDTH, VIRTUAL_HEIGHT, PLAYER_SIZE
from utils.resources import ResourceManager
from core.animation import Animation, AnimationConfig


class QuizDoor:
    """Дверь с вариантом ответа."""
    
    def __init__(self, x: int, y: int, width: int, height: int, answer_index: int):
        self.rect = pygame.Rect(x, y, width, height)
        self.answer_index = answer_index
        self.interaction_rect = pygame.Rect(
            x - 50, y, width + 100, height
        )  # Зона взаимодействия
        self.text_visible = False  # Видимость текста ответа
        
    def draw(self, surface: pygame.Surface, is_correct: bool = False, is_wrong: bool = False) -> None:
        """Отрисовка двери."""
        # Цвет двери
        if is_correct:
            color = Colors.GREEN
        elif is_wrong:
            color = Colors.RED
        else:
            color = Colors.DARK_BLUE
            
        # Рисуем дверь
        pygame.draw.rect(surface, color, self.rect, border_radius=15)
        pygame.draw.rect(surface, Colors.WHITE, self.rect, 3, border_radius=15)
        
        # Ручка двери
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
        self.rect = pygame.Rect(x - 128, y - 512, 256, 512)  # Хитбокс под размер текстуры
        self.interaction_radius = 200
        self.animation: Optional[Animation] = None
        self.texture_mode = False
        
    def load_animation(self, gif_path: str) -> None:
        """Загрузка GIF анимации для NPC."""
        try:
            anim_config = AnimationConfig(
                frame_range=(0, 7),        # Все 8 кадров
                frame_duration=200,        # 200мс на кадр
                size=(256, 512),           # Размер персонажа
                skip_frames=0,
                loop=True
            )
            from core.animation import TextureManager
            self.animation = TextureManager.load_gif_animation(gif_path, "quiz_npc", anim_config)
            self.animation.play(reset=True)
            self.texture_mode = True
        except Exception as e:
            print(f"Не удалось загрузить анимацию NPC: {e}")
            self.texture_mode = False
        
    def update_animation(self, dt: float) -> None:
        """Обновление анимации."""
        if self.animation and self.texture_mode:
            self.animation.update(int(dt * 1000))  # dt в секундах, переводим в мс
        
    def draw(self, surface: pygame.Surface) -> None:
        """Отрисовка NPC."""
        if self.texture_mode and self.animation:
            # Отрисовка текущего кадра анимации
            frame = self.animation.get_current_frame()
            if frame:
                # Центрируем по позиции x
                frame_x = self.x - frame.get_width() // 2
                frame_y = self.y - frame.get_height()
                surface.blit(frame, (frame_x, frame_y))
        else:
            # Резервная отрисовка (если нет текстуры)
            body_rect = pygame.Rect(self.x - 40, self.y - 150, 80, 150)
            pygame.draw.rect(surface, Colors.PURPLE, body_rect, border_radius=20)
            
            head_pos = (self.x, self.y - 170)
            pygame.draw.circle(surface, Colors.SKIN, head_pos, 30)
            
            pygame.draw.circle(surface, Colors.BLACK, (self.x - 10, self.y - 175), 5)
            pygame.draw.circle(surface, Colors.BLACK, (self.x + 10, self.y - 175), 5)
        
        # Индикатор взаимодействия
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


class QuizManager:
    """Управление викториной: вопросы, ответы, отрисовка."""

    def __init__(self):
        self.questions = QUIZ_QUESTIONS
        self.current_idx: int = 0
        self.active: bool = False
        self.answered: bool = False
        self.selected_idx: int = -1
        self.correct_idx: int = -1
        
        # NPC и двери
        self.npc: Optional[QuizNPC] = None
        self.doors: List[QuizDoor] = []
        self.show_question: bool = False
        self.question_text: str = ""
        self.door_answers: List[int] = []  # Индексы ответов для каждой двери
        
        # Состояние перехода через дверь
        self.door_transition_active: bool = False
        self.transition_start_time: float = 0
        self.target_door: Optional[QuizDoor] = None
        
        self._create_ui_elements()

    def _create_ui_elements(self) -> None:
        """Создание UI элементов для викторины."""
        cfg = QuizConfig
        
        # Создаем NPC в центре
        self.npc = QuizNPC(960, GROUND_Y)
        
        # Загружаем GIF анимацию для NPC
        self.npc.load_animation("assets/images/quiz_npc.gif")
        
        # Создаем 3 двери на фоне
        door_width = 200
        door_height = 350
        door_spacing = 100
        total_width = door_width * 3 + door_spacing * 2
        start_x = (1920 - total_width) // 2
        door_y = GROUND_Y - door_height
        
        self.doors = []
        for i in range(3):
            x = start_x + i * (door_width + door_spacing)
            self.doors.append(QuizDoor(x, door_y, door_width, door_height, i))

    def start(self, question_idx: int) -> None:
        """Активация викторины с указанным вопросом."""
        self.current_idx = question_idx
        self.active = True
        self.answered = False
        self.selected_idx = -1
        self.correct_idx = self.questions[question_idx]["ans"]
        self.show_question = False
        
        # Сбрасываем видимость текстов ответов на дверях
        for door in self.doors:
            door.text_visible = False
        
        # Распределяем ответы по дверям (берем 3 случайных из 4 вариантов)
        import random
        all_indices = [0, 1, 2, 3]
        self.door_answers = random.sample(all_indices, 3)
        
        # Назначаем ответы дверям
        for i, door in enumerate(self.doors):
            door.answer_index = self.door_answers[i]

    def show_answers(self) -> None:
        """Показать варианты ответов над дверями."""
        for door in self.doors:
            door.text_visible = True

    def handle_interaction(self, player_x: int, player_y: int, key_pressed: str) -> bool:
        """Обработка взаимодействия. Возвращает True если выбран ответ."""
        if not self.active:
            return False
            
        # Взаимодействие с NPC (показываем вопрос и варианты ответов)
        if key_pressed == 'e' and self.npc and self.npc.can_interact(player_x, player_y):
            if not self.show_question:
                self.show_question = True
                q = self.questions[self.current_idx]
                self.question_text = q['q']
                # Показываем варианты ответов над дверями
                self.show_answers()
            return False
            
        # Взаимодействие с дверями (только если показан вопрос и еще не отвечали)
        if self.show_question and not self.answered:
            for door in self.doors:
                if key_pressed == 'e' and door.can_interact(player_x):
                    self.selected_idx = door.answer_index
                    self.answered = True
                    self.target_door = door
                    return True
                    
        return False

    def handle_click(self, pos: Tuple[int, int]) -> bool:
        """Обработка клика мышью (для обратной совместимости)."""
        if not self.active or not self.show_question:
            return False

        if not self.answered:
            for i, door in enumerate(self.doors):
                if door.rect.collidepoint(pos):
                    self.selected_idx = door.answer_index
                    self.answered = True
                    return True
        return False

    def next_question(self) -> bool:
        """Переход к следующему вопросу. Возвращает False если вопросы закончились."""
        self.current_idx += 1
        if self.current_idx >= len(self.questions):
            return False
        self.start(self.current_idx)
        return True

    def start_door_transition(self, door: QuizDoor) -> None:
        """Начать анимацию перехода через дверь."""
        self.door_transition_active = True
        self.target_door = door
        import time
        self.transition_start_time = time.time()

    def update_door_transition(self, dt: float) -> bool:
        """
        Обновление состояния перехода через дверь.
        Возвращает True если переход завершен и нужно начинать следующий уровень.
        """
        if not self.door_transition_active:
            return False
            
        import time
        elapsed = time.time() - self.transition_start_time
        
        # Полный цикл занимает 1.5 секунды
        if elapsed >= 1.5:
            self.door_transition_active = False
            return True
            
        return False

    def get_transition_scale(self) -> float:
        """Получить текущий масштаб персонажа во время перехода (от 1.0 до 0.0)."""
        if not self.door_transition_active:
            return 1.0
            
        import time
        elapsed = time.time() - self.transition_start_time
        progress = min(elapsed / 1.5, 1.0)
        
        # Плавное уменьшение с использованием ease-out
        return 1.0 - progress

    def get_transition_y_offset(self) -> float:
        """Получить смещение по Y во время перехода (подъем вверх)."""
        if not self.door_transition_active:
            return 0.0
            
        import time
        elapsed = time.time() - self.transition_start_time
        progress = min(elapsed / 1.5, 1.0)
        
        # Поднимаем на 200 пикселей вверх
        return -200 * progress

    def draw(self, surface: pygame.Surface) -> None:
        """Отрисовка викторины."""
        if not self.active:
            return

        # Рисуем NPC
        if self.npc:
            self.npc.draw(surface)
            
        # Рисуем двери (скрываем выбранную правильную дверь если идет переход)
        for i, door in enumerate(self.doors):
            # Если дверь выбрана и ответ правильный - скрываем её во время перехода
            is_selected = self.answered and door == self.target_door
            is_correct = self.answered and door.answer_index == self.correct_idx
            
            if is_selected and is_correct and self.door_transition_active:
                continue  # Не рисуем дверь во время перехода
                
            is_wrong = self.answered and door.answer_index == self.selected_idx and door.answer_index != self.correct_idx
            door.draw(surface, is_correct, is_wrong)
            
            # Текст ответа над дверью (только если показан вопрос)
            if self.show_question and door.text_visible:
                q = self.questions[self.current_idx]
                answer_text = q['opts'][door.answer_index]
                font = pygame.font.Font(None, 32)
                text = font.render(answer_text, True, Colors.WHITE)
                text_bg = pygame.Surface((text.get_width() + 20, text.get_height() + 10), pygame.SRCALPHA)
                text_bg.fill((0, 0, 0, 150))
                surface.blit(text_bg, (door.rect.centerx - text.get_width() // 2 - 10, door.rect.top - 40))
                surface.blit(text, (door.rect.centerx - text.get_width() // 2, door.rect.top - 35))

        # Вопрос внизу экрана
        if self.show_question:
            q_font = pygame.font.Font(None, 48)
            q_text = q_font.render(self.question_text, True, Colors.WHITE)
            
            # Фон для вопроса
            bg_height = 100
            bg_rect = pygame.Rect(0, VIRTUAL_HEIGHT - bg_height - 20, VIRTUAL_WIDTH, bg_height)
            pygame.draw.rect(surface, Colors.DARK_BLUE, bg_rect, border_radius=15)
            pygame.draw.rect(surface, Colors.WHITE, bg_rect, 3, border_radius=15)
            
            surface.blit(q_text, (VIRTUAL_WIDTH // 2 - q_text.get_width() // 2, 
                                  VIRTUAL_HEIGHT - bg_height + 10))
                                  
            # Подсказка
            if not self.answered:
                hint_font = pygame.font.Font(None, 32)
                hint = hint_font.render("Подойди к двери и нажми [E]", True, Colors.GRAY)
                surface.blit(hint, (VIRTUAL_WIDTH // 2 - hint.get_width() // 2, 
                                    VIRTUAL_HEIGHT - 40))
            else:
                # Показываем результат
                result_font = pygame.font.Font(None, 36)
                if self.selected_idx == self.correct_idx:
                    if self.door_transition_active:
                        result = result_font.render("Переход...", True, Colors.GREEN)
                    else:
                        result = result_font.render("Правильно! Переход на следующий уровень...", True, Colors.GREEN)
                else:
                    result = result_font.render("Неправильно! Попробуй еще раз.", True, Colors.RED)
                surface.blit(result, (VIRTUAL_WIDTH // 2 - result.get_width() // 2, 
                                      VIRTUAL_HEIGHT - 120))

    @property
    def is_finished(self) -> bool:
        """Викторина завершена."""
        return self.current_idx >= len(self.questions)