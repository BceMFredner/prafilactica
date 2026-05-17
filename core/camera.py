class Camera:
    """Камера с плавным следованием за игроком."""

    def __init__(self, screen_width: int, level_width: int, offset_ratio: float = 1 / 3):
        self.screen_width = screen_width
        self.level_width = level_width
        self.offset_ratio = offset_ratio
        self.x: int = 0

    def update(self, player_x: int) -> None:
        """Обновление позиции камеры."""
        target = player_x - int(self.screen_width * self.offset_ratio)
        max_cam = self.level_width - self.screen_width
        self.x = max(0, min(target, max_cam))