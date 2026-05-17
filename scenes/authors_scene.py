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
        self.title_font = pygame.font.Font(None, 64)
        self.text_font = pygame.font.Font(None, 36)
        self.small_font = pygame.font.Font(None, 28)

        # Текст авторов (МЕНЯЙТЕ ЗДЕСЬ ИМЕНА!)
        self.authors_text = [
            "РАЗРАБОТЧИКИ ПРОЕКТА:",
            "",
            "• Иванов Иван - программист",
            "• Петрова Мария - дизайнер",
            "• Сидоров Алексей - контент",
            "",
            "Научный руководитель:",
            "• Смирнова Елена Викторовна",
            "",
            "Консультант:",
            "• Козлов Дмитрий Петрович",
        ]

        # Кнопка назад
        self.btn_back = Button(
            x=350,
            y=600,
            width=300,
            height=60,
            text="← Назад в меню",
            color=(52, 152, 219),
            hover_color=(41, 128, 185)
        )

    def draw(self) -> None:
        """Отрисовка меню."""
        self.screen.fill(Colors.DARK_BLUE)

        # Заголовок
        title = self.title_font.render("АВТОРЫ ПРОЕКТА", True, (255, 255, 255))
        title_rect = title.get_rect(center=(500, 80))
        self.screen.blit(title, title_rect)

        # Подчёркивание
        pygame.draw.line(self.screen, (52, 152, 219), (200, 130), (800, 130), 3)

        # Текст авторов
        y_offset = 180
        for line in self.authors_text:
            if line == "":  # Пустая строка
                y_offset += 20
                continue

            # Разные цвета для разных типов текста
            if "РАЗРАБОТЧИКИ" in line or "руководитель" in line.lower() or "Консультант" in line:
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