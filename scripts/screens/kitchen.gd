extends Control
## Экран кухни: принимает заказ, запускает мини-игры по очереди, затем налив
## напитка, подачу, подсчёт оценки и показ результата.

var _order: Dictionary = {}
var _cook_results: Array = []
var _drink_result: Dictionary = {}
var _current_dish_index := 0
var _current_minigame: MinigameBase = null
var _stage_root: Control
var _overlay_root: Control
var _intro_patience: ProgressBar
var _intro_name := ""
var _timeout_shown := false
var _rating_shown := false
var _serve_shown := false


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	UiKit.apply_theme(self)
	_order = GameState.active_order
	if _order.is_empty():
		# Заказа нет — возвращаемся в зал.
		call_deferred("_go_to_hall")
		return
	# Фон кухни
	var bg := TextureRect.new()
	bg.texture = UiKit.texture("res://art/ui/kitchen_bg.png")
	bg.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	bg.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	bg.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(bg)
	var dim := ColorRect.new()
	dim.color = Color(0.1, 0.06, 0.04, 0.42)
	dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	dim.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(dim)
	_stage_root = Control.new()
	_stage_root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_stage_root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_stage_root)
	_overlay_root = Control.new()
	_overlay_root.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_overlay_root.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_overlay_root)
	GameState.order_timed_out.connect(_on_order_timed_out)
	AudioManager.ensure_music()
	_show_intro()


func _process(_delta: float) -> void:
	if _intro_patience != null and is_instance_valid(_intro_patience) and not GameState.active_order.is_empty():
		var r := GameState.order_patience_ratio()
		_intro_patience.value = r * 100.0
		var col := Color("#5e8c3a") if r > 0.5 else (Color("#e0a12e") if r > 0.25 else Color("#c84a36"))
		_intro_patience.add_theme_stylebox_override("fill", UiKit.make_stylebox(col, col.darkened(0.25), 2, 8, 0, 0, 0))


func _clear_stage() -> void:
	_intro_patience = null
	for c in _stage_root.get_children():
		c.queue_free()


func _make_bar(value: float, color: Color, height: float = 20.0) -> ProgressBar:
	var pb := ProgressBar.new()
	pb.min_value = 0.0
	pb.max_value = 100.0
	pb.value = value * 100.0
	pb.show_percentage = false
	pb.custom_minimum_size = Vector2(0, height)
	pb.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	pb.add_theme_stylebox_override("background", UiKit.make_stylebox(Color("#dcc9a8"), UiKit.INK, 3, 9, 0, 0, 0))
	pb.add_theme_stylebox_override("fill", UiKit.make_stylebox(color, color.darkened(0.25), 2, 8, 0, 0, 0))
	pb.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return pb


func _wrap_label(text: String, size_px: int = 24, color: Color = UiKit.INK, title_font: bool = false) -> Label:
	var l := UiKit.make_label(text, size_px, color, title_font)
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	return l


# ---------------------------------------------------------------- вступление (заказ)

func _show_intro() -> void:
	_clear_stage()
	_serve_shown = false
	var center := CenterContainer.new()
	center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	center.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_stage_root.add_child(center)
	var panel := UiKit.make_panel(Color("#fff3da"), UiKit.INK, 26, 28, 18, 10)
	panel.custom_minimum_size = Vector2(1180, 640)
	center.add_child(panel)
	var root := VBoxContainer.new()
	root.add_theme_constant_override("separation", 10)
	panel.add_child(root)

	# Заголовок и терпение
	var head := HBoxContainer.new()
	head.add_theme_constant_override("separation", 16)
	root.add_child(head)
	var title := UiKit.make_title_label("Заказ гостя", 42)
	head.add_child(title)
	head.add_child(UiKit.make_spacer(true))
	var pat_lbl := UiKit.make_label("Терпение:", 26, UiKit.INK_SOFT)
	head.add_child(pat_lbl)
	_intro_patience = _make_bar(GameState.order_patience_ratio(), Color("#5e8c3a"), 24.0)
	_intro_patience.custom_minimum_size = Vector2(300, 24)
	_intro_patience.size_flags_horizontal = Control.SIZE_SHRINK_END
	head.add_child(_intro_patience)

	var body := HBoxContainer.new()
	body.add_theme_constant_override("separation", 24)
	body.size_flags_vertical = Control.SIZE_EXPAND_FILL
	root.add_child(body)

	# Левая колонка — посетитель
	var left := VBoxContainer.new()
	left.custom_minimum_size = Vector2(290, 0)
	left.add_theme_constant_override("separation", 6)
	body.add_child(left)
	var guest: GuestData = DataRegistry.get_guest(str(_order.get("guest_id", "")))
	var portrait := UiKit.make_texture("res://art/guests/%s_neutral.png" % (guest.sprite_prefix if guest != null else "gia"))
	portrait.custom_minimum_size = Vector2(260, 300)
	portrait.size_flags_vertical = Control.SIZE_EXPAND_FILL
	left.add_child(portrait)
	left.add_child(UiKit.make_label(guest.display_name if guest != null else "Гость", 34, UiKit.INK, true, HORIZONTAL_ALIGNMENT_CENTER))
	left.add_child(UiKit.make_label(guest.subtitle if guest != null else "", 24, UiKit.INK_SOFT, false, HORIZONTAL_ALIGNMENT_CENTER))
	var quote := UiKit.make_label("«" + (guest.greeting if guest != null else "Накормите меня!") + "»", 23, UiKit.INK_SOFT, false, HORIZONTAL_ALIGNMENT_CENTER)
	quote.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	quote.custom_minimum_size = Vector2(280, 0)
	left.add_child(quote)

	# Правая колонка — состав заказа
	var right := VBoxContainer.new()
	right.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	right.add_theme_constant_override("separation", 10)
	body.add_child(right)
	right.add_child(UiKit.make_label("Гость хочет:", 28, UiKit.INK, true))
	for item in _order.get("dishes", []):
		var dish: DishData = DataRegistry.get_dish(str(item.get("dish_id", "")))
		if dish == null:
			continue
		var card := UiKit.make_panel(Color("#fffaf0"), UiKit.INK, 18, 14, 8, 0)
		right.add_child(card)
		var ch := HBoxContainer.new()
		ch.add_theme_constant_override("separation", 14)
		card.add_child(ch)
		var icon := UiKit.make_texture(dish.icon_path)
		icon.custom_minimum_size = Vector2(104, 104)
		icon.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		ch.add_child(icon)
		var v := VBoxContainer.new()
		v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		v.add_theme_constant_override("separation", 2)
		ch.add_child(v)
		v.add_child(UiKit.make_label(dish.display_name, 32, UiKit.INK, true))
		var sub := _wrap_label(dish.description, 22, UiKit.INK_SOFT)
		sub.max_lines_visible = 2
		v.add_child(sub)
		var wanted := str(item.get("wanted_ingredient_name", ""))
		if wanted != "":
			var want_phrase := str(item.get("wanted_ingredient_caprice", ""))
			if want_phrase == "":
				want_phrase = DataRegistry.caprice_phrase(wanted)
			var cap := _wrap_label("Каприз гостя: %s!" % want_phrase, 25, UiKit.WINE, true)
			v.add_child(cap)
		else:
			var names: Array = []
			if not dish.ingredient_groups.is_empty():
				var g: Dictionary = dish.ingredient_groups[0]
				for opt in g.get("options", []):
					names.append(str(opt.get("name", "")))
			if not names.is_empty():
				v.add_child(_wrap_label("На выбор: " + ", ".join(names), 21, Color("#7a5a3a")))
	# Напиток
	var drink: DrinkData = DataRegistry.get_drink(str(_order.get("drink_id", "")))
	var dcard := UiKit.make_panel(Color("#fffaf0"), UiKit.INK, 18, 14, 8, 0)
	right.add_child(dcard)
	var dh := HBoxContainer.new()
	dh.add_theme_constant_override("separation", 14)
	dcard.add_child(dh)
	if drink != null:
		var di := UiKit.make_texture(drink.icon_path)
		di.custom_minimum_size = Vector2(82, 100)
		di.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		dh.add_child(di)
		var dv := VBoxContainer.new()
		dv.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		dv.add_theme_constant_override("separation", 2)
		dh.add_child(dv)
		dv.add_child(UiKit.make_label("Напиток: %s" % drink.display_name, 30, UiKit.INK, true))
		dv.add_child(_wrap_label("Подаётся в: %s. Налейте его в подходящий сосуд." % drink.vessel_name, 23, UiKit.INK_SOFT))
	# Подсказка
	right.add_child(_wrap_label("Готовьте пальцем: перетаскивайте, нажимайте, ведите по кругу и следите за таймером. Терпение гостя уже идёт — не мешкайте!", 22, UiKit.INK_SOFT))

	var bottom := HBoxContainer.new()
	bottom.alignment = BoxContainer.ALIGNMENT_CENTER
	root.add_child(bottom)
	var start_btn := UiKit.make_button("Начать готовку!", UiKit.GREEN, 34, Vector2(360, 70))
	start_btn.pressed.connect(_on_start_cooking)
	bottom.add_child(start_btn)


func _on_start_cooking() -> void:
	AudioManager.play_sfx("click", -3.0)
	_cook_results.clear()
	_drink_result = {}
	_current_dish_index = 0
	_start_dish(0)


# ---------------------------------------------------------------- запуск мини-игр

func _start_dish(index: int) -> void:
	_clear_stage()
	_current_dish_index = index
	var dishes: Array = _order.get("dishes", [])
	if index >= dishes.size():
		_start_drink()
		return
	var item: Dictionary = dishes[index]
	var dish: DishData = DataRegistry.get_dish(str(item.get("dish_id", "")))
	if dish == null:
		_start_dish(index + 1)
		return
	var mg: MinigameBase = null
	match dish.flow_type:
		"khinkali":
			mg = KhinkaliMinigame.new()
		"hachapuri":
			mg = HachapuriMinigame.new()
		"pot":
			mg = PotDishMinigame.new()
		"pkhali":
			mg = PkhaliMinigame.new()
		_:
			push_warning("Неизвестный тип мини-игры: %s" % dish.flow_type)
			_start_dish(index + 1)
			return
	mg.dish = dish
	mg.order_item = item
	mg.order = _order
	mg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mg.finished.connect(_on_dish_finished.bind(index))
	_stage_root.add_child(mg)
	_current_minigame = mg


func _on_dish_finished(result: Dictionary, index: int) -> void:
	if _timeout_shown or _rating_shown:
		return
	# Сохраняем результат по индексу блюда (на случай нестандартного порядка).
	while _cook_results.size() <= index:
		_cook_results.append({})
	_cook_results[index] = result
	_current_minigame = null
	var dishes: Array = _order.get("dishes", [])
	if index + 1 < dishes.size():
		call_deferred("_start_dish", index + 1)
	else:
		call_deferred("_start_drink")


func _start_drink() -> void:
	_clear_stage()
	var mg := DrinkMinigame.new()
	# В шапке показываем иконку заказанного напитка (сам DrinkMinigame её и выставит).
	var dishes: Array = _order.get("dishes", [])
	if not dishes.is_empty():
		mg.dish = DataRegistry.get_dish(str(dishes[dishes.size() - 1].get("dish_id", "")))
	mg.order = _order
	mg.finished.connect(_on_drink_finished)
	mg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_stage_root.add_child(mg)
	_current_minigame = mg


func _on_drink_finished(result: Dictionary) -> void:
	if _timeout_shown or _rating_shown:
		return
	_drink_result = result
	_current_minigame = null
	call_deferred("_show_serve_summary")


# ---------------------------------------------------------------- подача заказа

func _show_serve_summary() -> void:
	if _serve_shown or _timeout_shown:
		return
	_serve_shown = true
	_clear_stage()
	var center := CenterContainer.new()
	center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	center.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_stage_root.add_child(center)
	var panel := UiKit.make_panel(Color("#fff3da"), UiKit.INK, 26, 28, 18, 10)
	panel.custom_minimum_size = Vector2(1100, 600)
	center.add_child(panel)
	var root := VBoxContainer.new()
	root.add_theme_constant_override("separation", 12)
	panel.add_child(root)
	root.add_child(UiKit.make_title_label("Заказ готов!", 42))
	root.add_child(_wrap_label("Проверьте, всё ли верно. После подачи гость поставит оценку и заплатит.", 24, UiKit.INK_SOFT))
	var body := HBoxContainer.new()
	body.add_theme_constant_override("separation", 24)
	body.size_flags_vertical = Control.SIZE_EXPAND_FILL
	root.add_child(body)
	# Гость
	var guest: GuestData = DataRegistry.get_guest(str(_order.get("guest_id", "")))
	var left := VBoxContainer.new()
	left.custom_minimum_size = Vector2(270, 0)
	body.add_child(left)
	var portrait := UiKit.make_texture("res://art/guests/%s_neutral.png" % (guest.sprite_prefix if guest != null else "gia"))
	portrait.custom_minimum_size = Vector2(240, 280)
	portrait.size_flags_vertical = Control.SIZE_EXPAND_FILL
	left.add_child(portrait)
	left.add_child(UiKit.make_label(guest.display_name if guest != null else "Гость", 32, UiKit.INK, true, HORIZONTAL_ALIGNMENT_CENTER))
	left.add_child(UiKit.make_label("с нетерпением ждёт заказ", 22, UiKit.INK_SOFT, false, HORIZONTAL_ALIGNMENT_CENTER))
	# Блюда и напиток
	var right := VBoxContainer.new()
	right.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	right.add_theme_constant_override("separation", 8)
	body.add_child(right)
	var dishes: Array = _order.get("dishes", [])
	for i in range(dishes.size()):
		var item: Dictionary = dishes[i]
		var dish: DishData = DataRegistry.get_dish(str(item.get("dish_id", "")))
		var res: Dictionary = _cook_results[i] if i < _cook_results.size() else {}
		if dish == null:
			continue
		var card := UiKit.make_panel(Color("#fffaf0"), UiKit.INK, 18, 14, 8, 0)
		right.add_child(card)
		var h := HBoxContainer.new()
		h.add_theme_constant_override("separation", 14)
		card.add_child(h)
		var icon := UiKit.make_texture(dish.icon_path)
		icon.custom_minimum_size = Vector2(96, 96)
		h.add_child(icon)
		var v := VBoxContainer.new()
		v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		v.add_theme_constant_override("separation", 2)
		h.add_child(v)
		v.add_child(UiKit.make_label(dish.display_name, 31, UiKit.INK, true))
		var chosen: Array = res.get("chosen_names", [])
		v.add_child(_wrap_label("Состав: " + (", ".join(chosen) if not chosen.is_empty() else "по-нашему"), 23, UiKit.INK_SOFT))
		var wanted := str(item.get("wanted_ingredient_name", ""))
		if wanted != "":
			var want_phrase := str(item.get("wanted_ingredient_caprice", ""))
			if want_phrase == "":
				want_phrase = DataRegistry.caprice_phrase(wanted)
			var has_wanted: bool = res.get("choice_map", {}).get(str(item.get("wanted_group_id", "")), "") == str(item.get("wanted_ingredient", ""))
			var cap_txt := "Каприз гостя (%s): %s" % [want_phrase, "выполнен!" if has_wanted else "ОЙ, не угадали!"]
			v.add_child(UiKit.make_label(cap_txt, 23, Color("#3f7a2e") if has_wanted else UiKit.RED, true))
	# Напиток
	var drink: DrinkData = DataRegistry.get_drink(str(_drink_result.get("drink_id", "")))
	var dcard := UiKit.make_panel(Color("#fffaf0"), UiKit.INK, 18, 14, 8, 0)
	right.add_child(dcard)
	var dh := HBoxContainer.new()
	dh.add_theme_constant_override("separation", 14)
	dcard.add_child(dh)
	if drink != null:
		var di := UiKit.make_texture(drink.icon_path)
		di.custom_minimum_size = Vector2(78, 96)
		dh.add_child(di)
		var dv := VBoxContainer.new()
		dv.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		dh.add_child(dv)
		dv.add_child(UiKit.make_label("Напиток: %s" % drink.display_name, 30, UiKit.INK, true))
		dv.add_child(_wrap_label("Налито: %d%% • %s" % [int(round(float(_drink_result.get("fill", 0.0)) * 100.0)), drink.vessel_name], 23, UiKit.INK_SOFT))
	else:
		dh.add_child(_wrap_label("Напиток не выбран", 26, UiKit.RED))
	right.add_child(_wrap_label("Если что-то пошло не так — гость честно скажет об этом в оценке. Ну что, подаём?", 22, UiKit.INK_SOFT))

	var bottom := HBoxContainer.new()
	bottom.alignment = BoxContainer.ALIGNMENT_CENTER
	root.add_child(bottom)
	var serve_btn := UiKit.make_button("Подать заказ!", UiKit.GREEN, 36, Vector2(360, 72))
	serve_btn.pressed.connect(_on_serve_pressed)
	bottom.add_child(serve_btn)


func _on_serve_pressed() -> void:
	if _rating_shown or _timeout_shown:
		return
	AudioManager.play_sfx("click", -3.0)
	var calc := RatingCalculator.new(DataRegistry.dishes_by_id, DataRegistry.drinks_by_id, DataRegistry.guests_by_id)
	var eval_result: Dictionary = calc.evaluate(_order, _cook_results, _drink_result, GameState.get_total_comfort())
	# Сохраняем скорость подачи до того, как заказ закроется.
	var final_eval: Dictionary = GameState.complete_order(eval_result)
	_show_rating(final_eval)


# ---------------------------------------------------------------- оценка

func _make_score_row(caption: String, value: float, color: Color) -> HBoxContainer:
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 12)
	var l := UiKit.make_label(caption, 24, UiKit.INK)
	l.custom_minimum_size = Vector2(236, 0)
	h.add_child(l)
	var bar := _make_bar(value, color, 22.0)
	bar.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	h.add_child(bar)
	var v := UiKit.make_label("%d%%" % int(round(value * 100.0)), 24, UiKit.INK, true, HORIZONTAL_ALIGNMENT_RIGHT)
	v.custom_minimum_size = Vector2(64, 0)
	h.add_child(v)
	return h


func _show_rating(eval_result: Dictionary) -> void:
	_rating_shown = true
	_serve_shown = false
	_stage_root.visible = false
	for c in _overlay_root.get_children():
		c.queue_free()
	var dim := ColorRect.new()
	dim.color = UiKit.DIM
	dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	dim.mouse_filter = Control.MOUSE_FILTER_STOP
	_overlay_root.add_child(dim)
	var center := CenterContainer.new()
	center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_overlay_root.add_child(center)
	var panel := UiKit.make_panel(Color("#fff3da"), UiKit.INK, 26, 26, 16, 12)
	panel.custom_minimum_size = Vector2(1140, 664)
	center.add_child(panel)
	var root := VBoxContainer.new()
	root.add_theme_constant_override("separation", 8)
	panel.add_child(root)

	var stars: int = int(eval_result.get("stars", 1))
	var guest: GuestData = DataRegistry.get_guest(str(eval_result.get("guest_id", "")))
	var head := HBoxContainer.new()
	root.add_child(head)
	head.add_child(UiKit.make_title_label("Оценка гостя", 40))
	head.add_child(UiKit.make_spacer(true))
	head.add_child(UiKit.make_label("+%d опыта" % int(eval_result.get("xp", 0)), 28, UiKit.WINE, true))

	var body := HBoxContainer.new()
	body.add_theme_constant_override("separation", 22)
	body.size_flags_vertical = Control.SIZE_EXPAND_FILL
	root.add_child(body)

	# Левая колонка
	var left := VBoxContainer.new()
	left.custom_minimum_size = Vector2(400, 0)
	left.add_theme_constant_override("separation", 5)
	body.add_child(left)
	var top := HBoxContainer.new()
	top.add_theme_constant_override("separation", 10)
	left.add_child(top)
	var mood := "happy" if stars >= 4 else ("neutral" if stars == 3 else "angry")
	var portrait := UiKit.make_texture("res://art/guests/%s_%s.png" % [(guest.sprite_prefix if guest != null else "gia"), mood])
	portrait.custom_minimum_size = Vector2(150, 190)
	top.add_child(portrait)
	var tv := VBoxContainer.new()
	tv.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	tv.add_theme_constant_override("separation", 4)
	top.add_child(tv)
	tv.add_child(UiKit.make_label(guest.display_name if guest != null else "Гость", 30, UiKit.INK, true))
	var comment := _wrap_label("«" + str(eval_result.get("guest_comment", "")) + "»", 23, UiKit.INK_SOFT)
	tv.add_child(comment)
	# Звёзды
	var star_row := HBoxContainer.new()
	star_row.alignment = BoxContainer.ALIGNMENT_CENTER
	star_row.add_theme_constant_override("separation", 4)
	tv.add_child(star_row)
	var star_nodes: Array[TextureRect] = []
	for i in range(5):
		var st := TextureRect.new()
		st.texture = UiKit.texture("res://art/ui_icons/star_empty.png")
		st.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
		st.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
		st.custom_minimum_size = Vector2(50, 50)
		st.pivot_offset = Vector2(25, 25)
		star_row.add_child(st)
		star_nodes.append(st)
	# Оплата
	var pay_panel := UiKit.make_panel(Color("#fffaf0"), UiKit.INK, 18, 18, 10, 0)
	pay_panel.size_flags_vertical = Control.SIZE_EXPAND_FILL
	left.add_child(pay_panel)
	var pv := VBoxContainer.new()
	pv.add_theme_constant_override("separation", 4)
	pay_panel.add_child(pv)
	var bill: int = int(eval_result.get("bill", 0))
	var tip: int = int(eval_result.get("tip", 0))
	var total: int = int(eval_result.get("total", 0))
	var base: int = int(eval_result.get("total_base", 0))
	pv.add_child(UiKit.make_label("Счёт: %s ₽ × %.2f = %s ₽" % [UiKit.format_money(base), float(eval_result.get("multiplier", 1.0)), UiKit.format_money(bill)], 25, UiKit.INK))
	pv.add_child(UiKit.make_label("Чаевые: +%s ₽" % UiKit.format_money(tip), 25, Color("#3f7a2e") if tip > 0 else UiKit.INK_SOFT))
	var total_row := HBoxContainer.new()
	total_row.add_theme_constant_override("separation", 8)
	pv.add_child(total_row)
	var coin := UiKit.make_texture("res://art/ui_icons/coin.png")
	coin.custom_minimum_size = Vector2(42, 42)
	coin.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	total_row.add_child(coin)
	total_row.add_child(UiKit.make_label("Итого: %s ₽" % UiKit.format_money(total), 38, UiKit.WINE, true))
	pv.add_child(UiKit.make_label("Уют зала даёт бонус к чаевым: +%d" % GameState.get_total_comfort() if int(eval_result.get("comfort", 0)) > 0 else "Покупайте декор в зале — чаевые вырастут!", 21, UiKit.INK_SOFT))

	# Правая колонка — расшифровка оценки
	var right := VBoxContainer.new()
	right.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	right.add_theme_constant_override("separation", 4)
	body.add_child(right)
	right.add_child(UiKit.make_label("Из чего сложилась оценка", 28, UiKit.INK, true))
	var sc: Dictionary = eval_result.get("scores", {})
	right.add_child(_make_score_row("Точность заказа", float(sc.get("accuracy", 0.0)), Color("#e07a2e")))
	right.add_child(_make_score_row("Вкус и ингредиенты", float(sc.get("taste", 0.0)), Color("#6aa344")))
	right.add_child(_make_score_row("Таймер готовки", float(sc.get("timing", 0.0)), Color("#c84a36")))
	right.add_child(_make_score_row("Аккуратность действий", float(sc.get("precision", 0.0)), Color("#3f7c78")))
	right.add_child(_make_score_row("Напиток", float(sc.get("drink", 0.0)), Color("#8a4f9a")))
	right.add_child(_make_score_row("Скорость подачи", float(sc.get("speed", 0.0)), Color("#b8862e")))
	# Пояснения
	var notes: Array = eval_result.get("notes", [])
	var note_panel := UiKit.make_panel(Color("#fffaf0"), UiKit.INK, 16, 14, 8, 0)
	note_panel.size_flags_vertical = Control.SIZE_EXPAND_FILL
	right.add_child(note_panel)
	var nv := VBoxContainer.new()
	nv.add_theme_constant_override("separation", 2)
	note_panel.add_child(nv)
	if notes.is_empty():
		nv.add_child(_wrap_label("Всё прошло отлично! Гость доволен и заказам, и напитком, и скоростью.", 23, Color("#3f7a2e")))
	else:
		for note in notes:
			nv.add_child(_wrap_label("• " + str(note), 22, UiKit.INK_SOFT))
	# Уровень / прогресс
	if bool(eval_result.get("leveled_up", false)):
		var lvl_panel := UiKit.make_panel(Color("#ffe6a8"), UiKit.WINE, 18, 14, 8, 2)
		right.add_child(lvl_panel)
		var lv := VBoxContainer.new()
		lvl_panel.add_child(lv)
		lv.add_child(UiKit.make_label("Новый уровень %d — «%s»!" % [int(eval_result.get("level_after", 1)), str(eval_result.get("new_level_title", ""))], 27, UiKit.WINE, true))
		var names: Array = eval_result.get("unlocked_names", [])
		if not names.is_empty():
			lv.add_child(_wrap_label("Открыто новое блюдо: " + ", ".join(names) + "! Ищите его в заказе гостей.", 22, UiKit.INK))
		else:
			lv.add_child(_wrap_label("Гости станут чаще заглядывать в ваш ресторан!", 22, UiKit.INK))
	else:
		var next_xp := GameState.xp_for_next_level()
		var prog := UiKit.make_label("До следующего уровня: %s" % ("максимум достигнут!" if next_xp < 0 else "%d опыта" % maxi(0, next_xp - GameState.xp)), 23, UiKit.INK_SOFT)
		right.add_child(prog)

	var bottom := HBoxContainer.new()
	bottom.alignment = BoxContainer.ALIGNMENT_CENTER
	root.add_child(bottom)
	var back_btn := UiKit.make_button("В зал!", UiKit.GREEN, 34, Vector2(320, 68))
	back_btn.pressed.connect(_go_to_hall)
	bottom.add_child(back_btn)

	# Анимация звёзд и звуки
	if stars >= 4:
		AudioManager.play_sfx("success", -3.0)
	else:
		AudioManager.play_sfx("fail", -5.0)
	var tw := create_tween()
	for i in range(5):
		if i < stars:
			var st_node: TextureRect = star_nodes[i]
			var st_idx: int = i
			tw.tween_interval(0.22)
			tw.tween_callback(func() -> void:
				if is_instance_valid(st_node):
					st_node.texture = UiKit.texture("res://art/ui_icons/star.png")
					st_node.scale = Vector2(1.45, 1.45)
				AudioManager.play_sfx("star", -4.0, 1.0 + st_idx * 0.06)
			)
			tw.tween_property(st_node, "scale", Vector2.ONE, 0.18)
	tw.tween_interval(0.15)
	tw.tween_callback(func() -> void:
		AudioManager.play_sfx("coin", -2.0)
		if bool(eval_result.get("leveled_up", false)):
			AudioManager.play_sfx("levelup", -2.0)
	)
	if stars <= 2:
		pass


# ---------------------------------------------------------------- гость ушёл

func _on_order_timed_out() -> void:
	if _rating_shown or _timeout_shown:
		return
	_timeout_shown = true
	AudioManager.stop_all_loops()
	AudioManager.play_sfx("fail", -4.0)
	_stage_root.visible = false
	for c in _overlay_root.get_children():
		c.queue_free()
	var dim := ColorRect.new()
	dim.color = UiKit.DIM
	dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	dim.mouse_filter = Control.MOUSE_FILTER_STOP
	_overlay_root.add_child(dim)
	var center := CenterContainer.new()
	center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_overlay_root.add_child(center)
	var panel := UiKit.make_panel(Color("#fff3da"), UiKit.RED, 26, 28, 20, 12)
	panel.custom_minimum_size = Vector2(720, 400)
	center.add_child(panel)
	var root := VBoxContainer.new()
	root.add_theme_constant_override("separation", 10)
	panel.add_child(root)
	root.add_child(UiKit.make_title_label("Гость не дождался…", 42, UiKit.RED, HORIZONTAL_ALIGNMENT_CENTER))
	var guest: GuestData = DataRegistry.get_guest(str(_order.get("guest_id", "")))
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 18)
	h.alignment = BoxContainer.ALIGNMENT_CENTER
	root.add_child(h)
	if guest != null:
		var portrait := UiKit.make_texture("res://art/guests/%s_angry.png" % guest.sprite_prefix)
		portrait.custom_minimum_size = Vector2(170, 210)
		h.add_child(portrait)
		var v := VBoxContainer.new()
		v.custom_minimum_size = Vector2(420, 0)
		v.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		h.add_child(v)
		v.add_child(_wrap_label("«%s»" % guest.angry_line, 27, UiKit.INK, true))
		v.add_child(_wrap_label("Терпение лопнуло, и гость ушёл, не попробовав заказ. В следующий раз готовьте быстрее — или улучшите зал, чтобы гости стали терпеливее!", 24, UiKit.INK_SOFT))
	var bottom := HBoxContainer.new()
	bottom.alignment = BoxContainer.ALIGNMENT_CENTER
	root.add_child(bottom)
	var back := UiKit.make_button("Вернуться в зал", UiKit.ORANGE, 32, Vector2(320, 68))
	back.pressed.connect(_on_timeout_back)
	bottom.add_child(back)


func _on_timeout_back() -> void:
	AudioManager.play_sfx("click", -3.0)
	GameState.guest_lost()
	_go_to_hall()


func _go_to_hall() -> void:
	AudioManager.stop_all_loops()
	if get_tree() != null:
		get_tree().change_scene_to_file("res://scenes/restaurant.tscn")


func _exit_tree() -> void:
	if has_node("/root/AudioManager"):
		get_node("/root/AudioManager").stop_all_loops()
