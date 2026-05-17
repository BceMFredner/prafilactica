import pygame
from typing import List
from scenes.base_scene import BaseScene
from ui.button import Button
from config.settings import Colors, BUTTON_WIDTH, BUTTON_HEIGHT, BUTTON_CENTRE_COORD, MAIN_CENTRE, SCREEN_WIDTH, SCREEN_HEIGHT

class MenuScene(BaseScene):
    """Сцена главного меню."""

    def __init__(self, game):
        super().__init__(game)
        self._create_buttons()
        self._create_titles()
        self.bg_image = pygame.image.load("./assets/images/backgroundmainmenu.png").convert()
        # Увеличиваем фон на 10% для эффекта параллакса
        self.parallax_scale = 1.1
        self.bg_width = int(SCREEN_WIDTH * self.parallax_scale)
        self.bg_height = int(SCREEN_HEIGHT * self.parallax_scale)
        self.bg_image = pygame.transform.scale(self.bg_image, (self.bg_width, self.bg_height))
        self.bg_x = 0
        self.bg_y = 0
        self.parallax_factor = 0.02  # Коэффициент чувствительности параллакса

    def _create_buttons(self) -> None:
        """Создание кнопок меню."""
        self.buttons = {
            "pellicle": Button(BUTTON_CENTRE_COORD[0]-350, BUTTON_CENTRE_COORD[1]-310, BUTTON_WIDTH, BUTTON_HEIGHT, "Пелликула", Colors.BLUE, Colors.BLUE_HOVER),
            "plaque": Button(BUTTON_CENTRE_COORD[0]-350, BUTTON_CENTRE_COORD[1]-150, BUTTON_WIDTH, BUTTON_HEIGHT, "Налет", Colors.BLUE, Colors.BLUE_HOVER),
            "biofilm": Button(BUTTON_CENTRE_COORD[0]-350, BUTTON_CENTRE_COORD[1]+10, BUTTON_WIDTH, BUTTON_HEIGHT, "Бляшка", Colors.BLUE, Colors.BLUE_HOVER),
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
        """Обновление параллакса фона."""
        mouse_x, mouse_y = pygame.mouse.get_pos()

        # Рассчитываем смещение от центра экрана
        center_x = SCREEN_WIDTH // 2
        center_y = SCREEN_HEIGHT // 2

        offset_x = (mouse_x - center_x) * self.parallax_factor
        offset_y = (mouse_y - center_y) * self.parallax_factor

        # Ограничиваем смещение, чтобы фон не выходил за пределы
        max_offset_x = (self.bg_width - SCREEN_WIDTH) / 2
        max_offset_y = (self.bg_height - SCREEN_HEIGHT) / 2

        self.bg_x = max(-max_offset_x, min(max_offset_x, offset_x))
        self.bg_y = max(-max_offset_y, min(max_offset_y, offset_y))

    def draw(self) -> None:
        # Отрисовка фона со смещением (добавлено +150 для смещения вправо)
        self.screen.blit(self.bg_image, (-self.bg_x - 90, -self.bg_y))

        # Заголовки
        self.screen.blit(self.non_mineralized_title, (MAIN_CENTRE[0]-600,MAIN_CENTRE[1]-480))
        self.screen.blit(self.mineralized_title, (MAIN_CENTRE[0]+100,MAIN_CENTRE[1]-480))
        pygame.draw.line(self.screen, Colors.GRAY, (MAIN_CENTRE[0],MAIN_CENTRE[1]-400), (MAIN_CENTRE[0],MAIN_CENTRE[1]+100), 2)

        # Кнопки
        for btn in self.buttons.values():
            btn.draw(self.screen)