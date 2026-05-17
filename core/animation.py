import pygame
from pathlib import Path
from typing import List, Optional, Dict, Tuple
from dataclasses import dataclass


@dataclass
class AnimationFrame:
    """Кадр анимации с длительностью."""
    surface: pygame.Surface
    duration: int  # Длительность в миллисекундах


@dataclass
class AnimationConfig:
    """Конфигурация анимации для извлечения кадров из GIF."""
    
    # Диапазон кадров для использования (start, end)
    # Если None, используются все кадры
    frame_range: Optional[Tuple[int, int]] = None
    
    # Длительность каждого кадра в мс (переопределяет длительность из GIF)
    # Если None, используется длительность из GIF
    frame_duration: Optional[int] = None
    
    # Масштабирование кадров (width, height) или None для оригинального размера
    size: Optional[Tuple[int, int]] = None
    
    # Пропускать кадры (каждый N-ный кадр)
    skip_frames: int = 1
    
    # Зацикливать анимацию
    loop: bool = True


class Animation:
    """Класс для управления анимацией персонажа."""
    
    def __init__(self, name: str):
        self.name = name
        self.frames: List[AnimationFrame] = []
        self.current_frame: int = 0
        self.frame_timer: int = 0
        self.is_playing: bool = False
        self.loop: bool = True
        self.on_finish_callback = None
        
    def add_frame(self, surface: pygame.Surface, duration: int = 100) -> None:
        """Добавить кадр в анимацию."""
        self.frames.append(AnimationFrame(surface, duration))
        
    def clear_frames(self) -> None:
        """Очистить все кадры."""
        self.frames.clear()
        self.current_frame = 0
        self.frame_timer = 0
        
    def play(self, reset: bool = True) -> None:
        """Запустить анимацию."""
        if reset:
            self.current_frame = 0
            self.frame_timer = 0
        self.is_playing = True
        
    def stop(self) -> None:
        """Остановить анимацию на текущем кадре."""
        self.is_playing = False
        
    def pause(self) -> None:
        """Поставить на паузу."""
        self.is_playing = False
        
    def resume(self) -> None:
        """Продолжить воспроизведение."""
        self.is_playing = True
        
    def update(self, dt: int) -> bool:
        """
        Обновить анимацию.
        
        Args:
            dt: Время в миллисекундах с последнего обновления
            
        Returns:
            True если анимация завершилась (для не зацикленных)
        """
        if not self.is_playing or not self.frames:
            return False
            
        self.frame_timer += dt
        
        while self.frame_timer >= self.frames[self.current_frame].duration:
            self.frame_timer -= self.frames[self.current_frame].duration
            self.current_frame += 1
            
            if self.current_frame >= len(self.frames):
                if self.loop:
                    self.current_frame = 0
                else:
                    self.current_frame = len(self.frames) - 1
                    self.is_playing = False
                    if self.on_finish_callback:
                        self.on_finish_callback()
                    return True
                    
        return False
        
    def get_current_frame(self) -> Optional[pygame.Surface]:
        """Получить текущий кадр."""
        if not self.frames:
            return None
        return self.frames[self.current_frame].surface
        
    def set_frame(self, index: int) -> None:
        """Установить конкретный кадр."""
        if 0 <= index < len(self.frames):
            self.current_frame = index
            self.frame_timer = 0
            
    def set_loop(self, loop: bool) -> None:
        """Установить режим зацикливания."""
        self.loop = loop
        
    def set_on_finish(self, callback) -> None:
        """Установить callback по завершении анимации."""
        self.on_finish_callback = callback
        
    @property
    def frame_count(self) -> int:
        """Количество кадров в анимации."""
        return len(self.frames)
        
    @property
    def is_finished(self) -> bool:
        """Завершена ли анимация (для не зацикленных)."""
        return not self.is_playing and not self.loop


class TextureManager:
    """Менеджер текстур и анимаций из GIF файлов."""
    
    _animations: Dict[str, Dict[str, Animation]] = {}
    _textures: Dict[str, pygame.Surface] = {}
    
    @classmethod
    def load_gif_animation(cls, gif_path: str, animation_name: str,
                           config: Optional[AnimationConfig] = None) -> Animation:
        """
        Загрузить анимацию из GIF файла.
        
        Args:
            gif_path: Путь к GIF файлу
            animation_name: Имя анимации для хранения
            config: Конфигурация извлечения кадров
            
        Returns:
            Объект Animation
        """
        path = Path(gif_path)
        if not path.exists():
            raise FileNotFoundError(f"GIF файл не найден: {gif_path}")
            
        if config is None:
            config = AnimationConfig()
            
        # Создаём анимацию
        animation = Animation(animation_name)
        animation.set_loop(config.loop)
        
        # Загружаем GIF с помощью PIL для получения всех кадров
        try:
            from PIL import Image
        except ImportError:
            raise ImportError("Требуется библиотека Pillow. Установите: pip install Pillow")
            
        with Image.open(path) as img:
            frames_data = []
            
            # Получаем все кадры
            frame_index = 0
            while True:
                frames_data.append({
                    'image': img.copy(),
                    'duration': img.info.get('duration', 100)
                })
                
                try:
                    img.seek(img.tell() + 1)
                except EOFError:
                    break
                    
                frame_index += 1
                
            # Применяем конфигурацию
            start, end = 0, len(frames_data)
            if config.frame_range:
                start = max(0, config.frame_range[0])
                end = min(len(frames_data), config.frame_range[1])
                
            for i in range(start, end, max(1, config.skip_frames)):
                frame_data = frames_data[i]
                
                # Конвертируем в pygame Surface
                frame_img = frame_data['image'].convert('RGBA')
                surface = pygame.image.fromstring(frame_img.tobytes(), frame_img.size, 'RGBA')
                
                # Масштабируем если нужно
                if config.size:
                    surface = pygame.transform.scale(surface, config.size)
                    
                # Длительность кадра
                duration = config.frame_duration if config.frame_duration else frame_data['duration']
                
                animation.add_frame(surface, duration)
                
        # Сохраняем в кэш
        if gif_path not in cls._animations:
            cls._animations[gif_path] = {}
        cls._animations[gif_path][animation_name] = animation
        
        return animation
    
    @classmethod
    def get_animation(cls, gif_path: str, animation_name: str) -> Optional[Animation]:
        """Получить анимацию из кэша."""
        if gif_path in cls._animations:
            return cls._animations[gif_path].get(animation_name)
        return None
    
    @classmethod
    def load_texture(cls, texture_path: str, name: Optional[str] = None,
                     size: Optional[Tuple[int, int]] = None) -> pygame.Surface:
        """
        Загрузить текстуру (статичное изображение).
        
        Args:
            texture_path: Путь к файлу изображения
            name: Имя для кэширования (если None, используется путь)
            size: Размер для масштабирования
            
        Returns:
            pygame.Surface с текстурой
        """
        cache_name = name if name else texture_path
        
        if cache_name in cls._textures:
            texture = cls._textures[cache_name]
            if size:
                return pygame.transform.scale(texture, size)
            return texture
            
        path = Path(texture_path)
        if not path.exists():
            raise FileNotFoundError(f"Текстура не найдена: {texture_path}")
            
        texture = pygame.image.load(str(path)).convert_alpha()
        
        if size:
            texture = pygame.transform.scale(texture, size)
            
        cls._textures[cache_name] = texture
        return texture
    
    @classmethod
    def get_texture(cls, name: str) -> Optional[pygame.Surface]:
        """Получить текстуру из кэша."""
        return cls._textures.get(name)
    
    @classmethod
    def clear_cache(cls) -> None:
        """Очистить весь кэш текстур и анимаций."""
        cls._animations.clear()
        cls._textures.clear()
        
    @classmethod
    def create_single_frame_animation(cls, texture_path: str, name: str,
                                      duration: int = 100,
                                      size: Optional[Tuple[int, int]] = None) -> Animation:
        """
        Создать анимацию из одного кадра (статичная текстура).
        
        Args:
            texture_path: Путь к изображению
            name: Имя анимации
            duration: Длительность кадра
            size: Размер для масштабирования
            
        Returns:
            Объект Animation
        """
        texture = cls.load_texture(texture_path, size=size)
        animation = Animation(name)
        animation.add_frame(texture, duration)
        animation.set_loop(True)
        return animation
