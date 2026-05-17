import pygame
import os
import sys

# Инициализация pygame
pygame.init()

# Константы
SCREEN_WIDTH = 1920
SCREEN_HEIGHT = 1080
FPS = 60

# Физика
GRAVITY = 0.6
JUMP_FORCE = -12
GROUND_Y = 530  # Верхний край земли

# Цвета
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
GRAY = (128, 128, 128)
DARK_BLUE = (44, 62, 80)
BLUE = (52, 152, 219)
GREEN = (46, 204, 113)
ORANGE = (230, 126, 34)
PURPLE = (155, 89, 182)
RED = (231, 76, 60)
BEIGE = (245, 245, 220)
TRANSPARENT_OVERLAY = (0, 0, 0, 180)


class Button:
    def __init__(self, x, y, width, height, text, color, hover_color):
        self.rect = pygame.Rect(x, y, width, height)
        self.text = text
        self.color = color
        self.hover_color = hover_color
        self.current_color = color
        self.font = pygame.font.Font(None, 32)

    def draw(self, screen):
        mouse_pos = pygame.mouse.get_pos()
        self.current_color = self.hover_color if self.rect.collidepoint(mouse_pos) else self.color

        pygame.draw.rect(screen, self.current_color, self.rect, border_radius=10)
        pygame.draw.rect(screen, WHITE, self.rect, 2, border_radius=10)

        text_surface = self.font.render(self.text, True, WHITE)
        text_rect = text_surface.get_rect(center=self.rect.center)
        screen.blit(text_surface, text_rect)

    def is_clicked(self, event):
        return event.type == pygame.MOUSEBUTTONDOWN and self.rect.collidepoint(event.pos)


class Character:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = 50
        self.height = 80
        self.speed = 5
        self.vy = 0
        self.on_ground = True
        self.color = BLUE
        self.direction = 1
        self.jump_cooldown = 0

    def draw(self, screen):
        pygame.draw.rect(screen, self.color, (self.x, self.y, self.width, self.height), border_radius=10)
        pygame.draw.circle(screen, (255, 220, 180), (self.x + self.width // 2, self.y - 20), 25)
        eye_offset = 10 if self.direction > 0 else -10
        pygame.draw.circle(screen, BLACK, (self.x + self.width // 2 + eye_offset, self.y - 25), 5)
        leg_offset = 0 if self.on_ground else 5
        if self.on_ground:
            leg_offset = 10 if pygame.time.get_ticks() % 500 < 250 else -10
        pygame.draw.line(screen, self.color, (self.x + 15, self.y + self.height),
                         (self.x + 15, self.y + self.height + 20 + leg_offset), 8)
        pygame.draw.line(screen, self.color, (self.x + 35, self.y + self.height),
                         (self.x + 35, self.y + self.height + 20 - leg_offset), 8)

    def update_physics(self):
        if not self.on_ground:
            self.vy += GRAVITY
        if self.vy > 15:
            self.vy = 15
        self.y += self.vy
        if self.y + self.height >= GROUND_Y:
            self.y = GROUND_Y - self.height
            self.vy = 0
            self.on_ground = True
        if self.jump_cooldown > 0:
            self.jump_cooldown -= 1

    def jump(self):
        if self.on_ground and self.jump_cooldown == 0:
            self.vy = JUMP_FORCE
            self.on_ground = False
            self.jump_cooldown = 10

    def move(self, dx):
        self.x += dx
        self.direction = 1 if dx > 0 else (-1 if dx < 0 else self.direction)

class InfoPoint:
    def __init__(self, x, text, image_path=None):
        self.x = x
        self.text = text
        self.image_path = image_path
        self.image = None
        self.activated = False

        # 1. Создаем шрифт для измерения
        font = pygame.font.Font(None, 26)
        lines = text.split('\n')

        # 2. Ищем самую длинную строку текста в пикселях
        max_text_width = 0
        for line in lines:
            w, h = font.size(line)
            if w > max_text_width:
                max_text_width = w

        # 3. Настройки размера картинки
        img_w, img_h = 250, 200

        # 4. Вычисляем итоговую ширину окна
        # Окно должно быть шире И текста, И картинки
        padding = 40
        self.rect_width = max(max_text_width, img_w) + padding

        # Минимальная ширина, чтобы окно не было слишком узким
        if self.rect_width < 250:
            self.rect_width = 250

        # 5. Вычисляем высоту
        text_height = len(lines) * 30
        self.rect_height = text_height + 60  # 60 - отступы сверху/снизу

        if image_path:
            self.rect_height += img_h + 20  # +20 отступ между текстом и картинкой

        # 6. Загружаем и масштабируем картинку
        if image_path and os.path.exists(image_path):
            try:
                self.image = pygame.image.load(image_path)
                self.image = pygame.transform.scale(self.image, (img_w, img_h))
            except:
                pass

    def draw(self, screen, char_x, offset_x):
        if abs(char_x - self.x) < 150:
            self.activated = True

        if self.activated:
            # Центрируем окно относительно точки X в мире
            screen_x = self.x - (self.rect_width // 2) + offset_x
            screen_y = 150  # 👈 ОКНО ВИСИТ В ВОЗДУХЕ (меняй это число, чтобы поднять/опустить)

            rect = pygame.Rect(screen_x, screen_y, self.rect_width, self.rect_height)

            # Рисуем фон
            pygame.draw.rect(screen, BEIGE, rect, border_radius=15)
            pygame.draw.rect(screen, BLACK, rect, 3, border_radius=15)

            y_offset = 20

            # Рисуем картинку (если есть)
            if self.image:
                # Центрируем картинку внутри окна
                img_x = screen_x + (self.rect_width // 2) - (self.image.get_width() // 2)
                screen.blit(self.image, (img_x, screen_y + y_offset))
                y_offset += 220

                # Рисуем текст
            font = pygame.font.Font(None, 26)
            lines = self.text.split('\n')
            for line in lines:
                text_surface = font.render(line, True, BLACK)
                # Центрируем каждую строку текста
                text_x = screen_x + (self.rect_width // 2) - (text_surface.get_width() // 2)
                screen.blit(text_surface, (text_x, screen_y + y_offset))
                y_offset += 30


class Game:
    def __init__(self):
        self.screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
        pygame.display.set_caption("Стоматологические отложения")
        self.clock = pygame.time.Clock()
        self.running = True
        self.current_scene = "menu"
        self.character = None
        self.info_points = []
        self.camera_x = 0
        self.level_width = 4000
        # Загрузка фона
        try:
            self.bg_image = pygame.image.load("./images/background.png").convert()
            # Подгоняет картинку под нужное разрешение
            self.bg_image = pygame.transform.scale(self.bg_image, (1920, 1080))
            self.bg_width = self.bg_image.get_width()
            self.parallax_speed = 0.3
        except:
            self.bg_image = None

        self.quiz_mode = False
        self.quiz_active = False
        self.current_quiz_idx = 0
        self.quiz_answered = False
        self.quiz_selected_idx = -1
        self.quiz_correct_idx = -1
        self.quiz_buttons = []
        self.next_btn_rect = None

        self.quiz_questions = [
            {"q": "Что образует основу пелликулы?", "img": "images/pellicle1.jpg",
             "opts": ["Кальций", "Гликопротеины слюны", "Бактерии", "Пищевые остатки"], "ans": 1},
            {"q": "Какой цвет у наддесневого камня?", "img": "images/supra1.jpg",
             "opts": ["Черный", "Белый", "Желтый/коричневый", "Зеленый"], "ans": 2},
            {"q": "Что является основной причиной кариеса?", "img": "images/biofilm1.jpg",
             "opts": ["Пелликула", "Биопленка (бляшка)", "Вода", "Воздух"], "ans": 1}
        ]

        self.create_menu_buttons()

    def create_menu_buttons(self):
        self.non_mineralized_title = pygame.font.Font(None, 48).render("Неминерализованные", True, WHITE)
        self.mineralized_title = pygame.font.Font(None, 48).render("Минерализованные", True, WHITE)

        self.btn_pellicle = Button(100, 150, 300, 60, "Пелликула", BLUE, (52, 152, 219))
        self.btn_plaque = Button(100, 230, 300, 60, "Налет", BLUE, (52, 152, 219))
        self.btn_biofilm = Button(100, 310, 300, 60, "Бляшка", BLUE, (52, 152, 219))
        self.btn_supragingival = Button(600, 150, 300, 60, "Наддесневой камень", PURPLE, (142, 68, 173))
        self.btn_subgingival = Button(600, 230, 300, 60, "Поддесневой камень", PURPLE, (142, 68, 173))
        self.btn_quiz = Button(350, 470, 300, 60, "🏃 ЗАБЕГ (Квиз)", ORANGE, (230, 126, 34))
        self.btn_exit = Button(350, 550, 300, 60, "ВЫХОД", RED, (192, 57, 43))

    def start_level(self, level_name):
        self.current_scene = "level"
        self.character = Character(100, GROUND_Y - 80)
        self.camera_x = 0
        self.info_points = []
        self.quiz_mode = (level_name == "quiz")
        self.quiz_active = False
        self.current_quiz_idx = 0

        if self.quiz_mode:
            self.level_width = 3500
            self.quiz_triggers = [1000, 2000, 3000]
            return

        if level_name == "pellicle":
            self.level_title = "Пелликула"
            self.info_points.append(InfoPoint(300, "Пелликула — тонкая органическая пленка.", "images/pellicle1.jpg"))
            self.info_points.append(
                InfoPoint(850, "Состоит из гликопротеинов слюны.\nТолщина: 1-10 мкм.", "images/pellicle2.jpg"))
            self.info_points.append(InfoPoint(1400, "Образуется сразу после чистки зубов.", None))
            self.info_points.append(InfoPoint(1950, "Функции:\n• Защита эмали\n• Смазка\n• Барьер", None))
            self.info_points.append(InfoPoint(2500, "Пропускает ионы кальция.", None))
            self.info_points.append(InfoPoint(3100, "КОНЕЦ РАЗДЕЛА!", None))
        elif level_name == "plaque":
            self.level_title = "Налет"
            self.info_points.append(InfoPoint(300, "Зубной налет — мягкое отложение.", "images/plaque1.jpg"))
            self.info_points.append(InfoPoint(850, "Цвет: белый или желтоватый.", None))
            self.info_points.append(InfoPoint(3100, "КОНЕЦ РАЗДЕЛА!", None))
        elif level_name == "biofilm":
            self.level_title = "Бляшка"
            self.info_points.append(InfoPoint(300, "Биопленка — зрелая форма налета.", "images/biofilm1.jpg"))
            self.info_points.append(InfoPoint(3100, "КОНЕЦ РАЗДЕЛА!", None))
        elif level_name == "supragingival":
            self.level_title = "Наддесневой камень"
            self.info_points.append(InfoPoint(300, "Минерализованные отложения выше десны.", "images/supra1.jpg"))
            self.info_points.append(InfoPoint(3100, "КОНЕЦ РАЗДЕЛА!", None))
        elif level_name == "subgingival":
            self.level_title = "Поддесневой камень"
            self.info_points.append(InfoPoint(300, "Минерализованные отложения ниже десны.", "images/sub1.jpg"))
            self.info_points.append(InfoPoint(3100, "КОНЕЦ РАЗДЕЛА!", None))

    def activate_quiz(self):
        self.quiz_active = True
        self.quiz_answered = False
        self.quiz_selected_idx = -1
        self.quiz_correct_idx = self.quiz_questions[self.current_quiz_idx]["ans"]

        self.quiz_buttons = []
        start_y = 450
        btn_w, btn_h = 400, 60
        start_x = (SCREEN_WIDTH - (btn_w + 20) * 2) // 2

        for i, opt in enumerate(self.quiz_questions[self.current_quiz_idx]["opts"]):
            x = start_x + (i % 2) * (btn_w + 20)
            y = start_y + (i // 2) * (btn_h + 15)
            self.quiz_buttons.append(pygame.Rect(x, y, btn_w, btn_h))

        self.next_btn_rect = pygame.Rect(SCREEN_WIDTH // 2 - 100, 620, 200, 50)

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

            if self.current_scene == "menu":
                if self.btn_pellicle.is_clicked(event):
                    self.start_level("pellicle")
                elif self.btn_plaque.is_clicked(event):
                    self.start_level("plaque")
                elif self.btn_biofilm.is_clicked(event):
                    self.start_level("biofilm")
                elif self.btn_supragingival.is_clicked(event):
                    self.start_level("supragingival")
                elif self.btn_subgingival.is_clicked(event):
                    self.start_level("subgingival")
                elif self.btn_quiz.is_clicked(event):
                    self.start_level("quiz")
                elif self.btn_exit.is_clicked(event):
                    self.running = False

            elif self.current_scene == "level":
                if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                    self.current_scene = "menu"

                if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                    if not self.quiz_active:
                        self.character.jump()

                if self.quiz_active and event.type == pygame.MOUSEBUTTONDOWN:
                    if not self.quiz_answered:
                        for i, rect in enumerate(self.quiz_buttons):
                            if rect.collidepoint(event.pos):
                                self.quiz_selected_idx = i
                                self.quiz_answered = True
                    else:
                        if self.next_btn_rect.collidepoint(event.pos):
                            self.quiz_active = False
                            self.current_quiz_idx += 1
                            if self.current_quiz_idx >= len(self.quiz_questions):
                                self.current_scene = "menu"

    def update(self):
        if self.current_scene == "level" and self.character and not self.quiz_active:
            keys = pygame.key.get_pressed()
            if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
                self.character.move(self.character.speed)
            if keys[pygame.K_LEFT] or keys[pygame.K_a]:
                self.character.move(-self.character.speed)

            self.character.update_physics()

            if self.quiz_mode and self.current_quiz_idx < len(self.quiz_triggers):
                if self.character.x >= self.quiz_triggers[self.current_quiz_idx]:
                    self.character.x = self.quiz_triggers[self.current_quiz_idx]
                    self.activate_quiz()

            self.character.x = max(0, min(self.character.x, self.level_width - self.character.width))

            target_cam = self.character.x - SCREEN_WIDTH // 3
            self.camera_x = max(0, min(target_cam, self.level_width - SCREEN_WIDTH))

    def draw_menu(self):
        self.screen.fill(DARK_BLUE)
        self.screen.blit(self.non_mineralized_title, (80, 80))
        self.screen.blit(self.mineralized_title, (580, 80))
        pygame.draw.line(self.screen, GRAY, (500, 100), (500, 500), 2)

        self.btn_pellicle.draw(self.screen)
        self.btn_plaque.draw(self.screen)
        self.btn_biofilm.draw(self.screen)
        self.btn_supragingival.draw(self.screen)
        self.btn_subgingival.draw(self.screen)
        self.btn_quiz.draw(self.screen)
        self.btn_exit.draw(self.screen)

        font = pygame.font.Font(None, 24)


    def draw_level(self):
        # Рисуем параллакс-фон
        if self.bg_image:
            bg_offset = -(self.camera_x * self.parallax_speed) % self.bg_width
            x = bg_offset
            while x < SCREEN_WIDTH:
                self.screen.blit(self.bg_image, (x, 0))
                x += self.bg_width
        else:
            self.screen.fill((135, 206, 235))
        offset_x = -self.camera_x

        for point in self.info_points:
            pygame.draw.circle(self.screen, (255, 215, 0), (int(point.x + offset_x), GROUND_Y), 8)
            point.draw(self.screen, self.character.x, offset_x)

        if self.character:
            char_screen_x = self.character.x + offset_x
            shadow_width = 40 - abs(self.character.vy) * 2
            if shadow_width < 20: shadow_width = 20
            pygame.draw.ellipse(self.screen, (0, 0, 0, 50),
                                (char_screen_x + 5, GROUND_Y - 5, shadow_width, 10))
            temp_x = self.character.x
            self.character.x = char_screen_x
            self.character.draw(self.screen)
            self.character.x = temp_x

        font = pygame.font.Font(None, 36)
        title = font.render("Забег: Викторина" if self.quiz_mode else self.level_title, True, WHITE)
        pygame.draw.rect(self.screen, DARK_BLUE, (10, 10, 300, 50), border_radius=10)
        self.screen.blit(title, (20, 20))


        progress = self.character.x / self.level_width * 100
        pygame.draw.rect(self.screen, DARK_BLUE, (SCREEN_WIDTH // 2 - 100, 10, 200, 20))
        pygame.draw.rect(self.screen, GREEN, (SCREEN_WIDTH // 2 - 100, 10, 200 * progress / 100, 20))

        if self.quiz_active:
            overlay = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            overlay.fill(TRANSPARENT_OVERLAY)
            self.screen.blit(overlay, (0, 0))

            q = self.quiz_questions[self.current_quiz_idx]
            q_font = pygame.font.Font(None, 40)
            opt_font = pygame.font.Font(None, 30)

            q_text = q_font.render(f"Вопрос {self.current_quiz_idx + 1}: {q['q']}", True, WHITE)
            self.screen.blit(q_text, (SCREEN_WIDTH // 2 - q_text.get_width() // 2, 150))

            if q['img'] and os.path.exists(q['img']):
                try:
                    img = pygame.image.load(q['img'])
                    img = pygame.transform.scale(img, (200, 150))
                    self.screen.blit(img, (SCREEN_WIDTH // 2 - 100, 200))
                except:
                    pass

            for i, rect in enumerate(self.quiz_buttons):
                color = GRAY
                if self.quiz_answered:
                    if i == self.quiz_correct_idx:
                        color = GREEN
                    elif i == self.quiz_selected_idx:
                        color = RED
                pygame.draw.rect(self.screen, color, rect, border_radius=10)
                pygame.draw.rect(self.screen, WHITE, rect, 2, border_radius=10)

                txt = opt_font.render(q['opts'][i], True, WHITE)
                self.screen.blit(txt, (rect.x + 20, rect.y + 15))

            if self.quiz_answered:
                pygame.draw.rect(self.screen, BLUE, self.next_btn_rect, border_radius=10)
                pygame.draw.rect(self.screen, WHITE, self.next_btn_rect, 2, border_radius=10)
                self.screen.blit(opt_font.render("Далее →", True, WHITE),
                                 (self.next_btn_rect.x + 50, self.next_btn_rect.y + 15))

    def draw(self):
        if self.current_scene == "menu":
            self.draw_menu()
        elif self.current_scene == "level":
            self.draw_level()
        pygame.display.flip()

    def run(self):
        while self.running:
            self.handle_events()
            self.update()
            self.draw()
            self.clock.tick(FPS)
        pygame.quit()
        sys.exit()


if __name__ == "__main__":
    game = Game()
    game.run()