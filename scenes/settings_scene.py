"""
Сцена настроек игры.

Содержит:
- Переключатель полноэкранного режима
- Выбор разрешения (16:9 варианты)
- Настройка громкости музыки
- Настройка громкости голоса
- Кнопка "Авторы"
- Кнопка "Назад в меню"
- Кнопка "Принять изменения" с подтверждением
"""

import pygame
from typing import List, Dict, Any, Optional
from scenes.base_scene import BaseScene
from ui.button import Button
from config.settings import Colors, MAIN_CENTER, VIRTUAL_WIDTH, VIRTUAL_HEIGHT
from config.storage import SettingsStorage

class SettingsScene(BaseScene):
    """Сцена настроек игры."""
    
    # Доступные разрешения 16:9
    RESOLUTIONS_16_9 = [
        (1280, 720),
        (1920, 1080),
        (2560, 1440),
        (3840, 2160),
    ]

    CONFIRMATION_TIMEOUT: int = 10000  # 10 секунд в миллисекундах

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

        # Хранилище настроек
        self.storage = SettingsStorage()

        # Сохраняем исходные настройки для сравнения
        self.original_settings = self._load_original_settings()
        
        # Получаем текущие настройки из game
        self.current_fullscreen = getattr(game, 'fullscreen_enabled', True)
        self.current_resolution_idx = getattr(game, 'resolution_index', 0)
        self.music_volume = getattr(game, 'music_volume', 0.7)
        self.voice_volume = getattr(game, 'voice_volume', 0.7)

        # Флаг наличия изменений
        self.has_changes = False

        # Состояние подтверждения
        self.show_confirmation = False
        self.confirmation_start_time = 0
        self.pending_settings = {}

        # Кнопки подтверждения (создаются динамически)
        self.btn_confirm_yes = None
        self.btn_confirm_no = None
        
        # Создаем кнопки и элементы UI
        self._create_ui_elements()

    def _load_original_settings(self) -> Dict[str, Any]:
        """Загрузка оригинальных настроек из хранилища."""
        return self.storage.load()
    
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
        self.slider_music.set_game(self.game)
        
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
        self.slider_voice.set_game(self.game)
        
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

        # Кнопка принять изменения (изначально неактивная)
        self.btn_apply = Button(
            x=MAIN_CENTER[0] - 300,
            y=MAIN_CENTER[1] + 250,
            width=600,
            height=80,
            text="Принять изменения",
            color=Colors.GRAY,  # Серый пока не активна
            hover_color=Colors.GRAY,  # Не реагирует на ховер когда неактивна
            font_size=50
        )
        self.btn_apply.enabled = False  # Флаг активности кнопки
        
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
        self.btn_apply.set_game(self.game)
    
    def _get_fullscreen_text(self) -> str:
        """Получить текст кнопки полноэкранного режима."""
        status = "ВКЛ" if self.current_fullscreen else "ВЫКЛ"
        return f"Полноэкранный режим: {status}"
    
    def _get_resolution_text(self) -> str:
        """Получить текст кнопки разрешения."""
        if self.current_fullscreen:
            # В полноэкранном режиме показываем нативное разрешение монитора
            info = pygame.display.Info()
            native_res = f"{info.current_w}x{info.current_h}"
            return f"Разрешение: {native_res} (полный экран)"
        res = self.RESOLUTIONS_16_9[self.current_resolution_idx]
        return f"Разрешение: {res[0]}x{res[1]}"

    def _check_changes(self) -> None:
        """Проверка наличия изменений в настройках."""
        # Сравниваем текущие настройки с оригинальными
        changes = {
            "fullscreen_enabled": self.current_fullscreen != self.original_settings.get("fullscreen_enabled", True),
            "resolution_index": self.current_resolution_idx != self.original_settings.get("resolution_index", 0),
            "music_volume": self.music_volume != self.original_settings.get("music_volume", 0.5),
            "voice_volume": self.voice_volume != self.original_settings.get("voice_volume", 0.5),
        }

        self.has_changes = any(changes.values())

        # Обновляем состояние кнопки "Принять изменения"
        if self.has_changes:
            self.btn_apply.enabled = True
            self.btn_apply.color = Colors.GREEN
            self.btn_apply.hover_color = Colors.GREEN
        else:
            self.btn_apply.enabled = False
            self.btn_apply.color = Colors.GRAY
            self.btn_apply.hover_color = Colors.GRAY
    
    def on_enter(self) -> None:
        """Обновление настроек при входе в сцену."""

        # Перезагружаем оригинальные настройки
        self.original_settings = self._load_original_settings()

        self.current_fullscreen = getattr(self.game, 'fullscreen_enabled', True)
        self.current_resolution_idx = getattr(self.game, 'resolution_index', 0)
        self.music_volume = getattr(self.game, 'music_volume', 0.7)
        self.voice_volume = getattr(self.game, 'voice_volume', 0.7)
        self.slider_music.value = self.music_volume
        self.slider_voice.value = self.voice_volume
        # Сбрасываем состояния
        self.show_confirmation = False
        self.has_changes = False
        self.pending_settings = {}

        self._recreate_ui()
        self._check_changes()
    
    def _recreate_ui(self) -> None:
        """Пересоздание UI с актуальными значениями."""
        self._create_ui_elements()

    def _show_confirmation_dialog(self) -> None:
        """Показать диалог подтверждения настроек."""
        self.show_confirmation = True
        self.confirmation_start_time = pygame.time.get_ticks()

        # Сохраняем pending настройки
        self.pending_settings = {
            "fullscreen_enabled": self.current_fullscreen,
            "resolution_index": self.current_resolution_idx,
            "music_volume": self.music_volume,
            "voice_volume": self.voice_volume,
        }

        # Применяем настройки в игре только после подтверждения пользователя
        self.game.fullscreen_enabled = self.pending_settings["fullscreen_enabled"]
        self.game.resolution_index = self.pending_settings["resolution_index"]
        self.game.music_volume = self.pending_settings["music_volume"]
        self.game.voice_volume = self.pending_settings["voice_volume"]

        # Применяем настройки громкости музыки
        self.game.music_manager.set_volume(self.pending_settings["music_volume"])

        # Применяем настройки дисплея (fullscreen/resolution)
        self.game._apply_display_settings_only()

        # Создаем кнопки подтверждения с правильными координатами для текущего разрешения
        self._create_confirmation_buttons()



    def _confirm_settings(self) -> None:
        """Подтверждение настроек пользователем (окончательное сохранение)."""
        # Сохраняем настройки в файл только после подтверждения пользователя
        self.storage.save(self.pending_settings)

        # Обновляем оригинальные настройки
        self.original_settings = self.pending_settings.copy()

        # Сбрасываем флаг изменений
        self.has_changes = False
        self.btn_apply.enabled = False
        self.btn_apply.color = Colors.GRAY
        self.btn_apply.hover_color = Colors.GRAY

        # Скрываем диалог
        self.show_confirmation = False
        self.pending_settings = {}
        self.btn_confirm_yes = None
        self.btn_confirm_no = None


    def _cancel_settings(self) -> None:
        """Отмена настроек и возврат к предыдущим."""
        self.show_confirmation = False
        self.pending_settings = {}
        self.btn_confirm_yes = None
        self.btn_confirm_no = None

        # Возвращаем настройки к оригинальным
        self.current_fullscreen = self.original_settings.get("fullscreen_enabled", True)
        self.current_resolution_idx = self.original_settings.get("resolution_index", 0)
        self.music_volume = self.original_settings.get("music_volume", 0.7)
        self.voice_volume = self.original_settings.get("voice_volume", 0.7)

        # Применяем возврат настроек в игре
        self.game.fullscreen_enabled = self.current_fullscreen
        self.game.resolution_index = self.current_resolution_idx
        self.game.music_volume = self.music_volume
        self.game.voice_volume = self.voice_volume

        # Применяем настройки громкости музыки
        self.game.music_manager.set_volume(self.music_volume)

        # Применяем настройки дисплея
        self.game._apply_display_settings_only()

        # Обновляем слайдеры
        self.slider_music.value = self.music_volume
        self.slider_voice.value = self.voice_volume

        # Пересоздаем UI
        self._recreate_ui()
        self._check_changes()

    def _create_confirmation_buttons(self) -> None:
        """Создание кнопок подтверждения с правильными координатами для текущего разрешения."""
        dialog_width = 700
        dialog_height = 300
        dialog_y = MAIN_CENTER[1] - dialog_height // 2

        # Кнопка "Да"
        self.btn_confirm_yes = Button(
            x=MAIN_CENTER[0] - 250,
            y=MAIN_CENTER[1] + 50,
            width=200,
            height=60,
            text="Да",
            color=Colors.GREEN,
            hover_color=(36, 184, 93),  # Чуть темнее GREEN для ховера
            font_size=48
        )

        # Кнопка "Нет"
        self.btn_confirm_no = Button(
            x=MAIN_CENTER[0] + 50,
            y=MAIN_CENTER[1] + 50,
            width=200,
            height=60,
            text="Нет",
            color=Colors.RED,
            hover_color=Colors.RED_HOVER,
            font_size=48
        )

        # Устанавливаем ссылку на игру
        self.btn_confirm_yes.set_game(self.game)
        self.btn_confirm_no.set_game(self.game)
    
    def handle_events(self, events: List[pygame.event]) -> None:
        """Обработка событий сцены настроек."""
        for event in events:
            # Если показан диалог подтверждения, обрабатываем только его
            if self.show_confirmation:
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    # Используем кнопки для проверки кликов - они имеют правильные координаты
                    if self.btn_confirm_yes and self.btn_confirm_yes.is_clicked(event):
                        self._confirm_settings()
                        return

                    if self.btn_confirm_no and self.btn_confirm_no.is_clicked(event):
                        self._cancel_settings()
                        return

                # Проверяем истечение времени ожидания
                current_time = pygame.time.get_ticks()
                if current_time - self.confirmation_start_time > self.CONFIRMATION_TIMEOUT:
                    self._cancel_settings()

                continue

            # Обработка кликов по кнопкам
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if self.btn_fullscreen.is_clicked(event):
                    self.current_fullscreen = not self.current_fullscreen
                    # НЕ применяем настройки сразу - только меняем локальное значение
                    # Настройки применятся после нажатия "Принять"
                    self._check_changes()
                    self._recreate_ui()
                    return

                if self.btn_resolution.is_clicked(event):
                    if not self.current_fullscreen:
                        self.current_resolution_idx = (self.current_resolution_idx + 1) % len(self.RESOLUTIONS_16_9)
                        # НЕ применяем настройки сразу - только меняем локальное значение
                        # Настройки применятся после нажатия "Принять"
                        self._check_changes()
                        self._recreate_ui()
                    return

                if self.btn_authors.is_clicked(event):
                    self.game.switch_scene("authors")
                    return

                if self.btn_apply.is_clicked(event) and self.btn_apply.enabled:
                    self._show_confirmation_dialog()
                    return

                if self.btn_back.is_clicked(event):
                    self.game.switch_scene("menu")
                    return

            # Обработка слайдеров
            self.slider_music.handle_event(event)
            self.slider_voice.handle_event(event)

        # Обновляем значения из слайдеров и проверяем изменения
        old_music = self.music_volume
        old_voice = self.voice_volume
        self.music_volume = self.slider_music.value
        self.voice_volume = self.slider_voice.value

        # Проверяем изменения громкости (любое изменение, даже минимальное)
        if old_music != self.music_volume or old_voice != self.voice_volume:
            # НЕ применяем настройки сразу - только меняем локальное значение
            # Настройки применятся после нажатия "Принять"
            self._check_changes()
    
    def update(self, dt: float) -> None:
        """Обновление параллакса фона и проверка таймера подтверждения."""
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

        # Обновляем кнопки в фоне для ховер эффекта (если диалог не показан)
        if not self.show_confirmation:
            self.btn_fullscreen.update(mouse_x, mouse_y)
            self.btn_resolution.update(mouse_x, mouse_y)
            self.btn_authors.update(mouse_x, mouse_y)
            self.btn_apply.update(mouse_x, mouse_y)
            self.btn_back.update(mouse_x, mouse_y)

        # Обновляем кнопки подтверждения для ховер эффекта
        if self.show_confirmation:
            if self.btn_confirm_yes:
                self.btn_confirm_yes.update(mouse_x, mouse_y)
            if self.btn_confirm_no:
                self.btn_confirm_no.update(mouse_x, mouse_y)

        # Проверяем истечение времени ожидания подтверждения
        if self.show_confirmation:
            current_time = pygame.time.get_ticks()
            if current_time - self.confirmation_start_time > self.CONFIRMATION_TIMEOUT:
                self._cancel_settings()

        # Постоянно проверяем изменения в update (для слайдеров и кнопок)
        # Это нужно для корректной работы кнопки "Принять" при медленном движении
        if not self.show_confirmation:
            self._check_changes()
    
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
        self.btn_apply.draw(self.screen)
        self.btn_back.draw(self.screen)

        # Отрисовка диалога подтверждения если активен
        if self.show_confirmation:
            self._draw_confirmation_dialog()

    def _draw_confirmation_dialog(self) -> None:
        """Отрисовка диалога подтверждения настроек."""
        # Полупрозрачный фон
        overlay = pygame.Surface((VIRTUAL_WIDTH, VIRTUAL_HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        self.screen.blit(overlay, (0, 0))

        # Окно диалога
        dialog_width = 700
        dialog_height = 300
        dialog_x = MAIN_CENTER[0] - dialog_width // 2
        dialog_y = MAIN_CENTER[1] - dialog_height // 2

        # Рисуем фон окна
        pygame.draw.rect(self.screen, Colors.DARK_BLUE,
                        (dialog_x, dialog_y, dialog_width, dialog_height), border_radius=10)
        pygame.draw.rect(self.screen, Colors.WHITE,
                        (dialog_x, dialog_y, dialog_width, dialog_height), width=3, border_radius=10)

        # Текст вопроса
        question_text = self.text_font.render("Применить изменения?", True, Colors.WHITE)
        question_rect = question_text.get_rect(center=(MAIN_CENTER[0], dialog_y + 60))
        self.screen.blit(question_text, question_rect)

        # Таймер обратного отсчета
        current_time = pygame.time.get_ticks()
        elapsed = current_time - self.confirmation_start_time
        remaining = max(0, (self.CONFIRMATION_TIMEOUT - elapsed) / 1000)

        timer_text = self.small_font.render(f"Осталось секунд: {remaining:.1f}", True, Colors.ORANGE)
        timer_rect = timer_text.get_rect(center=(MAIN_CENTER[0], dialog_y + 120))
        self.screen.blit(timer_text, timer_rect)

        # Отрисовываем кнопки подтверждения через Button класс для корректной подсветки
        # Кнопки уже созданы в _show_confirmation_dialog() с правильными координатами
        if self.btn_confirm_yes:
            self.btn_confirm_yes.draw(self.screen)

        if self.btn_confirm_no:
            self.btn_confirm_no.draw(self.screen)


class VolumeSlider:
    """Слайдер громкости."""
    # Минимальное расстояние для регистрации изменения (в пикселях)
    # Уменьшено до 5 пикселей для более точной регистрации медленных движений
    MIN_CHANGE_PIXELS = 1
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

        self.game = None
        
        # Зона слайдера (без лейбла)
        self.slider_x = x + 200  # место для текста лейбла
        self.slider_width = width - 200
        self.handle_radius = 15
        # Для отслеживания последнего значения в пикселях
        self._last_pixel_value = self._value_to_pixels(value)
        # Сохраняем предыдущее значение для сравнения
        self._prev_value = value

    def _value_to_pixels(self, value: float) -> int:
        """Преобразование значения в пиксели."""
        return int(value * self.slider_width)

    def _pixels_to_value(self, pixels: int) -> float:
        """Преобразование пикселей в значение."""
        return max(0.0, min(1.0, pixels / self.slider_width))
    
    def handle_event(self, event: pygame.event) -> None:
        """Обработка событий для слайдера."""
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            # Используем виртуальные координаты мыши если есть game
            if hasattr(self, 'game') and self.game:
                mouse_x, mouse_y = self.game.get_virtual_mouse_pos()
            else:
                mouse_x, mouse_y = event.pos
            # Проверяем клик по ручке слайдера
            handle_x = self.slider_x + self._last_pixel_value
            handle_y = self.y + self.height // 2
            
            dist = ((mouse_x - handle_x) ** 2 + (mouse_y - handle_y) ** 2) ** 0.5
            if dist <= self.handle_radius * 1.5:
                self.dragging = True
        
        elif event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            self.dragging = False
        
        elif event.type == pygame.MOUSEMOTION and self.dragging:
            # Используем виртуальные координаты мыши если есть game
            if hasattr(self, 'game') and self.game:
                mouse_x, mouse_y = self.game.get_virtual_mouse_pos()
            else:
                mouse_x, _ = event.pos
            # Вычисляем новую позицию в пикселях
            new_pixel_value = mouse_x - self.slider_x
            new_pixel_value = max(0, min(self.slider_width, new_pixel_value))

            # Обновляем value каждый кадр при перетаскивании для мгновенной реакции
            # Это обеспечивает регистрацию даже медленных движений
            self.value = self._pixels_to_value(new_pixel_value)
            # Сохраняем pixel value для отрисовки
            self._last_pixel_value = new_pixel_value
            # Сбрасываем prev_value чтобы изменение было видно при следующей проверке
            self._prev_value = self.value

    def set_game(self, game) -> None:
        """Установить ссылку на игру для корректной работы мыши."""
        self.game = game
    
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

        # Рисуем заполненную часть на основе _last_pixel_value для консистентности
        fill_width = self._last_pixel_value
        fill_rect = pygame.Rect(self.slider_x, track_y - 5, fill_width, 10)
        pygame.draw.rect(surface, self.color, fill_rect, border_radius=5)
        
        # Рисуем ручку на основе _last_pixel_value
        handle_x = self.slider_x + fill_width
        handle_y = track_y
        pygame.draw.circle(surface, Colors.WHITE, (handle_x, handle_y), self.handle_radius)
        pygame.draw.circle(surface, self.color, (handle_x, handle_y), self.handle_radius - 3)
        
        # Рисуем процентное значение
        percent_text = self.font.render(f"{int(self.value * 100)}%", True, Colors.WHITE)
        surface.blit(percent_text, (self.slider_x + self.slider_width + 10, self.y - 5))
