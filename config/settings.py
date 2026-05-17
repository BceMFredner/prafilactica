from pathlib import Path
from dataclasses import dataclass
from typing import Tuple

BASE_DIR = Path(__file__).parent.parent
ASSETS_DIR = BASE_DIR / "assets"
IMAGES_DIR = ASSETS_DIR / "images"

# Экран
SCREEN_WIDTH: int = 1920
SCREEN_HEIGHT: int = 1080
FPS: int = 60

#Относительные размеры
MAIN_CENTRE: Tuple[int,int] = (SCREEN_WIDTH//2, SCREEN_HEIGHT//2)
BUTTON_WIDTH: int=600
BUTTON_HEIGHT: int=100

BUTTON_CENTRE_COORD: Tuple[int,int]=(MAIN_CENTRE[0]-(BUTTON_WIDTH//2),MAIN_CENTRE[1]-(BUTTON_HEIGHT//2))

PLAYER_SIZE: Tuple[int,int] = (512, 512)
HITBOX_SIZE: Tuple[int,int] = (170, 400)

#смещение анимации персонажа по вертикали
ANIM_OFFSET: int = -58

# Настройки тени персонажа
SHADOW_BASE_WIDTH: int = 100          # Базовая ширина тени
SHADOW_MIN_WIDTH: int = 20           # Минимальная ширина тени
SHADOW_HEIGHT: int = 17             # Высота тени
SHADOW_SCALE_FACTOR: float = 3     # Коэффициент уменьшения от скорости прыжка
SHADOW_Y_OFFSET: int = -11

# Физика
GRAVITY: float = 0.6
JUMP_FORCE: float = -16
GROUND_Y: int = SCREEN_HEIGHT-200


# Камера
CAMERA_OFFSET_RATIO: float = 1/3
PARALLAX_SPEED: float = 1

# InfoPoint
INFOPOINT_TRIGGER_RADIUS: int = 30
INFOPOINT_SCREEN_Y: int = 120


@dataclass(frozen=True)
class Colors:
    """Цветовая палитра игры."""
    WHITE: Tuple[int, int, int] = (255, 255, 255)
    BLACK: Tuple[int, int, int] = (0, 0, 0)
    GRAY: Tuple[int, int, int] = (128, 128, 128)
    DARK_BLUE: Tuple[int, int, int] = (44, 62, 80)
    BLUE: Tuple[int, int, int] = (52, 152, 219)
    BLUE_HOVER: Tuple[int, int, int] = (52, 152, 219)
    GREEN: Tuple[int, int, int] = (46, 204, 113)
    ORANGE: Tuple[int, int, int] = (230, 126, 34)
    ORANGE_HOVER: Tuple[int, int, int] = (230, 126, 34)
    PURPLE: Tuple[int, int, int] = (155, 89, 182)
    PURPLE_HOVER: Tuple[int, int, int] = (142, 68, 173)
    RED: Tuple[int, int, int] = (231, 76, 60)
    RED_HOVER: Tuple[int, int, int] = (192, 57, 43)
    BEIGE: Tuple[int, int, int] = (245, 245, 220)
    SKY_BLUE: Tuple[int, int, int] = (135, 206, 235)
    TRANSPARENT_OVERLAY: Tuple[int, int, int, int] = (0, 0, 0, 180)
    SHADOW: Tuple[int, int, int, int] = (0, 0, 0, 50)
    SKIN: Tuple[int, int, int] = (255, 220, 180)
    GOLD: Tuple[int, int, int] = (255, 215, 0)


@dataclass(frozen=True)
class QuizConfig:
    """Настройки викторины."""
    BUTTON_WIDTH: int = 400
    BUTTON_HEIGHT: int = 60
    BUTTON_SPACING: int = 20
    START_Y: int = 450
    NEXT_BTN_WIDTH: int = 200
    NEXT_BTN_HEIGHT: int = 50
    IMAGE_WIDTH: int = 200
    IMAGE_HEIGHT: int = 150


# Вопросы викторины
QUIZ_QUESTIONS = [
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

# Конфигурация уровней
LEVEL_CONFIGS = {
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