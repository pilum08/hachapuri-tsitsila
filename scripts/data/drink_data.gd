class_name DrinkData
extends Resource
## Описание напитка. Новый напиток добавляется отдельным .tres в resources/drinks.

@export var id: String = ""
@export var display_name: String = ""
@export var vessel_name: String = ""
## Форма сосуда: "wine_glass", "shot" или "tall_glass".
@export var vessel_type: String = "wine_glass"
@export var liquid_color: Color = Color("#8e2438")
@export var base_price: int = 5
@export var icon_path: String = ""
@export_multiline var description: String = ""
@export_multiline var fun_fact: String = ""
