"""
Конфигурация игры и настройки.

Этот модуль содержит все константы, настройки и конфигурационные данные игры:
- Настройки экрана и FPS
- Параметры физики персонажа
- Цветовая палитра
- Конфигурация уровней и викторины
"""

from pathlib import Path
from dataclasses import dataclass, field
from typing import Tuple, List, Dict, Any, Optional


# =============================================================================
# БАЗОВЫЕ ПУТИ
# =============================================================================

BASE_DIR: Path = Path(__file__).parent.parent
ASSETS_DIR: Path = BASE_DIR / "assets"
IMAGES_DIR: Path = ASSETS_DIR / "images"


# =============================================================================
# НАСТРОЙКИ ЭКРАНА
# =============================================================================

# Виртуальное разрешение для рендеринга (фиксированное)
VIRTUAL_WIDTH: int = 1920
VIRTUAL_HEIGHT: int = 1080

# Разрешение окна (используется только если FULLSCREEN = False)
SCREEN_WIDTH: int = 1280
SCREEN_HEIGHT: int = 720

# Полноэкранный режим (имеет приоритет над SCREEN_WIDTH/SCREEN_HEIGHT)
FULLSCREEN: bool = True
FPS: int = 60

# Вычисляемые значения экрана
MAIN_CENTER: Tuple[int, int] = (VIRTUAL_WIDTH // 2, VIRTUAL_HEIGHT // 2)


# =============================================================================
# НАСТРОЙКИ UI КНОПОК
# =============================================================================

BUTTON_WIDTH: int = 600
BUTTON_HEIGHT: int = 100
BUTTON_CENTER_COORD: Tuple[int, int] = (
    MAIN_CENTER[0] - (BUTTON_WIDTH // 2),
    MAIN_CENTER[1] - (BUTTON_HEIGHT // 2)
)


# =============================================================================
# ПАРАМЕТРЫ ПЕРСОНАЖА
# =============================================================================

# Размеры
PLAYER_SIZE: Tuple[int, int] = (512, 512)
HITBOX_SIZE: Tuple[int, int] = (170, 400)

# Анимация
ANIM_OFFSET: int = -58  # Смещение анимации по вертикали

# Тень персонажа
SHADOW_BASE_WIDTH: int = 100          # Базовая ширина тени
SHADOW_MIN_WIDTH: int = 20            # Минимальная ширина тени
SHADOW_HEIGHT: int = 17               # Высота тени
SHADOW_SCALE_FACTOR: float = 3.0      # Коэффициент уменьшения от скорости прыжка
SHADOW_Y_OFFSET: int = -11            # Смещение тени по Y

# Физика
GRAVITY: float = 0.6
JUMP_FORCE: float = -16.0
GROUND_Y: int = VIRTUAL_HEIGHT - 200


# =============================================================================
# НАСТРОЙКИ КАМЕРЫ
# =============================================================================

CAMERA_OFFSET_RATIO: float = 1/3
PARALLAX_SPEED: float = 1.0


# =============================================================================
# НАСТРОЙКИ ИНФО-ТОЧЕК
# =============================================================================

INFOPOINT_TRIGGER_RADIUS: int = 30
INFOPOINT_SCREEN_Y: int = 120
LETTER_IN_ROW: int = 30


# =============================================================================
# ЦВЕТОВАЯ ПАЛИТРА
# =============================================================================

@dataclass(frozen=True)
class Colors:
    """Цветовая палитра игры в формате RGB/RGBA."""
    
    # Основные цвета
    WHITE: Tuple[int, int, int] = (255, 255, 255)
    BLACK: Tuple[int, int, int] = (0, 0, 0)
    GRAY: Tuple[int, int, int] = (128, 128, 128)
    
    # Синие оттенки
    DARK_BLUE: Tuple[int, int, int] = (44, 62, 80)
    BLUE: Tuple[int, int, int] = (52, 152, 219)
    BLUE_HOVER: Tuple[int, int, int] = (41, 128, 185)
    SKY_BLUE: Tuple[int, int, int] = (135, 206, 235)
    
    # Зелёные оттенки
    GREEN: Tuple[int, int, int] = (46, 204, 113)
    
    # Оранжевые оттенки
    ORANGE: Tuple[int, int, int] = (230, 126, 34)
    ORANGE_HOVER: Tuple[int, int, int] = (211, 84, 0)
    
    # Фиолетовые оттенки
    PURPLE: Tuple[int, int, int] = (155, 89, 182)
    PURPLE_HOVER: Tuple[int, int, int] = (142, 68, 173)
    
    # Красные оттенки
    RED: Tuple[int, int, int] = (231, 76, 60)
    RED_HOVER: Tuple[int, int, int] = (192, 57, 43)
    
    # Специальные цвета
    BEIGE: Tuple[int, int, int] = (245, 245, 220)
    TRANSPARENT_OVERLAY: Tuple[int, int, int, int] = (0, 0, 0, 180)
    SHADOW: Tuple[int, int, int, int] = (0, 0, 0, 50)
    SKIN: Tuple[int, int, int] = (255, 220, 180)
    GOLD: Tuple[int, int, int] = (255, 215, 0)


# =============================================================================
# КОНФИГУРАЦИЯ ВИКТОРИНЫ
# =============================================================================

@dataclass(frozen=True)
class QuizConfig:
    """Настройки UI викторины."""
    
    BUTTON_WIDTH: int = 400
    BUTTON_HEIGHT: int = 60
    BUTTON_SPACING: int = 20
    START_Y: int = 450
    NEXT_BTN_WIDTH: int = 200
    NEXT_BTN_HEIGHT: int = 50
    IMAGE_WIDTH: int = 200
    IMAGE_HEIGHT: int = 150


# Вопросы викторины
QUIZ_QUESTIONS: List[Dict[str, Any]] = [
    {
        "q": "Что образует основу пелликулы?",
        "img": "assets/images/pellicle1.jpg",
        "opts": ["Кальций", "Гликопротеины слюны", "Бактерии", "Пищевые остатки"],
        "ans": 1
    },
    {
        "q": "Какой цвет у наддесневого камня?",
        "img": "assets/images/supra1.jpg",
        "opts": ["Черный", "Белый", "Желтый/коричневый", "Зеленый"],
        "ans": 2
    },
    {
        "q": "Что является основной причиной кариеса?",
        "img": "assets/images/biofilm1.jpg",
        "opts": ["Пелликула", "Биопленка (бляшка)", "Вода", "Воздух"],
        "ans": 1
    }
]


# =============================================================================
# КОНФИГУРАЦИЯ УРОВНЕЙ
# =============================================================================

@dataclass
class InfoPointData:
    """Структура данных информационной точки."""
    x: int
    text: str
    img: Optional[str] = None


@dataclass
class LevelConfig:
    """Конфигурация уровня."""
    title: str
    width: int
    info_points: List[Dict[str, Any]] = field(default_factory=list)
    quiz_triggers: List[int] = field(default_factory=list)


LEVEL_CONFIGS: Dict[str, Dict[str, Any]] = {
    "pellicle": {
        "title": "Пелликула",
        "width": 4000,
        "info_points": [
            {"x": 300, "text": "Пелликула — тонкая органическая пленка.", "img": "assets/images/pellicle1.jpg"},
            {"x": 850, "text": "Состоит из гликопротеинов слюны.\nТолщина: 1-10 мкм.", "img": "assets/images/pellicle2.jpg"},
            {"x": 1400, "text": "Образуется сразу после чистки зубов.", "img": None},
            {"x": 1950, "text": "Функции:\n• Защита эмали\n• Смазка\n• Барьер", "img": None},
            {"x": 2500, "text": "Пропускает ионы кальция.", "img": None},
            {"x": 3100, "text": "КОНЕЦ РАЗДЕЛА!", "img": None},
        ]
    },
    "plaque": {
        "title": "Налет",
        "width": 4000,
        "info_points": [
            {"x": 300, "text": "Зубной налет — мягкое отложение.", "img": "assets/images/plaque1.jpg"},
            {"x": 850, "text": "Цвет: белый или желтоватый.", "img": None},
            {"x": 3100, "text": "КОНЕЦ РАЗДЕЛА!", "img": None},
        ]
    },
    "biofilm": {
        "title": "Бляшка",
        "width": 4000,
        "info_points": [
            {"x": 300, "text": "Биопленка — зрелая форма налета.", "img": "assets/images/biofilm1.jpg"},
            {"x": 3100, "text": "КОНЕЦ РАЗДЕЛА!", "img": None},
        ]
    },
    "supragingival": {
        "title": "Наддесневой камень",
        "width": 4000,
        "info_points": [
            {"x": 300, "text": "Минерализованные отложения выше десны.", "img": "assets/images/supra1.jpg"},
            {"x": 3100, "text": "КОНЕЦ РАЗДЕЛА!", "img": None},
        ]
    },
    "subgingival": {
        "title": "Поддесневой камень",
        "width": 4000,
        "info_points": [
            {"x": 300, "text": "Минерализованные отложения ниже десны.", "img": "assets/images/sub1.jpg"},
            {"x": 3100, "text": "КОНЕЦ РАЗДЕЛА!", "img": None},
        ]
    },
    "quiz": {
        "title": "Забег: Викторина",
        "width": 3500,
        "quiz_triggers": [1000, 2000, 3000],
        "info_points": []
    }
}