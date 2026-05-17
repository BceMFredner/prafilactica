#!/usr/bin/env python3
"""Точка входа в игру "Стоматологические отложения"."""

import sys
from pathlib import Path

# Добавляем корень проекта в PATH для импортов
sys.path.insert(0, str(Path(__file__).parent))

from core.game import Game


def main():
    """Запуск игры."""
    game = Game()
    game.run()


if __name__ == "__main__":
    main()