class_name PkhaliMinigame
extends MinigameBase
## Пхали — холодная закуска:
## 1) выбрать основу и орехи, 2) нарубить основу ножом, 3) скатать шарики
## круговыми движениями, 4) украсить зёрнами граната, 5) подать.

const STEPS := 5
const BOARD := Rect2(52, 128, 688, 564)
const SIDE := Rect2(760, 128, 476, 564)
const CHOP_C := Vector2(392, 430)
const ROLL_C := Vector2(392, 430)
const BALL_SPOTS := [Vector2(325, 198), Vector2(438, 198), Vector2(551, 198)]
const SERVE_RECT := Rect2(862, 582, 370, 96)
const GARNISH_CHIP := Rect2(760 + 110, 262, 256, 196)

var _params: Dictionary = {}
var _choose_groups: Array = []
var _choice_step := 0
var _choice_map: Dictionary = {}
var _choice_objects: Dictionary = {}
var _selected := -1
var _cards: Array = []
var _pending_action := ""
var _phase := "choose"

var _warn_timer := 0.0
var _warn_text := ""

var _chop_progress := 0.0
var _chopping := false
var _chop_last := Vector2.ZERO
var _chop_total_dist := 0.0
var _chop_x_dist := 0.0
var _chop_quality := 1.0
var _chop_done_delay := -1.0
var _knife_pos := Vector2(600, 330)
var _knife_dir := 1.0

var _balls_count := 3
var _balls_done := 0
var _roll_qualities: Array = []
var _roll_progress := 0.0
var _rolling := false
var _roll_prev_angle := 0.0
var _roll_err := 0.0
var _roll_samples := 0
var _roll_done_delay := -1.0
var _roll_sfx_cd := 0.0

var _garnish_done := false
var _drag_garnish := false
var _drag_pos := Vector2.ZERO
var _garnish_done_delay := -1.0
var _pressed_btn := ""


func _on_ready_game() -> void:
	step_total = STEPS
	_params = dish.flow_params
	_balls_count = int(_params.get("balls_count", 3))
	_choose_groups.clear()
	for gi in _params.get("choose_groups", range(dish.ingredient_groups.size())):
		var idx := int(gi)
		if idx >= 0 and idx < dish.ingredient_groups.size():
			_choose_groups.append(dish.ingredient_groups[idx])
	_choice_step = 0
	_choice_map.clear()
	_choice_objects.clear()
	_phase = "choose"
	step_no = 1
	_begin_choice()


func _set_hint(t: String) -> void:
	hint_text = t


func _begin_choice() -> void:
	_selected = -1
	_cards.clear()
	if _choice_step < _choose_groups.size():
		var g: Dictionary = _choose_groups[_choice_step]
		_cards = _option_grid(Rect2(SIDE.position.x + 14, 236, SIDE.size.x - 28, 388), g.get("options", []).size(), 1, 14.0, 114.0)
		_set_hint("Шаг 1: " + str(g.get("prompt", "Выберите ингредиент")))
	else:
		_start_chop()


func _start_chop() -> void:
	_phase = "chop"
	step_no = 2
	_chop_progress = 0.0
	_chopping = false
	_chop_total_dist = 0.0
	_chop_x_dist = 0.0
	_knife_pos = Vector2(600, 330)
	_set_hint("Нарубите основу ножом: водите пальцем влево-вправо.")


func _start_roll() -> void:
	_phase = "roll"
	step_no = 3
	_balls_done = 0
	_roll_qualities.clear()
	_roll_progress = 0.0
	_rolling = false
	_roll_err = 0.0
	_roll_samples = 0
	_set_hint("Скатайте шарик: растирайте массу круговыми движениями.")


func _start_garnish() -> void:
	_phase = "garnish"
	step_no = 4
	_garnish_done = false
	_drag_garnish = false
	_set_hint("Украсьте пхали зёрнами граната — перетащите их на тарелку.")


func _finish_to_serve() -> void:
	_phase = "serve"
	step_no = 5
	_set_hint("Пхали готово! Нажмите «Подать на стол».")


func _tick(delta: float) -> void:
	if _warn_timer > 0.0:
		_warn_timer -= delta
	if _roll_sfx_cd > 0.0:
		_roll_sfx_cd -= delta
	if _pending_action != "":
		_pending_action = ""
		_begin_choice()
	if _chop_done_delay >= 0.0:
		_chop_done_delay -= delta
		if _chop_done_delay <= 0.0:
			_chop_done_delay = -1.0
			_start_roll()
	if _roll_done_delay >= 0.0:
		_roll_done_delay -= delta
		if _roll_done_delay <= 0.0:
			_roll_done_delay = -1.0
			if _balls_done >= _balls_count:
				_start_garnish()
			else:
				_roll_progress = 0.0
				_roll_err = 0.0
				_roll_samples = 0
				_rolling = false
				_set_hint("Шарик №%d готов! Скатайте следующий круговыми движениями." % (_balls_done + 1))
	if _garnish_done_delay >= 0.0:
		_garnish_done_delay -= delta
		if _garnish_done_delay <= 0.0:
			_garnish_done_delay = -1.0
			_finish_to_serve()


# ---------------------------------------------------------------- ввод

func _base_color() -> Color:
	for gid in _choice_objects.keys():
		var g: Dictionary = _find_group(gid)
		if str(g.get("id", "")) == "base":
			return Color(str(_choice_objects[gid].get("color", "#4f8a3b")))
	if not _choice_objects.is_empty():
		for gid in _choice_objects.keys():
			return Color(str(_choice_objects[gid].get("color", "#4f8a3b")))
	return Color("#4f8a3b")


func _find_group(gid: String) -> Dictionary:
	for g in _choose_groups:
		if str(g.get("id", "")) == gid:
			return g
	return {}


func _pointer_down(p: Vector2) -> void:
	match _phase:
		"choose":
			for i in range(_cards.size()):
				if _cards[i].has_point(p):
					_selected = i
					var g: Dictionary = _choose_groups[_choice_step]
					var opts: Array = g.get("options", [])
					if i < opts.size():
						var opt: Dictionary = opts[i]
						var gid := str(g.get("id", "group"))
						_choice_map[gid] = str(opt.get("id", ""))
						_choice_objects[gid] = opt
						_sfx("pop", -2.0)
						_choice_step += 1
						_selected = -1
						_pending_action = "next"
					return
		"chop":
			if Rect2(70, 136, 652, 548).has_point(p) and _chop_done_delay < 0.0:
				_chopping = true
				_chop_last = p
				_knife_pos = Vector2(clampf(p.x, 150.0, 620.0), 330.0 + clampf((p.y - 430.0) * 0.2, -60.0, 60.0))
				_sfx("chop", -6.0, randf_range(0.9, 1.1))
		"roll":
			if _roll_done_delay < 0.0 and not _rolling and p.distance_to(ROLL_C) <= 235.0:
				_rolling = true
				_roll_prev_angle = atan2(p.y - ROLL_C.y, p.x - ROLL_C.x)
				_sfx("knead", -7.0, randf_range(0.9, 1.1))
			elif _roll_done_delay < 0.0 and p.distance_to(ROLL_C) > 235.0:
				_warn_text = "Поставьте палец на массу в центре доски!"
				_warn_timer = 1.3
		"garnish":
			if not _garnish_done and GARNISH_CHIP.has_point(p):
				_drag_garnish = true
				_drag_pos = p
				_sfx("pop", -5.0)
		"serve":
			if SERVE_RECT.has_point(p):
				_pressed_btn = "serve"
				_serve()


func _pointer_move(p: Vector2) -> void:
	match _phase:
		"chop":
			if _chopping and _chop_done_delay < 0.0:
				var d := p - _chop_last
				_chop_last = p
				_knife_pos = Vector2(clampf(p.x, 150.0, 620.0), 330.0 + clampf((p.y - 430.0) * 0.2, -60.0, 60.0))
				if d.x > 0.4: _knife_dir = 1.0
				elif d.x < -0.4: _knife_dir = -1.0
				if Rect2(70, 136, 652, 548).has_point(p):
					_chop_total_dist += absf(d.x) + absf(d.y) * 0.6
					_chop_x_dist += absf(d.x)
					_chop_progress = clampf(_chop_progress + absf(d.x) / 260.0, 0.0, 1.0)
					if absf(d.x) > 12.0:
						_sfx("chop", -9.0, randf_range(0.85, 1.15))
					if _chop_progress >= 1.0 and _chop_done_delay < 0.0:
						_chopping = false
						_chop_quality = clampf(_chop_x_dist / maxf(1.0, _chop_total_dist), 0.6, 1.0)
						_chop_done_delay = 0.6
						_sfx("success", -5.0)
						_set_hint("Основа мелко нарублена! Аккуратность: %d%%. Лепим шарики…" % int(round(_chop_quality * 100.0)))
		"roll":
			if _rolling and _roll_done_delay < 0.0:
				var vec := p - ROLL_C
				var ang := atan2(vec.y, vec.x)
				var da := absf(_angle_delta(ang, _roll_prev_angle))
				_roll_prev_angle = ang
				if da < 1.25:
					_roll_progress = clampf(_roll_progress + da / TAU, 0.0, 1.0)
					_roll_err += clampf(absf(vec.length() - 100.0) / 92.0, 0.0, 1.0)
					_roll_samples += 1
					if _roll_sfx_cd <= 0.0:
						_sfx("knead", -9.0, randf_range(0.9, 1.1))
						_roll_sfx_cd = 0.28
				if _roll_progress >= 1.0:
					var q := clampf(1.0 - 0.62 * (_roll_err / float(max(1, _roll_samples))), 0.3, 1.0)
					_roll_qualities.append(q)
					_balls_done += 1
					_rolling = false
					_roll_done_delay = 0.65
					_sfx("pop", -3.0, 1.1 + _balls_done * 0.06)
					_sfx("star", -8.0)
					_set_hint("Шарик №%d готов! Аккуратность: %d%%" % [_balls_done, int(round(q * 100.0))])
		"garnish":
			if _drag_garnish:
				_drag_pos = p


func _pointer_up(p: Vector2) -> void:
	_pressed_btn = ""
	match _phase:
		"chop":
			_chopping = false
		"roll":
			_rolling = false
		"garnish":
			if _drag_garnish:
				_drag_garnish = false
				if p.distance_to(Vector2(392, 420)) <= 190.0 and not _garnish_done:
					_garnish_done = true
					_sfx("sparkle", -4.0)
					_set_hint("Пхали украшено гранатом! Сейчас подадим…")
					_garnish_done_delay = 0.65
				else:
					_sfx("whoosh", -10.0)


func _serve() -> void:
	if _phase != "serve":
		return
	_sfx("success", -3.0)
	var chosen_ids: Array = []
	var chosen_names: Array = []
	for gid in _choice_map.keys():
		if _choice_objects.has(gid):
			chosen_ids.append(str(_choice_map[gid]))
			chosen_names.append(str(_choice_objects[gid].get("name", "")))
	var roll_avg := 0.0
	for q in _roll_qualities:
		roll_avg += float(q)
	if not _roll_qualities.is_empty():
		roll_avg /= float(_roll_qualities.size())
	else:
		roll_avg = 1.0
	var precision := clampf((_chop_quality + roll_avg) * 0.5, 0.0, 1.0)
	var result := {
		"dish_id": dish.id,
		"name": dish.display_name,
		"choice_map": _choice_map.duplicate(),
		"chosen_ids": chosen_ids,
		"chosen_names": chosen_names,
		"timing": 1.0,
		"precision": precision,
		"chop_quality": _chop_quality,
		"roll_qualities": _roll_qualities.duplicate()
	}
	_finish_game(result)


# ---------------------------------------------------------------- рисование

func _draw_scene() -> void:
	match _phase:
		"choose": _draw_choose()
		"chop": _draw_chop()
		"roll": _draw_roll()
		"garnish": _draw_garnish()
		"serve": _draw_serve()


func _draw_choose() -> void:
	_round_rect(BOARD, Color("#fff3da"), UiKit.INK, 5, 24, 8)
	_tex_fit(dish.icon_path, Rect2(BOARD.position.x + 70, BOARD.position.y + 20, BOARD.size.x - 140, 330))
	_text(Rect2(BOARD.position.x + 30, BOARD.position.y + 356, BOARD.size.x - 60, 46), dish.display_name, 36, UiKit.INK, HORIZONTAL_ALIGNMENT_CENTER, true)
	var desc_rect := Rect2(BOARD.position.x + 56, BOARD.position.y + 406, BOARD.size.x - 112, 100)
	draw_multiline_string(UiKit.font_body(), desc_rect.position + Vector2(0, 26), dish.description, HORIZONTAL_ALIGNMENT_CENTER, desc_rect.size.x, 25, 4, UiKit.INK_SOFT)
	var fact_rect := Rect2(BOARD.position.x + 56, BOARD.position.y + 490, BOARD.size.x - 112, 44)
	draw_multiline_string(UiKit.font_body(), fact_rect.position + Vector2(0, 22), "Совет: " + dish.fun_fact, HORIZONTAL_ALIGNMENT_CENTER, fact_rect.size.x, 21, 2, Color("#7a5a3a"))
	_round_rect(SIDE, Color("#fff3da"), UiKit.INK, 5, 24, 8)
	var g: Dictionary = _choose_groups[_choice_step] if _choice_step < _choose_groups.size() else {}
	_text(Rect2(SIDE.position.x + 16, SIDE.position.y + 18, SIDE.size.x - 32, 44), "Выбор ингредиентов", 34, UiKit.INK, HORIZONTAL_ALIGNMENT_CENTER, true)
	_text(Rect2(SIDE.position.x + 20, SIDE.position.y + 64, SIDE.size.x - 40, 60), str(g.get("prompt", "")), 27, UiKit.WINE, HORIZONTAL_ALIGNMENT_CENTER)
	var opts: Array = g.get("options", [])
	for i in range(_cards.size()):
		_draw_option_card(_cards[i], opts[i], _selected == i, false)


func _draw_knife(pos: Vector2, direction: float) -> void:
	# нож: лезвие вниз, ручка вверх
	var blade := PackedVector2Array([pos + Vector2(-18, 6), pos + Vector2(18, 6), pos + Vector2(26, 92), pos + Vector2(0, 120), pos + Vector2(-26, 92)])
	_draw_closed_poly(blade, Color("#d8e0e4"), UiKit.INK, 5.0)
	draw_line(pos + Vector2(-8, 22), pos + Vector2(-12, 86), Color(1, 1, 1, 0.7), 5.0, true)
	var handle := PackedVector2Array([pos + Vector2(-14, -50), pos + Vector2(14, -50), pos + Vector2(18, 6), pos + Vector2(-18, 6)])
	_draw_closed_poly(handle, Color("#7a4a2f"), UiKit.INK, 5.0)
	draw_line(pos + Vector2(-8, -38), pos + Vector2(-8, -4), Color(1, 1, 1, 0.2), 4.0, true)
	draw_circle(pos + Vector2(0, -26), 5.0, UiKit.GOLD); draw_arc(pos + Vector2(0, -26), 5.0, 0, TAU, 12, UiKit.INK, 2.5, true)


func _draw_chop() -> void:
	_round_rect(Rect2(52, 128, 688, 564), Color("#d9a05b"), UiKit.INK, 5, 24, 8)
	for i in range(7):
		var y := 170 + i * 74
		draw_line(Vector2(74, y), Vector2(718, y + 4), Color("#bd8343"), 3.0, true)
	# разделочная доска
	draw_style_box(_sb(Color("#e8c58e"), UiKit.INK, 5, 26, 5), Rect2(120, 340, 550, 230))
	# горка рубленой основы
	var base := _base_color()
	var k := _chop_progress
	draw_circle(CHOP_C + Vector2(0, 8), 130.0 - 18.0 * k, Color(0.15, 0.09, 0.06, 0.14))
	var pile := _blob_points(CHOP_C + Vector2(0, 12), 124.0 - 8.0 * k, 72.0 - 4.0 * k, 30, 0.08, 12)
	_draw_closed_poly(pile, base.darkened(0.12), UiKit.INK, 5.5)
	var rng := RandomNumberGenerator.new()
	rng.seed = 31
	var pieces := 16 + int(k * 26.0)
	for i in range(pieces):
		var a := rng.randf() * TAU
		var rr := sqrt(rng.randf()) * 0.8
		var p := CHOP_C + Vector2(cos(a) * 100.0 * rr, 12.0 + sin(a) * 54.0 * rr)
		var sz := rng.randf_range(7.0, 13.0) * (1.0 - 0.4 * k)
		draw_circle(p, sz, base.lightened(0.12 + 0.12 * rng.randf()))
		draw_arc(p, sz, 0, TAU, 12, base.darkened(0.35), 2.5, true)
	# кусочки, которые «отлетают» при рубке
	if _chopping:
		for i in range(4):
			draw_circle(CHOP_C + Vector2(120 + i * 24, -70 + sin(_time * 12.0 + i) * 16.0), 7.0, base.lightened(0.1))
	# нож
	_draw_knife(_knife_pos, _knife_dir)
	_text(Rect2(80, 146, 500, 40), "Рубим основу", 32, Color("#5a351e"), HORIZONTAL_ALIGNMENT_LEFT, true)
	# правая панель
	_round_rect(SIDE, Color("#fff3da"), UiKit.INK, 5, 24, 8)
	_text(Rect2(SIDE.position.x + 16, SIDE.position.y + 20, SIDE.size.x - 32, 44), str(_params.get("chop_text", "Нарубите основу")), 33, UiKit.INK, HORIZONTAL_ALIGNMENT_CENTER, true)
	_tex_fit(dish.icon_path, Rect2(SIDE.position.x + 124, SIDE.position.y + 78, 228, 204))
	_text(Rect2(SIDE.position.x + 28, SIDE.position.y + 300, SIDE.size.x - 56, 36), "Водите пальцем влево-вправо по доске", 26, UiKit.INK, HORIZONTAL_ALIGNMENT_CENTER)
	_draw_progress_bar(Rect2(SIDE.position.x + 46, SIDE.position.y + 360, SIDE.size.x - 92, 42), _chop_progress, Color("#6aa344"))
	_text(Rect2(SIDE.position.x + 40, SIDE.position.y + 410, SIDE.size.x - 80, 38), "Нарублено: %d%%" % int(round(_chop_progress * 100.0)), 28, UiKit.INK, HORIZONTAL_ALIGNMENT_CENTER)
	var prec := 1.0
	if _chop_total_dist > 0.0:
		prec = clampf(_chop_x_dist / maxf(1.0, _chop_total_dist), 0.0, 1.0)
	_text(Rect2(SIDE.position.x + 40, SIDE.position.y + 466, SIDE.size.x - 80, 36), "Аккуратность: %d%%" % int(round(prec * 100.0)), 27, (Color("#3f7a2e") if prec > 0.8 else Color("#a86a1e")), HORIZONTAL_ALIGNMENT_CENTER, true)
	_text(Rect2(SIDE.position.x + 36, SIDE.position.y + 514, SIDE.size.x - 72, 34), "Ровные движения — залог вкуса!", 22, UiKit.INK_SOFT, HORIZONTAL_ALIGNMENT_CENTER)


func _draw_ball(pos: Vector2, r: float, color: Color, seed_i: int, garnish: bool = true) -> void:
	draw_circle(pos + Vector2(0, r * 0.78), r * 0.72, Color(0.15, 0.09, 0.06, 0.16))
	var blob := _blob_points(pos, r, r * 0.86, 28, 0.045, seed_i + 50)
	_draw_closed_poly(blob, color, UiKit.INK, 5.0)
	for i in range(7):
		var a := i * 0.9 + seed_i
		var p := pos + Vector2(cos(a) * r * 0.52, sin(a) * r * 0.42)
		draw_circle(p, r * 0.085, color.lightened(0.22) if i % 2 == 0 else color.darkened(0.2))
	draw_arc(pos + Vector2(-r * 0.2, -r * 0.2), r * 0.46, PI * 1.05, PI * 1.42, 10, Color(1, 1, 1, 0.3), 4.0, true)
	if garnish:
		for dx in [-r * 0.22, 0.0, r * 0.22]:
			draw_circle(pos + Vector2(dx, -r * 0.16 + absf(dx) * 0.2), r * 0.13, Color("#c42f4a"))
			draw_circle(pos + Vector2(dx - r * 0.04, -r * 0.2 + absf(dx) * 0.2), r * 0.045, Color(1, 0.85, 0.9))


func _draw_roll() -> void:
	_round_rect(Rect2(52, 128, 688, 564), Color("#e9c58f"), UiKit.INK, 5, 24, 8)
	# тарелка с уже готовыми шариками сверху
	draw_style_box(_sb(Color("#f7ead0"), Color("#b8862e"), 4, 18, 3), Rect2(244, 150, 380, 96))
	_text(Rect2(76, 150, 160, 40), "Готово:", 26, Color("#5a351e"), HORIZONTAL_ALIGNMENT_LEFT, true)
	for i in range(_balls_count):
		var sp: Vector2 = BALL_SPOTS[i]
		if i < _balls_done:
			_draw_ball(sp + Vector2(-40, -18), 28.0, _base_color(), i + 1, false)
			_text(Rect2(sp.x - 70, sp.y + 18, 60, 26), "%d%%" % int(round(float(_roll_qualities[i]) * 100.0)), 20, Color("#3f5f22"), HORIZONTAL_ALIGNMENT_CENTER, true)
		else:
			draw_arc(sp + Vector2(-40, 0), 22.0, 0, TAU, 20, Color("#b89a6a"), 3.0, true)
	# миска с массой в центре
	draw_circle(ROLL_C + Vector2(0, 14), 155.0, Color(0.15, 0.09, 0.06, 0.13))
	draw_circle(ROLL_C, 148.0, Color("#f3e4c6")); draw_arc(ROLL_C, 148.0, 0, TAU, 48, UiKit.INK, 6.0, true)
	draw_arc(ROLL_C, 132.0, 0, TAU, 48, Color("#c9b08a"), 4.0, true)
	var paste := _blob_points(ROLL_C, 104.0, 96.0, 34, 0.05 + (0.03 * sin(_time * 8.0) if _rolling else 0.015), 13)
	_draw_closed_poly(paste, _base_color().darkened(0.08), UiKit.INK, 5.0)
	for i in range(8):
		var a2 := i * 0.8
		draw_circle(ROLL_C + Vector2(cos(a2) * 58.0, sin(a2) * 52.0), 7.0, _base_color().lightened(0.2) if i % 2 == 0 else _base_color().darkened(0.22))
	# кольцо-ориентир и маркер
	draw_arc(ROLL_C, 100.0, 0, TAU, 48, Color(1, 1, 1, 0.6), 16.0, true)
	draw_arc(ROLL_C, 100.0, 0, TAU, 48, Color("#3f5f22"), 3.0, true)
	if _roll_progress > 0.01:
		draw_arc(ROLL_C, 100.0, -PI * 0.5, -PI * 0.5 + TAU * _roll_progress, 48, Color("#6aa344"), 16.0, true)
	var ga := -PI * 0.5 + TAU * _roll_progress
	var gp := ROLL_C + Vector2(cos(ga), sin(ga)) * 100.0
	draw_circle(gp, 22.0 + 3.0 * sin(_time * 7.0), Color(1, 1, 1, 0.85))
	draw_circle(gp, 14.0, Color("#6aa344")); draw_arc(gp, 14.0, 0, TAU, 18, UiKit.INK, 4.0, true)
	_text(Rect2(ROLL_C.x - 180, 610, 360, 38), "Шарик %d из %d" % [min(_balls_done + 1, _balls_count), _balls_count], 29, Color("#5a351e"), HORIZONTAL_ALIGNMENT_CENTER, true)
	# правая панель
	_round_rect(SIDE, Color("#fff3da"), UiKit.INK, 5, 24, 8)
	_text(Rect2(SIDE.position.x + 16, SIDE.position.y + 18, SIDE.size.x - 32, 44), "Лепим шарики пхали", 33, UiKit.INK, HORIZONTAL_ALIGNMENT_CENTER, true)
	_tex_fit(dish.icon_path, Rect2(SIDE.position.x + 130, SIDE.position.y + 74, 216, 200))
	_text(Rect2(SIDE.position.x + 28, SIDE.position.y + 286, SIDE.size.x - 56, 36), "Растирайте массу пальцем по кругу", 26, UiKit.INK, HORIZONTAL_ALIGNMENT_CENTER)
	_draw_progress_bar(Rect2(SIDE.position.x + 46, SIDE.position.y + 342, SIDE.size.x - 92, 42), _roll_progress, Color("#6aa344"))
	_text(Rect2(SIDE.position.x + 40, SIDE.position.y + 392, SIDE.size.x - 80, 38), "Круг: %d%%" % int(round(_roll_progress * 100.0)), 28, UiKit.INK, HORIZONTAL_ALIGNMENT_CENTER)
	var live := 1.0
	if _roll_samples > 0:
		live = clampf(1.0 - 0.62 * (_roll_err / float(_roll_samples)), 0.0, 1.0)
	_text(Rect2(SIDE.position.x + 40, SIDE.position.y + 446, SIDE.size.x - 80, 36), "Аккуратность: %d%%" % int(round(live * 100.0)), 27, (Color("#3f7a2e") if live > 0.72 else Color("#a86a1e")), HORIZONTAL_ALIGNMENT_CENTER, true)
	_text(Rect2(SIDE.position.x + 34, SIDE.position.y + 498, SIDE.size.x - 68, 34), "Держите палец на белом кольце!", 23, UiKit.INK_SOFT, HORIZONTAL_ALIGNMENT_CENTER)
	if _warn_timer > 0.0:
		_text(Rect2(SIDE.position.x + 24, SIDE.position.y + SIDE.size.y - 44, SIDE.size.x - 48, 34), _warn_text, 24, Color("#a52a24"), HORIZONTAL_ALIGNMENT_CENTER, true)


func _draw_pomegranate_cluster(pos: Vector2, r: float, seed_i: int = 0) -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 500 + seed_i
	for i in range(11):
		var a := i * 0.9
		var rr := r * 0.5 * sqrt(float(i) / 11.0)
		var p := pos + Vector2(cos(a) * rr * 1.2, sin(a) * rr * 0.9)
		draw_circle(p, r * 0.22, Color("#b72646"))
		draw_arc(p, r * 0.22, 0, TAU, 14, UiKit.INK, 3.5, true)
		draw_circle(p + Vector2(-r * 0.06, -r * 0.07), r * 0.06, Color(1, 0.85, 0.9))


func _draw_garnish() -> void:
	_round_rect(Rect2(52, 128, 688, 564), Color("#fff3da"), UiKit.INK, 5, 24, 8)
	# тарелка с шариками
	draw_style_box(_sb(Color("#f7ead0"), Color("#b8862e"), 5, 24, 6), Rect2(140, 430, 510, 190))
	draw_style_box(_sb(Color("#fff8ea"), Color("#c9b08a"), 4, 18, 2), Rect2(166, 448, 458, 152))
	# лист салата
	var leaf := _blob_points(Vector2(392, 520), 170.0, 56.0, 30, 0.05, 21)
	_draw_closed_poly(leaf, Color("#7fae54"), UiKit.INK, 4.5)
	var base := _base_color()
	_draw_ball(Vector2(280, 480), 50.0, base, 31, _garnish_done)
	_draw_ball(Vector2(504, 480), 50.0, Color("#7a3b58") if base.g > base.r else base, 32, _garnish_done)
	_draw_ball(Vector2(392, 510), 54.0, base, 33, _garnish_done)
	if not _garnish_done:
		draw_arc(Vector2(392, 480), 170.0 + 4.0 * sin(_time * 5.0), 0, TAU, 44, Color("#c42f4a"), 6.0, true)
	else:
		_text(Rect2(170, 636, 520, 38), "Пхали украшено и выглядит как в лучшем ресторане Тбилиси!", 24, Color("#3f7a2e"), HORIZONTAL_ALIGNMENT_CENTER, true)
	# правая панель
	_round_rect(SIDE, Color("#fff3da"), UiKit.INK, 5, 24, 8)
	_text(Rect2(SIDE.position.x + 16, SIDE.position.y + 20, SIDE.size.x - 32, 42), "Украшаем гранатом", 34, UiKit.INK, HORIZONTAL_ALIGNMENT_CENTER, true)
	_text(Rect2(SIDE.position.x + 22, SIDE.position.y + 68, SIDE.size.x - 44, 34), str(_params.get("garnish_name", "Зёрна граната")), 27, UiKit.WINE, HORIZONTAL_ALIGNMENT_CENTER)
	_round_rect(GARNISH_CHIP, Color("#ffe6a8") if not _garnish_done and not _drag_garnish else Color("#e6efd8"), UiKit.GOLD if not _garnish_done else UiKit.GREEN, 5, 22, 5)
	# мисочка с зёрнами
	draw_circle(GARNISH_CHIP.position + Vector2(128, 94), 62, Color("#f3e4c6")); draw_arc(GARNISH_CHIP.position + Vector2(128, 94), 62, 0, TAU, 30, UiKit.INK, 5.0, true)
	_draw_pomegranate_cluster(GARNISH_CHIP.position + Vector2(128, 90), 92.0, 3)
	if _garnish_done:
		_text(Rect2(GARNISH_CHIP.position.x, GARNISH_CHIP.position.y + GARNISH_CHIP.size.y - 42, GARNISH_CHIP.size.x, 34), "Украшено!", 27, Color("#3f7a2e"), HORIZONTAL_ALIGNMENT_CENTER, true)
	elif _drag_garnish:
		_text(Rect2(GARNISH_CHIP.position.x, GARNISH_CHIP.position.y + GARNISH_CHIP.size.y - 42, GARNISH_CHIP.size.x, 34), "Тяните на тарелку…", 24, UiKit.INK_SOFT, HORIZONTAL_ALIGNMENT_CENTER)
	else:
		_text(Rect2(GARNISH_CHIP.position.x, GARNISH_CHIP.position.y + GARNISH_CHIP.size.y - 42, GARNISH_CHIP.size.x, 34), "Потяните зёрна на пхали", 25, UiKit.INK, HORIZONTAL_ALIGNMENT_CENTER)
	_text(Rect2(SIDE.position.x + 26, SIDE.position.y + 496, SIDE.size.x - 52, 34), "Горсть спелых зёрен граната —", 24, UiKit.INK_SOFT, HORIZONTAL_ALIGNMENT_CENTER)
	_text(Rect2(SIDE.position.x + 26, SIDE.position.y + 528, SIDE.size.x - 52, 34), "и закуска заиграет яркими красками!", 24, UiKit.INK_SOFT, HORIZONTAL_ALIGNMENT_CENTER)
	if _drag_garnish:
		draw_circle(_drag_pos + Vector2(4, 8), 52, Color(0.15, 0.09, 0.06, 0.18))
		_draw_pomegranate_cluster(_drag_pos, 100.0, 9)


func _draw_serve() -> void:
	_round_rect(BOARD, Color("#fff3da"), UiKit.INK, 5, 24, 8)
	_tex_fit(dish.icon_path, Rect2(BOARD.position.x + 70, BOARD.position.y + 24, BOARD.size.x - 140, BOARD.size.y - 44))
	_round_rect(SIDE, Color("#fff3da"), UiKit.INK, 5, 24, 8)
	_text(Rect2(SIDE.position.x + 18, SIDE.position.y + 22, SIDE.size.x - 36, 42), "Пхали готово!", 34, UiKit.INK, HORIZONTAL_ALIGNMENT_CENTER, true)
	_text(Rect2(SIDE.position.x + 26, SIDE.position.y + 82, SIDE.size.x - 52, 34), "Холодная закуска — огня не требует", 25, UiKit.INK_SOFT, HORIZONTAL_ALIGNMENT_CENTER)
	var roll_avg := 0.0
	for q in _roll_qualities:
		roll_avg += float(q)
	if not _roll_qualities.is_empty():
		roll_avg /= float(_roll_qualities.size())
	var precision := clampf((_chop_quality + roll_avg) * 0.5, 0.0, 1.0)
	_text(Rect2(SIDE.position.x + 24, SIDE.position.y + 140, SIDE.size.x - 48, 36), "Нарезка: %d%%" % int(round(_chop_quality * 100.0)), 27, UiKit.INK, HORIZONTAL_ALIGNMENT_CENTER)
	_draw_stars(Vector2(SIDE.position.x + SIDE.size.x * 0.5 - 100, SIDE.position.y + 182), _stars_for(_chop_quality), 5, 14.0, 40.0)
	_text(Rect2(SIDE.position.x + 24, SIDE.position.y + 230, SIDE.size.x - 48, 36), "Шарики: %d%%" % int(round(roll_avg * 100.0)), 27, UiKit.INK, HORIZONTAL_ALIGNMENT_CENTER)
	_draw_stars(Vector2(SIDE.position.x + SIDE.size.x * 0.5 - 100, SIDE.position.y + 272), _stars_for(roll_avg), 5, 14.0, 40.0)
	_text(Rect2(SIDE.position.x + 24, SIDE.position.y + 326, SIDE.size.x - 48, 36), "Общая аккуратность: %d%%" % int(round(precision * 100.0)), 29, (Color("#3f7a2e") if precision > 0.75 else Color("#a86a1e")), HORIZONTAL_ALIGNMENT_CENTER, true)
	var names: Array = []
	for gid in _choice_map.keys():
		if _choice_objects.has(gid):
			names.append(str(_choice_objects[gid].get("name", "")))
	var line := ", ".join(names)
	var opt_rect := Rect2(SIDE.position.x + 24, SIDE.position.y + 382, SIDE.size.x - 48, 80)
	draw_multiline_string(UiKit.font_body(), opt_rect.position + Vector2(0, 24), "Состав: " + line, HORIZONTAL_ALIGNMENT_CENTER, opt_rect.size.x, 24, 3, UiKit.INK_SOFT)
	_draw_button(SERVE_RECT, "Подать на стол!", Color("#5e8c3a"), true, 36, _pressed_btn == "serve", 1.0)


func _stars_for(q: float) -> int:
	if q >= 0.9:
		return 5
	if q >= 0.72:
		return 4
	if q >= 0.55:
		return 3
	if q >= 0.35:
		return 2
	return 1
