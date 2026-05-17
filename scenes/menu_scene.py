import pygame
from typing import List
from scenes.base_scene import BaseScene
from ui.button import Button
from config.settings import Colors, BUTTON_WIDTH, BUTTON_HEIGHT, BUTTON_CENTRE_COORD, MAIN_CENTRE


class MenuScene(BaseScene):
    """Сцена главного меню."""

    def __init__(self, game):
        super().__init__(game)
        self._create_buttons()
        self._create_titles()
        self.bg_image = pygame.image.load("./assets/images/backgroundmainmenu.png").convert()
        self.bg_image = pygame.transform.scale(self.bg_image, (1920, 1080))

    def _create_buttons(self) -> None:
        """Создание кнопок меню."""
        self.buttons = {
            "pellicle": Button(BUTTON_CENTRE_COORD[0]-350, BUTTON_CENTRE_COORD[1]-330, BUTTON_WIDTH, BUTTON_HEIGHT, "Пелликула", Colors.BLUE, Colors.BLUE_HOVER),
            "plaque": Button(BUTTON_CENTRE_COORD[0]-350, BUTTON_CENTRE_COORD[1]-150, BUTTON_WIDTH, BUTTON_HEIGHT, "Налет", Colors.BLUE, Colors.BLUE_HOVER),
            "biofilm": Button(BUTTON_CENTRE_COORD[0]-350, BUTTON_CENTRE_COORD[1]+30, BUTTON_WIDTH, BUTTON_HEIGHT, "Бляшка", Colors.BLUE, Colors.BLUE_HOVER),
            "supragingival": Button(BUTTON_CENTRE_COORD[0]+350, BUTTON_CENTRE_COORD[1]-270, BUTTON_WIDTH, BUTTON_HEIGHT, "Наддесневой камень",
                                    Colors.PURPLE, Colors.PURPLE_HOVER),
            "subgingival": Button(BUTTON_CENTRE_COORD[0]+350, BUTTON_CENTRE_COORD[1]-70, BUTTON_WIDTH, BUTTON_HEIGHT, "Поддесневой камень",
                                  Colors.PURPLE, Colors.PURPLE_HOVER),
            "authors":Button(BUTTON_CENTRE_COORD[0], BUTTON_CENTRE_COORD[1]+340, BUTTON_WIDTH, BUTTON_HEIGHT, "Авторы",
                           Colors.ORANGE, Colors.ORANGE_HOVER),
            "quiz": Button(BUTTON_CENTRE_COORD[0], BUTTON_CENTRE_COORD[1]+230, BUTTON_WIDTH, BUTTON_HEIGHT, "Квиз",
                           Colors.ORANGE, Colors.ORANGE_HOVER),
            "exit": Button(BUTTON_CENTRE_COORD[0], BUTTON_CENTRE_COORD[1]+450, BUTTON_WIDTH, BUTTON_HEIGHT, "ВЫХОД", Colors.RED, Colors.RED_HOVER),
        }

    def _create_titles(self) -> None:
        """Создание заголовков разделов."""
        title_font = pygame.font.Font(None, 70)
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
                    elif key == "authors":  # 👈 Исправлено: проверяем ключ словаря
                        self.game.switch_scene("authors")
                    else:
                        self.game.switch_scene("level", level_name=key)
                    return  # Выходим после обработки одного клика

    def update(self, dt: float) -> None:
        """Логика обновления (не требуется для меню)."""
        pass

    def draw(self) -> None:
        """Отрисовка меню."""
        self.screen.blit(self.bg_image,(0,0))

        # Заголовки
        self.screen.blit(self.non_mineralized_title, (MAIN_CENTRE[0]-600,MAIN_CENTRE[1]-480))
        self.screen.blit(self.mineralized_title, (MAIN_CENTRE[0]+100,MAIN_CENTRE[1]-480))
        pygame.draw.line(self.screen, Colors.GRAY, (MAIN_CENTRE[0],MAIN_CENTRE[1]-400), (MAIN_CENTRE[0],MAIN_CENTRE[1]+100), 2)

        # Кнопки
        for btn in self.buttons.values():
            btn.draw(self.screen)