extends Control
## Главное меню: название игры, «Продолжить», «Новая игра» с вводом названия
## ресторана, переключатель звука. Здесь же проверяется наличие сохранения.

var _has_save := false
var _continue_btn: Button
var _sound_btn: Button
var _modal_layer: Control
var _name_edit: LineEdit
var _preview_label: Label
var _open_btn: Button
var _leaving := false


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	UiKit.apply_theme(self)
	_leaving = false
	_has_save = GameState.has_save()
	if _has_save:
		GameState.load_game()
	GameState.state_changed.connect(_refresh_sound)
	_build()
	AudioManager.ensure_music()


func _build() -> void:
	# Фон с фасадом ресторана
	var bg := TextureRect.new()
	bg.texture = UiKit.texture("res://art/ui/menu_bg.png")
	bg.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	bg.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_COVERED
	bg.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	bg.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(bg)
	var tint := ColorRect.new()
	tint.color = Color(0.08, 0.05, 0.04, 0.14)
	tint.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	tint.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(tint)

	# Логотип «Хачапури Цицила»
	var title := TextureRect.new()
	title.texture = UiKit.texture("res://art/ui/title.png")
	title.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	title.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED
	title.anchor_left = 0.5
	title.anchor_right = 0.5
	title.offset_left = -550
	title.offset_right = 550
	title.offset_top = 4
	title.offset_bottom = 334
	title.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(title)
	var subtitle := UiKit.make_label("уютный симулятор грузинского ресторана", 30, Color("#fff1d6"), false, HORIZONTAL_ALIGNMENT_CENTER)
	subtitle.add_theme_color_override("font_outline_color", UiKit.INK)
	subtitle.add_theme_constant_override("outline_size", 8)
	subtitle.anchor_left = 0.0
	subtitle.anchor_right = 1.0
	subtitle.offset_top = 314
	subtitle.offset_bottom = 352
	add_child(subtitle)

	# Нижняя панель кнопок
	var bottom := HBoxContainer.new()
	bottom.alignment = BoxContainer.ALIGNMENT_CENTER
	bottom.add_theme_constant_override("separation", 16)
	bottom.anchor_left = 0.0
	bottom.anchor_right = 1.0
	bottom.anchor_top = 1.0
	bottom.anchor_bottom = 1.0
	bottom.offset_top = -92
	bottom.offset_bottom = -16
	add_child(bottom)
	if _has_save:
		_continue_btn = UiKit.make_button("Продолжить", UiKit.GREEN, 31, Vector2(286, 72))
		_continue_btn.pressed.connect(_on_continue)
		bottom.add_child(_continue_btn)
	var new_btn := UiKit.make_button("Новая игра", UiKit.ORANGE, 31, Vector2(270, 72))
	new_btn.pressed.connect(_on_new_game)
	bottom.add_child(new_btn)
	_sound_btn = UiKit.make_button("Звук: вкл", UiKit.TEAL, 29, Vector2(250, 72), "res://art/ui_icons/sound_on.png")
	_sound_btn.add_theme_constant_override("icon_max_width", 32)
	_sound_btn.pressed.connect(_on_sound)
	bottom.add_child(_sound_btn)
	_refresh_sound()

	# Слой модальных окон (ввод названия, подтверждение)
	_modal_layer = Control.new()
	_modal_layer.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_modal_layer.mouse_filter = Control.MOUSE_FILTER_IGNORE
	add_child(_modal_layer)


func _refresh_sound() -> void:
	if _sound_btn == null:
		return
	if GameState.sound_on:
		_sound_btn.text = "Звук: вкл"
		_sound_btn.icon = UiKit.texture("res://art/ui_icons/sound_on.png")
	else:
		_sound_btn.text = "Звук: выкл"
		_sound_btn.icon = UiKit.texture("res://art/ui_icons/sound_off.png")


func _on_sound() -> void:
	GameState.toggle_sound()
	AudioManager.play_sfx("click", -4.0)
	_refresh_sound()


func _on_continue() -> void:
	if _leaving:
		return
	AudioManager.play_sfx("click", -3.0)
	if GameState.load_game():
		_leaving = true
		get_tree().change_scene_to_file("res://scenes/restaurant.tscn")
	else:
		_show_confirm("Не удалось прочитать сохранение", "Файл сохранения повреждён. Начните новую игру — это безопасно.", "Понятно", false)


func _on_new_game() -> void:
	if _leaving:
		return
	AudioManager.play_sfx("click", -3.0)
	if GameState.has_save():
		_show_confirm("Начать новую игру?", "Текущий прогресс — деньги, улучшения, открытые блюда и название ресторана — будет потерян безвозвратно.", "Да, начать заново", true)
	else:
		_show_name_entry()


func _clear_modal() -> void:
	for c in _modal_layer.get_children():
		c.queue_free()
	_name_edit = null
	_open_btn = null
	_preview_label = null


func _add_modal_frame() -> VBoxContainer:
	_clear_modal()
	var dim := ColorRect.new()
	dim.color = UiKit.DIM
	dim.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	dim.mouse_filter = Control.MOUSE_FILTER_STOP
	_modal_layer.add_child(dim)
	var center := CenterContainer.new()
	center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_modal_layer.add_child(center)
	var panel := UiKit.make_panel(Color("#fff3da"), UiKit.INK, 26, 30, 22, 12)
	center.add_child(panel)
	var v := VBoxContainer.new()
	v.add_theme_constant_override("separation", 12)
	panel.add_child(v)
	return v


func _show_confirm(title: String, text: String, yes_text: String, destructive: bool) -> void:
	var v := _add_modal_frame()
	v.custom_minimum_size = Vector2(660, 0)
	v.add_child(UiKit.make_title_label(title, 38, UiKit.WINE if destructive else UiKit.INK, HORIZONTAL_ALIGNMENT_CENTER))
	var lbl := UiKit.make_label(text, 25, UiKit.INK_SOFT, false, HORIZONTAL_ALIGNMENT_CENTER)
	lbl.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	lbl.custom_minimum_size = Vector2(600, 0)
	v.add_child(lbl)
	var row := HBoxContainer.new()
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_theme_constant_override("separation", 18)
	v.add_child(row)
	var cancel := UiKit.make_button("Отмена", Color("#8a6a4a"), 28, Vector2(190, 62))
	cancel.pressed.connect(func() -> void:
		AudioManager.play_sfx("click", -4.0)
		_clear_modal()
	)
	row.add_child(cancel)
	var yes := UiKit.make_button(yes_text, UiKit.RED if destructive else UiKit.GREEN, 28, Vector2(340, 62))
	yes.pressed.connect(func() -> void:
		AudioManager.play_sfx("click", -3.0)
		if destructive:
			_show_name_entry()
		else:
			_clear_modal()
	)
	row.add_child(yes)


func _show_name_entry() -> void:
	var v := _add_modal_frame()
	v.custom_minimum_size = Vector2(760, 0)
	v.add_child(UiKit.make_title_label("Как назовём ваш ресторан?", 38, UiKit.WINE, HORIZONTAL_ALIGNMENT_CENTER))
	var sub := UiKit.make_label("Название появится на вывеске над входом и в интерфейсе ресторана.", 24, UiKit.INK_SOFT, false, HORIZONTAL_ALIGNMENT_CENTER)
	sub.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	v.add_child(sub)
	# Вывеска-превью
	var sign_panel := PanelContainer.new()
	sign_panel.add_theme_stylebox_override("panel", UiKit.make_stylebox(Color("#5a2f1e"), UiKit.GOLD, 5, 18, 6, 18, 14))
	sign_panel.custom_minimum_size = Vector2(680, 86)
	v.add_child(sign_panel)
	_preview_label = UiKit.make_label("Ваш ресторан", 36, Color("#ffe4a8"), true, HORIZONTAL_ALIGNMENT_CENTER)
	_preview_label.clip_text = true
	_preview_label.add_theme_color_override("font_outline_color", UiKit.INK)
	_preview_label.add_theme_constant_override("outline_size", 5)
	sign_panel.add_child(_preview_label)
	# Поле ввода
	_name_edit = LineEdit.new()
	_name_edit.placeholder_text = "Например, «У Цицилы»"
	_name_edit.max_length = 18
	_name_edit.alignment = HORIZONTAL_ALIGNMENT_CENTER
	_name_edit.custom_minimum_size = Vector2(680, 72)
	_name_edit.virtual_keyboard_type = LineEdit.KEYBOARD_TYPE_DEFAULT
	_name_edit.text_changed.connect(_on_name_changed)
	_name_edit.text_submitted.connect(func(_t: String) -> void: _confirm_new_game())
	v.add_child(_name_edit)
	v.add_child(UiKit.make_label("До 18 символов. Можно использовать буквы, цифры и пробелы.", 21, UiKit.INK_SOFT, false, HORIZONTAL_ALIGNMENT_CENTER))
	var row := HBoxContainer.new()
	row.alignment = BoxContainer.ALIGNMENT_CENTER
	row.add_theme_constant_override("separation", 18)
	v.add_child(row)
	var back := UiKit.make_button("Назад", Color("#8a6a4a"), 28, Vector2(190, 66))
	back.pressed.connect(func() -> void:
		AudioManager.play_sfx("click", -4.0)
		_clear_modal()
	)
	row.add_child(back)
	_open_btn = UiKit.make_button("Открыть ресторан!", UiKit.GREEN, 31, Vector2(360, 68))
	_open_btn.disabled = true
	_open_btn.pressed.connect(_confirm_new_game)
	row.add_child(_open_btn)
	# Фокус на поле ввода (на телефоне откроется клавиатура)
	_name_edit.call_deferred("grab_focus")


func _on_name_changed(new_text: String) -> void:
	var clean := new_text.strip_edges()
	if clean == "":
		_preview_label.text = "Ваш ресторан"
		_preview_label.add_theme_color_override("font_color", Color("#d9b98a"))
		_open_btn.disabled = true
		return
	_open_btn.disabled = false
	_preview_label.add_theme_color_override("font_color", Color("#ffe4a8"))
	_preview_label.text = clean
	# Подбираем размер шрифта, чтобы длинное название поместилось на вывеске
	var f := UiKit.font_title()
	var fs := 38
	while fs > 18 and f.get_string_size(clean, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x > 620.0:
		fs -= 2
	_preview_label.add_theme_font_size_override("font_size", fs)


func _confirm_new_game() -> void:
	if _leaving or _name_edit == null or _open_btn == null or _open_btn.disabled:
		return
	var clean := _name_edit.text.strip_edges()
	if clean == "":
		return
	_leaving = true
	AudioManager.play_sfx("click", -3.0)
	AudioManager.play_sfx("coin", -8.0)
	GameState.start_new_game(clean)
	get_tree().change_scene_to_file("res://scenes/restaurant.tscn");
