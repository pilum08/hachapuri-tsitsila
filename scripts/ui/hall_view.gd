class_name HallView
extends Control
## Рисует зал ресторана в логических координатах 1280×720: слои декора, окно
## с горами, дверь с вывеской, кошечку на подоконнике, гостя с пузырём заказа
## и шкалой терпения. Реагирует на нажатия по гостю и кошечке.

signal guest_tapped
signal cat_tapped

const DW := 1280.0
const DH := 720.0
const GUEST_RECT := Rect2(884, 360, 236, 295)
const CAT_RECT := Rect2(284, 270, 156, 140)
const BUBBLE_X := 766.0
const BUBBLE_Y := 78.0
const BUBBLE_W := 490.0

var _time := 0.0
var _cat_pose := "sit"
var _cat_react_timer := 0.0
var _cat_idle_timer := 3.0
var _cat_idle_index := 0
var _guest_bob := 0.0
var _cat_love_timer := 0.0
var _guest_happy_timer := 0.0
var _last_touch_msec: int = -10000


func _ready() -> void:
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	mouse_filter = Control.MOUSE_FILTER_STOP
	focus_mode = Control.FOCUS_NONE
	_cat_pose = "sit"


func react_cat(pose: String, seconds: float = 4.0) -> void:
	_cat_pose = pose
	_cat_react_timer = seconds
	if pose == "happy":
		_cat_love_timer = seconds


func celebrate_guest(seconds: float = 3.5) -> void:
	react_cat("happy", seconds + 1.5)
	_guest_happy_timer = seconds


func _process(delta: float) -> void:
	_time += delta
	if _guest_happy_timer > 0.0:
		_guest_happy_timer -= delta
	if _cat_react_timer > 0.0:
		_cat_react_timer -= delta
		if _cat_react_timer <= 0.0:
			_cat_pose = "sit"
			_cat_react_timer = 0.0
	else:
		_cat_idle_timer -= delta
		if _cat_idle_timer <= 0.0:
			_cat_idle_timer = 7.0
			_cat_idle_index += 1
			var cycle := ["sit", "curious", "sleep"]
			_cat_pose = cycle[_cat_idle_index % cycle.size()]
	if _cat_love_timer > 0.0:
		_cat_love_timer -= delta
	queue_redraw()


func _view_data() -> Array:
	var s: float = minf(size.x / DW, size.y / DH)
	if s <= 0.0:
		s = 1.0
	var off := (size - Vector2(DW, DH) * s) * 0.5
	return [s, off]


func _to_logical(pos: Vector2) -> Vector2:
	var v := _view_data()
	return (pos - v[1]) / v[0]


func _gui_input(event: InputEvent) -> void:
	# Касание и мышь обрабатываются одинаково; эхо-события мыши после касания игнорируются.
	var pressed := false
	if event is InputEventScreenTouch:
		if event.index != 0:
			return
		_last_touch_msec = Time.get_ticks_msec()
		pressed = event.pressed
	elif event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT and event.pressed:
		if Time.get_ticks_msec() - _last_touch_msec < 150:
			return
		pressed = true
	else:
		return
	if not pressed:
		return
	var p := _to_logical(event.position)
	if CAT_RECT.has_point(p):
		_click_cat()
		accept_event()
		return
	if not GameState.active_order.is_empty():
		var bubble_h := _bubble_height()
		var bubble := Rect2(BUBBLE_X, BUBBLE_Y, BUBBLE_W, bubble_h)
		if GUEST_RECT.has_point(p) or bubble.has_point(p) or Rect2(1000, BUBBLE_Y, 240, bubble_h + 50).has_point(p):
			guest_tapped.emit()
			accept_event()


func _click_cat() -> void:
	var next_pose := "sit"
	match _cat_pose:
		"sleep": next_pose = "curious"
		"curious": next_pose = "happy"
		"happy": next_pose = "sleep"
		_: next_pose = "curious"
	react_cat(next_pose, 3.0)
	if has_node("/root/AudioManager"):
		get_node("/root/AudioManager").play_sfx("meow", -4.0, randf_range(0.95, 1.1))
		if next_pose == "happy":
			get_node("/root/AudioManager").play_sfx("purr", -8.0)
	cat_tapped.emit()


# ---------------------------------------------------------------- рисование

func _draw() -> void:
	draw_rect(Rect2(Vector2.ZERO, size), Color("#24160f"))
	var v := _view_data()
	draw_set_transform(v[1], 0.0, Vector2(v[0], v[0]))
	_draw_hall_layers()
	_draw_cat()
	_draw_guest_zone()
	_draw_front_effects()


func _tex(path: String, rect: Rect2) -> void:
	var t := UiKit.texture(path)
	if t != null:
		draw_texture_rect(t, rect, false)


func _draw_hall_layers() -> void:
	var lv_wall := GameState.get_decor_level("wallpaper")
	var lv_floor := GameState.get_decor_level("floor")
	var lv_ceil := GameState.get_decor_level("ceiling")
	var lv_curt := GameState.get_decor_level("curtains")
	var lv_chand := GameState.get_decor_level("chandelier")
	var lv_furn := GameState.get_decor_level("furniture")
	_tex("res://art/hall/wallpaper_%d.png" % lv_wall, Rect2(0, 0, 1280, 500))
	_tex("res://art/hall/floor_%d.png" % lv_floor, Rect2(0, 500, 1280, 220))
	_tex("res://art/hall/ceiling_%d.png" % lv_ceil, Rect2(0, 0, 1280, 100))
	_tex("res://art/hall/window.png", Rect2(60, 110, 380, 330))
	_tex("res://art/hall/door.png", Rect2(488, 205, 210, 300))
	_tex("res://art/hall/curtains_%d.png" % lv_curt, Rect2(10, 70, 480, 400))
	_tex("res://art/hall/chandelier_%d.png" % lv_chand, Rect2(610, 30, 300, 260))
	# Виноградная лоза: на старте редкая, с каждым купленным уровнем декора — пышнее.
	var decor_sum := lv_wall + lv_floor + lv_ceil + lv_curt + lv_chand + lv_furn
	var lv_vine := 0
	if decor_sum > 0:
		lv_vine = clampi(int(ceil(float(decor_sum) / 7.0)), 1, 4)
	_tex("res://art/hall/vine_%d.png" % lv_vine, Rect2(0, 0, 1280, 720))
	_tex("res://art/hall/furniture_%d.png" % lv_furn, Rect2(55, 495, 660, 230))
	# Вывеска с названием ресторана над входом
	_tex("res://art/ui/sign_plank.png", Rect2(433, 140, 324, 78))
	# цепочки
	draw_line(Vector2(462, 140), Vector2(462, 118), UiKit.INK, 5.0, true)
	draw_line(Vector2(728, 140), Vector2(728, 118), UiKit.INK, 5.0, true)
	draw_circle(Vector2(462, 119), 6.0, UiKit.GOLD)
	draw_arc(Vector2(462, 119), 6.0, 0, TAU, 12, UiKit.INK, 3.0, true)
	draw_circle(Vector2(728, 119), 6.0, UiKit.GOLD)
	draw_arc(Vector2(728, 119), 6.0, 0, TAU, 12, UiKit.INK, 3.0, true)
	var name_text := GameState.restaurant_name if GameState.restaurant_name != "" else "Хачапури Цицила"
	var f := UiKit.font_title()
	var fs := 31
	var max_w := 262.0
	while fs > 14 and f.get_string_size(name_text, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x > max_w:
		fs -= 1
	var asc := f.get_ascent(fs)
	var hh := f.get_height(fs)
	var by := 140.0 + (78.0 - hh) * 0.5 + asc
	draw_string_outline(f, Vector2(442, by), name_text, HORIZONTAL_ALIGNMENT_CENTER, 306.0, fs, 5, UiKit.INK)
	draw_string(f, Vector2(442, by), name_text, HORIZONTAL_ALIGNMENT_CENTER, 306.0, fs, Color("#ffe4a8"))


func _draw_cat() -> void:
	_tex("res://art/cat/cat_%s.png" % _cat_pose, CAT_RECT)
	# сердечки, когда кошечка довольна
	if _cat_love_timer > 0.0 and _cat_pose == "happy":
		for i in range(3):
			var ph := fmod(_time * 1.1 + i * 0.37, 1.0)
			var hx := 340.0 + i * 34.0 + sin(_time * 3.0 + i) * 8.0
			var hy := 290.0 - ph * 70.0
			_draw_heart(Vector2(hx, hy), 9.0 + i * 2.0, Color(0.88, 0.28, 0.35, 1.0 - ph * 0.7))
	# «мур-р-р» при поглаживании
	if _cat_react_timer > 0.0 and _cat_pose != "sleep":
		var txt := "мр-р-р…" if _cat_pose == "happy" else "мяу!"
		# Реплика — в облачке под окном, чтобы не перекрывать стекло.
		var speech := Rect2(280, 444, 168, 34)
		draw_style_box(UiKit.make_stylebox(Color("#fff6e2"), UiKit.INK, 4, 14, 3, 0, 0), speech)
		_text(speech, txt, 24, UiKit.INK, HORIZONTAL_ALIGNMENT_CENTER, false, 0, UiKit.INK)


func _bubble_rows() -> Array:
	var rows: Array = []
	var dishes: Array = GameState.active_order.get("dishes", [])
	for item in dishes:
		var dish: DishData = DataRegistry.get_dish(str(item.get("dish_id", "")))
		if dish != null:
			var wanted_name := str(item.get("wanted_ingredient_name", ""))
			var cap_phrase := str(item.get("wanted_ingredient_caprice", ""))
			if cap_phrase == "" and wanted_name != "":
				cap_phrase = DataRegistry.caprice_phrase(wanted_name)
			rows.append({
				"icon": dish.icon_path,
				"name": dish.display_name,
				"note": ("каприз: " + cap_phrase) if wanted_name != "" else ""
			})
	var drink: DrinkData = DataRegistry.get_drink(str(GameState.active_order.get("drink_id", "")))
	if drink != null:
		rows.append({"icon": drink.icon_path, "name": drink.display_name, "note": "напиток • " + drink.vessel_name})
	return rows


func _lower_first(s: String) -> String:
	if s.length() <= 1:
		return s
	return s.substr(0, 1).to_lower() + s.substr(1)


func _bubble_height() -> float:
	var rows := _bubble_rows()
	# Нижний отступ больше, чтобы длинная строка «напиток • ...» не упиралась в край пузыря.
	return 60.0 + rows.size() * 54.0


func _draw_guest_zone() -> void:
	if GameState.active_order.is_empty():
		# Ждём следующего гостя
		var p := Rect2(824, 320, 356, 144)
		draw_style_box(UiKit.make_stylebox(Color(1, 0.94, 0.82, 0.92), UiKit.INK, 5, 24, 8, 0, 0), p)
		_text(Rect2(p.position.x + 12, p.position.y + 18, p.size.x - 24, 44), "Ждём гостя…", 32, UiKit.INK, HORIZONTAL_ALIGNMENT_CENTER, true)
		_text(Rect2(p.position.x + 12, p.position.y + 66, p.size.x - 24, 32), "Скоро кто-нибудь заглянет на огонёк!", 23, UiKit.INK_SOFT, HORIZONTAL_ALIGNMENT_CENTER)
		# анимированные точечки
		for i in range(3):
			var a := 0.35 + 0.65 * (0.5 + 0.5 * sin(_time * 4.0 - i * 0.7))
			draw_circle(Vector2(p.position.x + 158.0 + i * 22.0, p.position.y + 116.0), 6.0, Color(UiKit.ORANGE, a))
		return
	var order := GameState.active_order
	var guest: GuestData = DataRegistry.get_guest(str(order.get("guest_id", "")))
	var mood := "neutral"
	var bounce := 0.0
	if _guest_happy_timer > 0.0:
		mood = "happy"
		bounce = -absf(sin(_time * 5.0)) * 6.0
	elif bool(order.get("timed_out", false)):
		mood = "angry"
	var sprite_path := "res://art/guests/%s_%s.png" % [(guest.sprite_prefix if guest != null else "gia"), mood]
	draw_texture_rect(UiKit.texture(sprite_path), Rect2(GUEST_RECT.position.x, GUEST_RECT.position.y + bounce + sin(_time * 2.0) * 2.5, GUEST_RECT.size.x, GUEST_RECT.size.y), false, Color(1, 1, 1, 1))
	# пузырь с заказом
	var rows := _bubble_rows()
	var bh := _bubble_height()
	var bubble := Rect2(BUBBLE_X, BUBBLE_Y, BUBBLE_W, bh)
	# хвостик пузыря
	var tail := PackedVector2Array([Vector2(930, BUBBLE_Y + bh - 4), Vector2(966, BUBBLE_Y + bh + 30), Vector2(990, BUBBLE_Y + bh - 4)])
	draw_colored_polygon(tail, Color("#fff6e2"))
	draw_polyline(PackedVector2Array([tail[0], tail[1], tail[2]]), UiKit.INK, 6.0, true)
	draw_style_box(UiKit.make_stylebox(Color("#fff6e2"), UiKit.INK, 6, 26, 10, 0, 0), bubble)
	draw_rect(Rect2(BUBBLE_X + 8, BUBBLE_Y + bh - 12, BUBBLE_W - 16, 12), Color("#fff6e2"))
	# шапка пузыря
	var gname := guest.display_name if guest != null else "Гость"
	_text(Rect2(bubble.position.x + 20, bubble.position.y + 8, 280, 34), gname, 26, UiKit.WINE, HORIZONTAL_ALIGNMENT_LEFT, true)
	if bool(order.get("picky", false)):
		_text(Rect2(bubble.position.x + bubble.size.x - 270, bubble.position.y + 8, 250, 34), "капризный заказ!", 23, UiKit.WINE, HORIZONTAL_ALIGNMENT_RIGHT, true)
	else:
		_text(Rect2(bubble.position.x + bubble.size.x - 270, bubble.position.y + 8, 250, 34), "заказ готов!", 22, Color("#7a5a3a"), HORIZONTAL_ALIGNMENT_RIGHT)
	# строки заказа
	for i in range(rows.size()):
		var row: Dictionary = rows[i]
		var ry := bubble.position.y + 44.0 + i * 54.0
		_tex_fit(row["icon"], Rect2(bubble.position.x + 16, ry, 48, 48))
		var note := str(row.get("note", ""))
		if note != "":
			_text(Rect2(bubble.position.x + 72, ry - 1, bubble.size.x - 90, 30), str(row["name"]), 26, UiKit.INK)
			_text(Rect2(bubble.position.x + 72, ry + 24, bubble.size.x - 90, 26), note, 21, UiKit.WINE)
		else:
			_text(Rect2(bubble.position.x + 72, ry + 4, bubble.size.x - 90, 40), str(row["name"]), 27, UiKit.INK)
	# шкала терпения под пузырём
	var ratio := GameState.order_patience_ratio()
	var bar_y := bubble.position.y + bh + 14.0
	_draw_heart(Vector2(bubble.position.x + 24, bar_y + 12), 12.0, Color("#d9485a") if ratio > 0.25 else Color("#b83a32"))
	var bar := Rect2(bubble.position.x + 46, bar_y, bubble.size.x - 60, 24)
	draw_style_box(UiKit.make_stylebox(Color("#e6d4b4"), UiKit.INK, 4, 12, 3, 0, 0), bar)
	var col := Color("#5e8c3a") if ratio > 0.5 else (Color("#e0a12e") if ratio > 0.25 else Color("#c84a36"))
	var pulse := 1.0 if ratio > 0.25 else (0.75 + 0.25 * sin(_time * 10.0))
	if ratio > 0.01:
		var w: float = maxf(18.0, (bar.size.x - 8.0) * ratio)
		draw_style_box(UiKit.make_stylebox(Color(col, pulse), col.darkened(0.3), 2, 9, 0, 0, 0), Rect2(bar.position.x + 4, bar.position.y + 4, w, bar.size.y - 8.0))
	_text(Rect2(bubble.position.x + 60, bar_y + 24, bubble.size.x - 80, 26), "Терпение гостя" + (" — вот-вот уйдёт!" if ratio <= 0.25 else ""), 20, UiKit.INK_SOFT, HORIZONTAL_ALIGNMENT_CENTER)
	# подсказка «нажмите»
	if not bool(order.get("timed_out", false)):
		var hint := Rect2(846, 664, 344, 40)
		draw_style_box(UiKit.make_stylebox(Color(0.32, 0.2, 0.12, 0.82), UiKit.INK, 4, 16, 4, 0, 0), hint)
		_text(hint, "Нажмите на гостя — принять заказ", 23, Color("#ffe9c2"), HORIZONTAL_ALIGNMENT_CENTER)


func _draw_heart(center: Vector2, r: float, color: Color) -> void:
	draw_circle(center + Vector2(-r * 0.5, -r * 0.2), r * 0.58, color)
	draw_circle(center + Vector2(r * 0.5, -r * 0.2), r * 0.58, color)
	draw_colored_polygon(PackedVector2Array([center + Vector2(-r * 1.02, 0.0), center + Vector2(r * 1.02, 0.0), center + Vector2(0, r * 1.15)]), color)


func _draw_front_effects() -> void:
	# лёгкая тёплая вспышка при высоком уровне декора
	var comfort := GameState.get_total_comfort()
	if comfort > 0 and GameState.active_order.is_empty():
		for i in range(5):
			var x := 540.0 + sin(_time * 0.7 + i * 1.9) * 260.0
			var y := 240.0 + cos(_time * 0.5 + i * 2.3) * 110.0
			var a := 0.25 + 0.2 * sin(_time * 2.0 + i)
			draw_circle(Vector2(x, y), 3.5, Color(1, 0.92, 0.7, a))


func _tex_fit(path: String, rect: Rect2) -> void:
	var t := UiKit.texture(path)
	if t == null:
		return
	var tw := float(t.get_width())
	var th := float(t.get_height())
	if tw <= 0.0 or th <= 0.0:
		return
	var k: float = minf(rect.size.x / tw, rect.size.y / th)
	var sz := Vector2(tw, th) * k
	draw_texture_rect(t, Rect2(rect.position + (rect.size - sz) * 0.5, sz), false)


func _text(rect: Rect2, text: String, size_px: int, color: Color = UiKit.INK, align: int = HORIZONTAL_ALIGNMENT_LEFT, title: bool = false, outline: int = 0, outline_color: Color = UiKit.INK) -> void:
	var f: Font = UiKit.font_title() if title else UiKit.font_body()
	var asc := f.get_ascent(size_px)
	var h := f.get_height(size_px)
	var by := rect.position.y + (rect.size.y - h) * 0.5 + asc
	if outline > 0:
		draw_string_outline(f, Vector2(rect.position.x, by), text, align, rect.size.x, size_px, outline, outline_color)
	draw_string(f, Vector2(rect.position.x, by), text, align, rect.size.x, size_px, color)
