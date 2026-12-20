class_name RecipesBook
extends Control
## Книга рецептов: все блюда из resources/dishes с описанием, ингредиентами,
## временем готовки и подсказками. Новые блюда появляются здесь автоматически.

signal closed


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	UiKit.apply_theme(self)
	GameState.patience_frozen = true
	_build()


func _exit_tree() -> void:
	GameState.patience_frozen = false


func _build() -> void:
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
	root.add_theme_constant_override("separation", 8)
	panel.add_child(root)

	var head := HBoxContainer.new()
	head.add_theme_constant_override("separation", 14)
	root.add_child(head)
	head.add_child(UiKit.make_title_label("Книга рецептов", 40))
	var lvl := UiKit.make_label("Уровень %d — «%s»" % [GameState.restaurant_level, GameState.level_title()], 25, UiKit.INK_SOFT)
	lvl.size_flags_vertical = Control.SIZE_SHRINK_CENTER
	head.add_child(lvl)
	head.add_child(UiKit.make_spacer(true))
	var close_btn := UiKit.make_button("Закрыть", UiKit.RED, 26, Vector2(146, 50))
	close_btn.pressed.connect(_on_close)
	head.add_child(close_btn)

	var scroll := ScrollContainer.new()
	scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	scroll.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	scroll.vertical_scroll_mode = ScrollContainer.SCROLL_MODE_AUTO
	scroll.follow_focus = false
	root.add_child(scroll)
	var grid := GridContainer.new()
	grid.columns = 2
	grid.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	grid.add_theme_constant_override("h_separation", 12)
	grid.add_theme_constant_override("v_separation", 12)
	scroll.add_child(grid)

	for dish in DataRegistry.dishes:
		grid.add_child(_make_card(dish))
	var foot := UiKit.make_label("Листайте книгу пальцем (на компьютере — колесиком мыши). Новые блюда открываются с ростом уровня ресторана!", 21, UiKit.INK_SOFT, false, HORIZONTAL_ALIGNMENT_CENTER)
	foot.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	foot.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	root.add_child(foot)


func _make_card(dish: DishData) -> PanelContainer:
	var unlocked := GameState.has_unlocked(dish.id)
	var card := UiKit.make_panel(Color("#fffaf0") if unlocked else Color("#ece0cc"), UiKit.INK if unlocked else Color("#9a8a76"), 20, 12, 10, 0)
	card.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	var h := HBoxContainer.new()
	h.add_theme_constant_override("separation", 10)
	card.add_child(h)
	var icon := UiKit.make_texture(dish.icon_path)
	icon.custom_minimum_size = Vector2(104, 104)
	icon.size_flags_vertical = Control.SIZE_SHRINK_BEGIN
	if not unlocked:
		icon.modulate = Color(0.55, 0.5, 0.46, 0.75)
	h.add_child(icon)
	var v := VBoxContainer.new()
	v.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	v.add_theme_constant_override("separation", 1)
	h.add_child(v)
	# Название блюда (не даём длинному названию растягивать карточку)
	var name_lbl := UiKit.make_label(dish.display_name, 25, UiKit.INK if unlocked else Color("#6f6154"), true)
	name_lbl.clip_text = true
	name_lbl.text_overrun_behavior = TextServer.OVERRUN_TRIM_ELLIPSIS
	name_lbl.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	name_lbl.custom_minimum_size = Vector2(10, 0)
	v.add_child(name_lbl)
	var status_line := "Открыто!  •  Цена: от %d ₽  •  готовка ≈ %d с" % [dish.base_price, int(round(dish.cook_seconds))] if unlocked else "Откроется на уровне %d  •  цена от %d ₽" % [dish.unlock_level, dish.base_price]
	v.add_child(_wrap(status_line, 21, Color("#3f7a2e") if unlocked else UiKit.WINE))
	v.add_child(_wrap(dish.description, 20, UiKit.INK_SOFT if unlocked else Color("#7a6c5e")))
	var ings: Array = []
	for g in dish.ingredient_groups:
		var names: Array = []
		for opt in g.get("options", []):
			names.append(str(opt.get("name", "")))
		ings.append(", ".join(names))
	v.add_child(_wrap("Ингредиенты: " + " | ".join(ings), 20, UiKit.INK if unlocked else Color("#7a6c5e")))
	v.add_child(_wrap("Напитки: " + ", ".join(_drink_names(dish.drink_pairings)), 20, UiKit.WINE if unlocked else Color("#8a7a6a")))
	if unlocked:
		v.add_child(_wrap("Совет: " + dish.fun_fact, 20, Color("#7a5a3a")))
	return card


func _drink_names(ids: Array) -> Array:
	var out: Array = []
	for did in ids:
		var d: DrinkData = DataRegistry.get_drink(str(did))
		if d != null:
			out.append(d.display_name)
	return out


func _wrap(text: String, size_px: int, color: Color) -> Label:
	var l := UiKit.make_label(text, size_px, color)
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	l.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	return l


func _on_close() -> void:
	AudioManager.play_sfx("click", -4.0)
	closed.emit()
	queue_free()
