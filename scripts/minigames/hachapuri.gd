class_name HachapuriMinigame
extends MinigameBase
## Хачапури (по-аджарски — лодочка, по-имеретински — круглая лепёшка):
## 1) замесить тесто круговыми движениями, 2) выбрать сыр, 3) сформировать
## лодочку/лепёшку, ведя палец по пунктиру, 4) испечь по таймеру,
## 5) добавить масло (и яйцо для аджарского), 6) подать.

const STEPS := 6
const BOARD := Rect2(52, 128, 688, 564)
const SIDE := Rect2(760, 128, 476, 564)
const DOUGH_C := Vector2(392, 420)
const TARGET_C := Vector2(380, 420)
const BAKE_C := Vector2(380, 432)
const TAKE_RECT := Rect2(776, 596, 438, 96)
const SERVE_RECT := Rect2(862, 582, 370, 96)

var _shape := "boat"
var _toppings: Array = []
var _options: Array = []
var _group_id := "cheese"
var _phase := "knead"

var _knead_progress := 0.0
var _kneading := false
var _knead_last_angle := 0.0
var _knead_done_delay := -1.0
var _knead_cd := 0.0
var _knead_visual_angle := 0.0

var _selected := -1
var _choose_delay := -1.0

var _path: Array = []
var _trace_idx := 0
var _tracing := false
var _trace_err := 0.0
var _trace_samples := 0
var _shape_quality := 0.0
var _shape_done_delay := -1.0
var _warn_timer := 0.0
var _warn_text := ""

var _bake_elapsed := 0.0
var _timing_total := 14.0
var _p_start := 7.0
var _p_end := 10.5
var _ok_start := 5.4
var _ok_end := 12.2
var _timing_quality := 0.0
var _sizzle_cd := 0.0
var _bake_feedback := ""
var _bake_feedback_col := UiKit.INK
var _pressed_btn := ""

var _butter_added := false
var _egg_added := false
var _drag_item := ""
var _drag_pos := Vector2.ZERO
var _toppings_done_delay := -1.0


func _on_ready_game() -> void:
	step_total = STEPS
	_shape = str(dish.flow_params.get("shape", "boat"))
	_toppings = dish.flow_params.get("toppings", ["butter"])
	if _shape == "boat" and not _toppings.has("egg"):
		_toppings.append("egg")
	_timing_total = float(dish.flow_params.get("timer_total", 14.0))
	_p_start = float(dish.flow_params.get("perfect_start", 7.0))
	_p_end = float(dish.flow_params.get("perfect_end", 10.5))
	_ok_start = float(dish.flow_params.get("ok_start", 5.4))
	_ok_end = float(dish.flow_params.get("ok_end", 12.2))
	if not dish.ingredient_groups.is_empty():
		var group: Dictionary = dish.ingredient_groups[0]
		_group_id = str(group.get("id", "cheese"))
		_options = group.get("options", [])
	_build_path()
	_phase = "knead"
	step_no = 1
	hint_text = "Замесите тесто: растирайте его круговыми движениями пальца."


func _build_path() -> void:
	_path.clear()
	if _shape == "boat":
		var a0 := deg_to_rad(200.0)
		var a1 := deg_to_rad(-20.0)
		var n := 36
		for i in range(n + 1):
			var a := lerpf(a0, a1, float(i) / n)
			_path.append(Vector2(380, 384) + Vector2(cos(a) * 236.0, sin(a) * 184.0))
	else:
		var center := Vector2(380, 414)
		var n2 := 40
		for i in range(n2 + 1):
			var a := -PI * 0.5 - TAU * float(i) / n2
			_path.append(center + Vector2(cos(a) * 222.0, sin(a) * 190.0))


func _set_hint(t: String) -> void:
	hint_text = t


func _need_butter() -> bool:
	return _toppings.has("butter")


func _need_egg() -> bool:
	return _toppings.has("egg")


func _chip_rects() -> Dictionary:
	var out := {}
	if _need_butter() and _need_egg():
		out["butter"] = Rect2(SIDE.position.x + 22, 258, 206, 188)
		out["egg"] = Rect2(SIDE.position.x + 246, 258, 208, 188)
	elif _need_butter():
		out["butter"] = Rect2(SIDE.position.x + 110, 250, 256, 210)
	elif _need_egg():
		out["egg"] = Rect2(SIDE.position.x + 110, 250, 256, 210)
	return out


func _option_cards() -> Array:
	return _option_grid(Rect2(SIDE.position.x + 22, 242, SIDE.size.x - 44, 380), _options.size(), 1, 14.0, 114.0)


func _tick(delta: float) -> void:
	if _warn_timer > 0.0:
		_warn_timer -= delta
	if _knead_cd > 0.0:
		_knead_cd -= delta

	if _kneading:
		_knead_visual_angle += delta * 2.4
		AudioManager.start_loop("rub_loop", -13.0)
	else:
		AudioManager.stop_loop("rub_loop")

	if _knead_done_delay >= 0.0:
		_knead_done_delay -= delta
		if _knead_done_delay <= 0.0:
			_knead_done_delay = -1.0
			_phase = "choose"
			step_no = 2
			_set_hint("Выберите сыр для хачапури — от него зависит вкус и цена.")

	if _choose_delay >= 0.0:
		_choose_delay -= delta
		if _choose_delay <= 0.0:
			_choose_delay = -1.0
			_phase = "shape"
			step_no = 3
			_trace_idx = 0
			_tracing = false
			_trace_err = 0.0
			_trace_samples = 0
			if _shape == "boat":
				_set_hint("Проведите пальцем по пунктиру от зелёного кружка.")
			else:
				_set_hint("Проведите пальцем по пунктиру от зелёного кружка.")

	if _shape_done_delay >= 0.0:
		_shape_done_delay -= delta
		if _shape_done_delay <= 0.0:
			_shape_done_delay = -1.0
			_phase = "bake"
			step_no = 4
			_boil_enter_bake()

	if _phase == "bake":
		_bake_elapsed += delta
		_sizzle_cd -= delta
		if _sizzle_cd <= 0.0:
			_sizzle_cd = 1.1
			_sfx("sizzle", -15.0, randf_range(0.9, 1.1))

	if _toppings_done_delay >= 0.0:
		_toppings_done_delay -= delta
		if _toppings_done_delay <= 0.0:
			_toppings_done_delay = -1.0
			_phase = "serve"
			step_no = 6
			_set_hint("Хачапури готово! Нажмите «Подать на стол».")


func _boil_enter_bake() -> void:
	_bake_elapsed = 0.0
	_sizzle_cd = 0.4
	_pressed_btn = ""
	_set_hint("Следите за таймером и достаньте хачапури в зелёной зоне!")


# ---------------------------------------------------------------- ввод

func _pointer_down(p: Vector2) -> void:
	match _phase:
		"knead":
			if p.distance_to(DOUGH_C) <= 215.0:
				_kneading = true
				_knead_last_angle = atan2(p.y - DOUGH_C.y, p.x - DOUGH_C.x)
				AudioManager.start_loop("rub_loop", -13.0)
				if _knead_cd <= 0.0:
					_sfx("knead", -7.0, randf_range(0.9, 1.1))
					_knead_cd = 0.3
		"choose":
			var cards := _option_cards()
			for i in range(cards.size()):
				if cards[i].has_point(p):
					_selected = i
					_choose_delay = 0.35
					_sfx("pop", -2.0)
					_set_hint("Отличный выбор! Сейчас сформируем хачапури…")
					return
		"shape":
			if _shape_done_delay < 0.0 and not _tracing and not _path.is_empty():
				if p.distance_to(_path[0]) <= 78.0:
					_tracing = true
					_trace_idx = 1
					_trace_err = p.distance_to(_path[0]) / 100.0
					_trace_samples = 1
					_sfx("pop", -8.0)
				else:
					_warn_text = "Начните с зелёного кружка в начале пунктира!"
					_warn_timer = 1.4
		"bake":
			if TAKE_RECT.has_point(p):
				_pressed_btn = "take"
				_take_from_oven()
		"toppings":
			var chips := _chip_rects()
			for key in chips.keys():
				if chips[key].has_point(p):
					if key == "butter" and _butter_added:
						return
					if key == "egg" and _egg_added:
						return
					_drag_item = key
					_drag_pos = p
					_sfx("pop", -5.0)
					return
		"serve":
			if SERVE_RECT.has_point(p):
				_pressed_btn = "serve"
				_serve()


func _pointer_move(p: Vector2) -> void:
	match _phase:
		"knead":
			if _kneading:
				var ang := atan2(p.y - DOUGH_C.y, p.x - DOUGH_C.x)
				var da := absf(_angle_delta(ang, _knead_last_angle))
				_knead_last_angle = ang
				if da < 1.2:
					_knead_progress = clampf(_knead_progress + da / (TAU * 1.6), 0.0, 1.0)
					if _knead_cd <= 0.0:
						_sfx("knead", -8.0, randf_range(0.9, 1.15))
						_knead_cd = 0.3
				if _knead_progress >= 1.0 and _knead_done_delay < 0.0:
					_kneading = false
					_knead_done_delay = 0.55
					AudioManager.stop_loop("rub_loop")
					_sfx("success", -5.0)
					_set_hint("Тесто замешено и стало мягким! Выберите сыр.")
		"shape":
			if _tracing and not _path.is_empty() and _trace_idx < _path.size():
				var dist: float = p.distance_to(_path[_trace_idx])
				# Аккуратность считаем по расстоянию до ближайшей точки идеального контура,
				# а не до «убегающей» вперёд целевой точки.
				var dmin := 999.0
				var i0: int = maxi(0, _trace_idx - 10)
				var i1: int = mini(_path.size() - 1, _trace_idx + 12)
				for i in range(i0, i1 + 1):
					dmin = minf(dmin, p.distance_to(_path[i]))
				_trace_err += clampf(dmin / 95.0, 0.0, 1.0)
				_trace_samples += 1
				if dist <= 62.0:
					while _trace_idx < _path.size() and p.distance_to(_path[_trace_idx]) <= 62.0:
						_trace_idx += 1
					if _trace_idx >= _path.size():
						_finish_shape()
		"toppings":
			if _drag_item != "":
				_drag_pos = p


func _pointer_up(p: Vector2) -> void:
	_pressed_btn = ""
	match _phase:
		"knead":
			_kneading = false
			AudioManager.stop_loop("rub_loop")
		"shape":
			_tracing = false
		"toppings":
			if _drag_item != "":
				if p.distance_to(TARGET_C) <= 175.0:
					var item := _drag_item
					if item == "butter" and not _butter_added:
						_butter_added = true
						_sfx("plop", -5.0, 1.2)
						_sfx("sizzle", -9.0)
					elif item == "egg" and not _egg_added:
						_egg_added = true
						_sfx("crack", -3.0)
						_sfx("plop", -7.0, 1.0)
					_check_toppings_done()
				else:
					_sfx("whoosh", -10.0)
				_drag_item = ""


func _finish_shape() -> void:
	var avg := _trace_err / float(max(1, _trace_samples))
	_shape_quality = clampf(1.0 - 0.78 * avg, 0.25, 1.0)
	_tracing = false
	_shape_done_delay = 0.7
	_sfx("sparkle", -5.0)
	if _shape == "boat":
		_set_hint("Лодочка готова! Аккуратность: %d%%. Отправляем в печь…" % int(round(_shape_quality * 100.0)))
	else:
		_set_hint("Лепёшка готова! Аккуратность: %d%%. Отправляем в печь…" % int(round(_shape_quality * 100.0)))


func _take_from_oven() -> void:
	if _phase != "bake":
		return
	_timing_quality = _calc_timing_quality(_bake_elapsed, _timing_total, _p_start, _p_end, _ok_start, _ok_end)
	var ph := _phase_name(_bake_elapsed, _p_start, _p_end, _ok_start, _ok_end)
	if ph == "perfect":
		_bake_feedback = "Идеально! Румяная корочка и тянущийся сыр."
		_bake_feedback_col = Color("#3f7a2e")
	elif ph == "almost" or ph == "late":
		_bake_feedback = "Вкусно! Но в зелёную зону можно было попасть точнее."
		_bake_feedback_col = Color("#a86a1e")
	elif ph == "raw":
		_bake_feedback = "Недопекли: тесто внутри сыровато."
		_bake_feedback_col = Color("#7a5a8a")
	else:
		_bake_feedback = "Перепекли: корочка подгорела."
		_bake_feedback_col = Color("#a52a24")
	_sfx("bell", -4.0)
	if _toppings.is_empty():
		_phase = "serve"
		step_no = 6
		_set_hint("Хачапури готово! Нажмите «Подать на стол».")
	else:
		_phase = "toppings"
		step_no = 5
		_drag_item = ""
		if _need_butter() and _need_egg():
			_set_hint("Перетащите масло и яйцо на горячее хачапури.")
		else:
			_set_hint("Перетащите масло на горячее хачапури.")


func _check_toppings_done() -> void:
	var done := true
	if _need_butter() and not _butter_added:
		done = false
	if _need_egg() and not _egg_added:
		done = false
	if done:
		_toppings_done_delay = 0.6
		_sfx("success", -5.0)
		_set_hint("Всё добавлено! Хачапури тает во рту…")


func _serve() -> void:
	if _phase != "serve":
		return
	AudioManager.stop_all_loops()
	_sfx("success", -3.0)
	var opt: Dictionary = _options[_selected] if _selected >= 0 and _selected < _options.size() else {}
	var result := {
		"dish_id": dish.id,
		"name": dish.display_name,
		"choice_map": {_group_id: str(opt.get("id", ""))},
		"chosen_ids": [str(opt.get("id", ""))],
		"chosen_names": [str(opt.get("name", ""))],
		"timing": _timing_quality,
		"precision": _shape_quality,
		"taste": float(opt.get("taste", 0.8)),
		"bake_feedback": _bake_feedback
	}
	_finish_game(result)


# ---------------------------------------------------------------- рисование

func _selected_cheese_color() -> Color:
	if _selected >= 0 and _selected < _options.size():
		return Color(str(_options[_selected].get("color", "#f5d47a")))
	return Color("#f5d47a")


func _draw_boat_full(c: Vector2, rx: float, ry: float, crust: Color, cheese: Color, with_butter: bool = false, with_egg: bool = false, steam_t: float = -1.0, spots: bool = true) -> void:
	var outer: Array = []
	var inner: Array = []
	var n := 28
	for i in range(n + 1):
		var a := lerpf(deg_to_rad(200.0), deg_to_rad(-20.0), float(i) / n)
		outer.append(c + Vector2(cos(a) * rx, sin(a) * ry))
		inner.append(c + Vector2(cos(a) * (rx - 48.0), sin(a) * (ry - 48.0)))
	var poly := PackedVector2Array()
	for pt in outer:
		poly.append(pt)
	for i in range(inner.size() - 1, -1, -1):
		poly.append(inner[i])
	_draw_closed_poly(poly, crust, UiKit.INK, 6.0)
	# подрумяненные пятна на бортике
	if spots:
		for i in [3, 8, 13, 18, 23]:
			var a2 := lerpf(deg_to_rad(200.0), deg_to_rad(-20.0), float(i) / n)
			var sp := c + Vector2(cos(a2) * (rx - 22.0), sin(a2) * (ry - 22.0))
			draw_circle(sp, 13.0, crust.darkened(0.2))
			draw_circle(sp + Vector2(-3, -3), 5.0, crust.lightened(0.2))
	# сырная начинка
	var cheese_poly := PackedVector2Array()
	for pt in inner:
		cheese_poly.append(pt + Vector2(0, -4))
	_draw_closed_poly(cheese_poly, cheese, cheese.darkened(0.32), 4.5)
	for i in range(5):
		var bx := c.x + (i - 2) * rx * 0.28
		var by := c.y + ry * 0.22 + (i % 2) * 12.0
		draw_circle(Vector2(bx, by), 9.0, cheese.lightened(0.22))
		draw_arc(Vector2(bx, by), 9.0, 0, TAU, 16, cheese.darkened(0.25), 2.5, true)
	if with_butter:
		draw_style_box(_sb(Color("#ffe27a"), Color("#b8862e"), 3, 6, 0), Rect2(c.x + rx * 0.14, c.y - 22, rx * 0.24, 26))
		draw_circle(Vector2(c.x + rx * 0.2, c.y + 8), 11.0, Color("#ffe27a"))
	if with_egg:
		var wp := _blob_points(c + Vector2(0, -6), rx * 0.24, ry * 0.17, 22, 0.08, 31)
		_draw_closed_poly(wp, Color("#fffaf0"), Color("#c9ad7a"), 4.0)
		draw_circle(c + Vector2(2, -8), rx * 0.095, Color("#f3b336"))
		draw_arc(c + Vector2(2, -8), rx * 0.095, 0, TAU, 22, Color("#b87a1e"), 4.0, true)
		draw_circle(c + Vector2(-6, -15), 6.0, Color("#ffe08a"))
	if steam_t >= 0.0:
		_draw_steam(c.x, c.y - ry * 0.5, steam_t, 0.85, Color(1, 0.97, 0.92, 0.55))


func _draw_round_full(c: Vector2, rx: float, ry: float, crust: Color, with_butter: bool = false, spots: bool = true) -> void:
	draw_circle(c + Vector2(0, ry * 0.72), rx * 0.8, Color(0.15, 0.09, 0.06, 0.15))
	var blob := _blob_points(c, rx, ry, 36, 0.03, 17)
	_draw_closed_poly(blob, crust, UiKit.INK, 6.0)
	if spots:
		for i in range(8):
			var a := i * 0.85 + 0.3
			var rr := 0.55 + 0.26 * ((i * 7) % 3) / 2.0
			var sp := c + Vector2(cos(a) * rx * rr, sin(a) * ry * rr)
			draw_circle(sp, rx * 0.085, crust.darkened(0.2))
			draw_circle(sp + Vector2(-4, -4), rx * 0.03, crust.lightened(0.2))
	# масляный блик
	draw_arc(c + Vector2(-rx * 0.12, -ry * 0.1), rx * 0.58, PI * 1.1, PI * 1.45, 14, crust.lightened(0.35), 8.0, true)
	if with_butter:
		for i in range(3):
			draw_arc(c + Vector2(0, 0), rx * (0.3 + i * 0.15), PI * 0.25 + i, PI * 0.7 + i, 10, Color(1, 0.95, 0.7, 0.55), 5.0, true)
		draw_circle(c + Vector2(rx * 0.25, -ry * 0.25), rx * 0.09, Color("#fff0a0"))


func _draw_scene() -> void:
	match _phase:
		"knead": _draw_knead()
		"choose": _draw_choose()
		"shape": _draw_shape()
		"bake": _draw_bake()
		"toppings": _draw_toppings()
		"serve": _draw_serve()


func _draw_knead() -> void:
	_round_rect(BOARD, Color("#d9a05b"), UiKit.INK, 6, 26, 8)
	for i in range(6):
		var y := BOARD.position.y + 50 + i * 86
		draw_line(Vector2(BOARD.position.x + 20, y), Vector2(BOARD.position.x + BOARD.size.x - 20, y + 4), Color("#bd8343"), 3.0, true)
	# тесто
	var wob := 0.05 + (0.04 * sin(_time * 9.0) if _kneading else 0.015 * sin(_time * 2.0))
	draw_circle(DOUGH_C + Vector2(0, 14), 155.0, Color(0.2, 0.12, 0.08, 0.16))
	var blob := _blob_points(DOUGH_C, 148.0, 138.0, 40, wob, 5)
	_draw_closed_poly(blob, Color("#f7e7c9"), UiKit.INK, 6.0)
	var inner := _blob_points(DOUGH_C + Vector2(0, -4), 112.0, 102.0, 36, 0.03, 6)
	var ic := inner.duplicate(); ic.append(inner[0])
	draw_polyline(ic, Color("#d9bf94"), 3.0, true)
	for i in range(6):
		var a := i * 1.05 + 0.4
		draw_arc(DOUGH_C + Vector2(cos(a) * 64.0, sin(a) * 56.0), 28.0, a, a + 2.0, 8, Color("#cfae7e"), 4.0, true)
	for i in range(10):
		var a2 := i * 2.1
		draw_circle(DOUGH_C + Vector2(cos(a2) * (166.0 + (i % 2) * 22.0), sin(a2) * (152.0 + (i % 3) * 16.0)), 4.5, Color(1, 0.98, 0.93, 0.6))
	# круговые стрелки-подсказки
	draw_arc(DOUGH_C, 208.0, -PI * 0.85, -PI * 0.15, 20, Color("#8f5a2a"), 7.0, true)
	var ae := DOUGH_C + Vector2(cos(-PI * 0.15), sin(-PI * 0.15)) * 208.0
	draw_colored_polygon(PackedVector2Array([ae + Vector2(18, -2), ae + Vector2(-8, 16), ae + Vector2(-6, -14)]), Color("#8f5a2a"))
	draw_arc(DOUGH_C, 208.0, PI * 0.15, PI * 0.85, 20, Color("#8f5a2a"), 7.0, true)
	var ae2 := DOUGH_C + Vector2(cos(PI * 0.85), sin(PI * 0.85)) * 208.0
	draw_colored_polygon(PackedVector2Array([ae2 + Vector2(-18, 2), ae2 + Vector2(8, -16), ae2 + Vector2(6, 14)]), Color("#8f5a2a"))
	# правая панель
	_round_rect(SIDE, Color("#fff3da"), UiKit.INK, 5, 24, 8)
	_text(Rect2(SIDE.position.x + 20, SIDE.position.y + 20, SIDE.size.x - 40, 46), "Замешиваем тесто", 36, UiKit.INK, HORIZONTAL_ALIGNMENT_CENTER, true)
	_tex_fit(dish.icon_path, Rect2(SIDE.position.x + 124, SIDE.position.y + 74, 228, 220))
	_text(Rect2(SIDE.position.x + 30, SIDE.position.y + 304, SIDE.size.x - 60, 38), "Растирайте тесто круговыми", 28, UiKit.INK, HORIZONTAL_ALIGNMENT_CENTER)
	_text(Rect2(SIDE.position.x + 30, SIDE.position.y + 340, SIDE.size.x - 60, 38), "движениями пальца по кругу", 28, UiKit.INK, HORIZONTAL_ALIGNMENT_CENTER)
	_draw_progress_bar(Rect2(SIDE.position.x + 46, SIDE.position.y + 410, SIDE.size.x - 92, 42), _knead_progress, Color("#6aa344"))
	_text(Rect2(SIDE.position.x + 40, SIDE.position.y + 460, SIDE.size.x - 80, 38), "Замешано: %d%%" % int(_knead_progress * 100.0), 28, UiKit.INK, HORIZONTAL_ALIGNMENT_CENTER)
	_text(Rect2(SIDE.position.x + 40, SIDE.position.y + 508, SIDE.size.x - 80, 34), "Совет: не отрывайте палец от теста.", 22, UiKit.INK_SOFT, HORIZONTAL_ALIGNMENT_CENTER)


func _draw_choose() -> void:
	_round_rect(BOARD, Color("#d9a05b"), UiKit.INK, 6, 26, 8)
	_draw_round_full(Vector2(392, 420), 190.0, 150.0, Color("#f1d6a4"), false, false)
	_text(Rect2(BOARD.position.x + 24, BOARD.position.y + 18, 420, 40), "Тесто готово!", 30, Color("#5a351e"), HORIZONTAL_ALIGNMENT_LEFT, true)
	# правая панель
	_round_rect(SIDE, Color("#fff3da"), UiKit.INK, 5, 24, 8)
	_text(Rect2(SIDE.position.x + 18, SIDE.position.y + 18, SIDE.size.x - 36, 44), "Какой сыр возьмём?", 34, UiKit.INK, HORIZONTAL_ALIGNMENT_CENTER, true)
	_text(Rect2(SIDE.position.x + 18, SIDE.position.y + 64, SIDE.size.x - 36, 34), "Сыр влияет на вкус, оценку и цену блюда", 23, UiKit.INK_SOFT, HORIZONTAL_ALIGNMENT_CENTER)
	var cards := _option_cards()
	for i in range(cards.size()):
		_draw_option_card(cards[i], _options[i], _selected == i, false)


func _draw_shape() -> void:
	_round_rect(Rect2(52, 128, 688, 564), Color("#e9c58f"), UiKit.INK, 5, 24, 8)
	var done := _shape_done_delay >= 0.0
	var cheese := _selected_cheese_color()
	if done:
		if _shape == "boat":
			_draw_boat_full(TARGET_C + Vector2(0, 12), 236.0, 186.0, Color("#e2a552"), cheese, false, false, -1.0)
		else:
			_draw_round_full(TARGET_C + Vector2(0, 8), 222.0, 190.0, Color("#e2a552"), false)
	else:
		# пунктирная направляющая
		for i in range(_path.size()):
			var pt: Vector2 = _path[i]
			if i < _trace_idx:
				continue
			draw_circle(pt, 8.0, Color(1, 1, 1, 0.75))
			draw_arc(pt, 8.0, 0, TAU, 12, Color("#8f6a42"), 3.0, true)
		# уже проведённая часть
		if _trace_idx >= 2:
			var drawn := PackedVector2Array()
			for i in range(min(_trace_idx + 1, _path.size())):
				drawn.append(_path[i])
			draw_polyline(drawn, UiKit.INK, 62.0, true)
			draw_polyline(drawn, Color("#f3dab0"), 50.0, true)
			draw_polyline(drawn, Color("#fff0d4"), 24.0, true)
			# сыр внутри по мере формирования
			if _trace_idx > _path.size() / 2 - 5:
				draw_circle(TARGET_C + Vector2(0, 40), 56.0, Color(cheese, 0.85))
		# маркеры старта и текущей цели
		if not _path.is_empty():
			var pulse := 1.0 + 0.16 * sin(_time * 7.0)
			var sp: Vector2 = _path[0]
			draw_circle(sp, 25.0 * pulse, Color(1, 1, 1, 0.85))
			draw_circle(sp, 16.0, Color("#6aa344"))
			draw_arc(sp, 16.0, 0, TAU, 20, UiKit.INK, 4.0, true)
			if _trace_idx < _path.size():
				var tp: Vector2 = _path[_trace_idx]
				draw_circle(tp, 20.0, Color(1, 1, 1, 0.7))
				draw_circle(tp, 12.0, Color("#e07a2e"))
				draw_arc(tp, 12.0, 0, TAU, 16, UiKit.INK, 4.0, true)
			if _trace_idx <= 1:
				var label := "Начните здесь!" if _shape == "boat" else "Начните с зелёного кружка!"
				_text(Rect2(sp.x - 160, sp.y - 64, 320, 38), label, 26, Color("#3f5f22"), HORIZONTAL_ALIGNMENT_CENTER)
		if _warn_timer > 0.0:
			_text(Rect2(72, 638, 648, 38), _warn_text, 26, Color("#a52a24"), HORIZONTAL_ALIGNMENT_CENTER)
	# правая панель
	_round_rect(SIDE, Color("#fff3da"), UiKit.INK, 5, 24, 8)
	var ttl := "Формируем лодочку" if _shape == "boat" else "Формируем лепёшку"
	_text(Rect2(SIDE.position.x + 18, SIDE.position.y + 20, SIDE.size.x - 36, 44), ttl, 34, UiKit.INK, HORIZONTAL_ALIGNMENT_CENTER, true)
	_tex_fit(dish.icon_path, Rect2(SIDE.position.x + 140, SIDE.position.y + 76, 196, 186))
	var ratio := float(_trace_idx) / float(max(1, _path.size() - 1))
	_draw_progress_bar(Rect2(SIDE.position.x + 44, SIDE.position.y + 288, SIDE.size.x - 88, 38), ratio, Color("#6aa344"))
	_text(Rect2(SIDE.position.x + 24, SIDE.position.y + 334, SIDE.size.x - 48, 36), "Пройдено по контуру: %d%%" % int(ratio * 100.0), 27, UiKit.INK, HORIZONTAL_ALIGNMENT_CENTER)
	var live_q := 1.0
	if _trace_samples > 0:
		live_q = clampf(1.0 - 0.78 * (_trace_err / float(_trace_samples)), 0.0, 1.0)
	_text(Rect2(SIDE.position.x + 24, SIDE.position.y + 378, SIDE.size.x - 48, 36), "Аккуратность: %d%%" % int(round(live_q * 100.0)), 28, (Color("#3f7a2e") if live_q > 0.75 else Color("#a86a1e")), HORIZONTAL_ALIGNMENT_CENTER, true)
	var l1 := "Ведите палец от зелёного кружка."
	var l2 := "Не отклоняйтесь далеко от пунктира."
	_text(Rect2(SIDE.position.x + 26, SIDE.position.y + 440, SIDE.size.x - 52, 34), l1, 24, UiKit.INK_SOFT, HORIZONTAL_ALIGNMENT_CENTER)
	_text(Rect2(SIDE.position.x + 26, SIDE.position.y + 474, SIDE.size.x - 52, 34), l2, 24, UiKit.INK_SOFT, HORIZONTAL_ALIGNMENT_CENTER)


func _crust_color_for_bake(elapsed: float) -> Color:
	var k := clampf(elapsed / maxf(1.0, _timing_total), 0.0, 1.0)
	if k < 0.42:
		return Color("#efd5a6").lerp(Color("#dea04c"), k / 0.42)
	if k < 0.72:
		return Color("#dea04c").lerp(Color("#c98535"), (k - 0.42) / 0.30)
	return Color("#c98535").lerp(Color("#6b3a1a"), clampf((k - 0.72) / 0.28, 0.0, 1.0))


func _draw_bake() -> void:
	# левая часть: печь
	var area := Rect2(52, 128, 688, 564)
	_round_rect(area, Color("#b5663f"), UiKit.INK, 5, 24, 8)
	# кирпичики
	for row in range(8):
		for col in range(6):
			var bx := area.position.x + 16 + col * 114 + (56 if row % 2 else 0)
			var by := area.position.y + 16 + row * 68
			if bx + 100 < area.position.x + area.size.x - 6:
				draw_style_box(_sb(Color("#c4784e"), Color("#8f4a2a"), 3, 10, 0), Rect2(bx, by, 100, 56))
	# устье печи
	var mouth := Rect2(128, 236, 536, 384)
	draw_style_box(_sb(Color("#3a2218"), UiKit.INK, 6, 50, 0), mouth)
	draw_style_box(_sb(Color("#22120c"), Color("#8a4a2a"), 4, 42, 0), Rect2(144, 256, 504, 340))
	# жар и пламя
	var t := _time
	for i in range(6):
		var fx := 204.0 + i * 74.0
		var fh := 54.0 + 20.0 * sin(t * 8.0 + i * 1.2)
		var flame := PackedVector2Array([Vector2(fx - 24, 600), Vector2(fx - 10, 600 - fh * 0.55), Vector2(fx, 600 - fh), Vector2(fx + 11, 600 - fh * 0.55), Vector2(fx + 24, 600)])
		draw_colored_polygon(flame, Color("#e8782e") if i % 2 == 0 else Color("#f2b13a"))
		draw_circle(Vector2(fx, 588), 10.0, Color("#ffe27a"))
	# хачапури в печи
	var crust := _crust_color_for_bake(_bake_elapsed)
	var cheese := _selected_cheese_color()
	if _shape == "boat":
		_draw_boat_full(BAKE_C + Vector2(0, -8), 196.0, 148.0, crust, cheese, false, false, -1.0, true)
		# пар из печи
		_draw_steam(BAKE_C.x, BAKE_C.y - 86, _time, 0.8, Color(1, 0.9, 0.75, 0.35))
	else:
		_draw_round_full(BAKE_C + Vector2(0, -6), 172.0, 138.0, crust, false, true)
		_draw_steam(BAKE_C.x, BAKE_C.y - 88, _time, 0.8, Color(1, 0.9, 0.75, 0.35))
	# дверца-рамка и ручка
	draw_style_box(_sb(Color("#8a4a2a"), UiKit.INK, 5, 22, 4), Rect2(116, 222, 560, 416))
	# вырезаем «окно» поверх рамки: рисуем внутреннюю рамку печи заново
	draw_style_box(_sb(Color("#2a150e"), UiKit.INK, 5, 40, 0), Rect2(136, 244, 520, 366))
	# заново рисуем хачапури внутри окна (чтобы рамка не перекрывала)
	draw_style_box(_sb(Color("#22120c"), Color("#6b3520"), 4, 34, 0), Rect2(150, 258, 492, 338))
	for i in range(6):
		var fx2 := 204.0 + i * 74.0
		var fh2 := 46.0 + 18.0 * sin(t * 8.0 + i * 1.2)
		var flame2 := PackedVector2Array([Vector2(fx2 - 22, 592), Vector2(fx2 - 9, 592 - fh2 * 0.55), Vector2(fx2, 592 - fh2), Vector2(fx2 + 10, 592 - fh2 * 0.55), Vector2(fx2 + 22, 592)])
		draw_colored_polygon(flame2, Color("#e8782e") if i % 2 == 0 else Color("#f2b13a"))
	if _shape == "boat":
		_draw_boat_full(BAKE_C + Vector2(0, -24), 184.0, 136.0, crust, cheese, false, false, -1.0, true)
	else:
		_draw_round_full(BAKE_C + Vector2(0, -22), 160.0, 126.0, crust, false, true)
	draw_style_box(_sb(Color("#d9a05b"), UiKit.INK, 5, 16, 4), Rect2(346, 606, 100, 26))
	_text(Rect2(area.position.x + 20, area.position.y + 16, 420, 42), "Печь", 32, Color("#fff1d6"), HORIZONTAL_ALIGNMENT_LEFT, true, 4, UiKit.INK)
	# правая панель с таймером
	var panel := Rect2(760, 128, 474, 416)
	var ph := _phase_name(_bake_elapsed, _p_start, _p_end, _ok_start, _ok_end)
	_draw_timer_panel(panel, _bake_elapsed, _timing_total, _p_start, _p_end, _ok_start, _ok_end, "ТАЙМЕР ПЕЧИ")
	var ready := ph == "perfect" or ph == "late" or ph == "almost"
	var btn_col := Color("#5e8c3a") if ph == "perfect" else (UiKit.ORANGE if ready else Color("#a89070"))
	_draw_button(TAKE_RECT, "Достать из печи!", btn_col, _bake_elapsed >= 1.2, 34, _pressed_btn == "take", 1.0 if ph == "perfect" else 0.0)
	if ph == "perfect":
		_draw_msg_strip(Rect2(760, 550, 474, 38), "Пора! Румяная корочка!", Color("#3f7a2e"), 26)
	elif ph == "over":
		_draw_msg_strip(Rect2(760, 550, 474, 38), "Уже подгорает — доставайте!", Color("#a52a24"), 24)
	else:
		_draw_msg_strip(Rect2(760, 550, 474, 38), "Ждём зелёную зону…", UiKit.INK_SOFT, 25)


func _draw_chip(rect: Rect2, item: String, added: bool, dragging: bool) -> void:
	_round_rect(rect, Color("#fffaf0") if not added else Color("#e6efd8"), UiKit.GOLD if not added else UiKit.GREEN, 5, 22, 5)
	var c := rect.position + Vector2(rect.size.x * 0.5, 82)
	if item == "butter":
		# кусочек масла
		draw_style_box(_sb(Color("#ffe27a"), Color("#b8862e"), 5, 12, 4), Rect2(c.x - 46, c.y - 26, 92, 52))
		draw_line(Vector2(c.x - 34, c.y - 14), Vector2(c.x + 24, c.y - 14), Color(1, 1, 1, 0.5), 6.0, true)
		draw_circle(Vector2(c.x + 28, c.y + 22), 9.0, Color("#ffe27a"))
		_text(Rect2(rect.position.x, rect.position.y + 124, rect.size.x, 34), "Масло", 28, UiKit.INK, HORIZONTAL_ALIGNMENT_CENTER, true)
	elif item == "egg":
		var wp := _blob_points(c, 50.0, 40.0, 22, 0.08, 33)
		_draw_closed_poly(wp, Color("#fffaf0"), Color("#c9ad7a"), 4.5)
		draw_circle(c + Vector2(2, 0), 22.0, Color("#f3b336"))
		draw_arc(c + Vector2(2, 0), 22.0, 0, TAU, 22, Color("#b87a1e"), 4.0, true)
		draw_circle(c + Vector2(-5, -7), 6.0, Color("#ffe08a"))
		_text(Rect2(rect.position.x, rect.position.y + 124, rect.size.x, 34), "Яйцо", 28, UiKit.INK, HORIZONTAL_ALIGNMENT_CENTER, true)
	if added:
		draw_style_box(_sb(Color("#e6efd8"), Color("#5e8c3a"), 4, 16, 0), Rect2(rect.position.x + 16, rect.position.y + rect.size.y - 46, rect.size.x - 32, 36))
		_text(Rect2(rect.position.x + 16, rect.position.y + rect.size.y - 44, rect.size.x - 32, 32), "Добавлено!", 24, Color("#3f7a2e"), HORIZONTAL_ALIGNMENT_CENTER, true)
	elif dragging:
		draw_style_box(_sb(Color("#f3e4c8"), Color("#b8a482"), 3, 16, 0), Rect2(rect.position.x + 16, rect.position.y + rect.size.y - 46, rect.size.x - 32, 36))
		_text(Rect2(rect.position.x + 16, rect.position.y + rect.size.y - 44, rect.size.x - 32, 32), "Перетащите на блюдо", 21, UiKit.INK_SOFT, HORIZONTAL_ALIGNMENT_CENTER)
	else:
		_text(Rect2(rect.position.x, rect.position.y + rect.size.y - 40, rect.size.x, 30), "потяните пальцем", 21, UiKit.INK_SOFT, HORIZONTAL_ALIGNMENT_CENTER)


func _draw_floating_item(item: String, pos: Vector2) -> void:
	draw_circle(pos + Vector2(4, 8), 36, Color(0.15, 0.09, 0.06, 0.2))
	if item == "butter":
		draw_style_box(_sb(Color("#ffe27a"), UiKit.INK, 5, 12, 4), Rect2(pos.x - 42, pos.y - 26, 84, 52))
		draw_line(pos + Vector2(-30, -12), pos + Vector2(22, -12), Color(1, 1, 1, 0.5), 6.0, true)
	else:
		var wp := _blob_points(pos, 48.0, 38.0, 22, 0.08, 33)
		_draw_closed_poly(wp, Color("#fffaf0"), Color("#c9ad7a"), 4.5)
		draw_circle(pos + Vector2(2, 0), 21.0, Color("#f3b336"))
		draw_arc(pos + Vector2(2, 0), 21.0, 0, TAU, 22, Color("#b87a1e"), 4.0, true)


func _draw_toppings() -> void:
	# левая часть: готовое горячее хачапури на доске
	_round_rect(BOARD, Color("#e9c58f"), UiKit.INK, 5, 24, 8)
	var crust := _crust_color_for_bake(_bake_elapsed)
	var cheese := _selected_cheese_color()
	if _shape == "boat":
		_draw_boat_full(TARGET_C + Vector2(0, 24), 238.0, 178.0, crust, cheese, _butter_added, _egg_added, _time, true)
	else:
		_draw_round_full(TARGET_C + Vector2(0, 10), 222.0, 184.0, crust, _butter_added, true)
		_draw_steam(TARGET_C.x, TARGET_C.y - 160, _time, 0.9, Color(1, 0.97, 0.92, 0.55))
	if _drag_item != "":
		var pulse := 1.0 + 0.08 * sin(_time * 8.0)
		if _toppings_remaining() == 1 or (_drag_item == "egg" and not _egg_added) or (_drag_item == "butter" and not _butter_added):
			draw_arc(TARGET_C + Vector2(0, 20), 110.0 * pulse, 0, TAU, 40, Color("#3f7a2e"), 8.0, true)
		_text(Rect2(TARGET_C.x - 180, TARGET_C.y + 196, 360, 38), "Отпустите палец над хачапури!", 26, Color("#3f5f22"), HORIZONTAL_ALIGNMENT_CENTER, true)
	# правая панель
	_round_rect(SIDE, Color("#fff3da"), UiKit.INK, 5, 24, 8)
	_text(Rect2(SIDE.position.x + 16, SIDE.position.y + 18, SIDE.size.x - 32, 42), "Последний штрих", 34, UiKit.INK, HORIZONTAL_ALIGNMENT_CENTER, true)
	var sub := "Перетащите масло и яйцо на горячее хачапури" if _need_egg() else "Перетащите масло на горячее хачапури"
	_text(Rect2(SIDE.position.x + 20, SIDE.position.y + 60, SIDE.size.x - 40, 34), sub, 23, UiKit.WINE, HORIZONTAL_ALIGNMENT_CENTER)
	var chips := _chip_rects()
	for key in chips.keys():
		var added: bool = _butter_added if key == "butter" else _egg_added
		_draw_chip(chips[key], key, added, _drag_item == key)
	# инфо о блюде
	var left_txt := ""
	if _need_butter() and not _butter_added:
		left_txt = "• Масло — для аромата и мягкости"
	if _need_egg() and not _egg_added:
		left_txt += ("
" if left_txt != "" else "") + "• Яйцо — визитная карточка аджарского хачапури"
	if left_txt != "":
		draw_multiline_string(UiKit.font_body(), Vector2(SIDE.position.x + 34, SIDE.position.y + 478), left_txt, HORIZONTAL_ALIGNMENT_LEFT, SIDE.size.x - 68, 23, 4, UiKit.INK_SOFT)
	else:
		_text(Rect2(SIDE.position.x + 20, SIDE.position.y + 480, SIDE.size.x - 40, 38), "Всё на месте! Сейчас подадим…", 26, Color("#3f7a2e"), HORIZONTAL_ALIGNMENT_CENTER, true)
	if _drag_item != "":
		_draw_floating_item(_drag_item, _drag_pos)


func _toppings_remaining() -> int:
	var r := 0
	if _need_butter() and not _butter_added:
		r += 1
	if _need_egg() and not _egg_added:
		r += 1
	return r


func _draw_serve() -> void:
	_round_rect(BOARD, Color("#fff3da"), UiKit.INK, 5, 24, 8)
	_tex_fit(dish.icon_path, Rect2(BOARD.position.x + 70, BOARD.position.y + 24, BOARD.size.x - 140, BOARD.size.y - 44))
	_round_rect(SIDE, Color("#fff3da"), UiKit.INK, 5, 24, 8)
	_text(Rect2(SIDE.position.x + 18, SIDE.position.y + 22, SIDE.size.x - 36, 42), "Хачапури готово!", 34, UiKit.INK, HORIZONTAL_ALIGNMENT_CENTER, true)
	_text(Rect2(SIDE.position.x + 26, SIDE.position.y + 76, SIDE.size.x - 52, 34), "Печь по таймеру: %d%%" % int(round(_timing_quality * 100.0)), 27, _bake_feedback_col, HORIZONTAL_ALIGNMENT_CENTER, true)
	_draw_stars(Vector2(SIDE.position.x + SIDE.size.x * 0.5 - 100, SIDE.position.y + 120), _timing_stars(), 5, 15.0, 40.0)
	var fb_rect := Rect2(SIDE.position.x + 28, SIDE.position.y + 168, SIDE.size.x - 56, 78)
	draw_multiline_string(UiKit.font_body(), fb_rect.position + Vector2(0, 26), _bake_feedback, HORIZONTAL_ALIGNMENT_CENTER, fb_rect.size.x, 24, 3, _bake_feedback_col)
	_text(Rect2(SIDE.position.x + 24, SIDE.position.y + 256, SIDE.size.x - 48, 34), "Форма и аккуратность: %d%%" % int(round(_shape_quality * 100.0)), 26, UiKit.INK, HORIZONTAL_ALIGNMENT_CENTER)
	_draw_stars(Vector2(SIDE.position.x + SIDE.size.x * 0.5 - 100, SIDE.position.y + 300), clampi(int(round(_shape_quality * 5.0)), 1, 5), 5, 15.0, 40.0)
	var opt_txt := "Сыр: " + (str(_options[_selected].get("name", "")) if _selected >= 0 and _selected < _options.size() else "—")
	_text(Rect2(SIDE.position.x + 24, SIDE.position.y + 352, SIDE.size.x - 48, 34), opt_txt, 26, UiKit.INK_SOFT, HORIZONTAL_ALIGNMENT_CENTER)
	_draw_button(SERVE_RECT, "Подать на стол!", Color("#5e8c3a"), true, 36, _pressed_btn == "serve", 1.0)


func _timing_stars() -> int:
	if _timing_quality >= 0.9:
		return 5
	if _timing_quality >= 0.72:
		return 4
	if _timing_quality >= 0.55:
		return 3
	if _timing_quality >= 0.35:
		return 2
	return 1
