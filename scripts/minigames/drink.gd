class_name DrinkMinigame
extends MinigameBase
## Налив напитка: игрок выбирает одну из трёх бутылок (вино, чача, тархун),
## наливает в соответствующий сосуд, удерживая палец, и вовремя отпускает,
## чтобы попасть в зелёную зону «идеальной порции». Затем подаёт напиток.

const LEFT := Rect2(60, 128, 340, 548)
const CENTER := Rect2(418, 128, 432, 548)
const RIGHT := Rect2(866, 128, 374, 548)
const HOLD_RECT := Rect2(474, 584, 320, 82)
const SERVE_RECT := Rect2(890, 584, 326, 82)
const TARGET_LO := 0.64
const TARGET_HI := 0.84
const POUR_RATE := 0.38

var ordered_id := ""
var chosen_id := ""
var fill := 0.0
var pouring := false
var _pressed_btn := ""
var _bottles: Array = []
var _card_rects: Array = []
var _zone_chimed := false
var _selected_flash := 0.0


func _on_ready_game() -> void:
	step_total = 1
	step_no = 1
	game_title = "Напиток к заказу"
	ordered_id = str(order.get("drink_id", ""))
	_bottles = DataRegistry.drinks.duplicate()
	if ordered_id == "" and not _bottles.is_empty():
		ordered_id = _bottles[0].id
	_card_rects.clear()
	for i in range(_bottles.size()):
		_card_rects.append(Rect2(RIGHT.position.x + 16, RIGHT.position.y + 72 + i * 122, RIGHT.size.x - 32, 110))
	chosen_id = ""
	fill = 0.0
	pouring = false
	_zone_chimed = false
	header_icon_override = ""
	_set_hint("Выберите нужный напиток и налейте его до зелёной отметки.")


func _set_hint(t: String) -> void:
	hint_text = t


func _chosen_drink() -> DrinkData:
	return DataRegistry.get_drink(chosen_id)


func _pour_quality() -> float:
	if chosen_id == "":
		return 0.0
	if fill >= TARGET_LO and fill <= TARGET_HI:
		return 1.0
	if fill < TARGET_LO:
		return clampf(1.0 - (TARGET_LO - fill) / TARGET_LO, 0.0, 1.0)
	return clampf(1.0 - (fill - TARGET_HI) / (1.0 - TARGET_HI), 0.0, 1.0)


func _tick(delta: float) -> void:
	if _selected_flash > 0.0:
		_selected_flash -= delta
	var drink := _chosen_drink()
	if pouring and drink != null and fill < 1.0:
		fill = clampf(fill + POUR_RATE * delta, 0.0, 1.0)
		AudioManager.start_loop("pour_loop", -8.0)
		if not _zone_chimed and fill >= TARGET_LO:
			_zone_chimed = true
			_sfx("star", -7.0)
		if fill >= 1.0:
			pouring = false
			AudioManager.stop_loop("pour_loop")
			_sfx("pour_done", -7.0)
	else:
		AudioManager.stop_loop("pour_loop")
		if fill < TARGET_LO - 0.02:
			_zone_chimed = false


func _pointer_down(p: Vector2) -> void:
	# Кнопка подачи
	if SERVE_RECT.has_point(p):
		if chosen_id != "" and fill >= 0.12:
			_pressed_btn = "serve"
			_serve()
		else:
			_set_hint("Сначала выберите напиток и налейте хотя бы немного!")
			_sfx("click", -4.0)
		return
	# Выбор бутылки
	for i in range(_card_rects.size()):
		if _card_rects[i].has_point(p):
			var d: DrinkData = _bottles[i]
			if chosen_id != d.id:
				chosen_id = d.id
				header_icon_override = d.icon_path
				fill = 0.0
				pouring = false
				_zone_chimed = false
				_selected_flash = 0.45
				_sfx("pop", -3.0)
				_set_hint("«%s» наливаем в %s: держите палец и отпустите в зелёной зоне!" % [d.display_name, d.vessel_name])
			return
	# Удержание кнопки «наливать» или сосуда
	if HOLD_RECT.has_point(p) or Rect2(CENTER.position.x + 120, 190, 192, 290).has_point(p):
		var drink := _chosen_drink()
		if drink == null:
			_set_hint("Сначала выберите напиток в правой панели!")
			_sfx("click", -4.0)
		elif fill >= 1.0:
			_set_hint("Сосуд уже полон — нажмите «Подать напиток».")
		else:
			pouring = true
			_pressed_btn = "hold"
			AudioManager.start_loop("pour_loop", -8.0)


func _pointer_up(_p: Vector2) -> void:
	pouring = false
	_pressed_btn = ""
	AudioManager.stop_loop("pour_loop")


func _serve() -> void:
	if chosen_id == "" or fill < 0.12:
		return
	AudioManager.stop_all_loops()
	_sfx("pour_done", -4.0)
	var q := _pour_quality()
	_finish_game({
		"drink_id": chosen_id,
		"fill": fill,
		"pour_quality": q,
		"correct": chosen_id == ordered_id
	})


# ---------------------------------------------------------------- рисование

func _draw_scene() -> void:
	_draw_order_panel()
	_draw_pour_panel()
	_draw_bottles_panel()


func _draw_order_panel() -> void:
	_round_rect(LEFT, Color("#fff3da"), UiKit.INK, 5, 24, 8)
	_text(Rect2(LEFT.position.x + 16, LEFT.position.y + 14, LEFT.size.x - 32, 42), "Заказ гостя", 34, UiKit.INK, HORIZONTAL_ALIGNMENT_CENTER, true)
	var guest: GuestData = DataRegistry.get_guest(str(order.get("guest_id", "")))
	var px := LEFT.position.x + 16
	var py := LEFT.position.y + 58
	if guest != null:
		_tex_fit("res://art/guests/%s_neutral.png" % guest.sprite_prefix, Rect2(px, py, 124, 155))
		_text(Rect2(px + 132, py + 2, LEFT.size.x - 148, 34), guest.display_name, 27, UiKit.INK, HORIZONTAL_ALIGNMENT_LEFT, true)
		var bubble := "Принесите: %s" % DataRegistry.get_drink(ordered_id).display_name if DataRegistry.get_drink(ordered_id) != null else "Принесите напиток"
		var bubble_rect := Rect2(px + 132, py + 42, LEFT.size.x - 148, 110)
		draw_multiline_string(UiKit.font_body(), bubble_rect.position + Vector2(0, 24), bubble, HORIZONTAL_ALIGNMENT_LEFT, bubble_rect.size.x, 24, 4, UiKit.INK)
	else:
		_text(Rect2(px, py + 60, LEFT.size.x - 32, 40), "Гость ждёт напиток!", 26, UiKit.INK, HORIZONTAL_ALIGNMENT_CENTER)
	var od: DrinkData = DataRegistry.get_drink(ordered_id)
	if od != null:
		_tex_fit(od.icon_path, Rect2(LEFT.position.x + 78, LEFT.position.y + 216, 184, 210))
		_text(Rect2(LEFT.position.x + 16, LEFT.position.y + 430, LEFT.size.x - 32, 40), od.display_name, 33, UiKit.INK, HORIZONTAL_ALIGNMENT_CENTER, true)
		_text(Rect2(LEFT.position.x + 16, LEFT.position.y + 470, LEFT.size.x - 32, 32), "Подают в: %s" % od.vessel_name, 22, UiKit.INK_SOFT, HORIZONTAL_ALIGNMENT_CENTER)
		_text(Rect2(LEFT.position.x + 16, LEFT.position.y + 510, LEFT.size.x - 32, 34), "Не перепутайте напиток!", 23, UiKit.WINE, HORIZONTAL_ALIGNMENT_CENTER, true)


func _profile_width(widths: Array, t: float) -> float:
	var n := widths.size() - 1
	var f := clampf(t, 0.0, 1.0) * n
	var i := mini(int(floor(f)), n - 1)
	return lerpf(float(widths[i]), float(widths[i + 1]), f - i)


func _vessel_path(t: float, type: String) -> Vector2:
	# Возвращает (полуширина, верхняя координата) для сосуда при доле высоты t.
	if type == "wine_glass":
		return Vector2(_profile_width([80.0, 88.0, 84.0, 48.0, 14.0], t), 200.0 + 170.0 * t)
	if type == "shot":
		return Vector2(lerpf(62.0, 46.0, t), 276.0 + 150.0 * t)
	return Vector2(lerpf(66.0, 56.0, t), 200.0 + 224.0 * t)


func _fill_polygon_inside(type: String, top_y: float, bottom_y: float, inset: float, fill_amt: float) -> PackedVector2Array:
	var pts := PackedVector2Array()
	if fill_amt <= 0.01:
		return pts
	var t0 := 1.0 - fill_amt
	# левая сторона сверху вниз, затем правая снизу вверх
	var steps := 14
	for i in range(steps + 1):
		var t := lerpf(t0, 1.0, float(i) / steps)
		var info := _vessel_path(t, type)
		pts.append(Vector2(634.0 - (info.x - inset), info.y))
	for i in range(steps, -1, -1):
		var t2 := lerpf(t0, 1.0, float(i) / steps)
		var info2 := _vessel_path(t2, type)
		pts.append(Vector2(634.0 + (info2.x - inset), info2.y))
	return pts


func _draw_vessel(cx: float, type: String, color: Color, fill_amt: float, t: float) -> void:
	var glass_light := Color("#f1e9da")
	var glass_edge := UiKit.INK
	if type == "":
		draw_style_box(_sb(Color(1, 0.97, 0.9, 0.35), Color("#9a8a78"), 4, 22, 0), Rect2(cx - 122, 238, 244, 230))
		_text(Rect2(cx - 120, 326, 240, 70), "Выберите напиток →", 28, UiKit.INK_SOFT, HORIZONTAL_ALIGNMENT_CENTER)
		return
	var top_y := 200.0
	var bottom_y := 370.0
	if type == "wine_glass":
		top_y = 200.0; bottom_y = 370.0
		# ножка и основание
		draw_style_box(_sb(glass_light, glass_edge, 5, 8, 0), Rect2(cx - 8, 368, 16, 72))
		draw_circle(Vector2(cx, 444), 62.0, glass_light)
		draw_arc(Vector2(cx, 444), 62.0, 0, TAU, 40, glass_edge, 5.0, true)
		var base_hi: PackedVector2Array = _blob_points(Vector2(cx, 444), 52.0, 13.0, 24, 0.0, 2)
		draw_colored_polygon(base_hi, Color("#fff8ec", 0.7))
		# чаша
		var bowl := PackedVector2Array()
		var n := 18
		for i in range(n + 1):
			var info := _vessel_path(float(i) / n, type)
			bowl.append(Vector2(cx - info.x, info.y))
		for i in range(n, -1, -1):
			var info2 := _vessel_path(float(i) / n, type)
			bowl.append(Vector2(cx + info2.x, info2.y))
		draw_colored_polygon(bowl, glass_light)
		# вино
		if fill_amt > 0.01:
			var lp := _fill_polygon_inside(type, top_y, bottom_y, 7.0, fill_amt * 0.93)
			if lp.size() >= 3:
				draw_colored_polygon(lp, color)
				var edge := lp.duplicate(); edge.append(lp[0])
				draw_polyline(edge, color.darkened(0.3), 3.0, true)
				var t0 := 1.0 - fill_amt * 0.93
				var w0 := _vessel_path(t0, type).x - 7.0
				var sy := top_y + 170.0 * t0
				var surf: PackedVector2Array = _blob_points(Vector2(cx, sy), w0, w0 * 0.14, 24, 0.0, 3)
				draw_colored_polygon(surf, color.lightened(0.22))
				# блик на вине
				draw_arc(Vector2(cx - 28, top_y + 118), 44.0, PI * 0.9, PI * 1.35, 10, Color(1, 1, 1, 0.35), 5.0, true)
		# контур чаши и блик стекла
		var closed := bowl.duplicate(); closed.append(bowl[0])
		draw_polyline(closed, glass_edge, 6.0, true)
		var rim: PackedVector2Array = _blob_points(Vector2(cx, top_y), 80.0, 13.0, 28, 0.0, 4)
		var rim_c := rim.duplicate(); rim_c.append(rim[0])
		draw_polyline(rim_c, glass_edge, 5.0, true)
		draw_arc(Vector2(cx - 50, top_y + 66), 34.0, PI * 0.75, PI * 1.25, 10, Color(1, 1, 1, 0.75), 5.0, true)
		draw_line(Vector2(cx - 40, top_y + 132), Vector2(cx - 20, top_y + 162), Color(1, 1, 1, 0.55), 4.0, true)
	elif type == "shot":
		top_y = 276.0; bottom_y = 426.0
		# основание-донышко
		draw_style_box(_sb(Color("#dcd3c2"), glass_edge, 5, 10, 0), Rect2(cx - 54, bottom_y - 8, 108, 22))
		var glass := PackedVector2Array([Vector2(cx - 62, top_y), Vector2(cx - 47, bottom_y + 6), Vector2(cx + 47, bottom_y + 6), Vector2(cx + 62, top_y)])
		draw_colored_polygon(glass, glass_light)
		if fill_amt > 0.01:
			var t0 := 1.0 - fill_amt * 0.88
			var lp := PackedVector2Array()
			lp.append(Vector2(cx - lerpf(62.0, 47.0, t0) + 7.0, top_y + 150.0 * t0))
			lp.append(Vector2(cx - 47.0 + 7.0, bottom_y + 1.0))
			lp.append(Vector2(cx + 47.0 - 7.0, bottom_y + 1.0))
			lp.append(Vector2(cx + lerpf(62.0, 47.0, t0) - 7.0, top_y + 150.0 * t0))
			draw_colored_polygon(lp, color)
			var edge := lp.duplicate(); edge.append(lp[0]); draw_polyline(edge, color.darkened(0.25), 3.0, true)
			var w0 := lerpf(62.0, 47.0, t0) - 7.0
			var surf: PackedVector2Array = _blob_points(Vector2(cx, top_y + 150.0 * t0), w0, w0 * 0.16, 20, 0.0, 5)
			draw_colored_polygon(surf, color.lightened(0.25))
			draw_arc(Vector2(cx - 16, top_y + 112), 30.0, PI * 0.8, PI * 1.3, 8, Color(1, 1, 1, 0.45), 4.0, true)
		var closed := glass.duplicate(); closed.append(glass[0])
		draw_polyline(closed, glass_edge, 6.0, true)
		var rim: PackedVector2Array = _blob_points(Vector2(cx, top_y), 62.0, 11.0, 24, 0.0, 6)
		var rc := rim.duplicate(); rc.append(rim[0]); draw_polyline(rc, glass_edge, 5.0, true)
		draw_line(Vector2(cx - 38, top_y + 22), Vector2(cx - 32, bottom_y - 20), Color(1, 1, 1, 0.75), 5.0, true)
		draw_line(Vector2(cx - 34, bottom_y - 8), Vector2(cx - 32, bottom_y + 2), Color(1, 1, 1, 0.5), 4.0, true)
	else:
		top_y = 200.0; bottom_y = 424.0
		# трубочка
		draw_line(Vector2(cx + 22, top_y - 28), Vector2(cx + 42, top_y + 96), Color("#d9483a"), 11.0, true)
		draw_line(Vector2(cx + 18, top_y - 28), Vector2(cx + 38, top_y + 96), Color("#fff1d6"), 4.0, true)
		var glass := PackedVector2Array([Vector2(cx - 66, top_y), Vector2(cx - 56, bottom_y), Vector2(cx + 56, bottom_y), Vector2(cx + 66, top_y)])
		draw_colored_polygon(glass, glass_light)
		if fill_amt > 0.01:
			var t0 := 1.0 - fill_amt * 0.93
			var lp := PackedVector2Array()
			lp.append(Vector2(cx - lerpf(66.0, 56.0, t0) + 7.0, top_y + 224.0 * t0))
			lp.append(Vector2(cx - 56.0 + 7.0, bottom_y - 3.0))
			lp.append(Vector2(cx + 56.0 - 7.0, bottom_y - 3.0))
			lp.append(Vector2(cx + lerpf(66.0, 56.0, t0) - 7.0, top_y + 224.0 * t0))
			draw_colored_polygon(lp, color)
			var edge := lp.duplicate(); edge.append(lp[0]); draw_polyline(edge, color.darkened(0.25), 3.0, true)
			var w0 := lerpf(66.0, 56.0, t0) - 7.0
			var surf: PackedVector2Array = _blob_points(Vector2(cx, top_y + 224.0 * t0), w0, w0 * 0.15, 22, 0.0, 7)
			draw_colored_polygon(surf, color.lightened(0.25))
			# лёд и пузырьки
			for i in range(4):
				var ice_y := lerpf(top_y + 224.0 * t0 + 20.0, bottom_y - 36.0, float(i) / 3.0)
				ice_y = clampf(ice_y, top_y + 60.0, bottom_y - 36.0)
				var ice_x := cx - 28.0 + (i % 2) * 44.0
				var ice_r := Rect2(ice_x, ice_y, 32, 28)
				draw_style_box(_sb(Color(0.92, 0.98, 0.9, 0.38), Color("#3f6f2a"), 3, 6, 0), ice_r)
			for i in range(5):
				var by := bottom_y - 20.0 - fmod(t * 34.0 + i * 41.0, 150.0)
				by = maxf(by, top_y + 224.0 * t0 + 10.0)
				draw_circle(Vector2(cx + sin(i * 2.1) * 22.0, by), 4.5, Color(1, 1, 1, 0.55))
		var closed := glass.duplicate(); closed.append(glass[0])
		draw_polyline(closed, glass_edge, 6.0, true)
		var rim: PackedVector2Array = _blob_points(Vector2(cx, top_y), 66.0, 11.0, 24, 0.0, 8)
		var rc := rim.duplicate(); rc.append(rim[0]); draw_polyline(rc, glass_edge, 5.0, true)
		draw_line(Vector2(cx - 46, top_y + 24), Vector2(cx - 40, bottom_y - 30), Color(1, 1, 1, 0.75), 5.0, true)
		# лимон на ободе
		draw_circle(Vector2(cx - 60, top_y - 2), 28.0, Color("#f5d24a"))
		draw_arc(Vector2(cx - 60, top_y - 2), 28.0, 0, TAU, 24, glass_edge, 5.0, true)
		draw_circle(Vector2(cx - 60, top_y - 2), 18.0, Color("#fff2a8"))
		for i in range(6):
			var a := i * PI / 3.0
			draw_line(Vector2(cx - 60, top_y - 2), Vector2(cx - 60 + cos(a) * 17.0, top_y - 2 + sin(a) * 17.0), Color("#d9a92c"), 3.0, true)
		# мята
		draw_circle(Vector2(cx + 36, top_y - 8), 15.0, Color("#3f8a3a")); draw_arc(Vector2(cx + 36, top_y - 8), 15.0, 0, TAU, 16, glass_edge, 4.0, true)
		draw_circle(Vector2(cx + 16, top_y - 14), 12.0, Color("#5aa54a")); draw_arc(Vector2(cx + 16, top_y - 14), 12.0, 0, TAU, 16, glass_edge, 4.0, true)
	draw_circle(Vector2(cx, 438), 4.0, Color(1, 1, 1, 0.0))


func _draw_pour_panel() -> void:
	_round_rect(CENTER, Color("#fff3da"), UiKit.INK, 5, 24, 8)
	var drink := _chosen_drink()
	var cx := 634.0
	var title := "Выберите напиток"
	if drink != null:
		title = "Наливаем: %s" % drink.display_name
	_text(Rect2(CENTER.position.x + 16, CENTER.position.y + 12, CENTER.size.x - 32, 40), title, 32, UiKit.INK, HORIZONTAL_ALIGNMENT_CENTER, true)
	var vt := drink.vessel_type if drink != null else ""
	var lc := drink.liquid_color if drink != null else Color("#d8c8a8")
	_draw_vessel(cx, vt, lc, fill, _time)
	# струя при наливе
	if pouring and drink != null:
		var surf_y := 200.0
		if vt == "wine_glass":
			surf_y = 200.0 + 170.0 * (1.0 - fill * 0.93)
		elif vt == "shot":
			surf_y = 276.0 + 150.0 * (1.0 - fill * 0.88)
		else:
			surf_y = 200.0 + 224.0 * (1.0 - fill * 0.93)
		var pts := PackedVector2Array()
		for k in range(8):
			var yy := lerpf(182.0, surf_y, float(k) / 7.0)
			pts.append(Vector2(cx + 8.0 + sin(_time * 18.0 + k * 0.9) * 4.0, yy))
		draw_polyline(pts, lc.darkened(0.15), 13.0, true)
		draw_polyline(pts, lc.lightened(0.2), 5.0, true)
		draw_circle(Vector2(cx, surf_y), 8.0 + 3.0 * sin(_time * 22.0), Color(1, 1, 1, 0.7))
	# шкала с зелёной зоной
	var bar := Rect2(CENTER.position.x + 42, 490, CENTER.size.x - 84, 34)
	draw_style_box(_sb(Color("#dcc9a8"), UiKit.INK, 4, 14, 0), bar)
	var bx := bar.position.x + 5.0
	var bw := bar.size.x - 10.0
	draw_rect(Rect2(bx + bw * TARGET_LO, bar.position.y + 6.0, bw * (TARGET_HI - TARGET_LO), bar.size.y - 12.0), Color("#7fb95a"))
	draw_rect(Rect2(bx + bw * TARGET_LO, bar.position.y + 6.0, bw * (TARGET_HI - TARGET_LO), bar.size.y - 12.0), Color("#3f7a2e"), false, 3.0)
	# заполнение
	if fill > 0.01:
		draw_rect(Rect2(bx, bar.position.y + bar.size.y - 11.0, bw * clampf(fill, 0.0, 1.0), 6.0), lc.darkened(0.15))
	var mx := bx + bw * clampf(fill, 0.0, 1.0)
	draw_line(Vector2(mx, bar.position.y - 9.0), Vector2(mx, bar.position.y + bar.size.y + 9.0), UiKit.INK, 6.0, true)
	draw_circle(Vector2(mx, bar.position.y - 10.0), 12.0, Color("#fff8ea")); draw_arc(Vector2(mx, bar.position.y - 10.0), 12.0, 0, TAU, 20, UiKit.INK, 4.5, true)
	_text(Rect2(bar.position.x, bar.position.y + 38, 216, 26), "Зелёная зона: 64–84%", 19, Color("#3f6a2e"), HORIZONTAL_ALIGNMENT_LEFT)
	_text(Rect2(bar.position.x + 216, bar.position.y + 38, bar.size.x - 216, 26), "Налито: %d%%" % int(round(fill * 100.0)), 20, UiKit.INK, HORIZONTAL_ALIGNMENT_RIGHT, true)
	# кнопка удержания
	var hold_enabled := drink != null and fill < 1.0
	var hold_text := "Держите — наливать"
	if drink != null and fill >= 1.0:
		hold_text = "Сосуд полон!"
	elif pouring:
		hold_text = "Наливаем…"
	_draw_button(HOLD_RECT, hold_text, UiKit.ORANGE, hold_enabled, 31, _pressed_btn == "hold" or pouring, 0.5 if drink != null and fill < 1.0 else 0.0)
	# подсказка о сосуде
	if drink != null and not pouring and fill < 0.01:
		_text(Rect2(CENTER.position.x + 20, 566, CENTER.size.x - 40, 24), "Налейте «%s» в %s" % [drink.display_name, drink.vessel_name], 22, UiKit.INK_SOFT, HORIZONTAL_ALIGNMENT_CENTER)


func _draw_bottles_panel() -> void:
	_round_rect(RIGHT, Color("#fff3da"), UiKit.INK, 5, 24, 8)
	_text(Rect2(RIGHT.position.x + 16, RIGHT.position.y + 12, RIGHT.size.x - 32, 42), "Бутылки за стойкой", 31, UiKit.INK, HORIZONTAL_ALIGNMENT_CENTER, true)
	for i in range(_bottles.size()):
		var d: DrinkData = _bottles[i]
		var r: Rect2 = _card_rects[i]
		var selected := chosen_id == d.id
		var bg := Color("#ffe6a8") if selected else Color("#fffaf0")
		_round_rect(r, bg, UiKit.GOLD if selected else UiKit.INK, 6 if selected else 5, 20, 4)
		_tex_fit(d.icon_path, Rect2(r.position.x + 8, r.position.y + 4, 100, r.size.y - 8))
		_text(Rect2(r.position.x + 112, r.position.y + 14, r.size.x - 150, 40), d.display_name, 32, UiKit.INK, HORIZONTAL_ALIGNMENT_LEFT, true)
		_text(Rect2(r.position.x + 112, r.position.y + 54, r.size.x - 150, 30), d.vessel_name, 22, UiKit.INK_SOFT)
		_text(Rect2(r.position.x + 112, r.position.y + 80, r.size.x - 150, 24), "%d ₽" % d.base_price, 21, UiKit.WINE)
		if selected:
			draw_circle(Vector2(r.position.x + r.size.x - 28, r.position.y + 28), 16.0, UiKit.GREEN)
			draw_polyline(PackedVector2Array([Vector2(r.position.x + r.size.x - 36, r.position.y + 28), Vector2(r.position.x + r.size.x - 30, r.position.y + 35), Vector2(r.position.x + r.size.x - 19, r.position.y + 20)]), Color.WHITE, 5.0, true)
	# кнопка подачи
	var can_serve := chosen_id != "" and fill >= 0.12
	var in_zone := fill >= TARGET_LO and fill <= TARGET_HI
	_draw_button(SERVE_RECT, "Подать напиток!", Color("#5e8c3a"), can_serve, 32, _pressed_btn == "serve", 1.0 if in_zone else 0.0)
