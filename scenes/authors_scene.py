import pygame
from scenes.base_scene import BaseScene
from ui.button import Button
from config.settings import Colors, MAIN_CENTRE


class AuthorsScene(BaseScene):
    def __init__(self, game):
        super().__init__(game)

        # Загрузка фона (как в уровне)
        try:
            self.bg_image = pygame.image.load("./images/background.png").convert()
            self.bg_image = pygame.transform.scale(self.bg_image, (1000, 700))
        except:
            self.bg_image = None

        # Заголовок
        self.title_font = pygame.font.Font(None, 128)
        self.text_font = pygame.font.Font(None, 72)
        self.small_font = pygame.font.Font(None, 60)

        # Текст авторов (МЕНЯЙТЕ ЗДЕСЬ ИМЕНА!)
        self.authors_text = [
            "РАЗРАБОТЧИКИ ПРОЕКТА:",
            "",
            "• Шеремет Анна ОС-207 ",
            "• Глушкова Лада ОС-207 ",
            "",
            "Научный руководитель:",
            "• Хелашвили Елизавета Зурабовна",
            "",
        ]

        # Кнопка назад
        self.btn_back = Button(
            x=MAIN_CENTRE[0]-200,
            y=MAIN_CENTRE[1]+300,
            width=400,
            height=100,
            text="Назад в меню",
            color=(52, 152, 219),
            hover_color=(41, 128, 185)
        )

    def draw(self) -> None:
        """Отрисовка меню."""
        self.screen.fill(Colors.DARK_BLUE)

        # Заголовок
        title = self.title_font.render("АВТОРЫ ПРОЕКТА", True, (255, 255, 255))
        title_rect = title.get_rect(MAIN_CENTRE[0],MAIN_CENTRE[1]-460)
        self.screen.blit(title, title_rect)

        # Подчёркивание
        pygame.draw.line(self.screen, (52, 152, 219), (MAIN_CENTRE[0],MAIN_CENTRE[1]-430), (MAIN_CENTRE[0],MAIN_CENTRE[1]-430), 3)

        # Текст авторов
        y_offset = 180
        for line in self.authors_text:
            if line == "":  # Пустая строка
                y_offset += 20
                continue

            # Разные цвета для разных типов текста
            if "РАЗРАБОТЧИКИ" in line or "руководитель" in line.lower() :
                color = (230, 126, 34)  # Оранжевый для заголовков
                font = self.text_font
            elif "•" in line:
                color = (255, 255, 255)  # Белый для имён
                font = self.small_font
            else:
                color = (200, 200, 200)  # Серый для остального
                font = self.small_font

            text_surface = font.render(line, True, color)
            text_rect = text_surface.get_rect(center=(500, y_offset))
            self.screen.blit(text_surface, text_rect)
            y_offset += 40

        # Кнопка назад
        self.btn_back.draw(self.screen)

    def handle_events(self, events):
        for event in events:
            if event.type == pygame.MOUSEBUTTONDOWN:
                if self.btn_back.is_clicked(event):
                    self.game.switch_scene("menu")

    def update(self, dt):
        pass  # Никакой анимации, статичная сцена