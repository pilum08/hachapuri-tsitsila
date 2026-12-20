extends Node
## Автотесты логики и мини-игр (запускаются вручную):
## godot --headless --path . res://tests/test_runner.tscn
## Проверяют данные, оценки, сохранение и прохождение всех мини-игр без экрана.

var _fails := 0
var _checks := 0
var _orig_save_exists := false
var _orig_save_text := ""


func _check(cond: bool, msg: String) -> void:
	_checks += 1
	if not cond:
		_fails += 1
		print("  [FAIL] ", msg)
	else:
		print("  [ok] ", msg)


func _ready() -> void:
	if FileAccess.file_exists(GameState.SAVE_PATH):
		_orig_save_exists = true
		var f := FileAccess.open(GameState.SAVE_PATH, FileAccess.READ)
		_orig_save_text = f.get_as_text()
		f.close()
	await get_tree().process_frame
	await _test_data()
	await _test_rating()
	await _test_state_save()
	await _test_minigames()
	await _test_screens()
	await _test_kitchen_flow()
	# Восстанавливаем сохранение пользователя (или удаляем тестовое)
	if _orig_save_exists:
		var f2 := FileAccess.open(GameState.SAVE_PATH, FileAccess.WRITE)
		f2.store_string(_orig_save_text)
		f2.close()
	else:
		GameState.delete_save()
	print("=== ТЕСТЫ ЗАВЕРШЕНЫ: проверок %d, ошибок %d ===" % [_checks, _fails])
	get_tree().quit(1 if _fails > 0 else 0)


func _test_data() -> void:
	print("— Данные —")
	_check(DataRegistry.dishes.size() == 6, "6 блюд загружено (сейчас %d)" % DataRegistry.dishes.size())
	_check(DataRegistry.drinks.size() == 3, "3 напитка")
	_check(DataRegistry.guests.size() == 6, "6 характеров гостей")
	_check(DataRegistry.decor_categories.size() == 6, "6 категорий декора")
	for cat in DataRegistry.decor_categories:
		_check(cat["items"].size() == 5, "в категории «%s» 5 уровней" % cat["name"])
	var flow_counts := {}
	for d in DataRegistry.dishes:
		_check(d.id != "" and d.display_name != "" and d.icon_path != "", "блюдо %s заполнено" % d.id)
		_check(ResourceLoader.exists(d.icon_path), "иконка блюда %s существует" % d.id)
		_check(["khinkali", "hachapuri", "pot", "pkhali"].has(d.flow_type), "тип мини-игры %s поддерживается" % d.id)
		_check(not d.ingredient_groups.is_empty(), "у блюда %s есть выбор ингредиентов" % d.id)
		flow_counts[d.flow_type] = int(flow_counts.get(d.flow_type, 0)) + 1
	_check(flow_counts.has("khinkali") and flow_counts.has("hachapuri"), "обязательные хинкали и хачапури на месте")
	# Капризы: творительный падеж для каждого ингредиента
	_check(DataRegistry.caprice_phrase("Баранина") == "с бараниной", "каприз с бараниной: правильная форма")
	var unknown_cap: Array = []
	for d in DataRegistry.dishes:
		for g in d.ingredient_groups:
			for opt in g.get("options", []):
				if not DataRegistry.has_caprice_phrase(str(opt.get("name", ""))):
					unknown_cap.append(str(opt.get("name", "")))
	_check(unknown_cap.is_empty(), "для всех ингредиентов есть форма каприза (нет: %s)" % ", ".join(unknown_cap))
	var unknown_icons: Array = []
	for d in DataRegistry.dishes:
		for g in d.ingredient_groups:
			for opt in g.get("options", []):
				var ip := DataRegistry.ingredient_icon_path(str(opt.get("name", "")))
				if ip == "" or not ResourceLoader.exists(ip):
					unknown_icons.append(str(opt.get("name", "")))
	_check(unknown_icons.is_empty(), "у всех ингредиентов есть рисованная иконка (нет: %s)" % ", ".join(unknown_icons))
	var extra_names := ["Мясо", "Рис", "Лук", "Ткемали", "Зелень", "Кинза", "Чеснок", "Фасоль", "Орехи", "Масло", "Яйцо", "Гранат", "Зёрна граната"]
	var missing_extra: Array = []
	for nm in extra_names:
		if DataRegistry.ingredient_icon_path(nm) == "":
			missing_extra.append(nm)
	_check(missing_extra.is_empty(), "иконки для закладки и топпингов на месте (нет: %s)" % ", ".join(missing_extra))
	for drink in DataRegistry.drinks:
		_check(ResourceLoader.exists(drink.icon_path), "иконка напитка %s существует" % drink.id)
		_check(drink.vessel_type in ["wine_glass", "shot", "tall_glass"], "сосуд напитка %s корректен" % drink.id)
	for cat in DataRegistry.decor_categories:
		for item in cat["items"]:
			_check(ResourceLoader.exists(item.texture_path), "слой %s существует" % item.texture_path)
	# Все ресурсы мини-игр должны иметь нужные параметры
	var khinkali: DishData = DataRegistry.get_dish("khinkali")
	_check(int(khinkali.flow_params.get("count", 0)) == 4, "у хинкали 4 штуки")
	_check(khinkali.flow_params.has("perfect_start") and khinkali.flow_params.has("perfect_end"), "у хинкали есть идеальная зона таймера")
	for g in DataRegistry.guests:
		_check(ResourceLoader.exists("res://art/guests/%s_neutral.png" % g.sprite_prefix), "спрайт гостя %s существует" % g.id)
	for pose in ["sleep", "sit", "happy", "curious"]:
		_check(ResourceLoader.exists("res://art/cat/cat_%s.png" % pose), "поза кошечки %s существует" % pose)
	for lv in range(5):
		_check(ResourceLoader.exists("res://art/hall/vine_%d.png" % lv), "лоза зала, уровень %d, существует" % lv)
	for mi in ["res://art/ui/oven.png", "res://art/ui/flame.png", "res://art/ui/pot_overlay.png", "res://art/ui/cauldron_overlay.png", "res://art/ui/dough_round.png", "res://art/ui/rolling_pin.png", "res://art/dishes/khinkali_raw.png"]:
		_check(ResourceLoader.exists(mi), "рисованный ассет мини-игр существует: %s" % mi.get_file())


func _fake_order(dish_id: String, drink_id: String, wanted_group: String = "", wanted_id: String = "") -> Dictionary:
	var item := {"dish_id": dish_id, "wanted_group_id": wanted_group, "wanted_ingredient": wanted_id, "wanted_ingredient_name": ""}
	return {
		"guest_id": "gia", "dishes": [item], "drink_id": drink_id, "picky": wanted_id != "",
		"patience_max": 100.0, "patience_left": 75.0, "timed_out": false
	}


func _test_rating() -> void:
	print("— Оценки —")
	var calc := RatingCalculator.new(DataRegistry.dishes_by_id, DataRegistry.drinks_by_id, DataRegistry.guests_by_id)
	# Идеальный заказ
	var order := _fake_order("khinkali", "chacha")
	var cook := [{"choice_map": {"filling": "lamb"}, "chosen_ids": ["lamb"], "chosen_names": ["Баранина"], "timing": 1.0, "precision": 0.95}]
	var ev := calc.evaluate(order, cook, {"drink_id": "chacha", "pour_quality": 1.0}, 0)
	_check(int(ev["stars"]) == 5, "идеальный заказ даёт 5 звёзд (получено %d, composite %.2f)" % [int(ev["stars"]), float(ev["composite"])])
	_check(int(ev["tip"]) > 0, "за 5 звёзд есть чаевые")
	_check(int(ev["xp"]) == 9, "за 5 звёзд дают 9 опыта")
	# Не тот напиток
	var ev2 := calc.evaluate(order, cook, {"drink_id": "wine", "pour_quality": 1.0}, 0)
	_check(int(ev2["stars"]) <= 3, "неверный напиток снижает оценку до 3 звёзд и ниже (получено %d)" % int(ev2["stars"]))
	# Промах по капризу
	var order_picky := _fake_order("khinkali", "chacha", "filling", "lamb")
	var cook_wrong := [{"choice_map": {"filling": "mushrooms"}, "chosen_ids": ["mushrooms"], "chosen_names": ["Грибы"], "timing": 1.0, "precision": 1.0}]
	var ev3 := calc.evaluate(order_picky, cook_wrong, {"drink_id": "chacha", "pour_quality": 1.0}, 0)
	_check(int(ev3["stars"]) <= 4, "невыполненный каприз не даёт 5 звёзд (получено %d)" % int(ev3["stars"]))
	_check(int(ev3["wanted_matched"]) == 0, "промах по капризу зафиксирован")
	# Плохой таймер и аккуратность
	var cook_bad := [{"choice_map": {"filling": "cheese"}, "chosen_ids": ["cheese"], "chosen_names": ["Сыр"], "timing": 0.1, "precision": 0.3}]
	var ev4 := calc.evaluate(_fake_order("khinkali", "tarhunch"), cook_bad, {"drink_id": "wine", "pour_quality": 0.0}, 0)
	_check(int(ev4["stars"]) <= 2, "плохая готовка и не тот напиток дают 1–2 звезды (получено %d)" % int(ev4["stars"]))
	# Уют увеличивает чаевые
	var ev5 := calc.evaluate(order, cook, {"drink_id": "chacha", "pour_quality": 1.0}, 40)
	_check(int(ev5["tip"]) > int(ev["tip"]), "уют в зале повышает чаевые (%d > %d)" % [int(ev5["tip"]), int(ev["tip"])])
	# Цена растёт от ингредиентов
	var cook_cheap := [{"choice_map": {"filling": "cheese"}, "chosen_ids": ["cheese"], "chosen_names": ["Сыр"], "timing": 1.0, "precision": 1.0}]
	var order2 := _fake_order("khinkali", "chacha")
	var ev6 := calc.evaluate(order2, cook_cheap, {"drink_id": "chacha", "pour_quality": 1.0}, 0)
	_check(int(ev6["total_base"]) < int(ev["total_base"]), "дорогой ингредиент увеличивает счёт (%d < %d)" % [int(ev6["total_base"]), int(ev["total_base"])])


func _test_state_save() -> void:
	print("— Состояние и сохранение —")
	GameState.start_new_game("Тестовый Ресторан")
	_check(GameState.restaurant_name == "Тестовый Ресторан", "название сохранено в состоянии")
	_check(GameState.money == 0, "старт с нуля денег")
	_check(GameState.unlocked_dishes.size() == 2, "на старте открыты 2 блюда (сейчас %d)" % GameState.unlocked_dishes.size())
	_check(GameState.get_decor_level("wallpaper") == 0, "стартовые обои — уровень 0")
	# Генерация заказов
	GameState.guests_served = 0
	var first := GameState.generate_order()
	_check(first["dishes"].size() == 1, "первый заказ из одного блюда")
	_check(GameState.unlocked_dishes.has(first["dishes"][0]["dish_id"]), "в заказе только открытое блюдо")
	_check(DataRegistry.drinks_by_id.has(first["drink_id"]), "в заказе есть напиток")
	# Открываем блюда и проверяем капризы/два блюда
	GameState.unlocked_dishes = DataRegistry.get_dishes_unlocked_at(6)
	GameState.restaurant_level = 6
	GameState.xp = 105
	GameState.guests_served = 20
	var two := 0
	var picky := 0
	for i in range(120):
		var o := GameState.generate_order()
		if o["dishes"].size() == 2: two += 1
		if bool(o["picky"]): picky += 1
	_check(two > 15, "на высоком уровне бывают заказы из двух блюд (%d из 120)" % two)
	_check(picky > 10, "на высоком уровне бывают капризы (%d из 120)" % picky)
	# Покупка декора
	GameState.restaurant_level = 1
	GameState.money = 200
	var item0: DecorItemData = DataRegistry.get_decor_item("furniture", 0)
	var item1: DecorItemData = DataRegistry.get_decor_item("furniture", 1)
	var item2: DecorItemData = DataRegistry.get_decor_item("furniture", 2)
	_check(not GameState.can_buy_decor(item2), "нельзя купить уровень 2, не купив уровень 1")
	_check(GameState.buy_decor(item1), "покупка уровня 1 за 120 ₽")
	_check(GameState.money == 80, "деньги списаны (осталось %d)" % GameState.money)
	_check(GameState.get_decor_level("furniture") == 1, "уровень категории обновился")
	_check(GameState.get_total_comfort() > 0, "уют увеличился")
	_check(not GameState.buy_decor(item2), "на уровень 2 не хватает денег")
	# Завершение заказа и уровень
	GameState.start_new_game("Растущий Ресторан")
	GameState.begin_order()
	var calc := RatingCalculator.new(DataRegistry.dishes_by_id, DataRegistry.drinks_by_id, DataRegistry.guests_by_id)
	var order := GameState.active_order
	var cook_res: Array = []
	for item in order["dishes"]:
		var d: DishData = DataRegistry.get_dish(item["dish_id"])
		var group: Dictionary = d.ingredient_groups[0]
		var opt: Dictionary = group["options"][0]
		cook_res.append({"choice_map": {str(group["id"]): str(opt["id"])}, "chosen_ids": [str(opt["id"])], "chosen_names": [str(opt["name"])], "timing": 1.0, "precision": 0.95})
	var ev := calc.evaluate(order, cook_res, {"drink_id": str(order["drink_id"]), "pour_quality": 1.0}, 0)
	var old_money := GameState.money
	var fin := GameState.complete_order(ev)
	_check(GameState.money == old_money + int(fin["total"]), "деньги начислены после подачи")
	_check(GameState.guests_served == 1, "счётчик обслуженных гостей увеличился")
	_check(GameState.active_order.is_empty(), "активный заказ очищен")
	_check(GameState.xp > 0, "опыт начислен")
	_check(not GameState.pending_toast.is_empty(), "для зала подготовлено сообщение о заработке")
	# Сохранение и загрузка
	var saved_money := GameState.money
	var saved_name := GameState.restaurant_name
	GameState.xp = 12
	GameState.restaurant_level = GameState.level_for_xp(12)
	GameState._unlock_for_level(2)
	GameState.money = 555
	GameState.buy_decor(DataRegistry.get_decor_item("curtains", 1))
	GameState.save_game()
	GameState.reset_progress(false)
	_check(GameState.money == 0, "сброс состояния работает")
	_check(GameState.load_game(), "загрузка сохранения работает")
	_check(GameState.restaurant_name == saved_name, "название восстановлено")
	_check(GameState.money == 555 - 90, "деньги восстановлены (%d)" % GameState.money)
	_check(GameState.get_decor_level("curtains") == 1, "купленный декор восстановлен")
	_check(GameState.restaurant_level == 2, "уровень восстановлен")
	_check(GameState.unlocked_dishes.has("kharcho"), "харчо открыто на 2 уровне")
	_check(GameState.sound_on == true, "настройка звука сохранена")
	GameState.toggle_sound()
	_check(GameState.sound_on == false, "звук выключается")
	GameState.toggle_sound()
	_check(GameState.sound_on == true, "звук включается обратно")


func _new_mg(mg: MinigameBase, dish_id: String, wanted_group: String = "", wanted_id: String = "") -> Array:
	var sink: Array = []
	GameState.start_new_game("Кухня-тест")
	var order: Dictionary = GameState.generate_order()
	# Для теста подменяем заказ на нужное блюдо
	var item := {"dish_id": dish_id, "wanted_group_id": wanted_group, "wanted_ingredient": wanted_id, "wanted_ingredient_name": "Баранина" if wanted_id == "lamb" else "", "wanted_group_prompt": ""}
	order["dishes"] = [item]
	GameState.active_order = order
	mg.dish = DataRegistry.get_dish(dish_id)
	mg.order_item = item
	mg.order = order
	mg.finished.connect(func(res: Dictionary) -> void: sink.append(res))
	add_child(mg)
	return sink


func _test_minigames() -> void:
	print("— Мини-игра «Хинкали» —")
	var kh := KhinkaliMinigame.new()
	var sink := await _new_mg(kh, "khinkali")
	await get_tree().process_frame
	_check(kh._phase == "roll", "хинкали начинается с раскатки теста")
	kh._pointer_down(Vector2(200, 380))
	kh._pointer_move(Vector2(640, 380))
	kh._pointer_move(Vector2(160, 380))
	kh._pointer_up(Vector2(160, 380))
	_check(kh._roll_progress >= 1.0, "тесто раскатывается движениями пальца")
	kh._tick(0.7)
	_check(kh._phase == "choose", "после раскатки — выбор начинки")
	var cards := kh._filling_card_rects()
	kh._pointer_down(cards[0].get_center())
	_check(kh._phase == "fill", "после выбора начинки — раскладка по кружочкам")
	for i in range(4):
		kh._pointer_down(kh.CIRCLE_CENTERS[i])
	_check(kh._fill_done_delay > 0.0, "начинка разложена по всем кружочкам")
	kh._tick(0.7)
	_check(kh._phase == "pinch", "после раскладки — защипывание")
	var quality_sum := 0.0
	for d in range(4):
		var c: Vector2 = kh.PINCH_CENTER
		var R: float = kh.PINCH_RIM
		var a0 := -PI * 0.5
		kh._pointer_down(c + Vector2(cos(a0), sin(a0)) * R)
		for k in range(1, 82):
			var a := a0 + k * 0.085
			kh._pointer_move(c + Vector2(cos(a), sin(a)) * (R + 6.0 * sin(k * 0.5)))
		kh._pointer_up(c + Vector2(0, R))
		_check(kh._pinch_qualities.size() == d + 1, "хинкали №%d защипнута (аккуратность %d%%)" % [d + 1, int(round(kh._pinch_last_quality * 100.0))])
		kh._tick(0.95)
	if not kh._pinch_qualities.is_empty():
		for q in kh._pinch_qualities: quality_sum += float(q)
		_check(quality_sum / kh._pinch_qualities.size() > 0.75, "аккуратное ведение по кругу даёт высокое качество")
	_check(kh._phase == "boil_drop", "после защипов — бросаем в кипяток")
	for i in range(4):
		kh._pointer_down(kh.DUMB_POS[i])
		kh._pointer_move(kh.POT_DROP_CENTER)
		kh._pointer_up(kh.POT_DROP_CENTER)
	_check(kh._in_pot.count(true) == 4, "все 4 хинкали в кастрюле")
	kh._tick(0.7)
	_check(kh._phase == "boil_timer", "таймер варки запущен")
	kh._tick(7.8)
	kh._pointer_down(kh.TAKE_RECT.get_center())
	kh._pointer_up(kh.TAKE_RECT.get_center())
	_check(kh._phase == "pepper", "шумовка вовремя вылавливает хинкали")
	_check(kh._timing_quality > 0.95, "идеальная зона таймера даёт 100%% (сейчас %d%%)" % int(round(kh._timing_quality * 100.0)))
	kh._pointer_down(Vector2(340, 300))
	kh._pointer_move(Vector2(640, 320))
	kh._pointer_move(Vector2(340, 310))
	kh._pointer_move(Vector2(640, 300))
	kh._pointer_up(Vector2(640, 300))
	_check(kh._phase == "serve", "перец и зелень добавляются движением пальца")
	kh._pointer_down(kh.SERVE_RECT.get_center())
	_check(sink.size() == 1, "хинкали поданы — мини-игра завершилась")
	if sink.size() == 1:
		var r0: Dictionary = sink[0]
		_check(r0["choice_map"]["filling"] == "lamb", "выбранная начинка попала в результат")
		_check(float(r0["timing"]) > 0.95, "результат таймера передан в оценку")
		_check(float(r0["precision"]) > 0.7, "результат защипов передан в оценку")
	kh.queue_free()
	await get_tree().process_frame

	print("— Мини-игра «Хачапури по-аджарски» —")
	var hp := HachapuriMinigame.new()
	sink = await _new_mg(hp, "khachapuri_adjar")
	await get_tree().process_frame
	_check(hp._shape == "boat", "аджарское хачапури — лодочка")
	hp._pointer_down(hp.DOUGH_C + Vector2(170, 0))
	for k in range(1, 120):
		var a := k * 0.18
		hp._pointer_move(hp.DOUGH_C + Vector2(cos(a) * 170.0, sin(a) * 170.0))
	_check(hp._knead_progress >= 1.0, "тесто замешивается круговыми движениями")
	hp._tick(0.7)
	_check(hp._phase == "choose", "после замеса — выбор сыра")
	var hp_cards := hp._option_cards()
	hp._pointer_down(hp_cards[2].get_center())
	hp._tick(0.5)
	_check(hp._phase == "shape", "после выбора сыра — лепка лодочки")
	hp._pointer_down(hp._path[0])
	for pt in hp._path:
		hp._pointer_move(pt)
	_check(hp._shape_quality > 0.85, "ровное ведение по пунктиру даёт высокую аккуратность (%d%%)" % int(round(hp._shape_quality * 100.0)))
	hp._tick(0.8)
	_check(hp._phase == "bake", "после лепки — печь и таймер")
	hp._tick(8.2)
	hp._pointer_down(hp.TAKE_RECT.get_center())
	hp._pointer_up(hp.TAKE_RECT.get_center())
	_check(hp._phase == "toppings", "после печи — масло и яйцо")
	_check(hp._timing_quality > 0.95, "печь вовремя — 100%%")
	var hp_chips := hp._chip_rects()
	for key in ["butter", "egg"]:
		hp._pointer_down(hp_chips[key].get_center())
		hp._pointer_move(hp.TARGET_C)
		hp._pointer_up(hp.TARGET_C)
	_check(hp._butter_added and hp._egg_added, "масло и яйцо добавлены перетаскиванием")
	hp._tick(0.7)
	_check(hp._phase == "serve", "хачапури готово к подаче")
	hp._pointer_down(hp.SERVE_RECT.get_center())
	_check(sink.size() == 1, "аджарское хачапури подано")
	if sink.size() == 1:
		_check(sink[0]["choice_map"]["cheese"] == "cheese_mix", "выбранный сыр попал в результат")
	hp.queue_free()
	await get_tree().process_frame

	print("— Мини-игра «Хачапури по-имеретински» —")
	var hr := HachapuriMinigame.new()
	sink = await _new_mg(hr, "khachapuri_imeruli")
	await get_tree().process_frame
	_check(hr._shape == "round", "имеретинское хачапури — круглая лепёшка")
	hr._pointer_down(hr.DOUGH_C + Vector2(170, 0))
	for k in range(1, 120):
		var a2 := k * 0.18
		hr._pointer_move(hr.DOUGH_C + Vector2(cos(a2) * 170.0, sin(a2) * 170.0))
	hr._tick(0.7)
	var hr_cards := hr._option_cards()
	hr._pointer_down(hr_cards[1].get_center())
	hr._tick(0.5)
	hr._pointer_down(hr._path[0])
	for pt in hr._path:
		hr._pointer_move(pt)
	_check(hr._shape_quality > 0.85, "круглая лепёшка формируется по кругу (%d%%)" % int(round(hr._shape_quality * 100.0)))
	hr._tick(0.8)
	_check(hr._phase == "bake", "круглая лепёшка отправлена в печь")
	hr._tick(8.5)
	hr._pointer_down(hr.TAKE_RECT.get_center())
	hr._pointer_up(hr.TAKE_RECT.get_center())
	_check(hr._phase == "toppings", "круглую лепёшку осталось смазать маслом")
	var hr_chips := hr._chip_rects()
	hr._pointer_down(hr_chips["butter"].get_center())
	hr._pointer_move(hr.TARGET_C)
	hr._pointer_up(hr.TARGET_C)
	hr._tick(0.7)
	_check(hr._phase == "serve", "круглое хачапури готово к подаче")
	hr._pointer_down(hr.SERVE_RECT.get_center())
	_check(sink.size() == 1, "имеретинское хачапури подано")
	hr.queue_free()
	await get_tree().process_frame

	# — Харчо и лобио
	for dish_id in ["kharcho", "lobio"]:
		print("— Мини-игра «%s» —" % ("Харчо" if dish_id == "kharcho" else "Лобио"))
		var pd := PotDishMinigame.new()
		sink = await _new_mg(pd, dish_id)
		await get_tree().process_frame
		_check(pd._phase == "choose", "начинается с выбора ингредиентов")
		for g in range(pd._choose_groups.size()):
			var cds := pd._cards
			pd._pointer_down(cds[0].get_center())
			pd._tick(0.05)
		_check(pd._phase == "add", "после выбора — закладка продуктов по порядку")
		var chips := pd._chip_rects()
		# неправильный порядок не принимается
		pd._pointer_down(chips[1].get_center())
		_check(pd._drag_index == -1, "продукт не по порядку не берётся")
		for i in range(chips.size()):
			pd._pointer_down(pd._chip_rects()[i].get_center())
			pd._pointer_move(pd.POT_C)
			pd._pointer_up(pd.POT_C)
		_check(pd._add_index == pd._sequence.size(), "все продукты добавлены по порядку")
		pd._tick(0.7)
		_check(pd._phase == "action", "после закладки — помешивание/толочка")
		if dish_id == "kharcho":
			pd._pointer_down(pd.POT_C + Vector2(128, 0))
			for k in range(1, 130):
				var a3 := k * 0.13
				pd._pointer_move(pd.POT_C + Vector2(cos(a3) * 128.0, sin(a3) * 128.0))
			_check(pd._action_done_delay > 0.0, "харчо перемешано круговыми движениями (качество %d%%)" % int(round(pd._action_quality * 100.0)))
		else:
			for k in range(12):
				pd._pointer_down(pd.POT_C + Vector2(0, -10))
			_check(pd._action_done_delay > 0.0, "лобио потолчено 12 нажатиями")
		pd._tick(0.7)
		_check(pd._phase == "timer", "таймер готовки запущен")
		pd._tick(7.6)
		pd._pointer_down(pd.FIRE_RECT.get_center())
		pd._pointer_up(pd.FIRE_RECT.get_center())
		_check(pd._phase == "serve", "блюдо снято с огня")
		pd._pointer_down(pd.SERVE_RECT.get_center())
		_check(sink.size() == 1, "%s подано" % dish_id)
		if sink.size() == 1:
			_check(sink[0]["choice_map"].size() == 2, "оба выбора ингредиентов попали в результат")
		pd.queue_free()
		await get_tree().process_frame

	print("— Мини-игра «Пхали» —")
	var pk := PkhaliMinigame.new()
	sink = await _new_mg(pk, "pkhali")
	await get_tree().process_frame
	for g in range(pk._choose_groups.size()):
		pk._pointer_down(pk._cards[0].get_center())
		pk._tick(0.05)
	_check(pk._phase == "chop", "после выбора — рубка основы")
	pk._pointer_down(Vector2(200, 430))
	pk._pointer_move(Vector2(600, 430))
	pk._pointer_move(Vector2(200, 430))
	pk._pointer_move(Vector2(600, 430))
	pk._pointer_up(Vector2(600, 430))
	_check(pk._chop_progress >= 1.0, "основа нарублена движениями ножа")
	pk._tick(0.7)
	_check(pk._phase == "roll", "после рубки — лепка шариков")
	for b in range(3):
		pk._pointer_down(pk.ROLL_C + Vector2(100, 0))
		for k in range(1, 52):
			var a4 := k * 0.13
			pk._pointer_move(pk.ROLL_C + Vector2(cos(a4) * 100.0, sin(a4) * 100.0))
		pk._pointer_up(pk.ROLL_C + Vector2(100, 0))
		pk._tick(0.75)
	_check(pk._balls_done == 3, "скатано 3 шарика")
	_check(pk._phase == "garnish", "после шариков — украшение гранатом")
	pk._pointer_down(pk.GARNISH_CHIP.get_center())
	pk._pointer_move(Vector2(392, 420))
	pk._pointer_up(Vector2(392, 420))
	pk._tick(0.75)
	_check(pk._phase == "serve", "пхали готово к подаче")
	pk._pointer_down(pk.SERVE_RECT.get_center())
	_check(sink.size() == 1, "пхали подано")
	if sink.size() == 1:
		_check(float(sink[0]["timing"]) == 1.0, "у холодной закуски таймер не требуется")
		_check(float(sink[0]["precision"]) > 0.7, "аккуратность пхали высокая")
	pk.queue_free()
	await get_tree().process_frame

	print("— Мини-игра «Напитки» —")
	for drink_id in ["wine", "chacha", "tarhunch"]:
		var dr := DrinkMinigame.new()
		GameState.start_new_game("Напитки-тест")
		var order_d: Dictionary = GameState.generate_order()
		order_d["drink_id"] = drink_id
		GameState.active_order = order_d
		dr.dish = DataRegistry.get_dish("khinkali")
		dr.order = order_d
		var sink_d: Array = []
		dr.finished.connect(func(res: Dictionary) -> void: sink_d.append(res))
		add_child(dr)
		await get_tree().process_frame
		var idx := 0
		for i in range(dr._bottles.size()):
			if dr._bottles[i].id == drink_id: idx = i
		dr._pointer_down(dr._card_rects[idx].get_center())
		_check(dr.chosen_id == drink_id, "выбрана бутылка %s" % drink_id)
		dr._pointer_down(dr.HOLD_RECT.get_center())
		dr._tick(1.95)
		dr._pointer_up(dr.HOLD_RECT.get_center())
		_check(dr.fill >= dr.TARGET_LO and dr.fill <= dr.TARGET_HI, "налито в зелёную зону (%d%%)" % int(round(dr.fill * 100.0)))
		dr._pointer_down(dr.SERVE_RECT.get_center())
		_check(sink_d.size() == 1, "напиток %s подан" % drink_id)
		if sink_d.size() == 1:
			_check(bool(sink_d[0]["correct"]) and float(sink_d[0]["pour_quality"]) > 0.99, "напиток и качество налива верны")
		dr.queue_free()
		await get_tree().process_frame
	# Неверный напиток
	var dr2 := DrinkMinigame.new()
	GameState.start_new_game("Напитки-тест-2")
	var od2: Dictionary = GameState.generate_order()
	od2["drink_id"] = "wine"
	GameState.active_order = od2
	dr2.dish = DataRegistry.get_dish("khinkali")
	dr2.order = od2
	var sink_d2: Array = []
	dr2.finished.connect(func(res: Dictionary) -> void: sink_d2.append(res))
	add_child(dr2)
	await get_tree().process_frame
	var wrong_idx := 0
	for i in range(dr2._bottles.size()):
		if dr2._bottles[i].id != "wine":
			wrong_idx = i
			break
	dr2._pointer_down(dr2._card_rects[wrong_idx].get_center())
	dr2._pointer_down(dr2.HOLD_RECT.get_center())
	dr2._tick(1.95)
	dr2._pointer_up(dr2.HOLD_RECT.get_center())
	dr2._pointer_down(dr2.SERVE_RECT.get_center())
	_check(sink_d2.size() == 1 and not bool(sink_d2[0]["correct"]), "ошибочный напиток фиксируется как неверный")
	dr2.queue_free()
	await get_tree().process_frame


func _test_kitchen_flow() -> void:
	print("— Полный цикл кухни —")
	GameState.start_new_game("Цикл кухни")
	GameState.begin_order()
	GameState.active_order["dishes"] = [
		{"dish_id": "khinkali", "wanted_group_id": "", "wanted_ingredient": "", "wanted_ingredient_name": "", "wanted_group_prompt": ""},
		{"dish_id": "khachapuri_adjar", "wanted_group_id": "", "wanted_ingredient": "", "wanted_ingredient_name": "", "wanted_group_prompt": ""}
	]
	GameState.active_order["drink_id"] = "wine"
	GameState.active_order["picky"] = false
	GameState.active_order["patience_left"] = float(GameState.active_order["patience_max"]) * 0.8
	var kit = load("res://scenes/kitchen.tscn").instantiate()
	add_child(kit)
	await get_tree().process_frame
	await get_tree().process_frame
	kit._on_start_cooking()
	await get_tree().process_frame
	await get_tree().process_frame
	var mg1 = kit._current_minigame
	_check(mg1 is KhinkaliMinigame, "первой запускается мини-игра «Хинкали»")
	if mg1 != null:
		mg1.finished.emit({"dish_id": "khinkali", "choice_map": {"filling": "lamb"}, "chosen_ids": ["lamb"], "chosen_names": ["Баранина"], "timing": 0.96, "precision": 0.92})
	await get_tree().process_frame
	await get_tree().process_frame
	await get_tree().process_frame
	var mg2 = kit._current_minigame
	_check(mg2 is HachapuriMinigame, "второй запускается мини-игра «Хачапури по-аджарски»")
	if mg2 != null:
		mg2.finished.emit({"dish_id": "khachapuri_adjar", "choice_map": {"cheese": "cheese_mix"}, "chosen_ids": ["cheese_mix"], "chosen_names": ["Смесь сыров"], "timing": 0.94, "precision": 0.9})
	await get_tree().process_frame
	await get_tree().process_frame
	await get_tree().process_frame
	var mg3 = kit._current_minigame
	_check(mg3 is DrinkMinigame, "после блюд запускается налив напитка")
	if mg3 != null:
		mg3.finished.emit({"drink_id": "wine", "fill": 0.75, "pour_quality": 1.0, "correct": true})
	await get_tree().process_frame
	await get_tree().process_frame
	await get_tree().process_frame
	_check(kit._serve_shown, "после напитка появляется экран «Заказ готов!»")
	var money_before := GameState.money
	kit._on_serve_pressed()
	await get_tree().process_frame
	await get_tree().process_frame
	_check(kit._rating_shown, "после подачи показывается экран оценки")
	_check(GameState.money > money_before, "деньги начислены после подачи (%d -> %d)" % [money_before, GameState.money])
	_check(GameState.active_order.is_empty(), "активный заказ закрыт")
	_check(not GameState.pending_toast.is_empty(), "для зала подготовлено сообщение о заработке")
	kit.queue_free()
	await get_tree().process_frame
	# Таймаут на кухне
	GameState.start_new_game("Таймаут кухни")
	GameState.begin_order()
	var kit2 = load("res://scenes/kitchen.tscn").instantiate()
	add_child(kit2)
	await get_tree().process_frame
	await get_tree().process_frame
	kit2._on_order_timed_out()
	await get_tree().process_frame
	_check(kit2._timeout_shown, "при нулевом терпении показывается экран «Гость не дождался»")
	kit2.queue_free()
	await get_tree().process_frame


func _test_screens() -> void:
	print("— Экраны —")
	GameState.start_new_game("Экранный Тест")
	# Меню
	var menu_scene: PackedScene = load("res://scenes/menu.tscn")
	_check(menu_scene != null, "сцена меню загружается")
	var menu = menu_scene.instantiate()
	add_child(menu)
	await get_tree().process_frame
	await get_tree().process_frame
	_check(menu.get_child_count() > 0, "меню построило интерфейс")
	menu.queue_free()
	await get_tree().process_frame
	# Ресторан
	var rest_scene: PackedScene = load("res://scenes/restaurant.tscn")
	_check(rest_scene != null, "сцена ресторана загружается")
	var rest = rest_scene.instantiate()
	add_child(rest)
	await get_tree().process_frame
	await get_tree().process_frame
	rest._spawn_guest()
	await get_tree().process_frame
	_check(not GameState.active_order.is_empty(), "в ресторане появляется гость с заказом")
	rest._on_upgrade_pressed()
	await get_tree().process_frame
	_check(rest._modal_open, "магазин улучшений открывается")
	# Закрываем магазин
	for ch in rest.get_children():
		if ch is UpgradeShop:
			ch._on_close()
	await get_tree().process_frame
	_check(not rest._modal_open, "магазин улучшений закрывается и снимает паузу терпения")
	rest._on_recipes_pressed()
	await get_tree().process_frame
	for ch in rest.get_children():
		if ch is RecipesBook:
			ch._on_close()
	await get_tree().process_frame
	rest.queue_free()
	await get_tree().process_frame
	# Кухня
	var kit_scene: PackedScene = load("res://scenes/kitchen.tscn")
	_check(kit_scene != null, "сцена кухни загружается")
	GameState.start_new_game("Кухня-экран")
	GameState.begin_order()
	var kit = kit_scene.instantiate()
	add_child(kit)
	await get_tree().process_frame
	await get_tree().process_frame
	_check(kit._intro_patience != null, "экран кухни показывает заказ гостя")
	kit._on_start_cooking()
	await get_tree().process_frame
	await get_tree().process_frame
	_check(kit._current_minigame != null, "после «Начать готовку» запускается первая мини-игра")
	kit._on_serve_pressed()
	# Принудительно завершим заказ, чтобы проверить экран оценки
	kit.queue_free()
	await get_tree().process_frame
