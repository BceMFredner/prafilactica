import pygame
from typing import List, Optional
from scenes.base_scene import BaseScene
from ui.button import Button
from config.settings import (
    Colors, BUTTON_WIDTH, BUTTON_HEIGHT,
    MAIN_CENTER, VIRTUAL_WIDTH, VIRTUAL_HEIGHT
)


class GameOverScene(BaseScene):
    """Сцена проигрыша в квизе."""

    def __init__(self, game):
        super().__init__(game)
        self.buttons = {}
        self.title_text: Optional[pygame.Surface] = None
        self.subtitle_text: Optional[pygame.Surface] = None
        self.quiz_completed: bool = True  # Был ли квиз завершен успешно
        self.screenshot: Optional[pygame.Surface] = None  # Скриншот из QuizScene

    def on_enter(self, quiz_completed: bool = True, screenshot: Optional[pygame.Surface] = None, **kwargs) -> None:
        """Инициализация сцены проигрыша.

        Args:
            quiz_completed: Был ли квиз завершен успешно
            screenshot: Скриншот экрана квиза в момент проигрыша
        """
        self.quiz_completed = quiz_completed
        self.screenshot = screenshot

        # Создаем кнопки
        menu_btn_x = MAIN_CENTER[0] - BUTTON_WIDTH // 2 - 310
        restart_btn_x = MAIN_CENTER[0] + 310 - BUTTON_WIDTH // 2

        self.buttons = {
            "menu": Button(
                menu_btn_x,
                MAIN_CENTER[1] + 200,
                BUTTON_WIDTH,
                BUTTON_HEIGHT,
                "В меню",
                Colors.ORANGE,
                Colors.ORANGE_HOVER
            ),
            "restart": Button(
                restart_btn_x,
                MAIN_CENTER[1] + 200,
                BUTTON_WIDTH,
                BUTTON_HEIGHT,
                "Заново",
                Colors.BLUE,
                Colors.BLUE_HOVER
            ),
        }

        # Устанавливаем ссылку на игру для всех кнопок
        for btn in self.buttons.values():
            btn.set_game(self.game)

        # Загружаем резервный фон (на случай, если скриншота нет)
        try:
            self.bg_image = pygame.image.load("./assets/images/backgroundquiz.png").convert()
            self.bg_image = pygame.transform.scale(self.bg_image, (VIRTUAL_WIDTH, VIRTUAL_HEIGHT))
        except Exception:
            self.bg_image = None

        # Создаем тексты
        title_font = pygame.font.Font(None, 96)
        subtitle_font = pygame.font.Font(None, 48)

        if self.quiz_completed:
            # Квиз пройден успешно
            self.title_text = title_font.render("Квиз пройден!", True, Colors.GREEN)
            self.subtitle_text = subtitle_font.render("Поздравляем с успешным завершением!", True, Colors.WHITE)
        else:
            # Квиз провален (закончились жизни)
            self.title_text = title_font.render("Игра окончена!", True, Colors.RED)
            self.subtitle_text = subtitle_font.render("У вас закончились жизни", True, Colors.WHITE)

    def handle_events(self, events: List[pygame.event]) -> None:
        """Обработка событий."""
        for event in events:
            for key, btn in self.buttons.items():
                if btn.is_clicked(event):
                    if key == "menu":
                        self.game.switch_scene("menu")
                    elif key == "restart":
                        self.game.switch_scene("quiz")
                    return

    def update(self, dt: float) -> None:
        """Обновление логики сцены."""
        pass

    def draw(self) -> None:
        """Отрисовка сцены проигрыша."""
        # Фон — используем скриншот из квиза, если он есть
        if self.screenshot:
            self.screen.blit(self.screenshot, (0, 0))
        elif self.bg_image:
            self.screen.blit(self.bg_image, (0, 0))
        else:
            self.screen.fill(Colors.DARK_BLUE)

        # Затемнение фона
        overlay = pygame.Surface((VIRTUAL_WIDTH, VIRTUAL_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 150))
        self.screen.blit(overlay, (0, 0))

        # Заголовок
        title_rect = self.title_text.get_rect(center=(VIRTUAL_WIDTH // 2, VIRTUAL_HEIGHT // 2 - 100))
        self.screen.blit(self.title_text, title_rect)

        # Подзаголовок
        subtitle_rect = self.subtitle_text.get_rect(center=(VIRTUAL_WIDTH // 2, VIRTUAL_HEIGHT // 2 - 30))
        self.screen.blit(self.subtitle_text, subtitle_rect)

        # Кнопки
        for btn in self.buttons.values():
            btn.draw(self.screen)