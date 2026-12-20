extends Node
## Реестр всех данных игры. Автоматически читает .tres-ресурсы из папок resources/.
## Благодаря этому новое блюдо, напиток, гость или предмет декора добавляются
## простым созданием нового файла-ресурса — без правки кода.

var dishes: Array[DishData] = []
var dishes_by_id: Dictionary = {}
var drinks: Array[DrinkData] = []
var drinks_by_id: Dictionary = {}
var guests: Array[GuestData] = []
var guests_by_id: Dictionary = {}
var decor_items: Array[DecorItemData] = []
## Категории декора: массив словарей {id, name, order, items: Array[DecorItemData]}.
var decor_categories: Array = []
var decor_categories_by_id: Dictionary = {}

## Формы для каприза «с ...»: винительный/творительный падеж для каждого ингредиента.
const INGREDIENT_CAPRICE := {
	"Имеретинский сыр": "с имеретинским сыром",
	"Сулугуни": "с сулугуни",
	"Смесь сыров": "со смесью сыров",
	"Говядина": "с говядиной",
	"Баранина": "с бараниной",
	"Умеренно острый": "с умеренно острым",
	"Острый с перцем": "с острым перцем",
	"По-мегрельски, с орехами": "по-мегрельски, с орехами",
	"Говядина со свининой": "с говядиной и свининой",
	"Сыр": "с сыром",
	"Грибы": "с грибами",
	"Красная фасоль": "с красной фасолью",
	"Стручковая фасоль": "со стручковой фасолью",
	"С луком и кинзой": "с луком и кинзой",
	"С грецкими орехами": "с грецкими орехами",
	"С ткемали": "с ткемали",
	"Шпинат": "со шпинатом",
	"Свёкла": "со свёклой",
	"Баклажан": "с баклажаном",
	"Грецкий орех": "с грецким орехом",
	"Лесной орех": "с лесным орехом",
}


## Иконки ингредиентов: имя варианта -> имя файла в art/ui_icons/ingredients/.
const INGREDIENT_ICONS := {
	"Имеретинский сыр": "imeruli_cheese",
	"Сулугуни": "suluguni",
	"Смесь сыров": "cheese_mix",
	"Говядина": "beef",
	"Баранина": "lamb",
	"Умеренно острый": "mild",
	"Острый с перцем": "hot",
	"По-мегрельски, с орехами": "megrel",
	"Говядина со свининой": "pork_beef",
	"Сыр": "cheese",
	"Грибы": "mushrooms",
	"Красная фасоль": "red_beans",
	"Стручковая фасоль": "green_beans",
	"С луком и кинзой": "onion_cilantro",
	"С грецкими орехами": "walnuts",
	"С ткемали": "tkemale",
	"Шпинат": "spinach",
	"Свёкла": "beet",
	"Баклажан": "eggplant",
	"Грецкий орех": "walnut",
	"Лесной орех": "hazelnuts",
	"Мясо": "beef",
	"Рис": "rice",
	"Лук": "onion",
	"Ткемали": "tkemale",
	"Зелень": "greens",
	"Кинза": "greens",
	"Чеснок": "garlic",
	"Фасоль": "red_beans",
	"Орехи": "walnuts",
	"Масло": "butter",
	"Яйцо": "egg",
	"Гранат": "pomegranate",
	"Зёрна граната": "pomegranate",
}


func ingredient_icon_path(name: String) -> String:
	var slug: String = str(INGREDIENT_ICONS.get(name.strip_edges(), ""))
	if slug == "":
		return ""
	var path := "res://art/ui_icons/ingredients/%s.png" % slug
	return path if ResourceLoader.exists(path) else ""


func has_caprice_phrase(name: String) -> bool:
	return INGREDIENT_CAPRICE.has(name.strip_edges())


func caprice_phrase(name: String) -> String:
	var key := name.strip_edges()
	if INGREDIENT_CAPRICE.has(key):
		return str(INGREDIENT_CAPRICE[key])
	if key == "":
		return ""
	var lower := key.substr(0, 1).to_lower() + key.substr(1)
	if lower.begins_with("с ") or lower.begins_with("со ") or lower.begins_with("по-"):
		return lower
	return "с " + lower


func _ready() -> void:
	load_all()


func load_all() -> void:
	dishes.clear()
	dishes_by_id.clear()
	drinks.clear()
	drinks_by_id.clear()
	guests.clear()
	guests_by_id.clear()
	decor_items.clear()
	decor_categories.clear()
	decor_categories_by_id.clear()

	for res in _load_resources("res://resources/dishes"):
		if res is DishData and res.id != "":
			dishes.append(res)
	dishes.sort_custom(func(a: DishData, b: DishData) -> bool:
		if a.unlock_level != b.unlock_level:
			return a.unlock_level < b.unlock_level
		return a.id < b.id
	)
	for d in dishes:
		dishes_by_id[d.id] = d

	for res in _load_resources("res://resources/drinks"):
		if res is DrinkData and res.id != "":
			drinks.append(res)
	drinks.sort_custom(func(a: DrinkData, b: DrinkData) -> bool: return a.id < b.id)
	for d in drinks:
		drinks_by_id[d.id] = d

	for res in _load_resources("res://resources/guests"):
		if res is GuestData and res.id != "":
			guests.append(res)
	guests.sort_custom(func(a: GuestData, b: GuestData) -> bool:
		if a.unlock_level != b.unlock_level:
			return a.unlock_level < b.unlock_level
		return a.id < b.id
	)
	for g in guests:
		guests_by_id[g.id] = g

	for res in _load_resources("res://resources/decor"):
		if res is DecorItemData and res.id != "":
			decor_items.append(res)
	decor_items.sort_custom(func(a: DecorItemData, b: DecorItemData) -> bool:
		if a.category_order != b.category_order:
			return a.category_order < b.category_order
		return a.level < b.level
	)
	for item in decor_items:
		if not decor_categories_by_id.has(item.category_id):
			var cat := {
				"id": item.category_id,
				"name": item.category_name,
				"order": item.category_order,
				"items": []
			}
			decor_categories_by_id[item.category_id] = cat
			decor_categories.append(cat)
		decor_categories_by_id[item.category_id]["items"].append(item)
	for cat in decor_categories:
		cat["items"].sort_custom(func(a: DecorItemData, b: DecorItemData) -> bool: return a.level < b.level)
	decor_categories.sort_custom(func(a: Dictionary, b: Dictionary) -> bool: return int(a["order"]) < int(b["order"]))


## Загружает все .tres/.res из папки. Работает и в редакторе, и в собранном APK.
func _load_resources(dir_path: String) -> Array:
	var out: Array = []
	var names: Array = []
	var dir := DirAccess.open(dir_path)
	if dir != null:
		for f in dir.get_files():
			var clean := f
			if clean.ends_with(".remap"):
				clean = clean.trim_suffix(".remap")
			if (clean.ends_with(".tres") or clean.ends_with(".res")) and not names.has(clean):
				names.append(clean)
	if names.is_empty() and ResourceLoader.has_method("list_directory"):
		# В экспортированной сборке список файлов надёжнее получать через ResourceLoader.
		for f in ResourceLoader.list_directory(dir_path):
			if f.ends_with(".tres") or f.ends_with(".res"):
				names.append(f)
	names.sort()
	for f in names:
		var full := dir_path.path_join(str(f))
		if ResourceLoader.exists(full):
			var res = load(full)
			if res != null:
				out.append(res)
		elif FileAccess.file_exists(full):
			# На всякий случай: текстовый .tres можно прочитать вручную.
			var parsed = ResourceLoader.load(full)
			if parsed != null:
				out.append(parsed)
	return out


func get_dish(id: String) -> DishData:
	return dishes_by_id.get(id, null)


func get_drink(id: String) -> DrinkData:
	return drinks_by_id.get(id, null)


func get_guest(id: String) -> GuestData:
	return guests_by_id.get(id, null)


func get_decor_item(category_id: String, level: int) -> DecorItemData:
	if not decor_categories_by_id.has(category_id):
		return null
	for item in decor_categories_by_id[category_id]["items"]:
		if item.level == level:
			return item
	return null


func get_decor_items(category_id: String) -> Array:
	if not decor_categories_by_id.has(category_id):
		return []
	return decor_categories_by_id[category_id]["items"]


func get_decor_texture(category_id: String, level: int) -> String:
	var item := get_decor_item(category_id, level)
	if item == null:
		return ""
	return item.texture_path


func get_starting_decor() -> Dictionary:
	var out := {}
	for cat in decor_categories:
		out[cat["id"]] = 0
	return out


func get_dishes_unlocked_at(level: int) -> Array[String]:
	var out: Array[String] = []
	for d in dishes:
		if d.unlock_level <= level:
			out.append(d.id)
	return out


func get_max_dish_unlock_level() -> int:
	var m := 1
	for d in dishes:
		m = max(m, d.unlock_level)
	return m
