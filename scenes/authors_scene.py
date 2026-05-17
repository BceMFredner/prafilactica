import pygame
from scenes.base_scene import BaseScene
from ui.button import Button
from config.settings import Colors, MAIN_CENTRE


class AuthorsScene(BaseScene):
    def __init__(self, game):
        super().__init__(game)

        # Загрузка фона
        try:
            self.bg_image = pygame.image.load("./assets/images/backgroundmenu.png").convert()
            self.bg_image = pygame.transform.scale(self.bg_image, (1920,1080))
        except:
            self.bg_image = None

        # Шрифты
        self.title_font = pygame.font.Font(None, 128)
        self.text_font = pygame.font.Font(None, 72)
        self.small_font = pygame.font.Font(None, 60)

        # 📝 СТРУКТУРИРОВАННЫЙ СПИСОК (меняйте имена и заголовки здесь)
        # Формат: (Текст, Шрифт, Цвет)
        self.authors_items = [
            ("РАЗРАБОТЧИКИ ПРОЕКТА:", self.text_font, (44, 62, 80)),
            ("• Шеремет Анна ОС-207", self.small_font, (255, 255, 255)),
            ("• Глушкова Лада ОС-207", self.small_font, (255, 255, 255)),
            ("Научный руководитель:", self.text_font, (44, 62, 80)),
            ("• Хелашвили Елизавета Зурабовна", self.small_font, (255, 255, 255)),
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
        self.screen.blit(self.bg_image,(0,0))

        # Заголовок
        title = self.title_font.render("АВТОРЫ ПРОЕКТА", True, (44, 62, 80))
        title_rect = title.get_rect(center=(MAIN_CENTRE[0], MAIN_CENTRE[1]-460))
        self.screen.blit(title, title_rect)

        # Подчёркивание
        pygame.draw.line(self.screen, (52, 152, 219), (MAIN_CENTRE[0]-500, MAIN_CENTRE[1]-400), (MAIN_CENTRE[0]+500, MAIN_CENTRE[1]-400), 3)

        # 📐 ОТРИСОВКА С ОДИНАКОВЫМ ИНТЕРВАЛОМ
        start_y = MAIN_CENTRE[1] - 350  # Начальная точка по Y
        vertical_gap = 45               # 🔑 ФИКСИРОВАННЫЙ ОТСТУП между строками (в пикселях)

        current_y = start_y
        for text, font, color in self.authors_items:
            surf = font.render(text, True, color)
            # Размещаем: центр по X, верхняя граница по current_y
            rect = surf.get_rect(centerx=MAIN_CENTRE[0], top=current_y)
            self.screen.blit(surf, rect)

            # Сдвигаем Y ровно на высоту текста + фиксированный отступ
            current_y += rect.height + vertical_gap

        # Кнопка назад
        self.btn_back.draw(self.screen)

    def handle_events(self, events):
        for event in events:
            if event.type == pygame.MOUSEBUTTONDOWN:
                if self.btn_back.is_clicked(event):
                    self.game.switch_scene("menu")

    def update(self, dt):
        pass  # Статичная сцена