extends Node
## Глобальное состояние игры: деньги, опыт, уровень, декор, название ресторана,
## активный заказ и сохранение в user:// (работает на Android без разрешений).

signal state_changed
signal order_timed_out
signal level_up(new_level: int, new_dishes: Array, new_title: String)
signal decor_purchased(category_id: String, level: int)

const SAVE_PATH := "user://hachapuri_tsitsila_save.json"
const SAVE_VERSION := 1
## Порог опыта для уровней 1..6 (индекс = уровень - 1).
const LEVEL_XP: Array[int] = [0, 10, 24, 44, 70, 105]
const LEVEL_TITLES: Array[String] = [
	"Забегаловка на углу",
	"Уютная закусочная",
	"Приличное кафе",
	"Грузинский ресторан",
	"Ресторан с именем",
	"Легенда Цицилы"
]
const START_MONEY := 0
const MAX_RESTAURANT_LEVEL := 6

# --- Сохраняемые данные ---
var restaurant_name: String = ""
var money: int = START_MONEY
var xp: int = 0
var restaurant_level: int = 1
var guests_served: int = 0
var guests_lost: int = 0
var stars_sum: int = 0
var total_earned: int = 0
var best_payment: int = 0
var unlocked_dishes: Array = []
var decor_levels: Dictionary = {}
var sound_on: bool = true
var last_guest_id: String = ""

# --- Временные данные (не сохраняются) ---
## Текущий заказ. Структура: {guest_id, dishes, drink_id, patience_max, patience_left, ...}
var active_order: Dictionary = {}
## Пока открыт магазин или книга рецептов, терпение гостя «замирает».
var patience_frozen: bool = false
## Короткое сообщение для зала после успешной подачи (не сохраняется).
var pending_toast: Dictionary = {}


func _ready() -> void:
	reset_progress(false)
	if has_save():
		load_game()


func _process(delta: float) -> void:
	if active_order.is_empty() or patience_frozen:
		return
	if bool(active_order.get("timed_out", false)):
		return
	var left: float = maxf(0.0, float(active_order.get("patience_left", 0.0)) - delta)
	active_order["patience_left"] = left
	if left <= 0.0:
		active_order["timed_out"] = true
		order_timed_out.emit()


# ---------------------------------------------------------------- сохранение

func has_save() -> bool:
	return FileAccess.file_exists(SAVE_PATH)


func save_game() -> bool:
	var data := {
		"version": SAVE_VERSION,
		"restaurant_name": restaurant_name,
		"money": money,
		"xp": xp,
		"restaurant_level": restaurant_level,
		"guests_served": guests_served,
		"guests_lost": guests_lost,
		"stars_sum": stars_sum,
		"total_earned": total_earned,
		"best_payment": best_payment,
		"unlocked_dishes": unlocked_dishes,
		"decor_levels": decor_levels,
		"sound_on": sound_on,
		"last_guest_id": last_guest_id
	}
	var f := FileAccess.open(SAVE_PATH, FileAccess.WRITE)
	if f == null:
		push_warning("Не удалось открыть файл сохранения: %s" % SAVE_PATH)
		return false
	f.store_string(JSON.stringify(data, "\t"))
	f.close()
	return true


func load_game() -> bool:
	if not FileAccess.file_exists(SAVE_PATH):
		return false
	var f := FileAccess.open(SAVE_PATH, FileAccess.READ)
	if f == null:
		return false
	var parsed = JSON.parse_string(f.get_as_text())
	f.close()
	if not (parsed is Dictionary):
		return false
	var data: Dictionary = parsed
	reset_progress(false)
	restaurant_name = str(data.get("restaurant_name", "Мой ресторан"))
	money = int(data.get("money", START_MONEY))
	xp = int(data.get("xp", 0))
	guests_served = int(data.get("guests_served", 0))
	guests_lost = int(data.get("guests_lost", 0))
	stars_sum = int(data.get("stars_sum", 0))
	total_earned = int(data.get("total_earned", 0))
	best_payment = int(data.get("best_payment", 0))
	sound_on = bool(data.get("sound_on", true))
	last_guest_id = str(data.get("last_guest_id", ""))
	restaurant_level = level_for_xp(xp)
	# Декор: берём только известные категории и корректные уровни.
	var saved_decor: Dictionary = data.get("decor_levels", {})
	for cat in DataRegistry.decor_categories:
		var cid: String = cat["id"]
		var max_level: int = 0
		for item in cat["items"]:
			max_level = maxi(max_level, item.level)
		decor_levels[cid] = clampi(int(saved_decor.get(cid, 0)), 0, max_level)
	# Открытые блюда: объединяем сохранённые с положенными по уровню.
	unlocked_dishes.clear()
	for did in data.get("unlocked_dishes", []):
		if DataRegistry.dishes_by_id.has(str(did)) and not unlocked_dishes.has(str(did)):
			unlocked_dishes.append(str(did))
	for did in DataRegistry.get_dishes_unlocked_at(restaurant_level):
		if not unlocked_dishes.has(did):
			unlocked_dishes.append(did)
	active_order = {}
	patience_frozen = false
	pending_toast = {}
	state_changed.emit()
	return true


## Сброс прогресса. Если keep_name = true, название ресторана сохраняется.
func reset_progress(keep_name: bool = false) -> void:
	if not keep_name or restaurant_name == "":
		restaurant_name = ""
	money = START_MONEY
	xp = 0
	restaurant_level = 1
	guests_served = 0
	guests_lost = 0
	stars_sum = 0
	total_earned = 0
	best_payment = 0
	last_guest_id = ""
	active_order = {}
	patience_frozen = false
	pending_toast = {}
	unlocked_dishes = []
	for did in DataRegistry.get_dishes_unlocked_at(1):
		unlocked_dishes.append(did)
	decor_levels = DataRegistry.get_starting_decor()
	sound_on = true


func start_new_game(p_name: String) -> void:
	reset_progress(false)
	restaurant_name = p_name.strip_edges()
	if restaurant_name == "":
		restaurant_name = "Мой ресторан"
	# Применяем настройку звука из-за возможного предыдущего сохранения.
	sound_on = true
	save_game()
	state_changed.emit()


func delete_save() -> void:
	if FileAccess.file_exists(SAVE_PATH):
		DirAccess.remove_absolute(ProjectSettings.globalize_path(SAVE_PATH))


# ---------------------------------------------------------------- уровень и опыт

func level_for_xp(value: int) -> int:
	var lvl := 1
	for i in range(LEVEL_XP.size()):
		if value >= LEVEL_XP[i]:
			lvl = i + 1
	return clampi(lvl, 1, MAX_RESTAURANT_LEVEL)


func level_title(lvl: int = -1) -> String:
	if lvl < 0:
		lvl = restaurant_level
	return LEVEL_TITLES[clampi(lvl - 1, 0, LEVEL_TITLES.size() - 1)]


func xp_for_next_level() -> int:
	if restaurant_level >= MAX_RESTAURANT_LEVEL:
		return -1
	return LEVEL_XP[restaurant_level]


func xp_progress_ratio() -> float:
	if restaurant_level >= MAX_RESTAURANT_LEVEL:
		return 1.0
	var start_xp: int = LEVEL_XP[restaurant_level - 1]
	var next_xp: int = LEVEL_XP[restaurant_level]
	if next_xp <= start_xp:
		return 1.0
	return clampf(float(xp - start_xp) / float(next_xp - start_xp), 0.0, 1.0)


func reputation_stars() -> float:
	if guests_served <= 0:
		return 0.0
	return float(stars_sum) / float(guests_served)


func _unlock_for_level(lvl: int) -> Array:
	var new_names: Array = []
	for d in DataRegistry.dishes:
		if d.unlock_level <= lvl and not unlocked_dishes.has(d.id):
			unlocked_dishes.append(d.id)
			new_names.append(d.display_name)
	return new_names


func has_unlocked(dish_id: String) -> bool:
	return unlocked_dishes.has(dish_id)


func get_unlocked_dish_data() -> Array[DishData]:
	var out: Array[DishData] = []
	for d in DataRegistry.dishes:
		if unlocked_dishes.has(d.id):
			out.append(d)
	return out


func get_next_unlock_info() -> Array:
	## Ближайшие блюда, которые откроются на следующих уровнях: [{level, names}]
	var out: Array = []
	for lvl in range(restaurant_level + 1, MAX_RESTAURANT_LEVEL + 1):
		var names: Array = []
		for d in DataRegistry.dishes:
			if d.unlock_level == lvl and not unlocked_dishes.has(d.id):
				names.append(d.display_name)
		if not names.is_empty():
			out.append({"level": lvl, "names": names})
	return out


# ---------------------------------------------------------------- уют и декор

func get_decor_level(category_id: String) -> int:
	return int(decor_levels.get(category_id, 0))


func get_total_comfort() -> int:
	var total := 0
	for cat_id in decor_levels.keys():
		var item: DecorItemData = DataRegistry.get_decor_item(cat_id, int(decor_levels[cat_id]))
		if item != null:
			total += item.comfort
	return total


func get_max_comfort() -> int:
	var total := 0
	for cat in DataRegistry.decor_categories:
		var items: Array = cat["items"]
		if not items.is_empty():
			total += items[items.size() - 1].comfort
	return total


func can_buy_decor(item: DecorItemData) -> bool:
	if item == null or item.price <= 0:
		return false
	return get_decor_level(item.category_id) == item.level - 1 and money >= item.price


func buy_decor(item: DecorItemData) -> bool:
	if not can_buy_decor(item):
		return false
	money -= item.price
	decor_levels[item.category_id] = item.level
	save_game()
	decor_purchased.emit(item.category_id, item.level)
	state_changed.emit()
	return true


func next_decor_item(category_id: String) -> DecorItemData:
	return DataRegistry.get_decor_item(category_id, get_decor_level(category_id) + 1)


func owned_decor_names() -> Array:
	var out: Array = []
	for cat in DataRegistry.decor_categories:
		var item: DecorItemData = DataRegistry.get_decor_item(cat["id"], get_decor_level(cat["id"]))
		if item != null:
			out.append("%s: %s" % [cat["name"], item.display_name])
	return out


# ---------------------------------------------------------------- гости и заказы

## Сколько секунд до следующего гостя (уменьшается с уровнем и уютом).
func next_guest_delay(after_success: bool = true) -> float:
	var comfort := get_total_comfort()
	var delay := 5.2 - float(restaurant_level - 1) * 0.35 - float(comfort) * 0.025
	if after_success:
		delay -= 1.2
	return clampf(delay, 1.6, 6.0)


## Генерирует новый заказ по текущему уровню ресторана и истории.
func generate_order() -> Dictionary:
	var comfort := get_total_comfort()
	var lvl := restaurant_level

	# 1. Выбираем посетителя, по возможности не повторяя предыдущего.
	var pool: Array[GuestData] = []
	for g in DataRegistry.guests:
		if g.unlock_level <= lvl:
			pool.append(g)
	if pool.is_empty():
		pool = DataRegistry.guests.duplicate()
	var guest: GuestData = pool[randi() % pool.size()]
	if pool.size() > 1:
		for attempt in range(4):
			if guest.id != last_guest_id:
				break
			guest = pool[randi() % pool.size()]
	last_guest_id = guest.id

	# 2. Доступные блюда.
	var avail: Array[DishData] = []
	for d in DataRegistry.dishes:
		if unlocked_dishes.has(d.id):
			avail.append(d)
	if avail.is_empty():
		avail = DataRegistry.dishes.duplicate()
	if avail.is_empty():
		return {}

	# 3. Одно или два блюда. Сложность растёт постепенно.
	var dish_count := 1
	if guests_served >= 2 and avail.size() >= 2:
		var two_chance := 0.16 + float(lvl - 1) * 0.07 + guest.two_dish_chance + float(maxi(0, guests_served - 2)) * 0.012
		if randf() < clampf(two_chance, 0.0, 0.8):
			dish_count = 2
	var chosen: Array[DishData] = []
	var first: DishData = avail[randi() % avail.size()]
	chosen.append(first)
	if dish_count == 2:
		var others: Array[DishData] = []
		for d in avail:
			if d.id != first.id:
				others.append(d)
		if not others.is_empty():
			chosen.append(others[randi() % others.size()])
		else:
			chosen.append(first)

	var order_dishes: Array = []
	for d in chosen:
		order_dishes.append({
			"dish_id": d.id,
			"wanted_ingredient": "",
			"wanted_ingredient_name": "",
			"wanted_ingredient_caprice": "",
			"wanted_group_id": "",
			"wanted_group_prompt": ""
		})

	# 4. Каприз: гость просит конкретный ингредиент. Появляется после первых гостей.
	var picky := false
	if guests_served >= 3 and randf() < clampf(guest.picky_chance * (0.55 + 0.13 * float(lvl - 1)), 0.0, 0.9):
		var candidates: Array = []
		for i in range(order_dishes.size()):
			var dish: DishData = DataRegistry.get_dish(order_dishes[i]["dish_id"])
			if dish != null and not dish.ingredient_groups.is_empty():
				candidates.append(i)
		if not candidates.is_empty():
			var idx: int = candidates[randi() % candidates.size()]
			var dish2: DishData = DataRegistry.get_dish(order_dishes[idx]["dish_id"])
			var group: Dictionary = dish2.ingredient_groups[randi() % dish2.ingredient_groups.size()]
			var options: Array = group.get("options", [])
			if not options.is_empty():
				var opt: Dictionary = options[randi() % options.size()]
				order_dishes[idx]["wanted_group_id"] = str(group.get("id", ""))
				order_dishes[idx]["wanted_ingredient"] = str(opt.get("id", ""))
				order_dishes[idx]["wanted_ingredient_name"] = str(opt.get("name", ""))
				order_dishes[idx]["wanted_ingredient_caprice"] = DataRegistry.caprice_phrase(str(opt.get("name", "")))
				order_dishes[idx]["wanted_group_prompt"] = str(group.get("prompt", ""))
				picky = true

	# 5. Напиток: чаще всего подходит к блюду, но не всегда.
	var pairings: Array = []
	for d in chosen:
		for pair_id in d.drink_pairings:
			if DataRegistry.drinks_by_id.has(pair_id):
				pairings.append(pair_id)
	var drink_id := ""
	if not pairings.is_empty() and randf() < 0.8:
		drink_id = pairings[randi() % pairings.size()]
	else:
		var drink_ids: Array = []
		for dr in DataRegistry.drinks:
			drink_ids.append(dr.id)
		if not drink_ids.is_empty():
			drink_id = drink_ids[randi() % drink_ids.size()]

	# 6. Терпение: зависит от характера, уровня и уюта в зале.
	var patience := guest.patience_seconds
	patience *= 1.0 + float(comfort) * 0.003
	patience *= 1.0 - minf(0.15, float(lvl - 1) * 0.025)
	if order_dishes.size() > 1:
		patience *= 1.25
	patience = maxf(70.0, patience)

	return {
		"guest_id": guest.id,
		"guest_name": guest.display_name,
		"guest_subtitle": guest.subtitle,
		"dishes": order_dishes,
		"drink_id": drink_id,
		"picky": picky,
		"patience_max": patience,
		"patience_left": patience,
		"timed_out": false,
		"created_ts": Time.get_ticks_msec()
	}


## Начать обслуживание нового гостя. Заказ сохраняется в active_order.
func begin_order() -> Dictionary:
	active_order = generate_order()
	patience_frozen = false
	return active_order


func clear_active_order() -> void:
	active_order = {}
	patience_frozen = false


func order_patience_ratio() -> float:
	if active_order.is_empty():
		return 0.0
	var mx: float = maxf(1.0, float(active_order.get("patience_max", 1.0)))
	return clampf(float(active_order.get("patience_left", 0.0)) / mx, 0.0, 1.0)


## Принять оплату и оценку, начислить деньги, опыт и открыть новые блюда.
func complete_order(eval_result: Dictionary) -> Dictionary:
	if active_order.is_empty():
		return eval_result
	var old_level := restaurant_level
	money += int(eval_result.get("total", 0))
	total_earned += int(eval_result.get("total", 0))
	best_payment = maxi(best_payment, int(eval_result.get("total", 0)))
	xp += int(eval_result.get("xp", 0))
	stars_sum += int(eval_result.get("stars", 1))
	guests_served += 1

	var new_level := level_for_xp(xp)
	var new_dishes: Array = []
	if new_level > old_level:
		restaurant_level = new_level
		new_dishes = _unlock_for_level(new_level)

	active_order = {}
	patience_frozen = false
	pending_toast = {
		"total": int(eval_result.get("total", 0)),
		"bill": int(eval_result.get("bill", 0)),
		"tip": int(eval_result.get("tip", 0)),
		"stars": int(eval_result.get("stars", 1)),
		"guest_name": str(eval_result.get("guest_name", ""))
	}
	eval_result["level_before"] = old_level
	eval_result["level_after"] = new_level
	eval_result["leveled_up"] = new_level > old_level
	eval_result["unlocked_names"] = new_dishes
	eval_result["new_level_title"] = level_title(new_level)
	save_game()
	state_changed.emit()
	if new_level > old_level:
		level_up.emit(new_level, new_dishes, level_title(new_level))
	return eval_result


## Гость ушёл, не дождавшись заказа.
func guest_lost() -> void:
	guests_lost += 1
	active_order = {}
	patience_frozen = false
	save_game()
	state_changed.emit()


func toggle_sound() -> bool:
	sound_on = not sound_on
	# В главном меню сохранения ещё может не быть — не создаём его из-за звука.
	if restaurant_name != "" and has_save():
		save_game()
	state_changed.emit()
	return sound_on
