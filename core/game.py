"""
Модуль управления игровым циклом и сценами.

Этот модуль содержит основной класс Game, который отвечает за:
- Инициализацию Pygame
- Управление игровым циклом
- Переключение между сценами
- Обработку событий уровня приложения
"""

import pygame
from typing import Dict, Optional, Any

from config.settings import FPS, VIRTUAL_WIDTH, VIRTUAL_HEIGHT, SCREEN_WIDTH, SCREEN_HEIGHT, FULLSCREEN
from scenes.base_scene import BaseScene
from scenes.menu_scene import MenuScene
from scenes.level_scene import LevelScene
from scenes.authors_scene import AuthorsScene
from scenes.settings_scene import SettingsScene
from core.music_manager import MusicManager


class Game:
    """
    Основной класс игры, управляющий циклом и сценами.

    Attributes:
        screen: Поверхность для отрисовки (фактическое разрешение окна)
        virtual_screen: Виртуальная поверхность для рендеринга (1920x1080)
        clock: Объект для контроля FPS
        running: Флаг активного состояния игры
        scenes: Словарь зарегистрированных сцен
        current_scene: Текущая активная сцена
    """

    def __init__(self) -> None:
        """Инициализация игры."""
        pygame.init()

        # Виртуальное разрешение для рендеринга (фиксированное 1920x1080)
        self.virtual_width: int = VIRTUAL_WIDTH
        self.virtual_height: int = VIRTUAL_HEIGHT

        # Загружаем сохраненные настройки пользователя
        from config.storage import SettingsStorage
        self.storage = SettingsStorage()
        saved_settings = self.storage.load()

        # Настройки (могут быть изменены в сцене настроек)
        self.fullscreen_enabled: bool = saved_settings.get("fullscreen_enabled", FULLSCREEN)
        self.resolution_index: int = saved_settings.get("resolution_index", 0)
        self.music_volume: float = saved_settings.get("music_volume", 0.7)
        self.voice_volume: float = saved_settings.get("voice_volume", 0.7)

        # Создаем виртуальную поверхность для рендеринга
        self.virtual_screen = pygame.Surface((self.virtual_width, self.virtual_height))

        # Менеджер музыки
        self.music_manager = MusicManager()

        # Определяем фактическое разрешение окна
        self._apply_display_settings()

        pygame.display.set_caption("Стоматологические отложения")

        # Тайминг
        self.clock = pygame.time.Clock()
        self.running: bool = True

        
        # Сцены
        self.scenes: Dict[str, BaseScene] = {}
        self.current_scene: Optional[BaseScene] = None
        
        self._setup_scenes()
    
    def _apply_display_settings(self) -> None:
        """Применение настроек дисплея (разрешение и полноэкранный режим)."""
        from config.settings import RESOLUTIONS_16_9
        
        if self.fullscreen_enabled:
            # Полноэкранный режим - используем нативное разрешение монитора
            info = pygame.display.Info()
            self.screen_width: int = info.current_w
            self.screen_height: int = info.current_h
            self.screen = pygame.display.set_mode((self.screen_width, self.screen_height), pygame.FULLSCREEN)
        else:
            # Оконный режим - используем выбранное разрешение из списка
            resolutions = RESOLUTIONS_16_9
            if self.resolution_index < len(resolutions):
                self.screen_width, self.screen_height = resolutions[self.resolution_index]
            else:
                self.screen_width, self.screen_height = SCREEN_WIDTH, SCREEN_HEIGHT
            self.screen = pygame.display.set_mode((self.screen_width, self.screen_height))
        
        # Применяем громкость музыки после изменения настроек
        self.music_manager.set_volume(self.music_volume)

    def _apply_display_settings_only(self) -> None:
        """Применение только настроек дисплея (без громкости)."""
        from config.settings import RESOLUTIONS_16_9

        if self.fullscreen_enabled:
            # Полноэкранный режим - используем нативное разрешение монитора
            info = pygame.display.Info()
            self.screen_width: int = info.current_w
            self.screen_height: int = info.current_h
            self.screen = pygame.display.set_mode((self.screen_width, self.screen_height), pygame.FULLSCREEN)
        else:
            # Оконный режим - используем выбранное разрешение из списка
            resolutions = RESOLUTIONS_16_9
            if self.resolution_index < len(resolutions):
                self.screen_width, self.screen_height = resolutions[self.resolution_index]
            else:
                self.screen_width, self.screen_height = SCREEN_WIDTH, SCREEN_HEIGHT
            self.screen = pygame.display.set_mode((self.screen_width, self.screen_height))

    def _setup_scenes(self) -> None:
        """Регистрация всех сцен игры."""
        self.scenes = {
            "menu": MenuScene(self),
            "level": LevelScene(self),
            "authors": AuthorsScene(self),
            "settings": SettingsScene(self),
        }
        self.switch_scene("menu")

    def switch_scene(self, scene_name: str, **kwargs: Any) -> None:
        """
        Переключение на указанную сцену.
        
        Args:
            scene_name: Имя сцены для переключения
            **kwargs: Параметры для передачи в on_enter() сцены
            
        Raises:
            KeyError: Если сцена с указанным именем не найдена
        """
        if scene_name not in self.scenes:
            raise KeyError(f"Сцена '{scene_name}' не найдена. Доступные: {list(self.scenes.keys())}")
        
        # Уведомляем текущую сцену о выходе
        if self.current_scene:
            self.current_scene.on_exit()
        
        # Переключаемся на новую сцену
        self.current_scene = self.scenes[scene_name]
        
        # Воспроизводим музыку для новой сцены
        self.music_manager.play(scene_name)
        
        # Уведомляем новую сцену о входе
        if hasattr(self.current_scene, 'on_enter') and callable(self.current_scene.on_enter):
            self.current_scene.on_enter(**kwargs)

    def run(self) -> None:
        """
        Главный игровой цикл.
        
        Обрабатывает события, обновляет логику и отрисовывает кадры
        до тех пор, пока флаг running не станет False.
        """
        # Загружаем фоновое изображение для заполнения черных полос
        try:
            self.bg_fill_image = pygame.image.load("./assets/images/backgroundmenu.png").convert()
            self.bg_fill_image = pygame.transform.scale(self.bg_fill_image, (VIRTUAL_WIDTH, VIRTUAL_HEIGHT))
        except:
            self.bg_fill_image = None
        
        while self.running:
            # Контроль FPS и расчёт delta time
            dt = self.clock.tick(FPS) / 1000.0
            
            # Получение всех событий
            events = pygame.event.get()

            # Добавляем событие MOUSEMOTION для обработки движения мыши в реальном времени
            # Это нужно для корректной работы ховер эффектов и слайдеров
            mouse_pos = pygame.mouse.get_pos()
            events.append(pygame.event.Event(pygame.MOUSEMOTION, {'pos': mouse_pos, 'rel': (0, 0)}))
            
            # Обработка системных событий
            for event in events:
                if event.type == pygame.QUIT:
                    self.running = False
                    break
            
            if not self.running:
                break
            
            # Обновление текущей сцены
            if self.current_scene:
                self.current_scene.handle_events(events)
                self.current_scene.update(dt)
                self.current_scene.draw()

            # Масштабирование с сохранением пропорций 16:9
            self._draw_scaled_content()

            # Обновление экрана
            pygame.display.flip()
        
        pygame.quit()
    
    def _draw_scaled_content(self) -> None:
        """
        Отрисовка контента с масштабированием по меньшей стороне.
        Сохраняет пропорции 16:9, заполняя черные полосы фоном.
        """
        # Вычисляем масштаб по меньшей стороне
        screen_ratio = self.screen_width / self.screen_height
        virtual_ratio = self.virtual_width / self.virtual_height
        
        if screen_ratio > virtual_ratio:
            # Экран шире чем 16:9 (например 20:9) - масштабируем по высоте
            scale = self.screen_height / self.virtual_height
            scaled_width = int(self.virtual_width * scale)
            scaled_height = self.screen_height
            offset_x = (self.screen_width - scaled_width) // 2
            offset_y = 0
        else:
            # Экран уже или равен 16:9 (например 4:3 или квадратный) - масштабируем по ширине
            scale = self.screen_width / self.virtual_width
            scaled_width = self.screen_width
            scaled_height = int(self.virtual_height * scale)
            offset_x = 0
            offset_y = (self.screen_height - scaled_height) // 2
        
        # Заполняем экран фоном (для черных полос)
        if self.bg_fill_image:
            bg_scaled = pygame.transform.scale(self.bg_fill_image, (self.screen_width, self.screen_height))
            self.screen.blit(bg_scaled, (0, 0))
        else:
            self.screen.fill((0, 0, 0))
        
        # Масштабируем виртуальный экран
        scaled_surface = pygame.transform.scale(self.virtual_screen, (scaled_width, scaled_height))
        self.screen.blit(scaled_surface, (offset_x, offset_y))

    @property
    def delta_time(self) -> float:
        """Получить время последнего кадра в секундах."""
        return self.clock.get_time() / 1000.0

    def get_virtual_mouse_pos(self) -> tuple[int, int]:
        """
        Получить позицию мыши в виртуальных координатах (1920x1080).

        Returns:
            Кортеж (x, y) координат мыши в виртуальном разрешении
        """
        real_x, real_y = pygame.mouse.get_pos()

        # Масштабируем координаты из реального разрешения в виртуальное
        virtual_x = int(real_x * self.virtual_width / self.screen_width)
        virtual_y = int(real_y * self.virtual_height / self.screen_height)

        return (virtual_x, virtual_y)