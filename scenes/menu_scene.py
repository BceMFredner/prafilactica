import pygame
from typing import List
from scenes.base_scene import BaseScene
from ui.button import Button
from config.settings import Colors, MAIN_CENTRE


class MenuScene(BaseScene):
    """Сцена главного меню."""

    def __init__(self, game):
        super().__init__(game)
        self._create_buttons()
        self._create_titles()

    def _create_buttons(self) -> None:
        """Создание кнопок меню."""
        self.buttons = {
            "pellicle": Button(MAIN_CENTRE[0]-500, 300, 600, 100, "Пелликула", Colors.BLUE, Colors.BLUE_HOVER),
            "plaque": Button(MAIN_CENTRE[0]-500, 450, 600, 100, "Налет", Colors.BLUE, Colors.BLUE_HOVER),
            "biofilm": Button(MAIN_CENTRE[0]-500, 630, 600, 100, "Бляшка", Colors.BLUE, Colors.BLUE_HOVER),
            "supragingival": Button(MAIN_CENTRE[0]+300, 300, 600, 100, "Наддесневой камень",
                                    Colors.PURPLE, Colors.PURPLE_HOVER),
            "subgingival": Button(MAIN_CENTRE[0]+300, 550, 600, 100, "Поддесневой камень",
                                  Colors.PURPLE, Colors.PURPLE_HOVER),
            "quiz": Button(MAIN_CENTRE[0], 800, 600, 100, "Квиз",
                           Colors.ORANGE, Colors.ORANGE_HOVER),
            "exit": Button(0, 900, 600, 100, "ВЫХОД", Colors.RED, Colors.RED_HOVER),
        }

    def _create_titles(self) -> None:
        """Создание заголовков разделов."""
        title_font = pygame.font.Font(None, 48)
        self.non_mineralized_title = title_font.render("Неминерализованные", True, Colors.WHITE)
        self.mineralized_title = title_font.render("Минерализованные", True, Colors.WHITE)

    def handle_events(self, events: List[pygame.event]) -> None:
        """Обработка событий меню."""
        for event in events:
            for key, btn in self.buttons.items():
                if btn.is_clicked(event):
                    if key == "exit":
                        self.game.running = False
                    elif key == "quiz":
                        self.game.switch_scene("level", level_name="quiz")
                    else:
                        self.game.switch_scene("level", level_name=key)
                    return

    def update(self, dt: float) -> None:
        """Логика обновления (не требуется для меню)."""
        pass

    def draw(self) -> None:
        """Отрисовка меню."""
        self.screen.fill(Colors.DARK_BLUE)

        # Заголовки
        self.screen.blit(self.non_mineralized_title, (80, 80))
        self.screen.blit(self.mineralized_title, (580, 80))
        pygame.draw.line(self.screen, Colors.GRAY, (500, 100), (500, 500), 2)

        # Кнопки
        for btn in self.buttons.values():
            btn.draw(self.screen)