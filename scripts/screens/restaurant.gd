extends Control
## Экран ресторана: зал с оформлением, HUD, ожидание гостя, приём заказа,
## кнопки магазина улучшений, книги рецептов и выключения звука.

var _hall: HallView
var _name_label: Label
var _level_label: Label
var _money_label: Label
var _stars_label: Label
var _xp_label: Label
var _xp_bar: ProgressBar
var _sound_btn: Button
var _cook_btn: Button
var _toast_layer: Control
var _toast_node: Node
var _waiting_timer := 0.0
var _modal_open := false
var _leaving := false


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	UiKit.apply_theme(self)
	_leaving = false
	_modal_open = false

	# Зал
	_hall = HallView.new()
	_hall.guest_tapped.connect(_on_guest_tapped)
	add_child(_hall)
	_build_hud()
	_build_actions()
	_toast_layer = Control.new()
	_toast_layer.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_toast_layer.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_toast_layer)

	GameState.state_changed.connect(_refresh_hud)
	GameState.order_timed_out.connect(_on_order_timed_out)
	AudioManager.ensure_music()

	# Возвращение с кухни с оплатой или первое появление в зале.
	if not GameState.pending_toast.is_empty():
		var info: Dictionary = GameState.pending_toast.duplicate()
		GameState.pending_toast = {}
		var st := int(info.get("stars", 1))
		var total := int(info.get("total", 0))
		var tip := int(info.get("tip", 0))
		var gname := str(info.get("guest_name", "Гость"))
		if st >= 4:
			_hall.celebrate_guest(4.2)
			AudioManager.play_sfx("purr", -6.0)
		elif st <= 2:
			_hall.react_cat("sleep", 4.0)
		_show_toast("+%s ₽ за заказ!" % UiKit.format_money(total), "Оценка: %s   •   Чаевые: +%s ₽   •   %s" % [UiKit.stars_text(st), UiKit.format_money(tip), gname], Color("#6aa344"), "res://art/ui_icons/coin.png")
		_waiting_timer = GameState.next_guest_delay(true)
	elif not GameState.active_order.is_empty():
		_waiting_timer = 0.0
	else:
		_waiting_timer = 1.2
	_refresh_hud()


func _build_hud() -> void:
	var top := PanelContainer.new()
	top.add_theme_stylebox_override("panel", UiKit.make_stylebox(Color(0.99, 0.94, 0.85, 0.94), UiKit.INK, 4, 20, 6, 14, 6))
	top.anchor_left = 0.0
	top.anchor_right = 1.0
	top.anchor_top = 0.0
	top.anchor_bottom = 0.0
	top.offset_left = 12
	top.offset_right = -12
	top.offset_top = 8
	top.offset_bottom = 76
	add_child(top)
	var bar := HBoxContainer.new()
	bar.add_theme_constant_override("separation", 14)
	bar.mouse_filter = Control.MOUSE_FILTER_IGNORE
	top.add_child(bar)

	# Название и уровень
	var nv := VBoxContainer.new()
	nv.add_theme_constant_override("separation", -2)
	nv.custom_minimum_size = Vector2(270, 0)
	nv.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	nv.mouse_filter = Control.MOUSE_FILTER_IGNORE
	bar.add_child(nv)
	_name_label = UiKit.make_label("", 28, UiKit.WINE, true)
	_name_label.clip_text = true
	_name_label.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	nv.add_child(_name_label)
	_level_label = UiKit.make_label("", 20, UiKit.INK_SOFT)
	nv.add_child(_level_label)
	bar.add_child(UiKit.make_spacer(true))

	# Деньги
	var money_box := HBoxContainer.new()
	money_box.add_theme_constant_override("separation", 6)
	money_box.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	money_box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	bar.add_child(money_box)
	var coin := UiKit.make_texture("res://art/ui_icons/coin.png")
	coin.custom_minimum_size = Vector2(36, 36)
	coin.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	money_box.add_child(coin)
	_money_label = UiKit.make_label("0 ₽", 30, UiKit.WINE, true)
	money_box.add_child(_money_label)

	# Средняя оценка
	var star_box := HBoxContainer.new()
	star_box.add_theme_constant_override("separation", 4)
	star_box.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	star_box.mouse_filter = Control.MOUSE_FILTER_IGNORE
	bar.add_child(star_box)
	var star := UiKit.make_texture("res://art/ui_icons/star.png")
	star.custom_minimum_size = Vector2(30, 30)
	star.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	star_box.add_child(star)
	_stars_label = UiKit.make_label("—", 27, UiKit.INK, true)
	star_box.add_child(_stars_label)

	# Опыт
	var xv := VBoxContainer.new()
	xv.add_theme_constant_override("separation", -4)
	xv.custom_minimum_size = Vector2(158, 0)
	xv.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	xv.mouse_filter = Control.MOUSE_FILTER_IGNORE
	bar.add_child(xv)
	_xp_label = UiKit.make_label("Опыт: 0 / 10", 19, UiKit.INK_SOFT)
	xv.add_child(_xp_label)
	_xp_bar = ProgressBar.new()
	_xp_bar.min_value = 0.0
	_xp_bar.max_value = 100.0
	_xp_bar.show_percentage = false
	_xp_bar.custom_minimum_size = Vector2(158, 16)
	_xp_bar.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_xp_bar.add_theme_stylebox_override("background", UiKit.make_stylebox(Color("#dcc9a8"), UiKit.INK, 3, 8, 0, 0, 0))
	_xp_bar.add_theme_stylebox_override("fill", UiKit.make_stylebox(UiKit.GOLD, UiKit.GOLD.darkened(0.3), 2, 6, 0, 0, 0))
	xv.add_child(_xp_bar)

	# Звук
	_sound_btn = UiKit.make_button("Звук: вкл", UiKit.TEAL, 23, Vector2(154, 48), "res://art/ui_icons/sound_on.png")
	_sound_btn.add_theme_constant_override("icon_max_width", 28)
	_sound_btn.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	_sound_btn.pressed.connect(_on_sound_pressed)
	bar.add_child(_sound_btn)


func _build_actions() -> void:
	var margin := MarginContainer.new()
	margin.anchor_left = 0.0
	margin.anchor_right = 0.0
	margin.anchor_top = 1.0
	margin.anchor_bottom = 1.0
	margin.offset_left = 14
	margin.offset_right = 1080
	margin.offset_top = -84
	margin.offset_bottom = -10
	margin.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(margin)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 12)
	row.mouse_filter = Control.MOUSE_FILTER_IGNORE
	margin.add_child(row)
	_cook_btn = UiKit.make_button("Принять заказ", UiKit.GREEN, 31, Vector2(330, 68))
	_cook_btn.pressed.connect(_on_cook_pressed)
	row.add_child(_cook_btn)
	var upgrade_btn := UiKit.make_button("Улучшения", UiKit.ORANGE, 29, Vector2(236, 68), "res://art/ui_icons/coin.png")
	upgrade_btn.add_theme_constant_override("icon_max_width", 32)
	upgrade_btn.pressed.connect(_on_upgrade_pressed)
	row.add_child(upgrade_btn)
	var recipes_btn := UiKit.make_button("Рецепты", Color("#8a5a34"), 29, Vector2(210, 68))
	recipes_btn.pressed.connect(_on_recipes_pressed)
	row.add_child(recipes_btn)


func _refresh_hud() -> void:
	if _name_label == null:
		return
	_name_label.text = GameState.restaurant_name if GameState.restaurant_name != "" else "Хачапури Цицила"
	_level_label.text = "Ур. %d • %s" % [GameState.restaurant_level, GameState.level_title()]
	_money_label.text = UiKit.format_money(GameState.money) + " ₽"
	if GameState.guests_served > 0:
		_stars_label.text = "%.1f" % GameState.reputation_stars()
	else:
		_stars_label.text = "—"
	var next_xp := GameState.xp_for_next_level()
	if next_xp < 0:
		_xp_label.text = "Максимальный уровень!"
	else:
		_xp_label.text = "Опыт: %d / %d" % [GameState.xp, next_xp]
	_xp_bar.value = GameState.xp_progress_ratio() * 100.0
	var active := not GameState.active_order.is_empty()
	_cook_btn.disabled = (not active) or _modal_open or _leaving
	_cook_btn.text = "Готовить!" if active else "Ждём гостя…"
	if GameState.sound_on:
		_sound_btn.text = "Звук: вкл"
		_sound_btn.icon = UiKit.texture("res://art/ui_icons/sound_on.png")
	else:
		_sound_btn.text = "Звук: выкл"
		_sound_btn.icon = UiKit.texture("res://art/ui_icons/sound_off.png")


func _process(delta: float) -> void:
	if _leaving or _modal_open:
		return
	if not GameState.active_order.is_empty():
		return
	if _waiting_timer > 0.0:
		_waiting_timer -= delta
		if _waiting_timer <= 0.0:
			_waiting_timer = 0.0
			_spawn_guest()


func _spawn_guest() -> void:
	if not GameState.active_order.is_empty() or _leaving:
		return
	GameState.begin_order()
	GameState.patience_frozen = false
	_hall.react_cat("curious", 3.0)
	AudioManager.play_sfx("bell", -6.0)
	_refresh_hud()


func _on_guest_tapped() -> void:
	_go_kitchen()


func _on_cook_pressed() -> void:
	_go_kitchen()


func _go_kitchen() -> void:
	if _leaving or _modal_open or GameState.active_order.is_empty():
		return
	if bool(GameState.active_order.get("timed_out", false)):
		return
	_leaving = true
	GameState.patience_frozen = false
	AudioManager.play_sfx("click", -4.0)
	AudioManager.stop_all_loops()
	get_tree().change_scene_to_file("res://scenes/kitchen.tscn")


func _on_order_timed_out() -> void:
	if _leaving or _modal_open:
		return
	if bool(GameState.active_order.get("timed_out", false)):
		AudioManager.play_sfx("fail", -4.0)
		GameState.guest_lost()
		_hall.react_cat("sleep", 4.5)
		_waiting_timer = GameState.next_guest_delay(false)
		_show_toast("Гость не дождался…", "Терпение лопнуло, и гость ушёл. Готовьте быстрее или улучшите зал — гости станут терпеливее!", UiKit.RED, "res://art/ui_icons/clock.png")
		_refresh_hud()


func _on_upgrade_pressed() -> void:
	if _modal_open or _leaving:
		return
	AudioManager.play_sfx("click", -4.0)
	_modal_open = true
	GameState.patience_frozen = true
	_refresh_hud()
	var shop := UpgradeShop.new()
	shop.closed.connect(_on_modal_closed)
	add_child(shop)


func _on_recipes_pressed() -> void:
	if _modal_open or _leaving:
		return
	AudioManager.play_sfx("click", -4.0)
	_modal_open = true
	GameState.patience_frozen = true
	_refresh_hud()
	var book := RecipesBook.new()
	book.closed.connect(_on_modal_closed)
	add_child(book)


func _on_modal_closed() -> void:
	_modal_open = false
	GameState.patience_frozen = false
	_refresh_hud()


func _on_sound_pressed() -> void:
	GameState.toggle_sound()
	if GameState.sound_on:
		AudioManager.play_sfx("click", -4.0)
	else:
		AudioManager.play_sfx("click", -4.0)
	_refresh_hud()


func _show_toast(title: String, subtitle: String, accent: Color, icon_path: String = "") -> void:
	if _toast_node != null and is_instance_valid(_toast_node):
		_toast_node.queue_free()
	var holder := CenterContainer.new()
	holder.anchor_left = 0.0
	holder.anchor_right = 1.0
	holder.anchor_top = 0.0
	holder.anchor_bottom = 0.0
	holder.offset_top = 86
	holder.offset_bottom = 188
	holder.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_toast_layer.add_child(holder)
	var panel := PanelContainer.new()
	panel.add_theme_stylebox_override("panel", UiKit.make_stylebox(Color("#fff6e2"), accent, 5, 22, 10, 22, 10))
	panel.mouse_filter = Control.MOUSE_FILTER_IGNORE
	holder.add_child(panel)
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 12)
	h.mouse_filter = Control.MOUSE_FILTER_IGNORE
	panel.add_child(h)
	if icon_path != "":
		var ic := UiKit.make_texture(icon_path)
		ic.custom_minimum_size = Vector2(46, 46)
		ic.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		h.add_child(ic)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 0)
	v.mouse_filter = Control.MOUSE_FILTER_IGNORE
	h.add_child(v)
	v.add_child(UiKit.make_label(title, 30, UiKit.WINE, true, HORIZONTAL_ALIGNMENT_CENTER))
	var sub := UiKit.make_label(subtitle, 22, UiKit.INK_SOFT, false, HORIZONTAL_ALIGNMENT_CENTER)
	sub.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	sub.custom_minimum_size = Vector2(0, 0)
	v.add_child(sub)
	holder.modulate.a = 0.0
	_toast_node = holder
	var tw := create_tween()
	tw.tween_property(holder, "modulate:a", 1.0, 0.25)
	tw.tween_interval(3.0)
	tw.tween_property(holder, "modulate:a", 0.0, 0.45)
	tw.tween_callback(Callable(holder, "queue_free"))


func _exit_tree() -> void:
	if has_node("/root/AudioManager"):
		get_node("/root/AudioManager").stop_all_loops()
