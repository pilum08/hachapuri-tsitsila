class_name KhinkaliMinigame
extends MinigameBase
## Хинкали — главная мини-игра:
## 1) раскатать тесто, 2) выбрать начинку и разложить по кружочкам,
## 3) защипнуть каждую хинкали пальцем по кругу, 4) бросить в кипяток,
## 5) сварить по большому таймеру и выловить шумовкой, 6) поперчить и подать.

const STEPS := 6
const BOARD := Rect2(52, 128, 656, 564)
const SIDE := Rect2(736, 128, 518, 564)
const CIRCLE_CENTERS := [Vector2(196, 314), Vector2(452, 314), Vector2(196, 530), Vector2(452, 530)]
const CIRCLE_R := 82.0
const DOUGH_CENTER := Vector2(370, 430)
const PINCH_CENTER := Vector2(380, 404)
const PINCH_RIM := 152.0
const DUMB_POS := [Vector2(160, 270), Vector2(360, 244), Vector2(186, 492), Vector2(400, 474)]
const POT_DROP_CENTER := Vector2(928, 438)
const POT_TIMER_CENTER := Vector2(360, 430)
const TAKE_RECT := Rect2(776, 596, 438, 96)
const SERVE_RECT := Rect2(862, 582, 370, 96)

var _count := 4
var _options: Array = []
var _group_id := "filling"
var _phase := "roll"
var _hint_override := ""

var _roll_progress := 0.0
var _roll_pressing := false
var _roll_last_x := 0.0
var _roll_pin_x := 360.0
var _roll_done_delay := -1.0
var _roll_sfx_cd := 0.0

var _selected_filling := -1
var _filled: Array = []
var _fill_done_delay := -1.0
var _warn_timer := 0.0
var _warn_text := ""

var _pinch_index := 0
var _pinch_qualities: Array = []
var _pinch_done_wait := -1.0
var _pinch_start_angle := -PI * 0.5
var _pinch_cum := 0.0
var _pinch_prev_angle := 0.0
var _pinch_pinching := false
var _pinch_err_sum := 0.0
var _pinch_samples := 0
var _pinch_wrong := 0.0
var _pinch_last_quality := 0.0

var _in_pot: Array = []
var _drag_idx := -1
var _drag_pos := Vector2.ZERO
var _pot_done_delay := -1.0

var _boil_elapsed := 0.0
var _timing_quality := 0.0
var _timing_total := 14.0
var _p_start := 6.5
var _p_end := 10.5
var _ok_start := 4.8
var _ok_end := 12.2

var _pepper_progress := 0.0
var _pepper_down := false
var _pepper_last := Vector2.ZERO
var _pepper_pos := Vector2(650, 250)
var _pepper_specks: Array = []
var _pepper_spawn_acc := 0.0
var _pressed_btn := ""
var _cook_feedback := ""
var _cook_feedback_col := UiKit.INK


func _on_ready_game() -> void:
	step_total = STEPS
	_count = clampi(int(dish.flow_params.get("count", 4)), 2, 4)
	_timing_total = float(dish.flow_params.get("timer_total", 14.0))
	_p_start = float(dish.flow_params.get("perfect_start", 6.5))
	_p_end = float(dish.flow_params.get("perfect_end", 10.5))
	_ok_start = float(dish.flow_params.get("ok_start", 4.8))
	_ok_end = float(dish.flow_params.get("ok_end", 12.2))
	var gi := clampi(int(dish.flow_params.get("filling_group", 0)), 0, max(0, dish.ingredient_groups.size() - 1))
	if not dish.ingredient_groups.is_empty():
		var group: Dictionary = dish.ingredient_groups[gi]
		_group_id = str(group.get("id", "filling"))
		_options = group.get("options", [])
	_filled.clear(); _in_pot.clear(); _pinch_qualities.clear()
	for i in range(_count):
		_filled.append(false)
		_in_pot.append(false)
	_phase = "roll"
	step_no = 1
	hint_text = "Раскатайте тесто: водите пальцем влево-вправо по тесту."


func _set_hint(t: String) -> void:
	hint_text = t


func _tick(delta: float) -> void:
	if _warn_timer > 0.0:
		_warn_timer -= delta
	if _roll_sfx_cd > 0.0:
		_roll_sfx_cd -= delta

	if _roll_done_delay >= 0.0:
		_roll_done_delay -= delta
		if _roll_done_delay <= 0.0:
			_roll_done_delay = -1.0
			_phase = "choose"
			step_no = 2
			_set_hint("Выберите начинку, затем нажмите на каждый кружочек теста.")

	if _fill_done_delay >= 0.0:
		_fill_done_delay -= delta
		if _fill_done_delay <= 0.0:
			_fill_done_delay = -1.0
			_start_pinch()

	if _pinch_done_wait >= 0.0:
		_pinch_done_wait -= delta
		if _pinch_done_wait <= 0.0:
			_pinch_done_wait = -1.0
			if _pinch_index + 1 >= _count:
				_phase = "boil_drop"
				step_no = 4
				_drag_idx = -1
				_set_hint("Перетащите все хинкали в кастрюлю с кипящей водой.")
			else:
				_pinch_index += 1
				_reset_pinch()
				_set_hint("Ведите пальцем по часовой стрелке по краю кружочка.")

	if _pot_done_delay >= 0.0:
		_pot_done_delay -= delta
		if _pot_done_delay <= 0.0:
			_pot_done_delay = -1.0
			_phase = "boil_timer"
			step_no = 5
			_boil_elapsed = 0.0
			_set_hint("Следите за таймером и выловите шумовкой в зелёной зоне!")

	if _phase == "boil_timer":
		_boil_elapsed += delta
		AudioManager.start_loop("boil_loop", -8.0)

	if _phase == "pepper" and _pepper_down:
		_pepper_spawn_acc += delta
		while _pepper_spawn_acc >= 0.035:
			_pepper_spawn_acc -= 0.035
			_pepper_specks.append({
				"pos": _pepper_pos + Vector2(randf_range(-14, 14), 28),
				"vel": Vector2(randf_range(-30, 30), randf_range(240, 380)),
				"life": 0.9
			})
	# Обновляем перчинки
	for i in range(_pepper_specks.size() - 1, -1, -1):
		var sp: Dictionary = _pepper_specks[i]
		sp["life"] = float(sp["life"]) - delta
		sp["pos"] = Vector2(sp["pos"]) + Vector2(sp["vel"]) * delta
		if float(sp["life"]) <= 0.0:
			_pepper_specks.remove_at(i)


func _reset_pinch() -> void:
	_pinch_cum = 0.0
	_pinch_pinching = false
	_pinch_err_sum = 0.0
	_pinch_samples = 0
	_pinch_wrong = 0.0
	_pinch_start_angle = -PI * 0.5
	_pinch_last_quality = 0.0


func _start_pinch() -> void:
	_phase = "pinch"
	step_no = 3
	_pinch_index = 0
	_pinch_qualities.clear()
	_reset_pinch()
	_set_hint("Ведите пальцем по часовой стрелке по краю кружочка.")


# ---------------------------------------------------------------- ввод

func _filling_card_rects() -> Array:
	var out: Array = []
	for i in range(_options.size()):
		var r := int(i / 2)
		var c := i % 2
		out.append(Rect2(756 + c * 242, 232 + r * 148, 230, 134))
	return out


func _pointer_down(p: Vector2) -> void:
	if _warn_timer > 0.0 and _phase == "choose":
		pass
	match _phase:
		"roll":
			if Rect2(60, 140, 680, 540).has_point(p):
				_roll_pressing = true
				_roll_last_x = p.x
				_roll_pin_x = clampf(p.x, 160, 590)
				if _roll_sfx_cd <= 0.0:
					_sfx("roll", -6.0, randf_range(0.9, 1.1))
					_roll_sfx_cd = 0.25
		"choose":
			var cards := _filling_card_rects()
			for i in range(cards.size()):
				if cards[i].has_point(p):
					_selected_filling = i
					_phase = "fill"
					_sfx("pop", -2.0)
					_set_hint("Начинка выбрана! Нажмите на каждый кружочек теста, чтобы её выложить.")
					return
		"fill":
			for i in range(_count):
				if p.distance_to(CIRCLE_CENTERS[i]) <= CIRCLE_R + 8.0 and not _filled[i]:
					_filled[i] = true
					_sfx("plop", -4.0, 0.9 + i * 0.06)
					var left := 0
					for f in _filled:
						if not f:
							left += 1
					if left > 0:
						_set_hint("Начинка разложена! Осталось кружочков: %d." % left)
					else:
						_set_hint("Начинка разложена! Теперь защипнём каждую хинкали.")
						_fill_done_delay = 0.55
					return
		"pinch":
			if _pinch_done_wait < 0.0 and not _pinch_pinching:
				var d := p.distance_to(PINCH_CENTER)
				var ang := atan2(p.y - PINCH_CENTER.y, p.x - PINCH_CENTER.x)
				if absf(d - PINCH_RIM) <= 86.0:
					_pinch_pinching = true
					_pinch_prev_angle = ang
					if _pinch_cum <= 0.001:
						_pinch_start_angle = ang
					_sfx("pinch", -8.0, 0.8)
				else:
					_warn_text = "Поставьте палец на край кружочка и ведите по часовой стрелке!"
					_warn_timer = 1.4
		"boil_drop":
			for i in range(_count):
				if _in_pot[i]:
					continue
				var dpos: Vector2 = DUMB_POS[i]
				if p.distance_to(dpos) <= 78.0:
					_drag_idx = i
					_drag_pos = p
					_sfx("pop", -6.0, 1.1)
					return
		"boil_timer":
			if TAKE_RECT.has_point(p):
				_pressed_btn = "take"
				_take_from_pot()
		"pepper":
			if Rect2(210, 170, 640, 500).has_point(p):
				_pepper_down = true
				_pepper_last = p
				_pepper_pos = p
				_sfx("grind", -6.0)
		"serve":
			if SERVE_RECT.has_point(p):
				_pressed_btn = "serve"
				_serve()


func _pointer_move(p: Vector2) -> void:
	match _phase:
		"roll":
			if _roll_pressing:
				var dx := p.x - _roll_last_x
				_roll_last_x = p.x
				_roll_pin_x = clampf(p.x, 150, 600)
				if Rect2(50, 130, 690, 550).has_point(p) and absf(dx) > 0.15:
					_roll_progress = clampf(_roll_progress + absf(dx) / 560.0, 0.0, 1.0)
					if _roll_sfx_cd <= 0.0:
						_sfx("roll", -8.0, randf_range(0.9, 1.15))
						_roll_sfx_cd = 0.28
					if _roll_progress >= 1.0 and _roll_done_delay < 0.0:
						_roll_done_delay = 0.55
						_roll_pressing = false
						_sfx("success", -4.0)
						_set_hint("Отлично! Тесто раскатано — сейчас появятся кружочки.")
		"pinch":
			if not _pinch_pinching or _pinch_done_wait >= 0.0:
				return
			var vec := p - PINCH_CENTER
			var d := vec.length()
			var ang := atan2(vec.y, vec.x)
			var delta_ang := _angle_delta(ang, _pinch_prev_angle)
			_pinch_prev_angle = ang
			if delta_ang > 0.0:
				_pinch_cum += minf(delta_ang, 0.45)
			else:
				_pinch_wrong += minf(-delta_ang, 0.45)
			var radial := absf(d - PINCH_RIM)
			if radial <= 86.0:
				_pinch_err_sum += radial / 86.0
				_pinch_samples += 1
			if _pinch_cum >= TAU - 0.10:
				_finish_one_pinch()
		"boil_drop":
			if _drag_idx >= 0:
				_drag_pos = p
		"pepper":
			if _pepper_down:
				var d2 := p - _pepper_last
				_pepper_last = p
				_pepper_pos = p
				if Rect2(210, 170, 640, 500).has_point(p):
					_pepper_progress = clampf(_pepper_progress + absf(d2.x) * 0.0018 + absf(d2.y) * 0.0009, 0.0, 1.0)
					if _pepper_progress >= 1.0:
						_phase = "serve"
						step_no = 6
						_pepper_down = false
						_sfx("sparkle", -4.0)
						_set_hint("Хинкали готовы! Нажмите «Подать на стол».")


func _pointer_up(p: Vector2) -> void:
	_pressed_btn = ""
	match _phase:
		"roll":
			_roll_pressing = false
		"pinch":
			_pinch_pinching = false
		"boil_drop":
			if _drag_idx >= 0:
				var over_pot := p.distance_to(POT_DROP_CENTER) <= 185.0
				if over_pot:
					_in_pot[_drag_idx] = true
					_sfx("splash", -2.0, 0.9 + _drag_idx * 0.05)
					_sfx("plop", -8.0)
					var left := 0
					for v in _in_pot:
						if not v:
							left += 1
					if left > 0:
						_set_hint("Хорошо! Осталось бросить в кастрюлю: %d." % left)
					else:
						_set_hint("Все хинкали в кастрюле! Вода закипает…")
						_pot_done_delay = 0.6
				else:
					_sfx("whoosh", -10.0)
				_drag_idx = -1
		"pepper":
			_pepper_down = false


func _finish_one_pinch() -> void:
	var avg_err := _pinch_err_sum / float(max(1, _pinch_samples))
	var wrong_pen := clampf(_pinch_wrong / maxf(TAU, _pinch_cum), 0.0, 1.0)
	var q := clampf(1.0 - 0.62 * avg_err - 0.22 * wrong_pen, 0.25, 1.0)
	_pinch_last_quality = q
	_pinch_qualities.append(q)
	_pinch_pinching = false
	_pinch_done_wait = 0.8
	_sfx("pinch", -2.0, 1.0 + _pinch_index * 0.05)
	_sfx("star", -8.0)
	_set_hint("Хинкали №%d защипнута! Аккуратность: %d%%" % [_pinch_index + 1, int(round(q * 100.0))])


func _take_from_pot() -> void:
	if _phase != "boil_timer":
		return
	_timing_quality = _calc_timing_quality(_boil_elapsed, _timing_total, _p_start, _p_end, _ok_start, _ok_end)
	var ph := _phase_name(_boil_elapsed, _p_start, _p_end, _ok_start, _ok_end)
	if ph == "perfect":
		_cook_feedback = "Идеально сварены! Сок внутри, тесто упругое."
		_cook_feedback_col = Color("#3f7a2e")
	elif ph == "almost" or ph == "late":
		_cook_feedback = "Неплохо! Но в зелёную зону можно было попасть точнее."
		_cook_feedback_col = Color("#a86a1e")
	elif ph == "raw":
		_cook_feedback = "Недоварили: тесто жёстковато."
		_cook_feedback_col = Color("#7a5a8a")
	else:
		_cook_feedback = "Переварили: хинкали размякли."
		_cook_feedback_col = Color("#a52a24")
	AudioManager.stop_loop("boil_loop")
	_sfx("scoop", -2.0)
	if ph == "perfect":
		_sfx("sparkle", -6.0)
	_phase = "pepper"
	step_no = 6
	_pepper_progress = 0.0
	_pepper_down = false
	_pepper_pos = Vector2(650, 250)
	_pepper_specks.clear()
	_set_hint("Проведите пальцем-перечницей по тарелке.")


func _serve() -> void:
	if _phase != "serve":
		return
	AudioManager.stop_all_loops()
	_sfx("success", -3.0)
	var opt: Dictionary = _options[_selected_filling] if _selected_filling >= 0 and _selected_filling < _options.size() else {}
	var precision := 0.0
	for q in _pinch_qualities:
		precision += float(q)
	if not _pinch_qualities.is_empty():
		precision /= float(_pinch_qualities.size())
	else:
		precision = 1.0
	var result := {
		"dish_id": dish.id,
		"name": dish.display_name,
		"choice_map": {_group_id: str(opt.get("id", ""))},
		"chosen_ids": [str(opt.get("id", ""))],
		"chosen_names": [str(opt.get("name", ""))],
		"timing": _timing_quality,
		"precision": clampf(precision, 0.0, 1.0),
		"taste": float(opt.get("taste", 0.8)),
		"pinch_qualities": _pinch_qualities.duplicate(),
		"cook_feedback": _cook_feedback
	}
	_finish_game(result)


# ---------------------------------------------------------------- отрисовка

func _draw_progress_bar(rect: Rect2, ratio: float, color: Color, bg: Color = Color("#dcc9a8")) -> void:
	draw_style_box(_sb(bg, UiKit.INK, 4, 14, 0), rect)
	var r := clampf(ratio, 0.0, 1.0)
	if r > 0.01:
		var w: float = maxf(16.0, (rect.size.x - 8.0) * r)
		draw_style_box(_sb(color, color.darkened(0.25), 2, 10, 0), Rect2(rect.position.x + 4, rect.position.y + 4, w, rect.size.y - 8.0))


func _draw_board(rect: Rect2, flour: bool = true) -> void:
	_round_rect(rect, Color("#d9a05b"), UiKit.INK, 6, 26, 8)
	# древесные прожилки
	for i in range(7):
		var y := rect.position.y + 34 + i * (rect.size.y - 68) / 6.0
		draw_line(Vector2(rect.position.x + 18, y), Vector2(rect.position.x + rect.size.x - 18, y + 3), Color("#bd8343"), 3.0, true)
	if flour:
		var rng := RandomNumberGenerator.new()
		rng.seed = 77
		for i in range(26):
			var fp := Vector2(rng.randf_range(rect.position.x + 30, rect.position.x + rect.size.x - 30), rng.randf_range(rect.position.y + 30, rect.position.y + rect.size.y - 30))
			draw_circle(fp, rng.randf_range(2.0, 5.0), Color(1, 0.98, 0.92, 0.5))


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


func _draw_dough_circle(c: Vector2, r: float, filled: bool, opt_color: Color, seed: int = 0) -> void:
	# тень
	draw_circle(c + Vector2(0, 6), r + 2.0, Color(0.2, 0.12, 0.08, 0.18))
	draw_circle(c, r, Color("#e8cda0"))
	draw_circle(c, r - 4.0, Color("#f8e8c8"))
	var pts := _blob_points(c, r - 5.0, r - 5.0, 32, 0.022, seed + 3)
	var closed := pts.duplicate(); closed.append(pts[0])
	draw_polyline(closed, Color("#c9a878"), 3.0, true)
	# мука
	for k in range(5):
		var a := k * 1.3 + seed
		var rr := (r - 22.0) * (0.4 + 0.12 * (k % 3))
		draw_circle(c + Vector2(cos(a), sin(a)) * rr, 3.0, Color(1, 1, 1, 0.55))
	if filled:
		var fp := _blob_points(c + Vector2(0, 2), r * 0.46, r * 0.4, 20, 0.08, seed + 9)
		_draw_closed_poly(fp, opt_color, opt_color.darkened(0.35), 4.0)
		draw_circle(c + Vector2(-r * 0.12, -r * 0.08), r * 0.1, Color(1, 1, 1, 0.25))
		draw_circle(c + Vector2(r * 0.15, r * 0.08), r * 0.07, opt_color.lightened(0.25))
		draw_circle(c + Vector2(-r * 0.05, r * 0.16), r * 0.05, opt_color.darkened(0.2))


func _draw_raw_khinkali(c: Vector2, r: float, seed: int = 0) -> void:
	# тень
	draw_circle(c + Vector2(0, r * 0.92), r * 0.7, Color(0.15, 0.09, 0.06, 0.16))
	var pts := PackedVector2Array()
	var n := 22
	for i in range(n):
		var a := TAU * i / n
		var rr := r * (1.0 + 0.04 * sin(a * 3.0 + seed))
		var yy := sin(a) * rr * 0.94
		var xx := cos(a) * rr * (0.86 - 0.16 * sin(a))
		pts.append(c + Vector2(xx, yy + r * 0.08))
	_draw_closed_poly(pts, Color("#f6e1ba"), UiKit.INK, 5.0)
	# складочки к хвостику
	var knot := c + Vector2(0, -r * 0.66)
	for i in range(5):
		var a2 := -PI * 0.5 + (i - 2) * 0.42
		var start := knot + Vector2(cos(a2) * r * 0.1, sin(a2) * r * 0.1)
		var end := c + Vector2(cos(a2) * r * 0.78, sin(a2) * r * 0.52 + r * 0.08)
		var mid := (start + end) * 0.5 + Vector2(cos(a2) * r * 0.12, r * 0.08)
		draw_polyline(PackedVector2Array([start, mid, end]), Color("#a9855a"), 3.2, true)
	# хвостик-узелок
	var kpts := PackedVector2Array([knot + Vector2(-r * 0.12, r * 0.12), knot + Vector2(-r * 0.03, -r * 0.2), knot + Vector2(r * 0.11, -r * 0.13), knot + Vector2(r * 0.04, r * 0.12)])
	_draw_closed_poly(kpts, Color("#f1d7aa"), UiKit.INK, 4.0)
	# блик
	draw_arc(c + Vector2(-r * 0.25, r * 0.25), r * 0.42, 0.6, 1.5, 8, Color(1, 1, 1, 0.5), 4.0, true)


func _draw_pot(cx: float, cy: float, half_w: float, t: float, in_pot_count: int, show_dumplings: bool) -> void:
	var half_h := half_w * 0.62
	# плита/подставка
	draw_style_box(_sb(Color("#3a302c"), UiKit.INK, 5, 20, 8), Rect2(cx - half_w - 34, cy + half_h * 0.94 - 18, half_w * 2 + 68, 46))
	# огонь
	for i in range(5):
		var fx := cx - half_w * 0.6 + i * half_w * 0.3
		var fh := 30.0 + 10.0 * sin(t * 9.0 + i * 1.3)
		var flame := PackedVector2Array([Vector2(fx - 16, cy + half_h * 0.94 + 4), Vector2(fx - 6, cy + half_h * 0.94 - fh * 0.45), Vector2(fx, cy + half_h * 0.94 - fh), Vector2(fx + 7, cy + half_h * 0.94 - fh * 0.45), Vector2(fx + 16, cy + half_h * 0.94 + 4)])
		draw_colored_polygon(flame, Color("#e8782e") if i % 2 == 0 else Color("#f2b13a"))
		draw_circle(Vector2(fx, cy + half_h * 0.94 - 4), 7.0, Color("#ffe27a"))
	# ручки кастрюли
	draw_arc(Vector2(cx - half_w - 4, cy), 34, PI * 0.55, PI * 1.45, 14, UiKit.INK, 16.0, true)
	draw_arc(Vector2(cx - half_w - 4, cy), 34, PI * 0.55, PI * 1.45, 14, Color("#70625a"), 10.0, true)
	draw_arc(Vector2(cx + half_w + 4, cy), 34, -PI * 0.45, PI * 0.45, 14, UiKit.INK, 16.0, true)
	draw_arc(Vector2(cx + half_w + 4, cy), 34, -PI * 0.45, PI * 0.45, 14, Color("#70625a"), 10.0, true)
	# корпус кастрюли
	var body := PackedVector2Array()
	var rim_y := cy - half_h * 0.26
	body.append(Vector2(cx - half_w, rim_y))
	body.append(Vector2(cx - half_w * 0.94, rim_y + half_h * 0.55))
	for k in range(9):
		var a := PI - PI * k / 8.0
		body.append(Vector2(cx + cos(a) * half_w * 0.86, rim_y + half_h * 0.62 + sin(a) * half_h * 0.36))
	body.append(Vector2(cx + half_w * 0.94, rim_y + half_h * 0.55))
	body.append(Vector2(cx + half_w, rim_y))
	_draw_closed_poly(body, Color("#5d5049"), UiKit.INK, 6.0)
	# блики металла
	draw_line(Vector2(cx - half_w * 0.72, rim_y + half_h * 0.28), Vector2(cx - half_w * 0.62, rim_y + half_h * 0.8), Color(1, 1, 1, 0.18), 12.0, true)
	draw_line(Vector2(cx + half_w * 0.55, rim_y + half_h * 0.3), Vector2(cx + half_w * 0.46, rim_y + half_h * 0.72), Color(0, 0, 0, 0.15), 10.0, true)
	# овальный обод и вода
	var back_rim := _blob_points(Vector2(cx, rim_y - 4), half_w, half_h * 0.29, 40, 0.0, 2)
	_draw_closed_poly(back_rim, Color("#8a7a6e"), UiKit.INK, 5.0)
	# овальные крышки рисуем через точки
	var rim_pts := _blob_points(Vector2(cx, rim_y), half_w, half_h * 0.3, 40, 0.0, 5)
	_draw_closed_poly(rim_pts, Color("#8a7a6e"), UiKit.INK, 5.0)
	var water_pts := _blob_points(Vector2(cx, rim_y + 4), half_w - 22.0, half_h * 0.25, 40, 0.01, 6)
	_draw_closed_poly(water_pts, Color("#7fb7cc"), Color("#4a7a8e"), 4.0)
	# волны и пузыри
	for k in range(3):
		var rr := half_w * (0.3 + k * 0.22)
		var yy := rim_y + 4.0 + sin(t * 3.0 + k) * 4.0
		draw_arc(Vector2(cx, yy), rr, PI * 0.15, PI * 0.85, 10, Color(1, 1, 1, 0.35), 3.0, true)
	for k in range(12):
		var ph := k * 1.9
		var bx := cx + sin(ph * 2.3) * half_w * 0.72
		var by := rim_y + 2.0 + cos(ph) * half_h * 0.16 - fmod(t * 22.0 + k * 11.0, 18.0)
		var br := 4.0 + (k % 3) * 2.0
		draw_arc(Vector2(bx, by), br, 0, TAU, 12, Color(1, 1, 1, 0.65), 2.5, true)
	# хинкали в воде
	if show_dumplings:
		for i in range(min(in_pot_count, 4)):
			var dx := cx + (i - 1.5) * half_w * 0.36
			var dy := rim_y + 6.0 + sin(t * 2.4 + i * 1.4) * 4.0 + (i % 2) * 6.0
			draw_circle(Vector2(dx, dy), half_w * 0.145, Color("#f3dcb4"))
			draw_arc(Vector2(dx, dy), half_w * 0.145, 0, TAU, 20, UiKit.INK, 4.5, true)
			draw_line(Vector2(dx, dy - 2), Vector2(dx, dy - half_w * 0.12), Color("#a9855a"), 3.5, true)
			draw_circle(Vector2(dx + 4, dy + 10), 3.0, Color("#a9855a"))
	# пар
	_draw_steam(cx, rim_y - half_h * 0.3 + 10.0, t, 1.0, Color(1, 0.97, 0.92, 0.55))


func _draw_scene() -> void:
	match _phase:
		"roll": _draw_roll()
		"choose", "fill": _draw_choose_fill()
		"pinch": _draw_pinch()
		"boil_drop": _draw_boil_drop()
		"boil_timer": _draw_boil_timer()
		"pepper", "serve": _draw_plate_stage()


func _draw_roll() -> void:
	_draw_board(Rect2(60, 132, 640, 552))
	# тесто: с каждым движением всё тоньше и шире
	var k := _roll_progress
	var rx := lerpf(118.0, 208.0, k)
	var ry := lerpf(104.0, 128.0, k)
	var dc := DOUGH_CENTER
	draw_circle(dc + Vector2(0, 12), rx + 4.0, Color(0.2, 0.12, 0.08, 0.14))
	var blob := _blob_points(dc, rx, ry, 40, 0.035 * (1.0 - k * 0.65), 12)
	_draw_closed_poly(blob, Color("#f7e7c9"), UiKit.INK, 6.0)
	var inner := _blob_points(dc, rx - 14, ry - 14, 40, 0.022 * (1.0 - k * 0.5), 13)
	var inner_closed := inner.duplicate(); inner_closed.append(inner[0])
	draw_polyline(inner_closed, Color("#d9bf94"), 3.0, true)
	# морщинки, которые разглаживаются
	for i in range(4):
		if k < float(i + 1) * 0.22:
			var ox := (i - 1.5) * 34.0
			draw_arc(dc + Vector2(ox, (i % 2) * 26.0 - 13.0), 22.0 - k * 14.0, 0.2, 2.2, 8, Color("#c7a574"), 4.0, true)
	# мука
	for i in range(9):
		var a := i * 2.1
		draw_circle(dc + Vector2(cos(a) * (rx + 22.0), sin(a) * (ry + 18.0)), 4.5, Color(1, 0.98, 0.93, 0.6))
	# скалка
	var px := _roll_pin_x
	var py := 384.0 + (6.0 if _roll_pressing else 0.0)
	draw_style_box(_sb(Color("#b97a42"), UiKit.INK, 5, 18, 6), Rect2(px - 112, py - 25, 224, 50))
	for hx in [-1, 1]:
		draw_style_box(_sb(Color("#8a5a34"), UiKit.INK, 5, 12, 4), Rect2(px + hx * 132 - 26, py - 14, 52, 28))
	draw_line(Vector2(px - 86, py - 11), Vector2(px + 70, py - 11), Color(1, 1, 1, 0.3), 6.0, true)
	# правая панель
	_round_rect(SIDE, Color("#fff3da"), UiKit.INK, 5, 24, 8)
	_text(Rect2(SIDE.position.x + 24, SIDE.position.y + 24, SIDE.size.x - 48, 48), "Раскатайте тесто", 38, UiKit.INK, HORIZONTAL_ALIGNMENT_CENTER, true)
	_tex_fit("res://art/dishes/khinkali.png", Rect2(SIDE.position.x + 130, SIDE.position.y + 86, 258, 240))
	_text(Rect2(SIDE.position.x + 34, SIDE.position.y + 336, SIDE.size.x - 68, 40), "Водите пальцем влево-вправо по тесту", 28, UiKit.INK, HORIZONTAL_ALIGNMENT_CENTER)
	_text(Rect2(SIDE.position.x + 34, SIDE.position.y + 376, SIDE.size.x - 68, 36), "Скалка сама следует за пальцем", 24, UiKit.INK_SOFT, HORIZONTAL_ALIGNMENT_CENTER)
	_draw_progress_bar(Rect2(SIDE.position.x + 44, SIDE.position.y + 438, SIDE.size.x - 88, 42), k, Color("#6aa344"))
	_text(Rect2(SIDE.position.x + 44, SIDE.position.y + 486, SIDE.size.x - 88, 40), "Раскатано: %d%%" % int(k * 100.0), 28, UiKit.INK, HORIZONTAL_ALIGNMENT_CENTER)


func _draw_compact_option(rect: Rect2, opt: Dictionary, selected: bool, pressed: bool) -> void:
	var bg := Color("#ffe6a8") if selected else Color("#fffaf0")
	if pressed:
		bg = bg.darkened(0.07)
	_round_rect(rect, bg, UiKit.GOLD if selected else UiKit.INK, 6 if selected else 5, 20, 2 if pressed else 5)
	var icon_path := DataRegistry.ingredient_icon_path(str(opt.get("name", "")))
	if icon_path != "":
		_tex_fit(icon_path, Rect2(rect.position.x + 7, rect.position.y + 9, 52, 52))
	else:
		var sw := Color(str(opt.get("color", "#c8872e")))
		var c := rect.position + Vector2(34, 40)
		draw_circle(c, 22, sw.darkened(0.2)); draw_circle(c, 19, sw); draw_arc(c, 19, 0, TAU, 24, UiKit.INK, 4.0, true)
		draw_circle(c + Vector2(-5, -6), 5, Color(1, 1, 1, 0.35))
	var f := UiKit.font_body()
	var name_x := rect.position.x + 64
	var name_w := rect.size.x - 74
	draw_multiline_string(f, Vector2(name_x, rect.position.y + 30), str(opt.get("name", "")), HORIZONTAL_ALIGNMENT_LEFT, name_w, 25, 2, UiKit.INK)
	var bonus := int(opt.get("price_bonus", 0))
	if bonus > 0:
		_text(Rect2(rect.position.x + rect.size.x - 92, rect.position.y + rect.size.y - 36, 80, 28), "+%d ₽" % bonus, 22, UiKit.WINE, HORIZONTAL_ALIGNMENT_RIGHT)
	var taste := float(opt.get("taste", 0.8))
	_draw_stars(Vector2(rect.position.x + 14, rect.position.y + rect.size.y - 36), clampi(int(round(taste * 5.0)), 1, 5), 5, 8.5, 19.0)
	if selected:
		draw_circle(rect.position + Vector2(rect.size.x - 22, 22), 12, UiKit.GREEN)
		draw_polyline(PackedVector2Array([rect.position + Vector2(rect.size.x - 28, 22), rect.position + Vector2(rect.size.x - 24, 27), rect.position + Vector2(rect.size.x - 15, 16)]), Color.WHITE, 4.0, true)


func _draw_choose_fill() -> void:
	_draw_board(BOARD)
	_text(Rect2(BOARD.position.x + 24, BOARD.position.y + 16, 360, 40), "Стол с тестом", 28, Color("#5a351e"), HORIZONTAL_ALIGNMENT_LEFT, true)
	var fill_color := Color("#a9563f")
	if _selected_filling >= 0 and _selected_filling < _options.size():
		fill_color = Color(str(_options[_selected_filling].get("color", "#a9563f")))
	for i in range(_count):
		_draw_dough_circle(CIRCLE_CENTERS[i], CIRCLE_R, _filled[i], fill_color, i + 1)
		if _filled[i]:
			_text(Rect2(CIRCLE_CENTERS[i].x - 60, CIRCLE_CENTERS[i].y + CIRCLE_R - 28, 120, 30), "начинка", 22, Color("#5a351e"), HORIZONTAL_ALIGNMENT_CENTER)
	# правая панель
	_round_rect(SIDE, Color("#fff3da"), UiKit.INK, 5, 24, 8)
	_text(Rect2(SIDE.position.x + 20, SIDE.position.y + 18, SIDE.size.x - 40, 42), "Начинка для хинкали", 34, UiKit.INK, HORIZONTAL_ALIGNMENT_CENTER, true)
	var sub := "Шаг 2: выберите начинку"
	if _phase == "fill":
		var sel_name := str(_options[_selected_filling].get("name", "")) if _selected_filling >= 0 else ""
		sub = "Выбрано: " + sel_name
	_text(Rect2(SIDE.position.x + 20, SIDE.position.y + 58, SIDE.size.x - 40, 34), sub, 26, UiKit.WINE, HORIZONTAL_ALIGNMENT_CENTER)
	var cards := _filling_card_rects()
	for i in range(cards.size()):
		_draw_compact_option(cards[i], _options[i], _selected_filling == i, false)
	# подсказка внизу панели
	var left := 0
	for f in _filled:
		if not f:
			left += 1
	if _phase == "fill":
		_text(Rect2(SIDE.position.x + 24, SIDE.position.y + SIDE.size.y - 122, SIDE.size.x - 48, 38), "Нажмите на кружочки теста слева", 27, UiKit.INK, HORIZONTAL_ALIGNMENT_CENTER)
		_text(Rect2(SIDE.position.x + 24, SIDE.position.y + SIDE.size.y - 82, SIDE.size.x - 48, 38), "Осталось разложить: %d из %d" % [left, _count], 28, Color("#3f7a2e"), HORIZONTAL_ALIGNMENT_CENTER)
	else:
		_text(Rect2(SIDE.position.x + 24, SIDE.position.y + SIDE.size.y - 116, SIDE.size.x - 48, 38), "Сначала выберите начинку —", 26, UiKit.INK_SOFT, HORIZONTAL_ALIGNMENT_CENTER)
		_text(Rect2(SIDE.position.x + 24, SIDE.position.y + SIDE.size.y - 80, SIDE.size.x - 48, 38), "потом разложите её по кружочкам.", 26, UiKit.INK_SOFT, HORIZONTAL_ALIGNMENT_CENTER)


func _draw_pinch() -> void:
	_round_rect(Rect2(52, 128, 656, 564), Color("#e9c58f"), UiKit.INK, 5, 24, 8)
	var c := PINCH_CENTER
	var done := _pinch_done_wait >= 0.0
	# круг-направляющая
	draw_arc(c, PINCH_RIM, 0, TAU, 80, Color(1, 1, 1, 0.5), 26.0, true)
	draw_arc(c, PINCH_RIM, 0, TAU, 80, Color("#8f6a42"), 3.0, true)
	if _pinch_cum > 0.02:
		draw_arc(c, PINCH_RIM, _pinch_start_angle, _pinch_start_angle + minf(_pinch_cum, TAU), 80, Color("#6aa344"), 24.0, true)
	if done:
		# готовая защипнутая хинкали
		draw_circle(c + Vector2(0, 132), 96, Color(0.2, 0.12, 0.08, 0.16))
		_draw_raw_khinkali(c + Vector2(0, 18), 128.0, _pinch_index + 5)
		_text(Rect2(c.x - 160, c.y + 178, 320, 48), "Хинкали №%d готова!" % (_pinch_index + 1), 32, Color("#3f5f22"), HORIZONTAL_ALIGNMENT_CENTER, true)
	else:
		# тесто
		draw_circle(c + Vector2(0, 10), 150, Color(0.2, 0.12, 0.08, 0.14))
		var blob := _blob_points(c, 142.0, 142.0, 40, 0.015, 7)
		_draw_closed_poly(blob, Color("#f8e8c8"), UiKit.INK, 6.0)
		var inner := _blob_points(c, 126.0, 126.0, 40, 0.012, 8)
		var ic := inner.duplicate(); ic.append(inner[0])
		draw_polyline(ic, Color("#d9bf94"), 3.0, true)
		# начинка
		var fill_color := Color("#a9563f")
		if _selected_filling >= 0 and _selected_filling < _options.size():
			fill_color = Color(str(_options[_selected_filling].get("color", "#a9563f")))
		var fp := _blob_points(c, 54.0, 50.0, 24, 0.07, 9)
		_draw_closed_poly(fp, fill_color, fill_color.darkened(0.35), 4.5)
		draw_circle(c + Vector2(-14, -10), 11, Color(1, 1, 1, 0.25))
		draw_circle(c + Vector2(16, 12), 8, fill_color.lightened(0.25))
		# собранные складочки
		var fold_count := int(floor(_pinch_cum / (TAU / 16.0) + 0.001))
		for i in range(fold_count):
			var a := _pinch_start_angle + (i + 0.5) * TAU / 16.0
			var rim := c + Vector2(cos(a), sin(a)) * (PINCH_RIM - 8.0)
			var gather := c + Vector2(cos(a) * 24.0, sin(a) * 16.0 - 26.0)
			var mid := c + Vector2(cos(a) * 92.0, sin(a) * 92.0 - 12.0)
			draw_polyline(PackedVector2Array([rim, mid, gather]), Color("#9b7446"), 5.0, true)
			draw_line(rim + Vector2(-sin(a), cos(a)) * 8.0, rim - Vector2(-sin(a), cos(a)) * 8.0, Color("#7a5630"), 4.0, true)
			draw_circle(rim * 0.35 + mid * 0.65, 7.0, Color("#f1d9b0"))
		# маркер следующего движения
		var guide_a := _pinch_start_angle + minf(_pinch_cum, TAU)
		var gpos := c + Vector2(cos(guide_a), sin(guide_a)) * PINCH_RIM
		var pulse := 1.0 + 0.18 * sin(_time * 7.0)
		draw_circle(gpos, 22.0 * pulse, Color(1, 1, 1, 0.85))
		draw_circle(gpos, 15.0, Color("#6aa344"))
		draw_arc(gpos, 15.0, 0, TAU, 20, UiKit.INK, 4.0, true)
		if _pinch_cum <= 0.01:
			_text(Rect2(c.x - 150, c.y - 206, 300, 42), "Начните с зелёного кружка", 26, Color("#3f5f22"), HORIZONTAL_ALIGNMENT_CENTER)
			# стрелка по часовой стрелке
			draw_arc(c, PINCH_RIM + 44.0, -PI * 0.42, -PI * 0.08, 16, Color("#3f5f22"), 6.0, true)
			var ae := c + Vector2(cos(-PI * 0.08), sin(-PI * 0.08)) * (PINCH_RIM + 44.0)
			draw_colored_polygon(PackedVector2Array([ae + Vector2(12, 2), ae + Vector2(-10, 14), ae + Vector2(-8, -12)]), Color("#3f5f22"))
		else:
			_text(Rect2(c.x - 150, c.y - 206, 300, 42), "%d%% пройдено" % int(minf(1.0, _pinch_cum / TAU) * 100.0), 26, Color("#3f5f22"), HORIZONTAL_ALIGNMENT_CENTER)
	# правая панель
	_round_rect(SIDE, Color("#fff3da"), UiKit.INK, 5, 24, 8)
	_text(Rect2(SIDE.position.x + 20, SIDE.position.y + 18, SIDE.size.x - 40, 42), "Защипываем хинкали", 34, UiKit.INK, HORIZONTAL_ALIGNMENT_CENTER, true)
	_text(Rect2(SIDE.position.x + 20, SIDE.position.y + 60, SIDE.size.x - 40, 38), "Хинкали №%d из %d" % [min(_pinch_index + 1, _count), _count], 28, UiKit.WINE, HORIZONTAL_ALIGNMENT_CENTER)
	# индикаторы хинкали
	var row_w := _count * 64.0
	var rx0 := SIDE.position.x + (SIDE.size.x - row_w) * 0.5 + 32.0
	for i in range(_count):
		var pc := Vector2(rx0 + i * 64.0, SIDE.position.y + 136)
		if i < _pinch_index:
			draw_circle(pc, 23, UiKit.GOLD); draw_arc(pc, 23, 0, TAU, 24, UiKit.INK, 4.5, true)
			draw_polyline(PackedVector2Array([pc + Vector2(-10, 0), pc + Vector2(-3, 8), pc + Vector2(11, -8)]), Color("#5a351e"), 5.0, true)
		elif i == _pinch_index:
			draw_circle(pc, 25, Color("#e07a2e")); draw_arc(pc, 25, 0, TAU, 24, UiKit.INK, 4.5, true)
			_text(Rect2(pc.x - 14, pc.y - 17, 28, 32), str(i + 1), 26, Color("#fff7e8"), HORIZONTAL_ALIGNMENT_CENTER, true)
		else:
			draw_circle(pc, 21, Color("#d8c8ac")); draw_arc(pc, 21, 0, TAU, 24, UiKit.INK, 4.0, true)
	# живая аккуратность
	var live_acc := 1.0
	if _pinch_samples > 0:
		live_acc = clampf(1.0 - 0.62 * (_pinch_err_sum / float(_pinch_samples)) - 0.22 * clampf(_pinch_wrong / maxf(0.5, _pinch_cum), 0.0, 1.0), 0.0, 1.0)
	if done:
		live_acc = _pinch_last_quality
	var acc_col := Color("#6aa344") if live_acc >= 0.8 else (Color("#e0a12e") if live_acc >= 0.55 else Color("#c84a36"))
	_text(Rect2(SIDE.position.x + 28, SIDE.position.y + 182, SIDE.size.x - 56, 40), "Аккуратность: %d%%" % int(round(live_acc * 100.0)), 32, acc_col, HORIZONTAL_ALIGNMENT_CENTER, true)
	_draw_progress_bar(Rect2(SIDE.position.x + 44, SIDE.position.y + 230, SIDE.size.x - 88, 34), live_acc, acc_col)
	# инструкция
	var lines := [
		"1. Поставьте палец на тесто у зелёного кружка.",
		"2. Ведите палец ПО ЧАСОВОЙ СТРЕЛКЕ по краю.",
		"3. Не отпускайте палец далеко от края —",
		"    так складки получатся аккуратными."
	]
	for i in range(lines.size()):
		_text(Rect2(SIDE.position.x + 30, SIDE.position.y + 286 + i * 35, SIDE.size.x - 60, 34), lines[i], 24, UiKit.INK_SOFT)
	# прошлые результаты
	if not _pinch_qualities.is_empty():
		var last_q := float(_pinch_qualities[_pinch_qualities.size() - 1])
		_text(Rect2(SIDE.position.x + 28, SIDE.position.y + SIDE.size.y - 116, SIDE.size.x - 56, 36), "Предыдущая хинкали: %d%%" % int(round(last_q * 100.0)), 25, UiKit.INK)
		_draw_stars(Vector2(SIDE.position.x + SIDE.size.x * 0.5 - 100, SIDE.position.y + SIDE.size.y - 70), clampi(int(round(last_q * 5.0)), 1, 5), 5, 14.0, 40.0)
	else:
		_text(Rect2(SIDE.position.x + 28, SIDE.position.y + SIDE.size.y - 96, SIDE.size.x - 56, 36), "Складок нужно 16 — ведите палец не спеша!", 24, UiKit.INK_SOFT, HORIZONTAL_ALIGNMENT_CENTER)
	if _warn_timer > 0.0:
		_text(Rect2(SIDE.position.x + 20, SIDE.position.y + SIDE.size.y - 56, SIDE.size.x - 40, 34), _warn_text, 23, Color("#a52a24"), HORIZONTAL_ALIGNMENT_CENTER)


func _draw_boil_drop() -> void:
	_draw_board(Rect2(52, 128, 560, 564), false)
	_text(Rect2(76, 148, 300, 40), "Хинкали на столе", 28, Color("#5a351e"), HORIZONTAL_ALIGNMENT_LEFT, true)
	for i in range(_count):
		if _in_pot[i] or i == _drag_idx:
			continue
		_draw_raw_khinkali(DUMB_POS[i], 60.0, i + 3)
	# правая зона с кастрюлей
	_round_rect(Rect2(632, 128, 622, 564), Color("#fff3da"), UiKit.INK, 5, 24, 8)
	_text(Rect2(656, 148, 574, 42), "Кипящая вода", 34, UiKit.INK, HORIZONTAL_ALIGNMENT_CENTER, true)
	_text(Rect2(656, 188, 574, 34), "Перетащите сюда каждую хинкали", 25, UiKit.INK_SOFT, HORIZONTAL_ALIGNMENT_CENTER)
	# подсветка зоны сброса
	var pc := Vector2(942, 452)
	var dragging := _drag_idx >= 0 and Rect2(632, 220, 622, 450).has_point(_drag_pos)
	var target_col := Color("#6aa344") if dragging else Color("#c9a878")
	draw_arc(pc, 186.0, 0, TAU, 48, Color(target_col, 0.75), 7.0, true)
	_draw_pot(pc.x, pc.y + 20.0, 168.0, _time, _count, _count)
	# счётчик брошенных
	var dropped := 0
	for v in _in_pot:
		if v:
			dropped += 1
	_text(Rect2(656, 634, 574, 40), "В кастрюле: %d из %d" % [dropped, _count], 29, UiKit.INK, HORIZONTAL_ALIGNMENT_CENTER, true)
	# перетаскиваемая хинкали
	if _drag_idx >= 0:
		_draw_raw_khinkali(_drag_pos, 64.0, _drag_idx + 3)
		draw_arc(_drag_pos, 74.0, 0, TAU, 24, Color(1, 1, 1, 0.5), 4.0, true)


func _draw_boil_timer() -> void:
	_round_rect(Rect2(52, 128, 664, 564), Color("#fff3da"), UiKit.INK, 5, 24, 8)
	_text(Rect2(76, 146, 500, 40), "Хинкали варятся", 34, UiKit.INK, HORIZONTAL_ALIGNMENT_LEFT, true)
	_draw_pot(POT_TIMER_CENTER.x, POT_TIMER_CENTER.y + 36.0, 188.0, _time, _count, _count)
	# маленькие часы-подсказка
	_text(Rect2(76, 636, 616, 38), "Зелёная зона — идеальная проварка. Не зевайте!", 25, UiKit.INK_SOFT, HORIZONTAL_ALIGNMENT_CENTER)
	# таймер
	var panel := Rect2(752, 128, 484, 416)
	var phase := _phase_name(_boil_elapsed, _p_start, _p_end, _ok_start, _ok_end)
	_draw_timer_panel(panel, _boil_elapsed, _timing_total, _p_start, _p_end, _ok_start, _ok_end, "ТАЙМЕР ВАРКИ")
	# большая кнопка «Достать шумовкой»
	var ready := phase == "perfect" or phase == "late" or phase == "almost"
	var btn_col := Color("#5e8c3a") if phase == "perfect" else (UiKit.ORANGE if ready else Color("#a89070"))
	var enabled := _boil_elapsed >= 1.0
	_draw_button(TAKE_RECT, "Достать шумовкой!", btn_col, enabled, 34, _pressed_btn == "take", 1.0 if phase == "perfect" else 0.0)
	# подсказка-стрелка на шумовку
	if phase == "perfect":
		_draw_msg_strip(Rect2(752, 550, 484, 38), "Пора! Хватайте шумовку!", Color("#3f7a2e"), 26)
	elif phase == "over":
		_draw_msg_strip(Rect2(752, 550, 484, 38), "Уже перевариваются — доставайте!", Color("#a52a24"), 24)
	else:
		_draw_msg_strip(Rect2(752, 550, 484, 38), "Ждём зелёную зону…", UiKit.INK_SOFT, 25)


func _draw_pepper_shaker(pos: Vector2) -> void:
	draw_circle(pos + Vector2(4, 6), 22, Color(0.15, 0.09, 0.06, 0.18))
	draw_style_box(_sb(Color("#f0e0be"), UiKit.INK, 4, 12, 2), Rect2(pos.x - 20, pos.y - 22, 40, 52))
	draw_style_box(_sb(Color("#b8b4ac"), UiKit.INK, 4, 8, 2), Rect2(pos.x - 23, pos.y - 40, 46, 22))
	for i in range(3):
		draw_circle(pos + Vector2(-9 + i * 9, pos.y - 31), 2.8, UiKit.INK)
	draw_line(pos + Vector2(-10, pos.y - 6), pos + Vector2(10, pos.y - 6), Color("#c9ad7a"), 4.0, true)


func _draw_plate_stage() -> void:
	# тарелка с готовыми хинкали
	_round_rect(Rect2(52, 128, 770, 564), Color("#fff3da"), UiKit.INK, 5, 24, 8)
	_tex_fit("res://art/dishes/khinkali.png", Rect2(150, 180, 580, 500))
	# дополнительный перец на тарелке
	for i in range(int(_pepper_progress * 26.0)):
		var rng := RandomNumberGenerator.new()
		rng.seed = 900 + i
		var sp := Vector2(325 + rng.randf() * 320, 430 + rng.randf() * 140)
		draw_circle(sp, rng.randf_range(2.2, 3.6), Color("#2d1b14"))
	# падающие перчинки
	for spk in _pepper_specks:
		draw_circle(Vector2(spk["pos"]), 3.2, Color("#2d1b14"))
	if _phase == "pepper":
		_draw_pepper_shaker(_pepper_pos)
	# правая панель
	var right := Rect2(842, 128, 394, 564)
	_round_rect(right, Color("#fff3da"), UiKit.INK, 5, 24, 8)
	_text(Rect2(right.position.x + 20, right.position.y + 20, right.size.x - 40, 42), "Сервировка", 36, UiKit.INK, HORIZONTAL_ALIGNMENT_CENTER, true)
	# оценка варки
	var col := _cook_feedback_col
	_text(Rect2(right.position.x + 22, right.position.y + 72, right.size.x - 44, 34), "Варка по таймеру: %d%%" % int(round(_timing_quality * 100.0)), 27, col, HORIZONTAL_ALIGNMENT_CENTER, true)
	_draw_stars(Vector2(right.position.x + right.size.x * 0.5 - 100, right.position.y + 114), clampi(int(round(_calc_stars(_timing_quality))), 1, 5), 5, 15.0, 40.0)
	var fb_rect := Rect2(right.position.x + 26, right.position.y + 160, right.size.x - 52, 110)
	draw_multiline_string(UiKit.font_body(), fb_rect.position + Vector2(0, 28), _cook_feedback, HORIZONTAL_ALIGNMENT_CENTER, fb_rect.size.x, 25, 4, col)
	# точность защипов
	var avg := 0.0
	for q in _pinch_qualities:
		avg += float(q)
	if not _pinch_qualities.is_empty():
		avg /= float(_pinch_qualities.size())
	_text(Rect2(right.position.x + 22, right.position.y + 286, right.size.x - 44, 34), "Аккуратность защипов: %d%%" % int(round(avg * 100.0)), 26, UiKit.INK, HORIZONTAL_ALIGNMENT_CENTER)
	_draw_stars(Vector2(right.position.x + right.size.x * 0.5 - 100, right.position.y + 326), clampi(int(round(avg * 5.0)), 1, 5), 5, 15.0, 40.0)
	# прогресс перца
	_text(Rect2(right.position.x + 24, right.position.y + 350, right.size.x - 48, 32), "Перец и зелень", 26, UiKit.INK, HORIZONTAL_ALIGNMENT_CENTER, true)
	_draw_progress_bar(Rect2(right.position.x + 44, right.position.y + 384, right.size.x - 88, 32), _pepper_progress, Color("#6aa344"))
	_text(Rect2(right.position.x + 24, right.position.y + 418, right.size.x - 48, 30), "Посыпано: %d%%" % int(round(_pepper_progress * 100.0)), 23, UiKit.INK_SOFT, HORIZONTAL_ALIGNMENT_CENTER)
	# кнопка подачи
	_draw_button(SERVE_RECT, "Подать на стол!", Color("#5e8c3a"), _phase == "serve", 36, _pressed_btn == "serve", 1.0 if _phase == "serve" else 0.0)


func _calc_stars(q: float) -> int:
	if q >= 0.9:
		return 5
	if q >= 0.72:
		return 4
	if q >= 0.55:
		return 3
	if q >= 0.35:
		return 2
	return 1
