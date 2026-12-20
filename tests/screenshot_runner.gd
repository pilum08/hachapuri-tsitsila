extends Control
## Снимает скриншоты игры для проверки оформления (запускается вручную, не входит в игру):
## godot --path . res://tests/screenshot_runner.tscn

var out_dir := ""
var host: Control


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	UiKit.apply_theme(self)
	out_dir = ProjectSettings.globalize_path("res://art-source/screenshots")
	DirAccess.make_dir_recursive_absolute(out_dir)
	await _run()
	get_tree().quit(0)


func _snap(name: String) -> void:
	await get_tree().process_frame
	await get_tree().process_frame
	await RenderingServer.frame_post_draw
	var img := get_viewport().get_texture().get_image()
	img.save_png(out_dir.path_join(name + ".png"))
	print("SNAP ", name, " ", img.get_width(), "x", img.get_height())


func _wait(sec: float) -> void:
	await get_tree().create_timer(sec).timeout


func _order(dishes: Array, drink_id: String, guest_id: String = "gia", picky: bool = false) -> Dictionary:
	return {
		"guest_id": guest_id, "guest_name": "", "guest_subtitle": "",
		"dishes": dishes, "drink_id": drink_id, "picky": picky,
		"patience_max": 140.0, "patience_left": 112.0, "timed_out": false
	}


func _dish_item(dish_id: String, wanted_group: String = "", wanted_id: String = "", wanted_name: String = "") -> Dictionary:
	return {"dish_id": dish_id, "wanted_ingredient": wanted_id, "wanted_ingredient_name": wanted_name, "wanted_group_id": wanted_group, "wanted_group_prompt": ""}


func _run() -> void:
	GameState.delete_save()
	# ---------- Меню ----------
	await _snap("01_menu")
	var menu = load("res://scenes/menu.tscn").instantiate()
	add_child(menu)
	await _snap("02_menu_main")
	menu._on_new_game()
	await _snap("03_menu_name_empty")
	menu._name_edit.text = "Хачапури у Цицилы"
	menu._on_name_changed(menu._name_edit.text)
	await _snap("04_menu_name_filled")
	menu.queue_free()
	await get_tree().process_frame

	# ---------- Ресторан (стартовый) ----------
	GameState.start_new_game("Хачапури у Цицилы")
	var rest = load("res://scenes/restaurant.tscn").instantiate()
	add_child(rest)
	await get_tree().process_frame
	rest._waiting_timer = 0.0
	GameState.active_order = _order([_dish_item("khinkali", "filling", "lamb", "Баранина"), _dish_item("khachapuri_adjar")], "wine", "gia", true)
	rest._refresh_hud()
	await _snap("05_restaurant_start_guest")

	# ---------- Ресторан (роскошь) ----------
	GameState.money = 2450
	GameState.xp = 112
	GameState.restaurant_level = 6
	GameState.unlocked_dishes = DataRegistry.get_dishes_unlocked_at(6)
	GameState.guests_served = 14
	GameState.stars_sum = 62
	for cat in DataRegistry.decor_categories:
		GameState.decor_levels[cat["id"]] = 4
	rest.queue_free()
	await get_tree().process_frame
	rest = load("res://scenes/restaurant.tscn").instantiate()
	add_child(rest)
	await get_tree().process_frame
	rest._waiting_timer = 0.0
	GameState.active_order = _order([_dish_item("khinkali"), _dish_item("khachapuri_adjar")], "chacha", "nino")
	rest._refresh_hud()
	rest._hall.celebrate_guest(5.0)
	await _snap("06_restaurant_luxury")

	# ---------- Магазин улучшений ----------
	rest._on_upgrade_pressed()
	await _snap("07_upgrade_shop")
	for ch in rest.get_children():
		if ch is UpgradeShop:
			GameState.money = 430
			GameState.decor_levels = {"furniture": 1, "curtains": 1, "wallpaper": 2, "floor": 0, "ceiling": 1, "chandelier": 0}
			ch._selected_category = "wallpaper"
			ch._rebuild()
			await _snap("07b_upgrade_shop_buy")
			ch._on_close()
	await get_tree().process_frame

	# ---------- Книга рецептов ----------
	rest._on_recipes_pressed()
	await _snap("08_recipes_book")
	for ch in rest.get_children():
		if ch is RecipesBook:
			ch._on_close()
	await get_tree().process_frame
	rest.queue_free()
	await get_tree().process_frame

	# ---------- Кухня: вступление, подача, оценка ----------
	GameState.start_new_game("Хачапури у Цицилы")
	GameState.money = 320
	GameState.xp = 8
	GameState.guests_served = 2
	GameState.stars_sum = 9
	var kitchen_order := _order([_dish_item("khinkali", "filling", "lamb", "Баранина"), _dish_item("khachapuri_adjar")], "wine", "gia", true)
	GameState.active_order = kitchen_order
	var kit = load("res://scenes/kitchen.tscn").instantiate()
	add_child(kit)
	await _snap("09_kitchen_intro")
	kit._cook_results = [
		{"dish_id": "khinkali", "choice_map": {"filling": "lamb"}, "chosen_ids": ["lamb"], "chosen_names": ["Баранина"], "timing": 0.97, "precision": 0.9},
		{"dish_id": "khachapuri_adjar", "choice_map": {"cheese": "cheese_mix"}, "chosen_ids": ["cheese_mix"], "chosen_names": ["Смесь сыров"], "timing": 0.92, "precision": 0.88}
	]
	kit._drink_result = {"drink_id": "wine", "fill": 0.74, "pour_quality": 1.0, "correct": true}
	kit._show_serve_summary()
	await _snap("10_kitchen_serve")
	GameState.active_order["patience_left"] = 78.0
	kit._on_serve_pressed()
	await _wait(1.9)
	await _snap("11_rating")
	kit.queue_free()
	await get_tree().process_frame

	# ---------- Полигон для мини-игр ----------
	host = Control.new()
	host.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(host)
	var bg := ColorRect.new()
	bg.color = Color("#2a1812")
	bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	host.add_child(bg)

	# ---------- Хинкали ----------
	var kh_order := _order([_dish_item("khinkali")], "chacha", "gia")
	GameState.active_order = kh_order
	var kh := KhinkaliMinigame.new()
	kh.dish = DataRegistry.get_dish("khinkali")
	kh.order = kh_order
	kh.order_item = kh_order["dishes"][0]
	host.add_child(kh)
	await _snap("12_khinkali_roll")
	kh._pointer_down(Vector2(200, 380)); kh._pointer_move(Vector2(640, 380)); kh._pointer_move(Vector2(160, 380)); kh._pointer_up(Vector2(160, 380))
	kh._tick(0.7)
	await _snap("13_khinkali_choose")
	kh._pointer_down(kh._filling_card_rects()[0].get_center())
	kh._pointer_down(kh.CIRCLE_CENTERS[0]); kh._pointer_down(kh.CIRCLE_CENTERS[2])
	await _snap("14_khinkali_fill")
	kh._pointer_down(kh.CIRCLE_CENTERS[1]); kh._pointer_down(kh.CIRCLE_CENTERS[3]); kh._tick(0.7)
	# частично защипнуть первую
	var c: Vector2 = kh.PINCH_CENTER; var R: float = kh.PINCH_RIM
	kh._pointer_down(c + Vector2(0, -R))
	for k in range(1, 34):
		var a := -PI * 0.5 + k * 0.085
		kh._pointer_move(c + Vector2(cos(a), sin(a)) * R)
	await _snap("15_khinkali_pinch")
	for k in range(34, 82):
		kh._pointer_move(c + Vector2(cos(-PI * 0.5 + k * 0.085), sin(-PI * 0.5 + k * 0.085)) * R)
	kh._pointer_up(c + Vector2(0, R)); kh._tick(0.9)
	for d in range(1, 4):
		kh._pointer_down(c + Vector2(0, -R))
		for k in range(1, 82):
			kh._pointer_move(c + Vector2(cos(-PI * 0.5 + k * 0.085), sin(-PI * 0.5 + k * 0.085)) * R)
		kh._pointer_up(c + Vector2(0, R)); kh._tick(0.9)
	await _snap("16_khinkali_drop")
	for i in range(4):
		kh._pointer_down(kh.DUMB_POS[i]); kh._pointer_move(kh.POT_DROP_CENTER); kh._pointer_up(kh.POT_DROP_CENTER)
	kh._pointer_down(kh.DUMB_POS[1]); kh._pointer_move(kh.POT_DROP_CENTER + Vector2(-80, 20))
	kh._tick(0.7)
	kh._pointer_up(kh.POT_DROP_CENTER)
	kh._tick(7.7)
	await _snap("17_khinkali_timer")
	kh._pointer_down(kh.TAKE_RECT.get_center()); kh._pointer_up(kh.TAKE_RECT.get_center())
	kh._pointer_down(Vector2(340, 300)); kh._pointer_move(Vector2(640, 320)); kh._pointer_move(Vector2(340, 310))
	await _snap("18_khinkali_pepper")
	kh._pointer_move(Vector2(640, 300)); kh._pointer_up(Vector2(640, 300))
	await _snap("19_khinkali_serve")
	kh.queue_free()
	await get_tree().process_frame

	# ---------- Хачапури по-аджарски ----------
	var hp_order := _order([_dish_item("khachapuri_adjar")], "wine", "tamara")
	GameState.active_order = hp_order
	var hp := HachapuriMinigame.new()
	hp.dish = DataRegistry.get_dish("khachapuri_adjar"); hp.order = hp_order; hp.order_item = hp_order["dishes"][0]
	host.add_child(hp)
	await _snap("20_hachapuri_knead")
	hp._pointer_down(hp.DOUGH_C + Vector2(170, 0))
	for k in range(1, 120):
		hp._pointer_move(hp.DOUGH_C + Vector2(cos(k * 0.18) * 170.0, sin(k * 0.18) * 170.0))
	hp._tick(0.7)
	await _snap("21_hachapuri_choose")
	hp._pointer_down(hp._option_cards()[2].get_center()); hp._tick(0.5)
	hp._pointer_down(hp._path[0])
	for pt in hp._path.slice(1, 22):
		hp._pointer_move(pt)
	await _snap("22_hachapuri_shape")
	for pt in hp._path.slice(22):
		hp._pointer_move(pt)
	hp._tick(0.8); hp._tick(8.2)
	await _snap("23_hachapuri_bake")
	hp._pointer_down(hp.TAKE_RECT.get_center()); hp._pointer_up(hp.TAKE_RECT.get_center())
	await _snap("24_hachapuri_toppings")
	var hp_chips := hp._chip_rects()
	hp._pointer_down(hp_chips["butter"].get_center()); hp._pointer_move(hp.TARGET_C); hp._pointer_up(hp.TARGET_C)
	hp._pointer_down(hp_chips["egg"].get_center()); hp._pointer_move(hp.TARGET_C); hp._pointer_up(hp.TARGET_C)
	hp._tick(0.7)
	await _snap("25_hachapuri_serve")
	hp.queue_free()
	await get_tree().process_frame

	# ---------- Харчо ----------
	var pd_order := _order([_dish_item("kharcho")], "wine", "badri")
	GameState.active_order = pd_order
	var pd := PotDishMinigame.new()
	pd.dish = DataRegistry.get_dish("kharcho"); pd.order = pd_order; pd.order_item = pd_order["dishes"][0]
	host.add_child(pd)
	await _snap("26_kharcho_choose")
	for g in range(pd._choose_groups.size()):
		pd._pointer_down(pd._cards[0].get_center()); pd._tick(0.05)
	for i in range(3):
		pd._pointer_down(pd._chip_rects()[i].get_center()); pd._pointer_move(pd.POT_C); pd._pointer_up(pd.POT_C)
	await _snap("27_kharcho_add")
	for i in range(3, 5):
		pd._pointer_down(pd._chip_rects()[i].get_center()); pd._pointer_move(pd.POT_C); pd._pointer_up(pd.POT_C)
	pd._tick(0.7)
	pd._pointer_down(pd.POT_C + Vector2(128, 0))
	for k in range(1, 60):
		pd._pointer_move(pd.POT_C + Vector2(cos(k * 0.13) * 128.0, sin(k * 0.13) * 128.0))
	await _snap("28_kharcho_stir")
	for k in range(60, 135):
		pd._pointer_move(pd.POT_C + Vector2(cos(k * 0.13) * 128.0, sin(k * 0.13) * 128.0))
	pd._tick(0.7); pd._tick(7.6)
	await _snap("29_kharcho_timer")
	pd.queue_free()
	await get_tree().process_frame

	# ---------- Пхали ----------
	var pk_order := _order([_dish_item("pkhali")], "tarhunch", "nino")
	GameState.active_order = pk_order
	var pk := PkhaliMinigame.new()
	pk.dish = DataRegistry.get_dish("pkhali"); pk.order = pk_order; pk.order_item = pk_order["dishes"][0]
	host.add_child(pk)
	for g in range(pk._choose_groups.size()):
		pk._pointer_down(pk._cards[0].get_center()); pk._tick(0.05)
	pk._pointer_down(Vector2(200, 430)); pk._pointer_move(Vector2(420, 430))
	await _snap("30_pkhali_chop")
	pk._pointer_move(Vector2(600, 430)); pk._pointer_move(Vector2(200, 430)); pk._pointer_move(Vector2(600, 430)); pk._pointer_up(Vector2(600, 430))
	pk._tick(0.7)
	pk._pointer_down(pk.ROLL_C + Vector2(100, 0))
	for k in range(1, 25):
		pk._pointer_move(pk.ROLL_C + Vector2(cos(k * 0.13) * 100.0, sin(k * 0.13) * 100.0))
	await _snap("31_pkhali_roll")
	pk.queue_free()
	await get_tree().process_frame

	# ---------- Напиток ----------
	var dr_order := _order([_dish_item("khachapuri_adjar")], "tarhunch", "manana")
	GameState.active_order = dr_order
	var dr := DrinkMinigame.new()
	dr.dish = DataRegistry.get_dish("khachapuri_adjar"); dr.order = dr_order
	host.add_child(dr)
	await get_tree().process_frame
	var tidx := 0
	for i in range(dr._bottles.size()):
		if dr._bottles[i].id == "tarhunch": tidx = i
	dr._pointer_down(dr._card_rects[tidx].get_center())
	dr._pointer_down(dr.HOLD_RECT.get_center())
	dr._tick(1.55)
	await _snap("32_drink_pour")
	dr._pointer_up(dr.HOLD_RECT.get_center())
	dr.queue_free()
	await get_tree().process_frame

	# ---------- Кошечка и гость крупным планом (для проверки) ----------
	GameState.delete_save()
	print("SCREENSHOTS DONE")
