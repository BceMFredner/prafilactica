# Система анимаций и текстур для персонажей

Эта система позволяет добавлять анимации и текстуры персонажам, используя GIF файлы. Вы можете контролировать какие кадры использовать из GIF и устанавливать длительность отдельных кадров.

## Основные компоненты

### 1. AnimationConfig - Конфигурация анимации

Класс для настройки параметров извлечения кадров из GIF:

```python
from core.animation import AnimationConfig

config = AnimationConfig(
    frame_range=(0, 10),      # Диапазон кадров (start, end) - использовать кадры с 0 по 10
    frame_duration=100,       # Длительность каждого кадра в мс (переопределяет GIF)
    size=(50, 80),            # Размер кадров (width, height)
    skip_frames=1,            # Пропускать кадры (1 = не пропускать, 2 = каждый второй и т.д.)
    loop=True                 # Зациклить анимацию
)
```

**Параметры:**
- `frame_range`: Кортеж (start, end) для выбора диапазона кадров из GIF. Если None - используются все кадры
- `frame_duration`: Длительность каждого кадра в миллисекундах. Если None - используется длительность из GIF
- `size`: Размер для масштабирования кадров (width, height). Если None - оригинальный размер
- `skip_frames`: Пропускать кадры (1 = все кадры, 2 = каждый второй, 3 = каждый третий и т.д.)
- `loop`: Зацикливать ли анимацию

### 2. TextureManager - Менеджер текстур и анимаций

Загрузка анимаций из GIF файлов:

```python
from core.animation import TextureManager, AnimationConfig

# Загрузка анимации из GIF с конфигурацией
config = AnimationConfig(
    frame_range=(5, 15),      # Использовать кадры 5-15
    frame_duration=150,       # Каждый кадр длится 150мс
    size=(64, 64),            # Масштабировать до 64x64 пикселей
    skip_frames=2,            # Пропускать каждый второй кадр
    loop=True                 # Зациклить
)

animation = TextureManager.load_gif_animation(
    "assets/images/character_run.gif",  # Путь к GIF файлу
    "run",                               # Имя анимации
    config                               # Конфигурация
)
```

Загрузка статичных текстур:

```python
# Загрузка текстуры
texture = TextureManager.load_texture(
    "assets/images/character_skin.png",  # Путь к изображению
    name="player_skin",                   # Имя для кэша (опционально)
    size=(50, 80)                         # Размер (опционально)
)

# Создание анимации из одного кадра (статичная текстура)
idle_animation = TextureManager.create_single_frame_animation(
    "assets/images/character_idle.png",
    "idle",
    duration=100,
    size=(50, 80)
)
```

### 3. Character - Работа с анимациями персонажа

#### Добавление анимации персонажу:

```python
from entities.character import Character
from core.animation import AnimationConfig

# Создаём персонажа
character = Character(100, 450)

# Загружаем анимацию из GIF напрямую через персонажа
config = AnimationConfig(
    frame_range=(0, 8),
    frame_duration=100,
    size=(50, 80),
    loop=True
)

character.load_animation_from_gif(
    "assets/images/run.gif",  # Путь к GIF
    "run",                     # Имя анимации
    config                     # Конфигурация
)

# Включаем режим использования текстур
character.set_texture_mode(True)

# Устанавливаем активную анимацию
character.set_animation("run")
```

#### Управление анимациями:

```python
# Переключение между анимациями
character.set_animation("idle")    # Анимация покоя
character.set_animation("run")     # Анимация бега
character.set_animation("jump")    # Анимация прыжка

# Получение анимации по имени
anim = character.get_animation("run")
if anim:
    print(f"Количество кадров: {anim.frame_count}")

# Ручное управление воспроизведением
anim = character.get_animation("attack")
anim.play(reset=True)      # Запустить с начала
anim.pause()               # Пауза
anim.resume()              # Продолжить
anim.stop()                # Остановить
anim.set_frame(5)          # Установить конкретный кадр

# Callback по завершении анимации (для не зацикленных)
def on_attack_complete():
    character.set_animation("idle")
    
anim.set_on_finish(on_attack_complete)
```

## Примеры использования

### Пример 1: Базовая загрузка GIF анимации

```python
from entities.character import Character
from core.animation import AnimationConfig

character = Character(100, 450)

# Простая загрузка всех кадров GIF
character.load_animation_from_gif(
    "assets/images/walk.gif",
    "walk"
)
character.set_texture_mode(True)
character.set_animation("walk")
```

### Пример 2: Выбор конкретных кадров с настройкой длительности

```python
# Используем только кадры 10-20 из GIF, каждый по 200мс
config = AnimationConfig(
    frame_range=(10, 20),      # Кадры с 10 по 20
    frame_duration=200,        # 200мс на кадр
    size=(64, 64),             # Размер 64x64
    skip_frames=1,             # Без пропуска
    loop=True                  # Зациклить
)

character.load_animation_from_gif(
    "assets/images/sprite_sheet.gif",
    "custom_walk",
    config
)
```

### Пример 3: Пропуск кадров для оптимизации

```python
# Пропускаем каждый второй кадр для уменьшения количества кадров
config = AnimationConfig(
    frame_range=(0, 50),       # Первые 50 кадров
    skip_frames=2,             # Пропускать каждый второй (будет 25 кадров)
    frame_duration=100,
    loop=True
)

character.load_animation_from_gif(
    "assets/images/detailed_animation.gif",
    "optimized_walk",
    config
)
```

### Пример 4: Разные анимации для разных состояний

```python
# Анимация покоя
idle_config = AnimationConfig(frame_range=(0, 4), frame_duration=150, loop=True)
character.load_animation_from_gif("assets/images/idle.gif", "idle", idle_config)

# Анимация бега
run_config = AnimationConfig(frame_range=(0, 8), frame_duration=80, loop=True)
character.load_animation_from_gif("assets/images/run.gif", "run", run_config)

# Анимация прыжка (не зацикленная)
jump_config = AnimationConfig(frame_range=(0, 6), frame_duration=100, loop=False)
character.load_animation_from_gif("assets/images/jump.gif", "jump", jump_config)

# Анимация атаки (не зацикленная с callback)
attack_config = AnimationConfig(frame_range=(0, 10), frame_duration=50, loop=False)
character.load_animation_from_gif("assets/images/attack.gif", "attack", attack_config)

# Настройка callback для возврата к idle после атаки
attack_anim = character.get_animation("attack")
attack_anim.set_on_finish(lambda: character.set_animation("idle"))
```

### Пример 5: Обновление анимации в игровом цикле

```python
# В главном игровом цикле (уже реализовано в level_scene.py):
def update(self, dt: float):
    # ... другая логика ...
    
    # Обновление анимации персонажа
    if character.current_animation:
        # dt в секундах, переводим в миллисекунды
        character.current_animation.update(int(dt * 1000))
```

### Пример 6: Полная интеграция в level_scene.py

```python
def on_enter(self, level_name: str = "pellicle"):
    # ... существующий код ...
    
    self.character = Character(100, GROUND_Y - 80)
    
    # Загрузка всех анимаций
    from core.animation import AnimationConfig
    
    # Idle анимация
    self.character.load_animation_from_gif(
        "assets/images/character_idle.gif",
        "idle",
        AnimationConfig(frame_range=(0, 4), frame_duration=200, size=(50, 80), loop=True)
    )
    
    # Run анимация
    self.character.load_animation_from_gif(
        "assets/images/character_run.gif",
        "run",
        AnimationConfig(frame_range=(0, 8), frame_duration=100, size=(50, 80), loop=True)
    )
    
    # Jump анимация
    self.character.load_animation_from_gif(
        "assets/images/character_jump.gif",
        "jump",
        AnimationConfig(frame_range=(0, 6), frame_duration=120, size=(50, 80), loop=False)
    )
    
    # Включаем режим текстур
    self.character.set_texture_mode(True)
    
    # Устанавливаем начальную анимацию
    self.character.set_animation("idle")
```

## API Reference

### AnimationConfig

| Параметр | Тип | Описание | По умолчанию |
|----------|-----|----------|--------------|
| frame_range | Optional[Tuple[int, int]] | Диапазон кадров (start, end) | None (все кадры) |
| frame_duration | Optional[int] | Длительность кадра в мс | None (из GIF) |
| size | Optional[Tuple[int, int]] | Размер кадров (width, height) | None (оригинальный) |
| skip_frames | int | Пропускать кадры (каждый N-ный) | 1 |
| loop | bool | Зацикливать анимацию | True |

### Animation

| Метод | Описание |
|-------|----------|
| `play(reset=True)` | Запустить анимацию |
| `stop()` | Остановить анимацию |
| `pause()` | Поставить на паузу |
| `resume()` | Продолжить воспроизведение |
| `update(dt)` | Обновить анимацию (dt в мс) |
| `get_current_frame()` | Получить текущий кадр |
| `set_frame(index)` | Установить конкретный кадр |
| `set_loop(loop)` | Установить режим зацикливания |
| `set_on_finish(callback)` | Установить callback по завершении |

### Character (методы для работы с анимациями)

| Метод | Описание |
|-------|----------|
| `add_animation(name, animation)` | Добавить анимацию |
| `set_animation(name, reset=True)` | Установить активную анимацию |
| `get_animation(name)` | Получить анимацию по имени |
| `load_animation_from_gif(gif_path, name, config)` | Загрузить анимацию из GIF |
| `load_texture(texture_path, size)` | Загрузить текстуру |
| `set_texture_mode(enabled)` | Включить/выключить режим текстур |

## Требования

Для работы системы требуется библиотека Pillow:

```bash
pip install Pillow>=10.0.0
```

Или обновите requirements.txt:

```
pygame>=2.5.0
Pillow>=10.0.0
```

## Примечания

1. **Формат файлов**: Поддерживаются GIF файлы с множественными кадрами
2. **Прозрачность**: Сохраняется альфа-канал (прозрачность) из GIF
3. **Ориентация**: Персонаж автоматически отражается по горизонтали при движении влево
4. **Производительность**: Используйте `skip_frames` для оптимизации слишком длинных анимаций
5. **Кэширование**: TextureManager кэширует загруженные текстуры и анимации
