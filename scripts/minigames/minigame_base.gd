class_name MinigameBase
extends Control
## Базовый класс всех мини-игр приготовления.
## Рисует в логических координатах 1280×720 (масштабируется под любой экран),
## обрабатывает мышь и касания (на Android касание превращается в мышь),
## рисует общую шапку с названием блюда, шагом, подсказкой и терпением гостя.

signal finished(result: Dictionary)

const DW := 1280.0
const DH := 720.0

var dish: DishData
var order_item: Dictionary = {}
var order: Dictionary = {}
var game_title: String = ""
var hint_text: String = ""
var step_no: int = 1
var step_total: int = 1
var _finished: bool = false
var _time: float = 0.0
var _sb_cache: Dictionary = {}
var _bg_texture: Texture2D
var header_icon_override: String = ""
var _last_touch_msec: int = -10000


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	focus_mode = Control.FOCUS_NONE
	if dish != null and game_title == "":
		game_title = dish.display_name
	_bg_texture = UiKit.texture("res://art/ui/kitchen_bg.png")
	_on_ready_game()


func _on_ready_game() -> void:
	pass


func _exit_tree() -> void:
	# При закрытии мини-игры обязательно выключаем все зацикленные звуки.
	if has_node("/root/AudioManager"):
		get_node("/root/AudioManager").stop_all_loops()


func _process(delta: float) -> void:
	_time += delta
	_tick(delta)
	queue_redraw()


func _tick(_delta: float) -> void:
	pass


# ---------------------------------------------------------------- ввод

func _gui_input(event: InputEvent) -> void:
	if _finished:
		return
	# Важно: на Android касание дублируется эмулированным событием мыши
	# (project.godot: emulate_mouse_from_touch=true). Чтобы не обработать действие
	# дважды, настоящие события касания имеют приоритет, а «мышиные» события,
	# пришедшие сразу после касания, игнорируются. На компьютере мышь работает
	# как касание.
	if event is InputEventScreenTouch:
		if event.index != 0:
			return
		_last_touch_msec = Time.get_ticks_msec()
		if event.pressed:
			_pointer_down(_to_logical(event.position))
		else:
			_pointer_up(_to_logical(event.position))
		accept_event()
		return
	if event is InputEventScreenDrag:
		if event.index != 0:
			return
		_last_touch_msec = Time.get_ticks_msec()
		_pointer_move(_to_logical(event.position))
		accept_event()
		return
	if Time.get_ticks_msec() - _last_touch_msec < 150:
		# Это эхо от только что обработанного касания.
		return
	if event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT:
		var p := _to_logical(event.position)
		if event.pressed:
			_pointer_down(p)
		else:
			_pointer_up(p)
		accept_event()
	elif event is InputEventMouseMotion and (event.button_mask & MOUSE_BUTTON_MASK_LEFT) != 0:
		_pointer_move(_to_logical(event.position))
		accept_event()


func _pointer_down(_p: Vector2) -> void:
	pass


func _pointer_move(_p: Vector2) -> void:
	pass


func _pointer_up(_p: Vector2) -> void:
	pass


func _view_data() -> Array:
	var s: float = minf(size.x / DW, size.y / DH)
	if s <= 0.0:
		s = 1.0
	var off := (size - Vector2(DW, DH) * s) * 0.5
	return [s, off]


func _to_logical(pos: Vector2) -> Vector2:
	var v := _view_data()
	return (pos - v[1]) / v[0]


func _finish_game(result: Dictionary) -> void:
	if _finished:
		return
	_finished = true
	finished.emit(result)


func _sfx(sound: String, vol: float = 0.0, pitch: float = 1.0) -> void:
	if has_node("/root/AudioManager"):
		get_node("/root/AudioManager").play_sfx(sound, vol, pitch)


# ---------------------------------------------------------------- отрисовка

func _draw() -> void:
	# Фон за пределами логического кадра
	draw_rect(Rect2(Vector2.ZERO, size), Color("#24160f"))
	var v := _view_data()
	draw_set_transform(v[1], 0.0, Vector2(v[0], v[0]))
	if _bg_texture != null:
		draw_texture_rect(_bg_texture, Rect2(0, 0, DW, DH), false)
	draw_rect(Rect2(0, 0, DW, DH), Color(0.12, 0.07, 0.04, 0.46))
	_draw_backdrop_extra()
	_draw_scene()
	_draw_header()


func _draw_backdrop_extra() -> void:
	pass


func _draw_scene() -> void:
	pass


func _sb(bg: Color, border: Color = UiKit.INK, bw: int = 5, radius: int = 22, shadow: int = 6) -> StyleBoxFlat:
	var key := "%s|%s|%d|%d|%d" % [bg.to_html(), border.to_html(), bw, radius, shadow]
	if not _sb_cache.has(key):
		_sb_cache[key] = UiKit.make_stylebox(bg, border, bw, radius, shadow, 0, 0)
	return _sb_cache[key]


func _round_rect(rect: Rect2, bg: Color, border: Color = UiKit.INK, bw: int = 5, radius: int = 22, shadow: int = 6) -> void:
	draw_style_box(_sb(bg, border, bw, radius, shadow), rect)


func _draw_header() -> void:
	# Шапка: иконка блюда, название, шаг, подсказка и терпение гостя.
	_round_rect(Rect2(22, 12, 1236, 94), Color("#fff3da"), UiKit.INK, 5, 24, 8)
	var icon_path := header_icon_override if header_icon_override != "" else (dish.icon_path if dish != null else "")
	var tex := UiKit.texture(icon_path)
	if tex != null:
		draw_texture_rect(tex, _fit_rect(tex, Rect2(34, 22, 76, 76)), false)
	else:
		draw_circle(Vector2(72, 60), 34, UiKit.GOLD)
	_text(Rect2(122, 16, 700, 46), game_title, 38, UiKit.INK, HORIZONTAL_ALIGNMENT_LEFT, true)
	# Подсказку автоматически уменьшаем, чтобы она не наезжала на шкалу терпения.
	var hint_font := UiKit.font_body()
	var hint_size := 26
	while hint_size > 17 and hint_font.get_string_size(hint_text, HORIZONTAL_ALIGNMENT_LEFT, -1, hint_size).x > 620.0:
		hint_size -= 1
	_text(Rect2(122, 58, 630, 40), hint_text, hint_size, UiKit.INK_SOFT, HORIZONTAL_ALIGNMENT_LEFT)
	_text(Rect2(850, 16, 392, 42), "Шаг %d из %d" % [step_no, step_total], 28, UiKit.INK, HORIZONTAL_ALIGNMENT_RIGHT, false)
	# Терпение гостя
	var ratio := 1.0
	if not GameState.active_order.is_empty():
		ratio = GameState.order_patience_ratio()
	var bar := Rect2(880, 64, 362, 18)
	draw_style_box(_sb(Color("#dcc9a8"), UiKit.INK_SOFT, 3, 9, 0), bar)
	var col := Color("#5e8c3a") if ratio > 0.5 else (Color("#e0a12e") if ratio > 0.25 else Color("#c84a36"))
	if ratio > 0.01:
		draw_style_box(_sb(col, col.darkened(0.25), 2, 8, 0), Rect2(bar.position.x + 2, bar.position.y + 2, maxf(8.0, (bar.size.x - 4) * ratio), bar.size.y - 4))
	_text(Rect2(760, 60, 116, 26), "Терпение:", 21, UiKit.INK_SOFT, HORIZONTAL_ALIGNMENT_RIGHT)


func _text(rect: Rect2, text: String, size_px: int, color: Color = UiKit.INK, align: int = HORIZONTAL_ALIGNMENT_LEFT, title: bool = false, outline: int = 0, outline_color: Color = UiKit.INK, pad: float = 0.0) -> void:
	var f: Font = UiKit.font_title() if title else UiKit.font_body()
	var asc := f.get_ascent(size_px)
	var h := f.get_height(size_px)
	var by := rect.position.y + (rect.size.y - h) * 0.5 + asc
	var x := rect.position.x + pad
	var w := maxf(10.0, rect.size.x - pad)
	if outline > 0:
		draw_string_outline(f, Vector2(x, by), text, align, w, size_px, outline, outline_color)
	draw_string(f, Vector2(x, by), text, align, w, size_px, color)


func _text_wrapped(rect: Rect2, text: String, size_px: int, color: Color = UiKit.INK, align: int = HORIZONTAL_ALIGNMENT_LEFT, title: bool = false) -> void:
	var f: Font = UiKit.font_title() if title else UiKit.font_body()
	draw_multiline_string(f, rect.position + Vector2(0, f.get_ascent(size_px)), text, align, rect.size.x, size_px, -1, color)


func _draw_tex(path: String, rect: Rect2) -> void:
	var tex := UiKit.texture(path)
	if tex != null:
		draw_texture_rect(tex, rect, false)


func _fit_rect(tex: Texture2D, rect: Rect2) -> Rect2:
	if tex == null:
		return rect
	var tw := float(tex.get_width())
	var th := float(tex.get_height())
	if tw <= 0.0 or th <= 0.0:
		return rect
	var k: float = minf(rect.size.x / tw, rect.size.y / th)
	var sz := Vector2(tw, th) * k
	return Rect2(rect.position + (rect.size - sz) * 0.5, sz)


func _tex_fit(path: String, rect: Rect2) -> void:
	var tex := UiKit.texture(path)
	if tex != null:
		draw_texture_rect(tex, _fit_rect(tex, rect), false)


func _draw_steam(cx: float, cy: float, t: float, strength: float = 1.0, color: Color = Color(1, 0.97, 0.9, 0.55)) -> void:
	for i in range(3):
		var dx := (i - 1) * 26.0
		var pts := PackedVector2Array()
		for k in range(8):
			var yy := cy - k * 13.0 * strength
			var xx := cx + dx + sin(t * 2.2 + k * 0.9 + i * 1.7) * (8.0 + k * 1.5) * strength
			pts.append(Vector2(xx, yy))
		draw_polyline(pts, color, 6.0 * strength, true)


func _draw_star(center: Vector2, radius: float, color: Color, outline_color: Color = UiKit.INK, outline_w: float = 3.0) -> void:
	var pts := PackedVector2Array()
	for i in range(10):
		var a := -PI / 2.0 + i * PI / 5.0
		var rr := radius if i % 2 == 0 else radius * 0.45
		pts.append(center + Vector2(cos(a), sin(a)) * rr)
	draw_colored_polygon(pts, color)
	if outline_w > 0.0:
		pts.append(pts[0])
		draw_polyline(pts, outline_color, outline_w, true)


func _draw_stars(pos: Vector2, rating: int, max_stars: int = 5, radius: float = 12.0, gap: float = 28.0) -> void:
	for i in range(max_stars):
		var c := UiKit.GOLD if i < rating else Color("#cbb898")
		_draw_star(pos + Vector2(i * gap + radius, radius), radius, c, UiKit.INK, 2.5)


func _draw_button(rect: Rect2, text: String, color: Color = UiKit.ORANGE, enabled: bool = true, font_size: int = 34, pressed: bool = false, pulse: float = 0.0) -> void:
	var bg := color if enabled else Color("#9a8c7e")
	if pressed and enabled:
		bg = color.darkened(0.16)
	elif not enabled:
		bg = Color("#9a8c7e")
	elif pulse > 0.0:
		# мягкое «дыхание» кнопки
		bg = color.lightened(0.08 + 0.1 * (0.5 + 0.5 * sin(_time * 6.0)) * pulse)
	var r := rect
	if pressed and enabled:
		r = Rect2(rect.position + Vector2(0, 3), rect.size - Vector2(0, 3))
	_round_rect(r, bg, UiKit.INK if enabled else Color("#5a4c42"), 5, 20, 1 if pressed else 6)
	_text(Rect2(r.position.x + 8, r.position.y, r.size.x - 16, r.size.y), text, font_size, Color("#fff7e8") if enabled else Color("#e2d8ca"), HORIZONTAL_ALIGNMENT_CENTER, false, 4, UiKit.INK)


## Небольшая «плашка» с сообщением (например, подсказка о зоне таймера).
func _draw_msg_strip(rect: Rect2, text: String, color: Color = UiKit.INK_SOFT, font_size: int = 26) -> void:
	_round_rect(rect, Color("#fffaf0"), color.darkened(0.15) if color != UiKit.INK_SOFT else UiKit.INK, 4, 14, 3)
	_text(Rect2(rect.position.x + 8, rect.position.y, rect.size.x - 16, rect.size.y), text, font_size, color, HORIZONTAL_ALIGNMENT_CENTER, true)


## Рисует карточку выбора ингредиента.
func _draw_option_card(rect: Rect2, opt: Dictionary, selected: bool, pressed: bool = false, enabled: bool = true) -> void:
	var bg := Color("#fffaf0")
	if selected:
		bg = Color("#ffe6a8")
	elif not enabled:
		bg = Color("#e3d5bd")
	if pressed and enabled:
		bg = bg.darkened(0.08)
	var rr := rect
	if pressed and enabled:
		rr = Rect2(rect.position + Vector2(0, 3), rect.size - Vector2(0, 3))
	_round_rect(rr, bg, UiKit.GOLD if selected else UiKit.INK, 6 if selected else 5, 22, 2 if pressed else 6)
	# рисованная иконка ингредиента (или цветной кружок, если иконки нет)
	var icon_path := DataRegistry.ingredient_icon_path(str(opt.get("name", "")))
	if icon_path != "":
		_tex_fit(icon_path, Rect2(rr.position.x + 14, rr.position.y + rr.size.y * 0.5 - 36, 72, 72))
	else:
		var sw := Color(str(opt.get("color", "#c8872e")))
		var c := rr.position + Vector2(52, rr.size.y * 0.5)
		draw_circle(c, 30, sw.darkened(0.2))
		draw_circle(c, 27, sw)
		draw_arc(c, 27, 0, TAU, 28, UiKit.INK, 4.0, true)
		draw_circle(c + Vector2(-8, -9), 8, Color(1, 1, 1, 0.35))
	# название и описание
	_text(Rect2(rr.position.x + 96, rr.position.y + 8, rr.size.x - 108, 40), str(opt.get("name", "")), 31, UiKit.INK, HORIZONTAL_ALIGNMENT_LEFT, false, 0, UiKit.INK, 0.0)
	_text(Rect2(rr.position.x + 96, rr.position.y + 46, rr.size.x - 108, 32), str(opt.get("desc", "")), 22, UiKit.INK_SOFT)
	# вкус звёздами и надбавка к цене
	var taste := float(opt.get("taste", 0.8))
	var star_count := clampi(int(round(taste * 5.0)), 1, 5)
	_draw_stars(Vector2(rr.position.x + 96, rr.position.y + rr.size.y - 38), star_count, 5, 10.0, 24.0)
	var bonus := int(opt.get("price_bonus", 0))
	if bonus > 0:
		_text(Rect2(rr.position.x + rr.size.x - 150, rr.position.y + rr.size.y - 42, 136, 34), "+%d ₽" % bonus, 25, UiKit.WINE, HORIZONTAL_ALIGNMENT_RIGHT, false)


## Сетка карточек выбора: возвращает массив Rect2.
func _option_grid(area: Rect2, count: int, columns: int = 2, gap: float = 18.0, card_h: float = 108.0) -> Array:
	var rows: int = int(ceil(float(count) / float(columns)))
	var total_h: float = rows * card_h + (rows - 1) * gap
	var y0: float = area.position.y + maxf(0.0, (area.size.y - total_h) * 0.5)
	var cw: float = (area.size.x - gap * (columns - 1)) / columns
	var out: Array = []
	for i in range(count):
		var r := int(i / columns)
		var c := i % columns
		out.append(Rect2(area.position.x + c * (cw + gap), y0 + r * (card_h + gap), cw, card_h))
	return out


## Универсальная отрисовка таймера с зонами. Возвращает текстовую фазу.
func _draw_timer_panel(panel: Rect2, elapsed: float, total: float, p_start: float, p_end: float, ok_start: float, ok_end: float, title: String = "ТАЙМЕР ГОТОВКИ") -> String:
	_round_rect(panel, Color("#fff3da"), UiKit.INK, 5, 24, 8)
	_text(Rect2(panel.position.x + 24, panel.position.y + 14, panel.size.x - 48, 40), title, 30, UiKit.INK, HORIZONTAL_ALIGNMENT_CENTER, true)
	var bar := Rect2(panel.position.x + 28, panel.position.y + 96, panel.size.x - 56, 54)
	# зоны
	var segs := [
		[0.0, ok_start / total, Color("#9fb2c4")],
		[ok_start / total, p_start / total, Color("#e8c15a")],
		[p_start / total, p_end / total, Color("#6aa344")],
		[p_end / total, ok_end / total, Color("#e08a3a")],
		[ok_end / total, 1.0, Color("#b8403a")]
	]
	for sg in segs:
		var x0 := bar.position.x + bar.size.x * float(sg[0])
		var x1 := bar.position.x + bar.size.x * float(sg[1])
		if x1 - x0 < 1.0:
			continue
		draw_rect(Rect2(x0, bar.position.y, x1 - x0, bar.size.y), sg[2])
	draw_rect(bar, UiKit.INK, false, 5.0)
	# подписи зон
	var labels := [
		[0.0, ok_start / total, "сырое"],
		[p_start / total, p_end / total, "ИДЕАЛЬНО"],
		[ok_end / total, 1.0, "поздно"]
	]
	var zone_font := UiKit.font_body()
	for lb in labels:
		var lx0 := bar.position.x + bar.size.x * float(lb[0])
		var lx1 := bar.position.x + bar.size.x * float(lb[1])
		if lx1 - lx0 > 34.0:
			var ztxt := str(lb[2])
			var zsize := 21
			while zsize > 12 and zone_font.get_string_size(ztxt, HORIZONTAL_ALIGNMENT_LEFT, -1, zsize).x > (lx1 - lx0 - 4.0):
				zsize -= 1
			_text(Rect2(lx0, bar.position.y + bar.size.y + 6, lx1 - lx0, 30), ztxt, zsize, UiKit.INK_SOFT, HORIZONTAL_ALIGNMENT_CENTER, false, 0, UiKit.INK, 0.0)
	# бегунок
	var t_ratio := clampf(elapsed / total, 0.0, 1.0)
	var nx := bar.position.x + bar.size.x * t_ratio
	# Линия-указатель заканчивается на нижней границе шкалы и не перечёркивает подписи зон под ней.
	draw_line(Vector2(nx, bar.position.y - 16), Vector2(nx, bar.position.y + bar.size.y + 2), UiKit.INK, 7.0, true)
	draw_circle(Vector2(nx, bar.position.y - 18), 15, UiKit.CREAM)
	draw_arc(Vector2(nx, bar.position.y - 18), 15, 0, TAU, 28, UiKit.INK, 5.0, true)
	# крупный таймер
	var left_frac := 1.0 - t_ratio
	var phase := ""
	var phase_col := UiKit.INK_SOFT
	if elapsed < ok_start:
		phase = "Ещё сыровато…"
	elif elapsed < p_start:
		phase = "Почти готово!"
		phase_col = Color("#b8781e")
	elif elapsed <= p_end:
		phase = "Самое время! Пора доставать!"
		phase_col = Color("#3f7a2e")
	elif elapsed <= ok_end:
		phase = "Уже пора! Не переготовьте!"
		phase_col = Color("#b8641e")
	else:
		phase = "Переготовили!"
		phase_col = Color("#a52a24")
	_text(Rect2(panel.position.x + 24, panel.position.y + 192, panel.size.x - 48, 74), "%.1f с" % maxf(0.0, total - elapsed), 62, UiKit.INK, HORIZONTAL_ALIGNMENT_CENTER, true)
	_text(Rect2(panel.position.x + 20, panel.position.y + 270, panel.size.x - 40, 46), phase, 28, phase_col, HORIZONTAL_ALIGNMENT_CENTER, false)
	return phase


func _calc_timing_quality(elapsed: float, total: float, p_start: float, p_end: float, ok_start: float, ok_end: float) -> float:
	if elapsed >= p_start and elapsed <= p_end:
		return 1.0
	if elapsed < ok_start:
		return lerpf(0.08, 0.35, clampf(elapsed / maxf(0.1, ok_start), 0.0, 1.0))
	if elapsed > ok_end:
		return lerpf(0.35, 0.05, clampf((elapsed - ok_end) / maxf(0.1, total - ok_end), 0.0, 1.0))
	if elapsed < p_start:
		return lerpf(0.4, 0.9, clampf((elapsed - ok_start) / maxf(0.1, p_start - ok_start), 0.0, 1.0))
	return lerpf(0.9, 0.4, clampf((elapsed - p_end) / maxf(0.1, ok_end - p_end), 0.0, 1.0))


func _phase_name(elapsed: float, p_start: float, p_end: float, ok_start: float, ok_end: float) -> String:
	if elapsed < ok_start:
		return "raw"
	if elapsed < p_start:
		return "almost"
	if elapsed <= p_end:
		return "perfect"
	if elapsed <= ok_end:
		return "late"
	return "over"


func _angle_delta(a: float, b: float) -> float:
	var d := a - b
	while d > PI:
		d -= TAU
	while d < -PI:
		d += TAU
	return d


func _blob_points(c: Vector2, rx: float, ry: float, n: int = 28, wobble: float = 0.03, seed: int = 1) -> PackedVector2Array:
	var rng := RandomNumberGenerator.new()
	rng.seed = seed
	var pts := PackedVector2Array()
	var ph := rng.randf() * TAU
	for i in range(n):
		var a := TAU * i / n
		var k := 1.0 + wobble * (0.6 * sin(a * 3.0 + ph) + 0.4 * sin(a * 5.0 + ph * 1.7))
		pts.append(c + Vector2(cos(a) * rx * k, sin(a) * ry * k))
	return pts


func _draw_closed_poly(pts: PackedVector2Array, fill: Color, outline: Color = UiKit.INK, w: float = 5.0) -> void:
	draw_colored_polygon(pts, fill)
	var closed := pts.duplicate()
	closed.append(pts[0])
	draw_polyline(closed, outline, w, true)


func _draw_progress_bar(rect: Rect2, ratio: float, color: Color, bg: Color = Color("#dcc9a8")) -> void:
	draw_style_box(_sb(bg, UiKit.INK, 4, 14, 0), rect)
	var r := clampf(ratio, 0.0, 1.0)
	if r > 0.01:
		var w: float = maxf(16.0, (rect.size.x - 8.0) * r)
		draw_style_box(_sb(color, color.darkened(0.25), 2, 10, 0), Rect2(rect.position.x + 4, rect.position.y + 4, w, rect.size.y - 8.0))
