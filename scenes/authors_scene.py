import pygame
from typing import List
from scenes.base_scene import BaseScene
from ui.button import Button
from config.settings import Colors, MAIN_CENTER, VIRTUAL_WIDTH, VIRTUAL_HEIGHT


class AuthorsScene(BaseScene):
    def __init__(self, game):
        super().__init__(game)

        # Загрузка фона
        try:
            self.bg_image = pygame.image.load("./assets/images/backgroundmenu.png").convert()
            # Увеличиваем фон на 10% для эффекта параллакса
            self.parallax_scale = 1.1
            self.bg_width = int(VIRTUAL_WIDTH * self.parallax_scale)
            self.bg_height = int(VIRTUAL_HEIGHT * self.parallax_scale)
            self.bg_image = pygame.transform.scale(self.bg_image, (self.bg_width, self.bg_height))
            self.bg_x = 0
            self.bg_y = 0
            self.parallax_factor = 0.02  # Коэффициент чувствительности параллакса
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
            x=MAIN_CENTER[0]-200,
            y=MAIN_CENTER[1]+300,
            width=400,
            height=100,
            text="Назад в меню",
            color=(52, 152, 219),
            hover_color=(41, 128, 185)
        )
        self.btn_back.set_game(self.game)

    def draw(self) -> None:
        """Отрисовка сцены авторов."""
        # Отрисовка фона со смещением
        self.screen.blit(self.bg_image, (-self.bg_x - 90, -self.bg_y))

        # Заголовок
        title = self.title_font.render("АВТОРЫ ПРОЕКТА", True, (44, 62, 80))
        title_rect = title.get_rect(center=(MAIN_CENTER[0], MAIN_CENTER[1]-460))
        self.screen.blit(title, title_rect)

        # Подчёркивание
        pygame.draw.line(self.screen, (52, 152, 219), (MAIN_CENTER[0]-500, MAIN_CENTER[1]-400), (MAIN_CENTER[0]+500, MAIN_CENTER[1]-400), 3)

        # 📐 ОТРИСОВКА С ОДИНАКОВЫМ ИНТЕРВАЛОМ
        start_y = MAIN_CENTER[1] - 350  # Начальная точка по Y
        vertical_gap = 45               # 🔑 ФИКСИРОВАННЫЙ ОТСТУП между строками (в пикселях)

        current_y = start_y
        for text, font, color in self.authors_items:
            surf = font.render(text, True, color)
            # Размещаем: центр по X, верхняя граница по current_y
            rect = surf.get_rect(centerx=MAIN_CENTER[0], top=current_y)
            self.screen.blit(surf, rect)

            # Сдвигаем Y ровно на высоту текста + фиксированный отступ
            current_y += rect.height + vertical_gap

        # Кнопка назад
        self.btn_back.draw(self.screen)

    def handle_events(self, events: List[pygame.event]) -> None:
        """Обработка событий сцены авторов."""
        for event in events:
            if event.type == pygame.MOUSEBUTTONDOWN:
                if self.btn_back.is_clicked(event):
                    self.game.switch_scene("menu")

    def update(self, dt: float) -> None:
        """Обновление параллакса фона."""
        mouse_x, mouse_y = self.game.get_virtual_mouse_pos()

        # Рассчитываем смещение от центра экрана
        center_x = VIRTUAL_WIDTH // 2
        center_y = VIRTUAL_HEIGHT // 2

        offset_x = (mouse_x - center_x) * self.parallax_factor
        offset_y = (mouse_y - center_y) * self.parallax_factor

        # Ограничиваем смещение, чтобы фон не выходил за пределы
        max_offset_x = (self.bg_width - VIRTUAL_WIDTH) / 2
        max_offset_y = (self.bg_height - VIRTUAL_HEIGHT) / 2

        self.bg_x = max(-max_offset_x, min(max_offset_x, offset_x))
        self.bg_y = max(-max_offset_y, min(max_offset_y, offset_y))