class_name GuestData
extends Resource
## Характер посетителя. Новый гость — отдельный .tres в resources/guests.

@export var id: String = ""
@export var display_name: String = ""
## Короткая подпись-характер: «Гурман-скептик», «Торопливая модница» и т.п.
@export var subtitle: String = ""
## Префикс файлов спрайтов: art/guests/<sprite_prefix>_neutral.png и т.д.
@export var sprite_prefix: String = ""
## Фраза при появлении (может содержать {dish} и {drink}).
@export var greeting: String = ""
## Фраза при восторге (5 звёзд).
@export var thanks: String = ""
## Фраза при плохой оценке.
@export var angry_line: String = ""
## Базовое терпение в секундах.
@export var patience_seconds: float = 110.0
## Множитель чаевых.
@export var tip_multiplier: float = 1.0
## Шанс каприза (попросит конкретный ингредиент).
@export var picky_chance: float = 0.2
## Дополнительный шанс заказа из двух блюд.
@export var two_dish_chance: float = 0.0
## С какого уровня ресторана появляется гость.
@export var unlock_level: int = 1
## Любимые ингредиенты (id опций блюд) — повышают вкус.
@export var loved_ingredients: Array = []
## Нелюбимые ингредиенты — снижают вкус.
@export var hated_ingredients: Array = []
## Любимые напитки — за правильный из них гость щедрее.
@export var favorite_drinks: Array = []
