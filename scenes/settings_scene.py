"""
Сцена настроек игры.

Содержит:
- Переключатель полноэкранного режима
- Выбор разрешения (16:9 варианты)
- Настройка громкости музыки
- Настройка громкости голоса
- Кнопка "Авторы"
- Кнопка "Назад в меню"
"""

import pygame
from typing import List, Dict, Any, Optional
from scenes.base_scene import BaseScene
from ui.button import Button
from config.settings import Colors, MAIN_CENTER, VIRTUAL_WIDTH, VIRTUAL_HEIGHT


class SettingsScene(BaseScene):
    """Сцена настроек игры."""
    
    # Доступные разрешения 16:9
    RESOLUTIONS_16_9 = [
        (1280, 720),
        (1920, 1080),
        (2560, 1440),
        (3840, 2160),
    ]
    
    def __init__(self, game):
        super().__init__(game)
        
        # Загрузка фона
        try:
            self.bg_image = pygame.image.load("./assets/images/backgroundmenu.png").convert()
            self.parallax_scale = 1.1
            self.bg_width = int(VIRTUAL_WIDTH * self.parallax_scale)
            self.bg_height = int(VIRTUAL_HEIGHT * self.parallax_scale)
            self.bg_image = pygame.transform.scale(self.bg_image, (self.bg_width, self.bg_height))
            self.bg_x = 0
            self.bg_y = 0
            self.parallax_factor = 0.02
        except:
            self.bg_image = None
        
        # Шрифты
        self.title_font = pygame.font.Font(None, 100)
        self.text_font = pygame.font.Font(None, 60)
        self.small_font = pygame.font.Font(None, 48)
        
        # Получаем текущие настройки из game
        self.current_fullscreen = getattr(game, 'fullscreen_enabled', True)
        self.current_resolution_idx = getattr(game, 'resolution_index', 0)
        self.music_volume = getattr(game, 'music_volume', 0.7)
        self.voice_volume = getattr(game, 'voice_volume', 0.7)
        
        # Создаем кнопки и элементы UI
        self._create_ui_elements()
    
    def _create_ui_elements(self) -> None:
        """Создание всех UI элементов настроек."""
        base_x = MAIN_CENTER[0] - 400
        base_y = MAIN_CENTER[1] - 350
        button_width = 800
        button_height = 70
        spacing = 90
        
        # Кнопка полноэкранного режима
        self.btn_fullscreen = Button(
            x=base_x,
            y=base_y,
            width=button_width,
            height=button_height,
            text=self._get_fullscreen_text(),
            color=Colors.BLUE,
            hover_color=Colors.BLUE_HOVER,
            font_size=50
        )
        
        # Кнопка выбора разрешения
        self.btn_resolution = Button(
            x=base_x,
            y=base_y + spacing,
            width=button_width,
            height=button_height,
            text=self._get_resolution_text(),
            color=Colors.PURPLE,
            hover_color=Colors.PURPLE_HOVER,
            font_size=50
        )
        
        # Слайдер громкости музыки
        self.slider_music = VolumeSlider(
            x=base_x,
            y=base_y + spacing * 2,
            width=button_width,
            height=50,
            label="Громкость музыки",
            value=self.music_volume,
            color=Colors.GREEN
        )
        
        # Слайдер громкости голоса
        self.slider_voice = VolumeSlider(
            x=base_x,
            y=base_y + spacing * 3,
            width=button_width,
            height=50,
            label="Громкость голоса",
            value=self.voice_volume,
            color=Colors.ORANGE
        )
        
        # Кнопка Авторы
        self.btn_authors = Button(
            x=base_x,
            y=base_y + spacing * 4,
            width=button_width,
            height=button_height,
            text="Авторы",
            color=Colors.GOLD,
            hover_color=(200, 170, 0),
            font_size=50
        )
        
        # Кнопка назад
        self.btn_back = Button(
            x=MAIN_CENTER[0] - 300,
            y=MAIN_CENTER[1] + 350,
            width=600,
            height=80,
            text="Назад в меню",
            color=Colors.RED,
            hover_color=Colors.RED_HOVER,
            font_size=50
        )
        
        # Устанавливаем ссылку на игру для всех кнопок
        for btn in [self.btn_fullscreen, self.btn_resolution, self.btn_authors, self.btn_back]:
            btn.set_game(self.game)
    
    def _get_fullscreen_text(self) -> str:
        """Получить текст кнопки полноэкранного режима."""
        status = "ВКЛ" if self.current_fullscreen else "ВЫКЛ"
        return f"Полноэкранный режим: {status}"
    
    def _get_resolution_text(self) -> str:
        """Получить текст кнопки разрешения."""
        if self.current_fullscreen:
            return "Разрешение: Авто (полный экран)"
        res = self.RESOLUTIONS_16_9[self.current_resolution_idx]
        return f"Разрешение: {res[0]}x{res[1]}"
    
    def on_enter(self) -> None:
        """Обновление настроек при входе в сцену."""
        self.current_fullscreen = getattr(self.game, 'fullscreen_enabled', True)
        self.current_resolution_idx = getattr(self.game, 'resolution_index', 0)
        self.music_volume = getattr(self.game, 'music_volume', 0.7)
        self.voice_volume = getattr(self.game, 'voice_volume', 0.7)
        self.slider_music.value = self.music_volume
        self.slider_voice.value = self.voice_volume
        self._recreate_ui()
    
    def _recreate_ui(self) -> None:
        """Пересоздание UI с актуальными значениями."""
        self._create_ui_elements()
    
    def handle_events(self, events: List[pygame.event]) -> None:
        """Обработка событий сцены настроек."""
        for event in events:
            # Обработка кликов по кнопкам
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if self.btn_fullscreen.is_clicked(event):
                    self.current_fullscreen = not self.current_fullscreen
                    self._recreate_ui()
                    return
                
                if self.btn_resolution.is_clicked(event):
                    if not self.current_fullscreen:
                        self.current_resolution_idx = (self.current_resolution_idx + 1) % len(self.RESOLUTIONS_16_9)
                        self._recreate_ui()
                    return
                
                if self.btn_authors.is_clicked(event):
                    self.game.switch_scene("authors")
                    return
                
                if self.btn_back.is_clicked(event):
                    # Сохраняем настройки в игре
                    self.game.fullscreen_enabled = self.current_fullscreen
                    self.game.resolution_index = self.current_resolution_idx
                    self.game.music_volume = self.music_volume
                    self.game.voice_volume = self.voice_volume
                    
                    # Применяем настройки громкости музыки
                    self.game.music_manager.set_volume(self.music_volume)
                    
                    # Применяем настройки дисплея
                    self.game._apply_display_settings()
                    
                    self.game.switch_scene("menu")
                    return
            
            # Обработка слайдеров
            self.slider_music.handle_event(event)
            self.slider_voice.handle_event(event)
            
            # Обновляем значения из слайдеров
            self.music_volume = self.slider_music.value
            self.voice_volume = self.slider_voice.value
    
    def update(self, dt: float) -> None:
        """Обновление параллакса фона."""
        mouse_x, mouse_y = self.game.get_virtual_mouse_pos()
        
        center_x = VIRTUAL_WIDTH // 2
        center_y = VIRTUAL_HEIGHT // 2
        
        offset_x = (mouse_x - center_x) * self.parallax_factor
        offset_y = (mouse_y - center_y) * self.parallax_factor
        
        max_offset_x = (self.bg_width - VIRTUAL_WIDTH) / 2
        max_offset_y = (self.bg_height - VIRTUAL_HEIGHT) / 2
        
        self.bg_x = max(-max_offset_x, min(max_offset_x, offset_x))
        self.bg_y = max(-max_offset_y, min(max_offset_y, offset_y))
        
        # Обновляем позицию мыши для слайдеров
        self.slider_music.update(mouse_x, mouse_y)
        self.slider_voice.update(mouse_x, mouse_y)
    
    def draw(self) -> None:
        """Отрисовка сцены настроек."""
        # Отрисовка фона со смещением
        self.screen.blit(self.bg_image, (-self.bg_x - 90, -self.bg_y))
        
        # Заголовок
        title = self.title_font.render("НАСТРОЙКИ", True, Colors.WHITE)
        title_rect = title.get_rect(center=(MAIN_CENTER[0], MAIN_CENTER[1] - 480))
        self.screen.blit(title, title_rect)
        
        # Подчёркивание
        pygame.draw.line(self.screen, Colors.GRAY, (MAIN_CENTER[0] - 400, MAIN_CENTER[1] - 420), 
                        (MAIN_CENTER[0] + 400, MAIN_CENTER[1] - 420), 3)
        
        # Отрисовка кнопок
        self.btn_fullscreen.draw(self.screen)
        self.btn_resolution.draw(self.screen)
        self.slider_music.draw(self.screen)
        self.slider_voice.draw(self.screen)
        self.btn_authors.draw(self.screen)
        self.btn_back.draw(self.screen)


class VolumeSlider:
    """Слайдер громкости."""
    
    def __init__(self, x: int, y: int, width: int, height: int, 
                 label: str, value: float = 0.5, color: tuple = Colors.GREEN):
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.label = label
        self.value = value  # от 0.0 до 1.0
        self.color = color
        self.dragging = False
        self.font = pygame.font.Font(None, 45)
        
        # Зона слайдера (без лейбла)
        self.slider_x = x + 200  # место для текста лейбла
        self.slider_width = width - 200
        self.handle_radius = 15
    
    def handle_event(self, event: pygame.event) -> None:
        """Обработка событий для слайдера."""
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            mouse_x, mouse_y = event.pos
            # Проверяем клик по ручке слайдера
            handle_x = self.slider_x + int(self.value * self.slider_width)
            handle_y = self.y + self.height // 2
            
            dist = ((mouse_x - handle_x) ** 2 + (mouse_y - handle_y) ** 2) ** 0.5
            if dist <= self.handle_radius * 1.5:
                self.dragging = True
        
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self.dragging = False
        
        elif event.type == pygame.MOUSEMOTION and self.dragging:
            mouse_x, _ = event.pos
            # Ограничиваем значение от 0 до 1
            new_value = (mouse_x - self.slider_x) / self.slider_width
            self.value = max(0.0, min(1.0, new_value))
    
    def update(self, mouse_x: int, mouse_y: int) -> None:
        """Обновление состояния слайдера (для ховер эффекта)."""
        pass
    
    def draw(self, surface: pygame.Surface) -> None:
        """Отрисовка слайдера."""
        # Рисуем лейбл
        label_surface = self.font.render(self.label, True, Colors.WHITE)
        surface.blit(label_surface, (self.x, self.y - 5))
        
        # Рисуем фон трека
        track_y = self.y + self.height // 2
        track_rect = pygame.Rect(self.slider_x, track_y - 5, self.slider_width, 10)
        pygame.draw.rect(surface, Colors.GRAY, track_rect, border_radius=5)
        
        # Рисуем заполненную часть
        fill_width = int(self.slider_width * self.value)
        fill_rect = pygame.Rect(self.slider_x, track_y - 5, fill_width, 10)
        pygame.draw.rect(surface, self.color, fill_rect, border_radius=5)
        
        # Рисуем ручку
        handle_x = self.slider_x + fill_width
        handle_y = track_y
        pygame.draw.circle(surface, Colors.WHITE, (handle_x, handle_y), self.handle_radius)
        pygame.draw.circle(surface, self.color, (handle_x, handle_y), self.handle_radius - 3)
        
        # Рисуем процентное значение
        percent_text = self.font.render(f"{int(self.value * 100)}%", True, Colors.WHITE)
        surface.blit(percent_text, (self.slider_x + self.slider_width + 10, self.y - 5))
