class_name UiKit
extends RefCounted
## Единый стиль интерфейса: шрифты с кириллицей, кнопки-«пряники», панели-«пергамент».
## Все экраны используют эти помощники, чтобы оформление было одинаковым.

const INK := Color("#3a2118")
const INK_SOFT := Color("#5c3b2a")
const CREAM := Color("#f7e6c8")
const PAPER := Color("#f2d6b3")
const PAPER_DARK := Color("#e2c195")
const ORANGE := Color("#d57432")
const ORANGE_HOVER := Color("#e88a48")
const ORANGE_PRESSED := Color("#b25523")
const GREEN := Color("#6f7f36")
const GREEN_HOVER := Color("#859646")
const GREEN_PRESSED := Color("#566429")
const RED := Color("#b23a26")
const RED_HOVER := Color("#c64a33")
const RED_PRESSED := Color("#8e2c1c")
const GOLD := Color("#d9a441")
const GOLD_LIGHT := Color("#f4d68c")
const WINE := Color("#7a1e1b")
const WINE_DARK := Color("#4f1415")
const TEAL := Color("#3f6b62")
const DIM := Color(0.08, 0.05, 0.035, 0.72)

static var _theme: Theme = null
static var _font_body: Font = null
static var _font_title: Font = null
static var _tex_cache: Dictionary = {}


static func font_body() -> Font:
	if _font_body == null:
		_font_body = load("res://fonts/Neucha-Regular.ttf")
	return _font_body


static func font_title() -> Font:
	if _font_title == null:
		_font_title = load("res://fonts/RussoOne-Regular.ttf")
	return _font_title


static func texture(path: String) -> Texture2D:
	if path == "":
		return null
	if not _tex_cache.has(path):
		if ResourceLoader.exists(path):
			_tex_cache[path] = load(path)
		else:
			_tex_cache[path] = null
	return _tex_cache[path]


static func make_stylebox(bg: Color, border: Color = INK, border_w: int = 4, radius: int = 18, shadow: int = 0, pad_h: float = 20.0, pad_v: float = 12.0) -> StyleBoxFlat:
	var sb := StyleBoxFlat.new()
	sb.bg_color = bg
	sb.border_color = border
	sb.border_width_left = border_w
	sb.border_width_right = border_w
	sb.border_width_top = border_w
	sb.border_width_bottom = border_w
	sb.corner_radius_top_left = radius
	sb.corner_radius_top_right = radius
	sb.corner_radius_bottom_left = radius
	sb.corner_radius_bottom_right = radius
	if shadow > 0:
		sb.shadow_color = Color(0.1, 0.05, 0.03, 0.32)
		sb.shadow_size = shadow
		sb.shadow_offset = Vector2(0, max(2, shadow / 2))
	sb.content_margin_left = pad_h
	sb.content_margin_right = pad_h
	sb.content_margin_top = pad_v
	sb.content_margin_bottom = pad_v
	return sb


static func get_theme() -> Theme:
	if _theme != null:
		return _theme
	var t := Theme.new()
	t.default_font = font_body()
	t.default_font_size = 28
	# --- Label ---
	t.set_color("font_color", "Label", INK)
	t.set_font("font", "Label", font_body())
	t.set_font_size("font_size", "Label", 28)
	# --- Button (базовый оранжевый стиль) ---
	var sb_n := make_stylebox(ORANGE, INK, 4, 18, 4, 24, 12)
	var sb_h := make_stylebox(ORANGE_HOVER, INK, 4, 18, 5, 24, 12)
	var sb_p := make_stylebox(ORANGE_PRESSED, INK, 4, 18, 2, 24, 14)
	sb_p.shadow_offset = Vector2(0, 1)
	var sb_d := make_stylebox(Color("#8f8174"), Color("#4f443c"), 4, 18, 0, 24, 12)
	t.set_stylebox("normal", "Button", sb_n)
	t.set_stylebox("hover", "Button", sb_h)
	t.set_stylebox("pressed", "Button", sb_p)
	t.set_stylebox("disabled", "Button", sb_d)
	t.set_stylebox("focus", "Button", StyleBoxEmpty.new())
	t.set_font("font", "Button", font_body())
	t.set_font_size("font_size", "Button", 30)
	t.set_color("font_color", "Button", Color("#fff7e8"))
	t.set_color("font_hover_color", "Button", Color("#ffffff"))
	t.set_color("font_pressed_color", "Button", Color("#ffe9c8"))
	t.set_color("font_focus_color", "Button", Color("#fff7e8"))
	t.set_color("font_disabled_color", "Button", Color("#ddd2c2"))
	t.set_color("font_outline_color", "Button", INK)
	t.set_constant("outline_size", "Button", 3)
	t.set_constant("icon_max_width", "Button", 38)
	t.set_constant("h_separation", "Button", 12)
	# --- LineEdit ---
	var le_n := make_stylebox(CREAM, INK, 4, 14, 2, 18, 12)
	var le_f := make_stylebox(Color("#fff8e8"), GOLD, 5, 14, 3, 18, 12)
	t.set_stylebox("normal", "LineEdit", le_n)
	t.set_stylebox("focus", "LineEdit", le_f)
	t.set_stylebox("read_only", "LineEdit", make_stylebox(PAPER_DARK, INK_SOFT, 4, 14, 0, 18, 12))
	t.set_font("font", "LineEdit", font_body())
	t.set_font_size("font_size", "LineEdit", 34)
	t.set_color("font_color", "LineEdit", INK)
	t.set_color("font_placeholder_color", "LineEdit", Color("#9a7b5c"))
	t.set_color("caret_color", "LineEdit", INK)
	t.set_color("selection_color", "LineEdit", GOLD)
	t.set_constant("minimum_character_width", "LineEdit", 4)
	# --- Panel / PanelContainer ---
	t.set_stylebox("panel", "Panel", make_stylebox(CREAM, INK, 4, 22, 6))
	t.set_stylebox("panel", "PanelContainer", make_stylebox(CREAM, INK, 4, 22, 6))
	# --- ScrollContainer / scrollbars ---
	var grabber := make_stylebox(Color("#b8862e"), Color("#7a531e"), 2, 8, 0, 0, 0)
	grabber.content_margin_left = 8; grabber.content_margin_right = 8
	t.set_stylebox("grabber", "VScrollBar", grabber)
	t.set_stylebox("grabber_highlight", "VScrollBar", grabber)
	t.set_stylebox("grabber_pressed", "VScrollBar", grabber)
	var scroll_bg := StyleBoxFlat.new()
	scroll_bg.bg_color = Color(0.3, 0.2, 0.12, 0.15)
	scroll_bg.corner_radius_top_left = 8; scroll_bg.corner_radius_top_right = 8
	scroll_bg.corner_radius_bottom_left = 8; scroll_bg.corner_radius_bottom_right = 8
	scroll_bg.content_margin_left = 8; scroll_bg.content_margin_right = 8
	t.set_stylebox("scroll", "VScrollBar", scroll_bg)
	_theme = t
	return t


static func apply_theme(root: Control) -> void:
	root.theme = get_theme()
	# Тонкий слой бумажного зерна поверх всего интерфейса: панели, кнопки и шкалы
	# выглядят как бумага, но чтение текста не страдает.
	if not root.has_meta("_paper_skin"):
		root.set_meta("_paper_skin", true)
		var grain_tex := texture("res://art/ui/paper_grain.png")
		if grain_tex != null:
			var layer := CanvasLayer.new()
			layer.name = "PaperGrainOverlay"
			layer.layer = 60
			var grain := TextureRect.new()
			grain.texture = grain_tex
			grain.texture_repeat = CanvasItem.TEXTURE_REPEAT_ENABLED
			grain.stretch_mode = TextureRect.STRETCH_TILE
			grain.mouse_filter = Control.MOUSE_FILTER_IGNORE
			grain.modulate = Color(1.0, 1.0, 1.0, 0.16)
			layer.add_child(grain)
			root.add_child(layer)
			grain.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)


static func make_button(text: String, color: Color = ORANGE, font_size: int = 30, min_size: Vector2 = Vector2(220, 64), icon_path: String = "") -> Button:
	var b := Button.new()
	b.text = text
	b.custom_minimum_size = min_size
	b.focus_mode = Control.FOCUS_NONE
	b.mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND
	style_button(b, color, font_size)
	if icon_path != "":
		b.icon = texture(icon_path)
		b.expand_icon = false
		b.add_theme_constant_override("icon_max_width", 38)
	return b


static func style_button(b: Button, color: Color, font_size: int = 30) -> void:
	var hover := color.lightened(0.12)
	var pressed := color.darkened(0.18)
	var disabled := Color("#8f8174")
	b.add_theme_stylebox_override("normal", make_stylebox(color, INK, 4, 18, 4, 24, 12))
	b.add_theme_stylebox_override("hover", make_stylebox(hover, INK, 4, 18, 5, 24, 12))
	var sp := make_stylebox(pressed, INK, 4, 18, 1, 24, 14)
	sp.shadow_offset = Vector2(0, 1)
	b.add_theme_stylebox_override("pressed", sp)
	b.add_theme_stylebox_override("disabled", make_stylebox(disabled, Color("#4f443c"), 4, 18, 0, 24, 12))
	b.add_theme_stylebox_override("focus", StyleBoxEmpty.new())
	b.add_theme_font_override("font", font_body())
	b.add_theme_font_size_override("font_size", font_size)
	b.add_theme_color_override("font_color", Color("#fff7e8"))
	b.add_theme_color_override("font_hover_color", Color("#ffffff"))
	b.add_theme_color_override("font_pressed_color", Color("#ffe9c8"))
	b.add_theme_color_override("font_focus_color", Color("#fff7e8"))
	b.add_theme_color_override("font_disabled_color", Color("#ddd2c2"))
	b.add_theme_color_override("font_outline_color", INK)
	b.add_theme_constant_override("outline_size", 3)


static func make_label(text: String, size: int = 28, color: Color = INK, title: bool = false, align: int = HORIZONTAL_ALIGNMENT_LEFT) -> Label:
	var l := Label.new()
	l.text = text
	l.add_theme_font_override("font", font_title() if title else font_body())
	l.add_theme_font_size_override("font_size", size)
	l.add_theme_color_override("font_color", color)
	l.horizontal_alignment = align
	l.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return l


static func make_title_label(text: String, size: int = 42, color: Color = INK, align: int = HORIZONTAL_ALIGNMENT_LEFT) -> Label:
	var l := make_label(text, size, color, true, align)
	l.add_theme_color_override("font_outline_color", Color(0.12, 0.07, 0.05, 0.55))
	l.add_theme_constant_override("outline_size", 6)
	return l


static func make_texture(path: String, expand: bool = true, aspect: bool = true) -> TextureRect:
	var tr := TextureRect.new()
	tr.texture = texture(path)
	tr.mouse_filter = Control.MOUSE_FILTER_IGNORE
	if expand:
		tr.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
	tr.stretch_mode = TextureRect.STRETCH_KEEP_ASPECT_CENTERED if aspect else TextureRect.STRETCH_SCALE
	return tr


static func make_panel(bg: Color = PAPER, border: Color = INK, radius: int = 24, pad_h: float = 20.0, pad_v: float = 16.0, shadow: int = 8) -> PanelContainer:
	var p := PanelContainer.new()
	p.add_theme_stylebox_override("panel", make_stylebox(bg, border, 4, radius, shadow, pad_h, pad_v))
	return p


static func make_margin(pad_h: int, pad_v: int = 0) -> MarginContainer:
	var m := MarginContainer.new()
	m.add_theme_constant_override("margin_left", pad_h)
	m.add_theme_constant_override("margin_right", pad_h)
	m.add_theme_constant_override("margin_top", pad_v)
	m.add_theme_constant_override("margin_bottom", pad_v)
	return m


static func make_spacer(horizontal: bool = true, min_size: int = 0) -> Control:
	var c := Control.new()
	if horizontal:
		c.size_flags_horizontal = Control.SIZE_EXPAND_FILL
		c.custom_minimum_size = Vector2(min_size, 0)
	else:
		c.size_flags_vertical = Control.SIZE_EXPAND_FILL
		c.custom_minimum_size = Vector2(0, min_size)
	c.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return c


static func format_money(value: int) -> String:
	# 1250 -> "1 250"
	var s := str(absi(value))
	var out := ""
	while s.length() > 3:
		out = " " + s.substr(s.length() - 3) + out
		s = s.substr(0, s.length() - 3)
	out = s + out
	return ("-" if value < 0 else "") + out


static func stars_text(stars: int) -> String:
	return "★".repeat(stars) + "☆".repeat(max(0, 5 - stars))


static func set_full_rect(c: Control) -> void:
	c.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)


static func gui_touch_position(event: InputEvent) -> Variant:
	# Возвращает [position, pressed] для событий касания/мыши или null.
	if event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT:
		return [event.position, event.pressed]
	if event is InputEventMouseMotion and (event.button_mask & MOUSE_BUTTON_MASK_LEFT) != 0:
		return [event.position, true]
	if event is InputEventScreenTouch:
		return [event.position, event.pressed]
	if event is InputEventScreenDrag:
		return [event.position, true]
	return null
