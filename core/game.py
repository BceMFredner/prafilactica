import pygame
from config.settings import FPS
from scenes import MenuScene, LevelScene, AuthorsScene


class Game:
    """Основной класс игры, управляющий циклом и сценами."""

    def __init__(self):
        pygame.init()
        self.screen = pygame.display.set_mode((1920, 1080))
        pygame.display.set_caption("Стоматологические отложения")
        self.clock = pygame.time.Clock()
        self.running = True

        self.scenes = {}
        self.current_scene = None

        self._setup_scenes()

    def _setup_scenes(self) -> None:
        """Регистрация сцен."""
        self.scenes["menu"] = MenuScene(self)
        self.scenes["level"] = LevelScene(self)
        self.scenes["authors"] = AuthorsScene(self)
        self.switch_scene("menu")

    def switch_scene(self, scene_name: str, **kwargs) -> None:
        """Переключение сцены с передачей параметров."""
        if self.current_scene:
            self.current_scene.on_exit()

        self.current_scene = self.scenes[scene_name]

        if hasattr(self.current_scene, 'on_enter'):
            self.current_scene.on_enter(**kwargs)

    def run(self) -> None:
        """Главный игровой цикл."""
        while self.running:
            dt = self.clock.tick(FPS) / 1000
            events = pygame.event.get()

            for event in events:
                if event.type == pygame.QUIT:
                    self.running = False

            self.current_scene.handle_events(events)
            self.current_scene.update(dt)
            self.current_scene.draw()

            pygame.display.flip()

        pygame.quit()