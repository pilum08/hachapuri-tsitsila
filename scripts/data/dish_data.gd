class_name DishData
extends Resource
## Описание блюда. Чтобы добавить новое блюдо, создайте новый .tres в resources/dishes
## с этим скриптом и укажите flow_type одного из готовых типов мини-игр:
## "khinkali", "hachapuri", "pot", "pkhali".

@export var id: String = ""
@export var display_name: String = ""
@export_multiline var description: String = ""
@export var icon_path: String = ""
## Тип мини-игры: "khinkali", "hachapuri", "pot", "pkhali".
@export var flow_type: String = ""
## С какого уровня ресторана открывается блюдо (1 — доступно сразу).
@export var unlock_level: int = 1
## Базовая цена за порцию (без добавок за ингредиенты).
@export var base_price: int = 20
## Базовое время приготовления для карточки рецепта.
@export var cook_seconds: float = 10.0
## Насколько блюдо относится к «сытным» (используется в подсказках).
@export var is_hearty: bool = false
## Напитки, которые традиционно подходят к блюду (id из resources/drinks).
@export var drink_pairings: Array = []
## Группы выбора ингредиентов. Каждая группа:
## { "id": String, "prompt": String, "options": [
##     { "id": String, "name": String, "taste": float 0..1, "price_bonus": int,
##       "color": String, "desc": String } ] }
@export var ingredient_groups: Array = []
## Параметры конкретной мини-игры (таймер, форма, порядок добавления и т.п.).
@export var flow_params: Dictionary = {}
@export_multiline var fun_fact: String = ""
