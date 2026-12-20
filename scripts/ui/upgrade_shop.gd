class_name UpgradeShop
extends Control
## Магазин оформления зала. Категории и уровни берутся из ресурсов
## resources/decor/*.tres, поэтому новые предметы добавляются без правки кода.

signal closed
signal decor_changed

var _selected_category := ""
var _tabs_box: VBoxContainer
var _content_box: VBoxContainer
var _money_label: Label
var _selected_info: Label
var _toast_label: Label
var _tab_buttons: Dictionary = {}
var _buy_buttons: Dictionary = {}
var _toast_timer := 0.0


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	UiKit.apply_theme(self)
	GameState.patience_frozen = true
	if not DataRegistry.decor_categories.is_empty():
		_selected_category = str(DataRegistry.decor_categories[0]["id"])
	_build_ui()
	_rebuild()


func _exit_tree() -> void:
	GameState.patience_frozen = false


func _process(delta: float) -> void:
	if _toast_timer > 0.0:
		_toast_timer -= delta
		if _toast_timer <= 0.0 and _toast_label != null:
			_toast_label.text = ""


func _build_ui() -> void:
	var dim := ColorRect.new()
	dim.color = UiKit.DIM
	dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(dim)
	var center := CenterContainer.new()
	center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(center)
	var panel := UiKit.make_panel(Color("#fff3da"), UiKit.INK, 26, 24, 16, 12)
	panel.custom_minimum_size = Vector2(1190, 660)
	center.add_child(panel)
	var root := VBoxContainer.new()
	root.add_theme_constant_override("separation", 10)
	panel.add_child(root)

	# Заголовок
	var head := HBoxContainer.new()
	head.add_theme_constant_override("separation", 14)
	root.add_child(head)
	head.add_child(UiKit.make_title_label("Оформление зала", 40))
	head.add_child(UiKit.make_label("Превратите забегаловку в роскошный ресторан!", 23, UiKit.INK_SOFT))
	head.add_child(UiKit.make_spacer(true))
	var coin := UiKit.make_texture("res://art/ui_icons/coin.png")
	coin.custom_minimum_size = Vector2(40, 40)
	coin.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	head.add_child(coin)
	_money_label = UiKit.make_label(UiKit.format_money(GameState.money) + " ₽", 34, UiKit.WINE, true)
	head.add_child(_money_label)
	var close_btn := UiKit.make_button("Закрыть", UiKit.RED, 26, Vector2(146, 50))
	close_btn.pressed.connect(_on_close)
	head.add_child(close_btn)

	var body := HBoxContainer.new()
	body.add_theme_constant_override("separation", 18)
	body.size_flags_vertical = Control.SIZE_EXPAND_FILL
	root.add_child(body)

	# Левая колонка — категории
	var left_panel := UiKit.make_panel(Color("#f3e0bc"), UiKit.INK, 20, 12, 12, 0)
	left_panel.custom_minimum_size = Vector2(330, 0)
	body.add_child(left_panel)
	var left_scroll := ScrollContainer.new()
	left_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	left_scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	left_panel.add_child(left_scroll)
	_tabs_box = VBoxContainer.new()
	_tabs_box.add_theme_constant_override("separation", 8)
	_tabs_box.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	left_scroll.add_child(_tabs_box)

	# Правая часть — уровни выбранной категории
	var right_panel := UiKit.make_panel(Color("#fffaf0"), UiKit.INK, 20, 18, 12, 0)
	right_panel.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	body.add_child(right_panel)
	var right_v := VBoxContainer.new()
	right_v.add_theme_constant_override("separation", 6)
	right_panel.add_child(right_v)
	_selected_info = UiKit.make_label("", 23, UiKit.INK_SOFT)
	right_v.add_child(_selected_info)
	_content_box = VBoxContainer.new()
	_content_box.add_theme_constant_override("separation", 6)
	_content_box.size_flags_vertical = Control.SIZE_EXPAND_FILL
	right_v.add_child(_content_box)
	_toast_label = UiKit.make_label("", 23, Color("#3f7a2e"), true, HORIZONTAL_ALIGNMENT_CENTER)
	_toast_label.custom_minimum_size = Vector2(0, 28)
	right_v.add_child(_toast_label)


func _rebuild() -> void:
	_rebuild_tabs()
	_rebuild_content()
	if _money_label != null:
		_money_label.text = UiKit.format_money(GameState.money) + " ₽"


func _rebuild_tabs() -> void:
	for c in _tabs_box.get_children():
		c.queue_free()
	_tab_buttons.clear()
	for cat in DataRegistry.decor_categories:
		var cid := str(cat["id"])
		var cur_level := GameState.get_decor_level(cid)
		var cur_item: DecorItemData = DataRegistry.get_decor_item(cid, cur_level)
		var b := Button.new()
		b.custom_minimum_size = Vector2(300, 74)
		b.focus_mode = Control.FOCUS_NONE
		b.alignment = HORIZONTAL_ALIGNMENT_LEFT
		b.text = "%s\n%s" % [str(cat["name"]), (cur_item.display_name if cur_item != null else "—")]
		var selected := cid == _selected_category
		UiKit.style_button(b, UiKit.GREEN if selected else Color("#9a6a42"), 24)
		b.pressed.connect(_on_tab_pressed.bind(cid))
		_tabs_box.add_child(b)
		_tab_buttons[cid] = b


func _row_style(kind: String) -> StyleBoxFlat:
	# kind: "owned" | "next" | "future"
	if kind == "owned":
		return UiKit.make_stylebox(Color("#edf3e2"), Color("#6f8f56"), 3, 16, 0, 12, 6)
	if kind == "next":
		return UiKit.make_stylebox(Color("#fff3d2"), UiKit.INK, 3, 16, 2, 12, 6)
	return UiKit.make_stylebox(Color("#eee3cf"), Color("#b7a88e"), 3, 16, 0, 12, 6)


func _rebuild_content() -> void:
	for c in _content_box.get_children():
		c.queue_free()
	_buy_buttons.clear()
	var cat: Dictionary = DataRegistry.decor_categories_by_id.get(_selected_category, {})
	if cat.is_empty():
		return
	var items: Array = cat.get("items", [])
	var cur_level: int = GameState.get_decor_level(_selected_category)
	var cur_name := "—"
	for it in items:
		var lvl_it: DecorItemData = it
		if lvl_it.level == cur_level:
			cur_name = lvl_it.display_name
	_selected_info.text = "%s  •  сейчас: %s (уровень %d из %d)" % [str(cat.get("name", "")), cur_name, cur_level, items.size() - 1]
	for it2 in items:
		var item: DecorItemData = it2
		var is_owned: bool = item.level <= cur_level
		var is_next: bool = item.level == cur_level + 1
		var kind: String = "owned" if is_owned else ("next" if is_next else "future")
		var row := PanelContainer.new()
		row.add_theme_stylebox_override("panel", _row_style(kind))
		row.custom_minimum_size = Vector2(0, 78)
		_content_box.add_child(row)
		var h := HBoxContainer.new()
		h.add_theme_constant_override("separation", 10)
		row.add_child(h)
		# Номер уровня
		var badge := UiKit.make_label("Ур. %d" % item.level, 23, UiKit.INK if kind != "future" else Color("#8a7a66"), true, HORIZONTAL_ALIGNMENT_CENTER)
		badge.custom_minimum_size = Vector2(56, 0)
		badge.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		h.add_child(badge)
		# Миниатюра слоя
		var thumb_panel := PanelContainer.new()
		thumb_panel.add_theme_stylebox_override("panel", UiKit.make_stylebox(Color("#e4d1af"), Color("#9a8468"), 3, 12, 0, 4, 4))
		thumb_panel.custom_minimum_size = Vector2(112, 58)
		thumb_panel.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		h.add_child(thumb_panel)
		var thumb := UiKit.make_texture(item.texture_path)
		thumb.custom_minimum_size = Vector2(96, 48)
		thumb.modulate = Color(1, 1, 1, 1.0 if kind != "future" else 0.65)
		thumb_panel.add_child(thumb)
		# Название и описание
		var tv := VBoxContainer.new()
		tv.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		tv.add_theme_constant_override("separation", 0)
		tv.size_flags_vertical = Control.SIZE_SHRINK_CENTER
		h.add_child(tv)
		var name_lbl := UiKit.make_label(item.display_name, 27, UiKit.INK if kind != "future" else Color("#7a6a58"), true)
		tv.add_child(name_lbl)
		var desc_lbl := UiKit.make_label(item.description, 21, UiKit.INK_SOFT if kind != "future" else Color("#958574"))
		desc_lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
		desc_lbl.max_lines_visible = 2
		desc_lbl.custom_minimum_size = Vector2(0, 0)
		tv.add_child(desc_lbl)
		# Правая часть: статус/цена
		if is_owned:
			var st := UiKit.make_label("Базовый" if item.level == 0 else "Куплено!", 23, UiKit.INK_SOFT if item.level == 0 else Color("#4f7a36"), true, HORIZONTAL_ALIGNMENT_RIGHT)
			st.custom_minimum_size = Vector2(120, 0)
			st.size_flags_vertical = Control.SIZE_SHRINK_CENTER
			h.add_child(st)
		elif is_next:
			var price_lbl := UiKit.make_label("%s ₽" % UiKit.format_money(item.price), 27, UiKit.WINE, true, HORIZONTAL_ALIGNMENT_RIGHT)
			price_lbl.custom_minimum_size = Vector2(104, 0)
			price_lbl.size_flags_vertical = Control.SIZE_SHRINK_CENTER
			h.add_child(price_lbl)
			var buy := UiKit.make_button("Купить", UiKit.GREEN if GameState.money >= item.price else Color("#9a8c7e"), 25, Vector2(128, 52))
			buy.size_flags_vertical = Control.SIZE_SHRINK_CENTER
			buy.disabled = GameState.money < item.price
			buy.pressed.connect(_on_buy_pressed.bind(item))
			h.add_child(buy)
			_buy_buttons[item.id] = buy
		else:
			var lock := UiKit.make_label("Откроется после
предыдущего уровня", 20, Color("#958574"), false, HORIZONTAL_ALIGNMENT_RIGHT)
			lock.custom_minimum_size = Vector2(190, 0)
			lock.size_flags_vertical = Control.SIZE_SHRINK_CENTER
			h.add_child(lock)


func _on_tab_pressed(category_id: String) -> void:
	if _selected_category == category_id:
		return
	_selected_category = category_id
	AudioManager.play_sfx("click", -4.0)
	_rebuild()


func _on_buy_pressed(item: DecorItemData) -> void:
	if GameState.buy_decor(item):
		AudioManager.play_sfx("coin", -2.0)
		AudioManager.play_sfx("sparkle", -6.0)
		_toast_label.add_theme_color_override("font_color", Color("#3f7a2e"))
		_toast_label.text = "Куплено: %s! Зал преобразился, а чаевые станут больше." % item.display_name
		_toast_timer = 3.0
		decor_changed.emit()
		_rebuild()
	else:
		AudioManager.play_sfx("click", -2.0)
		_toast_label.text = "Не хватает денег — обслужите ещё гостей!"
		_toast_label.add_theme_color_override("font_color", UiKit.RED)
		_toast_timer = 2.5


func _on_close() -> void:
	AudioManager.play_sfx("click", -4.0)
	closed.emit()
	queue_free()
