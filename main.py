#!/usr/bin/env python3
"""
Точка входа в игру "Стоматологические отложения".

Образовательная 2D-игра о зубных отложениях, разработанная на Python + Pygame.
Архитектура: ООП, модульная структура, типизация, сцены.

Пример запуска:
    $ python main.py

Автор: Команда разработчиков
Версия: 1.0.0
"""

import sys
from pathlib import Path

# Добавляем корень проекта в PATH для импортов
sys.path.insert(0, str(Path(__file__).parent))

from core.game import Game


def main() -> None:
    """Запуск игры."""
    try:
        game = Game()
        game.run()
    except KeyboardInterrupt:
        print("\nИгра завершена пользователем.")
    except Exception as e:
        print(f"Критическая ошибка: {e}")
        raise
    finally:
        print("Спасибо за игру!")


if __name__ == "__main__":
    main()