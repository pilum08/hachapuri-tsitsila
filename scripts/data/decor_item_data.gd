class_name DecorItemData
extends Resource
## Один предмет оформления зала (уровень одной из категорий улучшений).
## Все категории и уровни — это отдельные .tres в resources/decor.

@export var id: String = ""
@export var category_id: String = ""
@export var category_name: String = ""
## Порядок категории в магазине (0 — столики, 1 — шторы и т.д.).
@export var category_order: int = 0
## Уровень улучшения: 0 — стартовое состояние, 4 — максимальная роскошь.
@export var level: int = 0
@export var display_name: String = ""
@export_multiline var description: String = ""
## Стоимость покупки (для уровня 0 — 0).
@export var price: int = 0
## Сколько «уюта» даёт предмет (влияет на чаевые, терпение и поток гостей).
@export var comfort: int = 0
## Путь к слою зала для этого уровня.
@export var texture_path: String = ""
