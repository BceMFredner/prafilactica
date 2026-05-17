import pygame
import os
from typing import List, Dict, Optional, Tuple
from config.settings import QuizConfig, Colors, QUIZ_QUESTIONS
from utils.resources import ResourceManager


class QuizManager:
    """Управление викториной: вопросы, ответы, отрисовка."""

    def __init__(self):
        self.questions = QUIZ_QUESTIONS
        self.current_idx: int = 0
        self.active: bool = False
        self.answered: bool = False
        self.selected_idx: int = -1
        self.correct_idx: int = -1

        self.buttons: List[pygame.Rect] = []
        self.next_btn: Optional[pygame.Rect] = None

        self._create_ui_elements()

    def _create_ui_elements(self) -> None:
        """Создание UI элементов для викторины."""
        cfg = QuizConfig
        start_x = (1920 - (cfg.BUTTON_WIDTH + cfg.BUTTON_SPACING) * 2) // 2

        self.buttons = []
        for i in range(4):
            x = start_x + (i % 2) * (cfg.BUTTON_WIDTH + cfg.BUTTON_SPACING)
            y = cfg.START_Y + (i // 2) * (cfg.BUTTON_HEIGHT + 15)
            self.buttons.append(pygame.Rect(x, y, cfg.BUTTON_WIDTH, cfg.BUTTON_HEIGHT))

        self.next_btn = pygame.Rect(
            1920 // 2 - cfg.NEXT_BTN_WIDTH // 2,
            620,
            cfg.NEXT_BTN_WIDTH,
            cfg.NEXT_BTN_HEIGHT
        )

    def start(self, question_idx: int) -> None:
        """Активация викторины с указанным вопросом."""
        self.current_idx = question_idx
        self.active = True
        self.answered = False
        self.selected_idx = -1
        self.correct_idx = self.questions[question_idx]["ans"]

    def handle_click(self, pos: Tuple[int, int]) -> bool:
        """Обработка клика. Возвращает True если нажат 'Далее'."""
        if not self.active:
            return False

        if not self.answered:
            for i, rect in enumerate(self.buttons):
                if rect.collidepoint(pos):
                    self.selected_idx = i
                    self.answered = True
                    return False
        else:
            if self.next_btn.collidepoint(pos):
                return True  # Сигнал для перехода к следующему вопросу
        return False

    def next_question(self) -> bool:
        """Переход к следующему вопросу. Возвращает False если вопросы закончились."""
        self.current_idx += 1
        if self.current_idx >= len(self.questions):
            return False
        self.start(self.current_idx)
        return True

    def draw(self, surface: pygame.Surface) -> None:
        """Отрисовка викторины."""
        if not self.active:
            return

        # Затемнение фона
        overlay = pygame.Surface((1920, 1080), pygame.SRCALPHA)
        overlay.fill(Colors.TRANSPARENT_OVERLAY)
        surface.blit(overlay, (0, 0))

        q = self.questions[self.current_idx]

        # Вопрос
        q_font = pygame.font.Font(None, 40)
        opt_font = pygame.font.Font(None, 30)

        q_text = q_font.render(f"Вопрос {self.current_idx + 1}: {q['q']}", True, Colors.WHITE)
        surface.blit(q_text, (1920 // 2 - q_text.get_width() // 2, 150))

        # Изображение вопроса
        if q.get('img') and os.path.exists(q['img']):
            img = ResourceManager.load_image(q['img'],
                                             (QuizConfig.IMAGE_WIDTH, QuizConfig.IMAGE_HEIGHT))
            if img:
                surface.blit(img, (1920 // 2 - QuizConfig.IMAGE_WIDTH // 2, 200))

        # Варианты ответов
        for i, rect in enumerate(self.buttons):
            color = Colors.GRAY
            if self.answered:
                if i == self.correct_idx:
                    color = Colors.GREEN
                elif i == self.selected_idx:
                    color = Colors.RED
            pygame.draw.rect(surface, color, rect, border_radius=10)
            pygame.draw.rect(surface, Colors.WHITE, rect, 2, border_radius=10)

            txt = opt_font.render(q['opts'][i], True, Colors.WHITE)
            surface.blit(txt, (rect.x + 20, rect.y + 15))

        # Кнопка "Далее"
        if self.answered:
            pygame.draw.rect(surface, Colors.BLUE, self.next_btn, border_radius=10)
            pygame.draw.rect(surface, Colors.WHITE, self.next_btn, 2, border_radius=10)
            next_txt = opt_font.render("Далее →", True, Colors.WHITE)
            surface.blit(next_txt, (self.next_btn.x + 50, self.next_btn.y + 15))

    @property
    def is_finished(self) -> bool:
        """Викторина завершена."""
        return self.current_idx >= len(self.questions)