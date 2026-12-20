class_name PotDishMinigame
extends MinigameBase
## Универсальная мини-игра для блюд в котле/горшочке (харчо, лобио):
## 1) выбрать ингредиенты, 2) перетащить продукты в котёл по порядку,
## 3) помешать или потолочь, 4) сварить по таймеру, 5) подать.
## Все параметры (продукты, действие, таймер, цвета) берутся из ресурса блюда.

const STEPS := 5
const BOARD := Rect2(52, 128, 688, 564)
const SIDE := Rect2(760, 128, 476, 564)
const POT_C := Vector2(396, 404)
const FIRE_RECT := Rect2(776, 596, 438, 96)
const SERVE_RECT := Rect2(862, 582, 370, 96)

var _params: Dictionary = {}
var _choose_groups: Array = []
var _choice_step := 0
var _choice_map: Dictionary = {}
var _choice_objects: Dictionary = {}
var _selected := -1
var _cards: Array = []
var _pending_action := ""

var _sequence: Array = []
var _add_index := 0
var _drag_index := -1
var _drag_pos := Vector2.ZERO
var _added_delay := -1.0
var _warn_timer := 0.0
var _warn_text := ""

var _action := "stir"
var _action_kind := "stir"
var _action_goal := 2.0
var _action_progress := 0.0
var _action_quality := 1.0
var _stir_active := false
var _stir_prev_angle := 0.0
var _stir_err := 0.0
var _stir_samples := 0
var _stir_cd := 0.0
var _mash_hits := 0
var _action_done_delay := -1.0
var _mash_flash := 0.0

var _timer_total := 13.0
var _p_start := 6.0
var _p_end := 9.5
var _ok_start := 4.5
var _ok_end := 11.2
var _elapsed := 0.0
var _timing_quality := 0.0
var _sizzle_cd := 0.0
var _cook_feedback := ""
var _cook_feedback_col := UiKit.INK
var _pressed_btn := ""

var _phase := "choose"


func _on_ready_game() -> void:
	step_total = STEPS
	_params = dish.flow_params
	_action_kind = str(_params.get("action", "stir"))
	_action_goal = float(_params.get("action_goal", 2.0))
	_timer_total = float(_params.get("timer_total", 13.0))
	_p_start = float(_params.get("perfect_start", 6.0))
	_p_end = float(_params.get("perfect_end", 9.5))
	_ok_start = float(_params.get("ok_start", 4.5))
	_ok_end = float(_params.get("ok_end", 11.2))
	_sequence = _params.get("add_sequence", [])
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


func _begin_choice() -> void:
	_selected = -1
	_cards.clear()
	if _choice_step < _choose_groups.size():
		var g: Dictionary = _choose_groups[_choice_step]
		_cards = _option_grid(Rect2(SIDE.position.x + 14, 236, SIDE.size.x - 28, 388), g.get("options", []).size(), 1, 14.0, 114.0)
		_set_hint("Шаг 1: " + str(g.get("prompt", "Выберите ингредиент")))
	else:
		_start_add()


func _set_hint(t: String) -> void:
	hint_text = t


func _start_add() -> void:
	_phase = "add"
	step_no = 2
	_add_index = 0
	_drag_index = -1
	if not _sequence.is_empty():
		_set_hint("Перетащите в котёл по порядку: %s." % str(_sequence[0].get("name", "продукт")))
	else:
		_start_action()


func _start_action() -> void:
	_phase = "action"
	step_no = 3
	_action_progress = 0.0
	_action_quality = 1.0
	_stir_active = false
	_stir_err = 0.0
	_stir_samples = 0
	_mash_hits = 0
	_stir_cd = 0.0
	if _action_kind == "stir":
		_set_hint("Помешайте блюдо пальцем по кольцу-подсказке (%d оборота)." % int(round(_action_goal)))
	else:
		_set_hint(str(_params.get("action_text", "Потолките блюдо толкушкой")))


func _start_timer() -> void:
	_phase = "timer"
	step_no = 4
	_elapsed = 0.0
	_sizzle_cd = 0.3
	_pressed_btn = ""
	_set_hint("Следите за таймером и снимите блюдо с огня в зелёной зоне!")


func _tick(delta: float) -> void:
	if _warn_timer > 0.0:
		_warn_timer -= delta
	if _stir_cd > 0.0:
		_stir_cd -= delta
	if _mash_flash > 0.0:
		_mash_flash -= delta
	if _pending_action != "":
		_pending_action = ""
		_begin_choice()
	if _added_delay >= 0.0:
		_added_delay -= delta
		if _added_delay <= 0.0:
			_added_delay = -1.0
			_start_action()
	if _action_done_delay >= 0.0:
		_action_done_delay -= delta
		if _action_done_delay <= 0.0:
			_action_done_delay = -1.0
			_start_timer()
	if _phase == "timer":
		_elapsed += delta
		_sizzle_cd -= delta
		if _sizzle_cd <= 0.0:
			_sizzle_cd = 1.0
			_sfx("sizzle", -15.0, randf_range(0.9, 1.1))
	if _phase == "action" and _action_kind == "stir" and _stir_active and _stir_cd <= 0.0:
		_sfx("stir", -10.0)
		_stir_cd = 0.32


# ---------------------------------------------------------------- ввод

func _pot_drop_ok(p: Vector2) -> bool:
	return p.distance_to(Vector2(396, 392)) <= 225.0


func _chip_rects() -> Array:
	var out: Array = []
	for i in range(_sequence.size()):
		out.append(Rect2(SIDE.position.x + 16, SIDE.position.y + 116 + i * 80, SIDE.size.x - 32, 68))
	return out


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
		"add":
			var chips := _chip_rects()
			for i in range(chips.size()):
				if chips[i].has_point(p):
					if i == _add_index:
						_drag_index = i
						_drag_pos = p
						_sfx("pop", -6.0)
					elif i > _add_index:
						_warn_text = "Сейчас очередь: %s!" % str(_sequence[_add_index].get("name", ""))
						_warn_timer = 1.4
						_sfx("click", -4.0)
					return
		"action":
			if _action_kind == "stir":
				if p.distance_to(POT_C) <= 235.0 and not _stir_active and _action_done_delay < 0.0:
					_stir_active = true
					_stir_prev_angle = atan2(p.y - POT_C.y, p.x - POT_C.x)
					_sfx("stir", -8.0)
			else:
				if _action_done_delay < 0.0 and p.distance_to(POT_C + Vector2(0, -10)) <= 205.0:
					_mash_hits += 1
					_mash_flash = 0.14
					_action_progress = clampf(float(_mash_hits) / maxf(1.0, _action_goal), 0.0, 1.0)
					_sfx("knead", -4.0, 0.85 + 0.03 * _mash_hits)
					if _mash_hits == 1:
						_sfx("plop", -8.0)
					if _mash_hits >= int(round(_action_goal)):
						_finish_action(1.0)
				else:
					_warn_text = "Толкушка должна попадать в центр горшочка!"
					_warn_timer = 1.0
		"timer":
			if FIRE_RECT.has_point(p):
				_pressed_btn = "fire"
				_take_off_fire()
		"serve":
			if SERVE_RECT.has_point(p):
				_pressed_btn = "serve"
				_serve()


func _pointer_move(p: Vector2) -> void:
	match _phase:
		"add":
			if _drag_index >= 0:
				_drag_pos = p
		"action":
			if _action_kind == "stir" and _stir_active and _action_done_delay < 0.0:
				var vec := p - POT_C
				var ang := atan2(vec.y, vec.x)
				var da := absf(_angle_delta(ang, _stir_prev_angle))
				_stir_prev_angle = ang
				if da < 1.3:
					_action_progress = clampf(_action_progress + da / (TAU * maxf(0.5, _action_goal)), 0.0, 1.0)
					_stir_err += clampf(absf(vec.length() - 128.0) / 96.0, 0.0, 1.0)
					_stir_samples += 1
				if _action_progress >= 1.0:
					var avg := _stir_err / float(max(1, _stir_samples))
					_finish_action(clampf(1.0 - 0.62 * avg, 0.3, 1.0))


func _pointer_up(p: Vector2) -> void:
	_pressed_btn = ""
	match _phase:
		"add":
			if _drag_index >= 0:
				if _pot_drop_ok(p):
					var item: Dictionary = _sequence[_drag_index]
					_add_index += 1
					_sfx("plop", -4.0, 0.9 + _add_index * 0.05)
					_sfx("splash", -10.0)
					if _add_index >= _sequence.size():
						_set_hint("Всё в котле! Сейчас приступим к самому вкусному…")
						_added_delay = 0.6
					else:
						_set_hint("Отлично! Теперь добавьте: %s." % str(_sequence[_add_index].get("name", "")))
				else:
					_sfx("whoosh", -10.0)
				_drag_index = -1
		"action":
			_stir_active = false


func _finish_action(quality: float) -> void:
	_action_quality = clampf(quality, 0.3, 1.0)
	_action_done_delay = 0.65
	_stir_active = false
	_sfx("success", -5.0)
	if _action_kind == "stir":
		_set_hint("Хорошо перемешано! Аккуратность: %d%%. Ставим на огонь…" % int(round(_action_quality * 100.0)))
	else:
		_set_hint("Лобио стало однородным и ароматным! Ставим на огонь…")


func _take_off_fire() -> void:
	if _phase != "timer":
		return
	_timing_quality = _calc_timing_quality(_elapsed, _timer_total, _p_start, _p_end, _ok_start, _ok_end)
	var ph := _phase_name(_elapsed, _p_start, _p_end, _ok_start, _ok_end)
	if ph == "perfect":
		_cook_feedback = "Идеально! Наваристо, ароматно и в самый раз."
		_cook_feedback_col = Color("#3f7a2e")
	elif ph == "almost" or ph == "late":
		_cook_feedback = "Вкусно! Но в зелёную зону можно было попасть точнее."
		_cook_feedback_col = Color("#a86a1e")
	elif ph == "raw":
		_cook_feedback = "Недоварили: блюдо получилось жидковатым."
		_cook_feedback_col = Color("#7a5a8a")
	else:
		_cook_feedback = "Переварили: вкус стал слишком тяжёлым."
		_cook_feedback_col = Color("#a52a24")
	_sfx("bell", -4.0)
	_phase = "serve"
	step_no = 5
	_set_hint("Блюдо готово! Нажмите «Подать на стол».")


func _serve() -> void:
	if _phase != "serve":
		return
	AudioManager.stop_all_loops()
	_sfx("success", -3.0)
	var chosen_ids: Array = []
	var chosen_names: Array = []
	for gid in _choice_map.keys():
		if _choice_objects.has(gid):
			chosen_ids.append(str(_choice_map[gid]))
			chosen_names.append(str(_choice_objects[gid].get("name", "")))
	var result := {
		"dish_id": dish.id,
		"name": dish.display_name,
		"choice_map": _choice_map.duplicate(),
		"chosen_ids": chosen_ids,
		"chosen_names": chosen_names,
		"timing": _timing_quality,
		"precision": _action_quality,
		"cook_feedback": _cook_feedback
	}
	_finish_game(result)


# ---------------------------------------------------------------- рисование

func _liquid_color() -> Color:
	return Color(str(_params.get("liquid_color", "#b5482d")))


func _draw_steam_pot(cx: float, cy: float, t: float) -> void:
	_draw_steam(cx, cy, t, 1.05, Color(1, 0.97, 0.92, 0.55))


func _draw_cauldron(cx: float, cy: float, half_w: float, t: float, with_fire: bool = true) -> void:
	var half_h := half_w * 0.6
	var rim_y := cy - half_h * 0.2
	# плита
	if with_fire:
		draw_style_box(_sb(Color("#3a302c"), UiKit.INK, 5, 20, 8), Rect2(cx - half_w - 26, rim_y + half_h * 0.94, half_w * 2 + 52, 50))
		for i in range(5):
			var fx := cx - half_w * 0.56 + i * half_w * 0.28
			var fh := 36.0 + 12.0 * sin(t * 8.5 + i * 1.1)
			var base_y := rim_y + half_h * 0.98 + 8.0
			draw_circle(Vector2(fx, base_y - fh * 0.35), fh * 1.05, Color(0.95, 0.55, 0.22, 0.20))
			_tex_fit("res://art/ui/flame.png", Rect2(fx - fh * 0.72, base_y - fh * 2.0, fh * 1.44, fh * 2.0))
	# ручки
	draw_arc(Vector2(cx - half_w - 6, rim_y + half_h * 0.3), 38, PI * 0.55, PI * 1.45, 14, UiKit.INK, 17.0, true)
	draw_arc(Vector2(cx - half_w - 6, rim_y + half_h * 0.3), 38, PI * 0.55, PI * 1.45, 14, Color("#9a5a3a"), 11.0, true)
	draw_arc(Vector2(cx + half_w + 6, rim_y + half_h * 0.3), 38, -PI * 0.45, PI * 0.45, 14, UiKit.INK, 17.0, true)
	draw_arc(Vector2(cx + half_w + 6, rim_y + half_h * 0.3), 38, -PI * 0.45, PI * 0.45, 14, Color("#9a5a3a"), 11.0, true)
	# тело котла (глина/чугун)
	var body := PackedVector2Array()
	body.append(Vector2(cx - half_w, rim_y))
	body.append(Vector2(cx - half_w * 0.97, rim_y + half_h * 0.5))
	for k in range(11):
		var a := PI - PI * k / 10.0
		body.append(Vector2(cx + cos(a) * half_w * 0.86, rim_y + half_h * 0.6 + sin(a) * half_h * 0.4))
	body.append(Vector2(cx + half_w * 0.97, rim_y + half_h * 0.5))
	body.append(Vector2(cx + half_w, rim_y))
	_draw_closed_poly(body, Color("#8a4a32"), UiKit.INK, 6.0)
	draw_line(Vector2(cx - half_w * 0.72, rim_y + half_h * 0.3), Vector2(cx - half_w * 0.6, rim_y + half_h * 0.82), Color(1, 1, 1, 0.16), 13.0, true)
	# орнамент на боку
	for i in range(5):
		var ox := cx - half_w * 0.46 + i * half_w * 0.23
		draw_circle(Vector2(ox, rim_y + half_h * 0.78), 7.0, Color("#f0c76a"))
		draw_arc(Vector2(ox, rim_y + half_h * 0.78), 7.0, 0, TAU, 14, UiKit.INK, 3.0, true)
	# обод
	var rim_pts := _blob_points(Vector2(cx, rim_y), half_w, half_h * 0.29, 40, 0.0, 4)
	_draw_closed_poly(rim_pts, Color("#a35a3c"), UiKit.INK, 5.5)
	# рисованный глиняный котёл поверх геометрии
	_tex_fit("res://art/ui/cauldron_overlay.png", Rect2(cx - 1.28 * half_w, cy - 0.36 * half_w, 2.56 * half_w, 0.88 * half_w))
	var soup_pts := _blob_points(Vector2(cx, rim_y + 3), half_w - 24.0, half_h * 0.23, 40, 0.015, 5)
	_draw_closed_poly(soup_pts, _liquid_color(), _liquid_color().darkened(0.35), 4.0)
	# продукты, уже добавленные в котёл
	var n_added := _add_index if _phase in ["add", "action", "timer", "serve"] else 0
	if _phase == "choose":
		n_added = 0
	var added_count: int = mini(n_added, _sequence.size())
	for i in range(added_count):
		var it: Dictionary = _sequence[i]
		var col := Color(str(it.get("color", "#e8c070")))
		var ix := cx + (i - (added_count - 1) * 0.5) * (half_w * 0.36)
		var iy := rim_y + 2.0 + (i % 2) * 8.0 + sin(t * 2.2 + i) * 3.0
		var icon_path := DataRegistry.ingredient_icon_path(str(it.get("name", "")))
		if icon_path != "":
			_tex_fit(icon_path, Rect2(ix - 18.0, iy - 20.0, 36.0, 36.0))
		else:
			draw_circle(Vector2(ix, iy), 15.0, col.darkened(0.25))
			draw_circle(Vector2(ix, iy - 2), 12.0, col)
			draw_arc(Vector2(ix, iy), 13.0, 0, TAU, 16, UiKit.INK, 3.0, true)
	# пузыри и волны
	for k in range(3):
		draw_arc(Vector2(cx, rim_y + 4), half_w * (0.25 + k * 0.2), PI * 0.18, PI * 0.82, 10, Color(1, 1, 1, 0.25), 3.0, true)
	for k in range(10):
		var ph := k * 2.1
		var bx := cx + sin(ph * 1.7) * half_w * 0.7
		var by := rim_y + 2.0 + cos(ph) * half_h * 0.13 - fmod(t * 18.0 + k * 9.0, 15.0)
		draw_arc(Vector2(bx, by), 4.0 + (k % 3), 0, TAU, 10, Color(1, 1, 1, 0.55), 2.5, true)
	_draw_steam_pot(cx, rim_y - half_h * 0.28, t)


func _draw_scene() -> void:
	match _phase:
		"choose": _draw_choose()
		"add": _draw_add()
		"action": _draw_action()
		"timer": _draw_timer()
		"serve": _draw_serve()


func _draw_choose() -> void:
	_round_rect(BOARD, Color("#fff3da"), UiKit.INK, 5, 24, 8)
	# большая картинка блюда
	_tex_fit(dish.icon_path, Rect2(BOARD.position.x + 70, BOARD.position.y + 20, BOARD.size.x - 140, 330))
	_text(Rect2(BOARD.position.x + 30, BOARD.position.y + 356, BOARD.size.x - 60, 46), dish.display_name, 38, UiKit.INK, HORIZONTAL_ALIGNMENT_CENTER, true)
	var desc_rect := Rect2(BOARD.position.x + 60, BOARD.position.y + 408, BOARD.size.x - 120, 110)
	draw_multiline_string(UiKit.font_body(), desc_rect.position + Vector2(0, 26), dish.description, HORIZONTAL_ALIGNMENT_CENTER, desc_rect.size.x, 25, 4, UiKit.INK_SOFT)
	# правая панель
	_round_rect(SIDE, Color("#fff3da"), UiKit.INK, 5, 24, 8)
	var g: Dictionary = _choose_groups[_choice_step] if _choice_step < _choose_groups.size() else {}
	_text(Rect2(SIDE.position.x + 16, SIDE.position.y + 18, SIDE.size.x - 32, 44), "Выбор ингредиентов", 34, UiKit.INK, HORIZONTAL_ALIGNMENT_CENTER, true)
	_text(Rect2(SIDE.position.x + 20, SIDE.position.y + 64, SIDE.size.x - 40, 60), str(g.get("prompt", "")), 27, UiKit.WINE, HORIZONTAL_ALIGNMENT_CENTER)
	var opts: Array = g.get("options", [])
	for i in range(_cards.size()):
		_draw_option_card(_cards[i], opts[i], _selected == i, false)


func _draw_add() -> void:
	_round_rect(BOARD, Color("#e9c58f"), UiKit.INK, 5, 24, 8)
	_text(Rect2(BOARD.position.x + 24, BOARD.position.y + 16, 500, 40), "Котёл на огне", 30, Color("#5a351e"), HORIZONTAL_ALIGNMENT_LEFT, true)
	_draw_cauldron(POT_C.x, POT_C.y - 8, 212.0, _time, true)
	if _drag_index >= 0:
		var pulse := 1.0 + 0.06 * sin(_time * 8.0)
		draw_arc(Vector2(POT_C.x, POT_C.y - 12), 172.0 * pulse, 0, TAU, 44, Color("#3f7a2e"), 8.0, true)
		_text(Rect2(BOARD.position.x + 60, 632, BOARD.size.x - 120, 38), "Отпустите палец над котлом!", 27, Color("#3f5f22"), HORIZONTAL_ALIGNMENT_CENTER, true)
	# правая панель
	_round_rect(SIDE, Color("#fff3da"), UiKit.INK, 5, 24, 8)
	_text(Rect2(SIDE.position.x + 16, SIDE.position.y + 16, SIDE.size.x - 32, 42), "Закладка по порядку", 34, UiKit.INK, HORIZONTAL_ALIGNMENT_CENTER, true)
	_text(Rect2(SIDE.position.x + 20, SIDE.position.y + 62, SIDE.size.x - 40, 34), "Перетаскивайте продукты в котёл слева", 24, UiKit.INK_SOFT, HORIZONTAL_ALIGNMENT_CENTER)
	var chips := _chip_rects()
	for i in range(chips.size()):
		var r: Rect2 = chips[i]
		var is_done := i < _add_index
		var is_next := i == _add_index
		var bg := Color("#e6efd8") if is_done else (Color("#ffe6a8") if is_next else Color("#fffaf0"))
		_round_rect(r, bg, UiKit.GREEN if is_next else UiKit.INK, 5, 20, 4)
		var it: Dictionary = _sequence[i]
		var col := Color(str(it.get("color", "#e8c070")))
		var icon_path := DataRegistry.ingredient_icon_path(str(it.get("name", "")))
		if icon_path != "":
			_tex_fit(icon_path, Rect2(r.position.x + 14, r.position.y + r.size.y * 0.5 - 26, 56, 56))
		else:
			var ic := Vector2(r.position.x + 42, r.position.y + r.size.y * 0.5)
			draw_circle(ic, 22, col.darkened(0.25)); draw_circle(ic, 19, col); draw_arc(ic, 19, 0, TAU, 20, UiKit.INK, 3.5, true)
		_text(Rect2(r.position.x + 76, r.position.y + 8, 190, r.size.y - 16), "%d. %s" % [i + 1, str(it.get("name", ""))], 28, UiKit.INK, HORIZONTAL_ALIGNMENT_LEFT, false)
		if is_done:
			draw_circle(Vector2(r.position.x + r.size.x - 42, r.position.y + r.size.y * 0.5), 18, UiKit.GREEN)
			draw_polyline(PackedVector2Array([Vector2(r.position.x + r.size.x - 50, r.position.y + r.size.y * 0.5), Vector2(r.position.x + r.size.x - 44, r.position.y + r.size.y * 0.5 + 7), Vector2(r.position.x + r.size.x - 33, r.position.y + r.size.y * 0.5 - 7)]), Color.WHITE, 5.0, true)
		elif is_next:
			_text(Rect2(r.position.x + r.size.x - 140, r.position.y + r.size.y - 36, 128, 28), "тяните в котёл →", 20, Color("#5a351e"), HORIZONTAL_ALIGNMENT_RIGHT)
		else:
			_text(Rect2(r.position.x + r.size.x - 110, r.position.y + r.size.y - 36, 96, 28), "ждёт", 21, UiKit.INK_SOFT, HORIZONTAL_ALIGNMENT_RIGHT)
	if _warn_timer > 0.0:
		_text(Rect2(SIDE.position.x + 16, SIDE.position.y + SIDE.size.y - 50, SIDE.size.x - 32, 34), _warn_text, 24, Color("#a52a24"), HORIZONTAL_ALIGNMENT_CENTER, true)
	if _drag_index >= 0:
		var it2: Dictionary = _sequence[_drag_index]
		var col2 := Color(str(it2.get("color", "#e8c070")))
		var icon2 := DataRegistry.ingredient_icon_path(str(it2.get("name", "")))
		if icon2 != "":
			draw_circle(_drag_pos + Vector2(4, 8), 44, Color(0.15, 0.09, 0.06, 0.18))
			_tex_fit(icon2, Rect2(_drag_pos.x - 46, _drag_pos.y - 46, 92, 92))
		else:
			draw_circle(_drag_pos + Vector2(4, 8), 36, Color(0.15, 0.09, 0.06, 0.2))
			draw_circle(_drag_pos, 34, col2.darkened(0.25)); draw_circle(_drag_pos, 29, col2)
			draw_arc(_drag_pos, 29, 0, TAU, 24, UiKit.INK, 5.0, true)
		_text(Rect2(_drag_pos.x - 90, _drag_pos.y - 56, 180, 34), str(it2.get("name", "")), 24, UiKit.CREAM, HORIZONTAL_ALIGNMENT_CENTER, false, 4, UiKit.INK)


func _draw_action() -> void:
	_round_rect(BOARD, Color("#e9c58f"), UiKit.INK, 5, 24, 8)
	_text(Rect2(BOARD.position.x + 24, BOARD.position.y + 16, 620, 40), str(_params.get("pot_title", "Блюдо")), 32, Color("#5a351e"), HORIZONTAL_ALIGNMENT_LEFT, true)
	_draw_cauldron(POT_C.x, POT_C.y - 8, 212.0, _time, true)
	if _action_kind == "stir":
		# кольцо-ориентир для помешивания
		draw_arc(POT_C, 128.0, 0, TAU, 48, Color(1, 1, 1, 0.55), 16.0, true)
		draw_arc(POT_C, 128.0, 0, TAU, 48, Color("#3f5f22"), 3.0, true)
		var ang := _time * 1.4
		var gp := POT_C + Vector2(cos(ang), sin(ang)) * 128.0
		draw_circle(gp, 20.0 + 3.0 * sin(_time * 6.0), Color(1, 1, 1, 0.85))
		draw_circle(gp, 13.0, Color("#6aa344"))
		draw_arc(gp, 13.0, 0, TAU, 18, UiKit.INK, 4.0, true)
		# деревянная ложка-мешалка, следующая за пальцем
		var spoon_angle := _time * 3.0 if not _stir_active else atan2(_stir_prev_angle, 1.0) * 0.0 + _stir_prev_angle + 1.2
		var sp := POT_C + Vector2(cos(spoon_angle), sin(spoon_angle)) * 70.0
		draw_line(POT_C + Vector2(cos(spoon_angle) * 20.0, sin(spoon_angle) * 20.0 - 40.0), sp, Color("#9a6335"), 14.0, true)
		draw_line(POT_C + Vector2(cos(spoon_angle) * 20.0, sin(spoon_angle) * 20.0 - 40.0), sp, UiKit.INK, 4.0, true)
		draw_circle(sp, 22.0, Color("#b47840")); draw_arc(sp, 22.0, 0, TAU, 18, UiKit.INK, 4.0, true)
	elif _action_kind == "mash":
		# толкушка: опускается при каждом нажатии
		var down := 26.0 if _mash_flash > 0.0 else 0.0
		var base := POT_C + Vector2(0, -28 + down)
		draw_line(base + Vector2(0, -200), base + Vector2(0, -26), Color("#9a6335"), 24.0, true)
		draw_line(base + Vector2(0, -200), base + Vector2(0, -26), UiKit.INK, 7.0, true)
		draw_circle(base + Vector2(0, -6), 40.0, Color("#c08a54")); draw_arc(base + Vector2(0, -6), 40.0, 0, TAU, 24, UiKit.INK, 6.0, true)
		draw_line(base + Vector2(-18, -18), base + Vector2(12, -18), Color(1, 1, 1, 0.35), 7.0, true)
		var pulse := 1.0 + 0.05 * sin(_time * 7.0)
		draw_arc(POT_C + Vector2(0, -10), 150.0 * pulse, 0, TAU, 44, Color("#6aa344"), 7.0, true)
		_text(Rect2(POT_C.x - 220, 636, 440, 40), "Нажимайте пальцем по горшочку!", 27, Color("#3f5f22"), HORIZONTAL_ALIGNMENT_CENTER, true)
	# правая панель
	_round_rect(SIDE, Color("#fff3da"), UiKit.INK, 5, 24, 8)
	var ttl := "Помешиваем по кругу" if _action_kind == "stir" else "Толчём лобио"
	_text(Rect2(SIDE.position.x + 16, SIDE.position.y + 20, SIDE.size.x - 32, 44), ttl, 34, UiKit.INK, HORIZONTAL_ALIGNMENT_CENTER, true)
	_tex_fit(dish.icon_path, Rect2(SIDE.position.x + 120, SIDE.position.y + 80, 236, 210))
	_draw_progress_bar(Rect2(SIDE.position.x + 44, SIDE.position.y + 310, SIDE.size.x - 88, 42), _action_progress, Color("#6aa344"))
	if _action_kind == "stir":
		_text(Rect2(SIDE.position.x + 24, SIDE.position.y + 362, SIDE.size.x - 48, 36), "Размешано: %d%%" % int(round(_action_progress * 100.0)), 28, UiKit.INK, HORIZONTAL_ALIGNMENT_CENTER)
		_text(Rect2(SIDE.position.x + 24, SIDE.position.y + 412, SIDE.size.x - 48, 34), "Ведите пальцем по кольцу внутри котла", 23, UiKit.INK_SOFT, HORIZONTAL_ALIGNMENT_CENTER)
		_text(Rect2(SIDE.position.x + 24, SIDE.position.y + 446, SIDE.size.x - 48, 34), "туда-обратно или по кругу.", 23, UiKit.INK_SOFT, HORIZONTAL_ALIGNMENT_CENTER)
		var live := 1.0
		if _stir_samples > 0:
			live = clampf(1.0 - 0.62 * (_stir_err / float(_stir_samples)), 0.0, 1.0)
		_text(Rect2(SIDE.position.x + 24, SIDE.position.y + 500, SIDE.size.x - 48, 36), "Аккуратность: %d%%" % int(round(live * 100.0)), 27, Color("#3f5f22"), HORIZONTAL_ALIGNMENT_CENTER, true)
	else:
		_text(Rect2(SIDE.position.x + 24, SIDE.position.y + 362, SIDE.size.x - 48, 36), "Нажатий: %d из %d" % [_mash_hits, int(round(_action_goal))], 28, UiKit.INK, HORIZONTAL_ALIGNMENT_CENTER)
		_text(Rect2(SIDE.position.x + 24, SIDE.position.y + 420, SIDE.size.x - 48, 34), "Быстро нажимайте пальцем по котлу —", 23, UiKit.INK_SOFT, HORIZONTAL_ALIGNMENT_CENTER)
		_text(Rect2(SIDE.position.x + 24, SIDE.position.y + 454, SIDE.size.x - 48, 34), "лобио должно стать однородным.", 23, UiKit.INK_SOFT, HORIZONTAL_ALIGNMENT_CENTER)
		_text(Rect2(SIDE.position.x + 24, SIDE.position.y + 510, SIDE.size.x - 48, 36), "Осталось нажатий: %d" % maxi(0, int(round(_action_goal)) - _mash_hits), 26, Color("#3f5f22"), HORIZONTAL_ALIGNMENT_CENTER, true)


func _draw_timer() -> void:
	_round_rect(BOARD, Color("#fff3da"), UiKit.INK, 5, 24, 8)
	_text(Rect2(BOARD.position.x + 24, BOARD.position.y + 16, 600, 40), "%s варится" % str(_params.get("pot_title", "Блюдо")), 34, UiKit.INK, HORIZONTAL_ALIGNMENT_LEFT, true)
	_draw_cauldron(POT_C.x, POT_C.y + 4, 212.0, _time, true)
	_text(Rect2(BOARD.position.x + 40, 636, BOARD.size.x - 80, 38), "Зелёная зона — идеальная готовность. Снимайте с огня вовремя!", 24, UiKit.INK_SOFT, HORIZONTAL_ALIGNMENT_CENTER)
	var panel := Rect2(760, 128, 474, 416)
	var ph := _phase_name(_elapsed, _p_start, _p_end, _ok_start, _ok_end)
	_draw_timer_panel(panel, _elapsed, _timer_total, _p_start, _p_end, _ok_start, _ok_end, "ТАЙМЕР ГОТОВКИ")
	var ready := ph == "perfect" or ph == "late" or ph == "almost"
	var btn_col := Color("#5e8c3a") if ph == "perfect" else (UiKit.ORANGE if ready else Color("#a89070"))
	_draw_button(FIRE_RECT, "Снять с огня!", btn_col, _elapsed >= 1.0, 34, _pressed_btn == "fire", 1.0 if ph == "perfect" else 0.0)
	if ph == "perfect":
		_draw_msg_strip(Rect2(760, 550, 474, 38), "Пора! Снимайте с огня!", Color("#3f7a2e"), 26)
	elif ph == "over":
		_draw_msg_strip(Rect2(760, 550, 474, 38), "Уже переваривается — снимайте!", Color("#a52a24"), 24)
	else:
		_draw_msg_strip(Rect2(760, 550, 474, 38), "Ждём зелёную зону…", UiKit.INK_SOFT, 25)


func _draw_serve() -> void:
	_round_rect(BOARD, Color("#fff3da"), UiKit.INK, 5, 24, 8)
	_tex_fit(dish.icon_path, Rect2(BOARD.position.x + 70, BOARD.position.y + 24, BOARD.size.x - 140, BOARD.size.y - 44))
	_round_rect(SIDE, Color("#fff3da"), UiKit.INK, 5, 24, 8)
	_text(Rect2(SIDE.position.x + 18, SIDE.position.y + 22, SIDE.size.x - 36, 42), "%s готово!" % dish.display_name, 32, UiKit.INK, HORIZONTAL_ALIGNMENT_CENTER, true)
	_text(Rect2(SIDE.position.x + 24, SIDE.position.y + 78, SIDE.size.x - 48, 34), "Готовность по таймеру: %d%%" % int(round(_timing_quality * 100.0)), 27, _cook_feedback_col, HORIZONTAL_ALIGNMENT_CENTER, true)
	_draw_stars(Vector2(SIDE.position.x + SIDE.size.x * 0.5 - 100, SIDE.position.y + 122), _stars_for(_timing_quality), 5, 15.0, 40.0)
	var fb_rect := Rect2(SIDE.position.x + 28, SIDE.position.y + 170, SIDE.size.x - 56, 80)
	draw_multiline_string(UiKit.font_body(), fb_rect.position + Vector2(0, 26), _cook_feedback, HORIZONTAL_ALIGNMENT_CENTER, fb_rect.size.x, 24, 3, _cook_feedback_col)
	_text(Rect2(SIDE.position.x + 24, SIDE.position.y + 268, SIDE.size.x - 48, 34), "Аккуратность: %d%%" % int(round(_action_quality * 100.0)), 26, UiKit.INK, HORIZONTAL_ALIGNMENT_CENTER)
	_draw_stars(Vector2(SIDE.position.x + SIDE.size.x * 0.5 - 100, SIDE.position.y + 310), _stars_for(_action_quality), 5, 15.0, 40.0)
	var names: Array = []
	for gid in _choice_map.keys():
		if _choice_objects.has(gid):
			names.append(str(_choice_objects[gid].get("name", "")))
	var line := "Выбрано: " + ", ".join(names)
	var opt_rect := Rect2(SIDE.position.x + 24, SIDE.position.y + 360, SIDE.size.x - 48, 70)
	draw_multiline_string(UiKit.font_body(), opt_rect.position + Vector2(0, 24), line, HORIZONTAL_ALIGNMENT_CENTER, opt_rect.size.x, 24, 3, UiKit.INK_SOFT)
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
