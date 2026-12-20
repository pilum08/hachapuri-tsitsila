class_name RatingCalculator
extends RefCounted
## Подсчёт оценки посетителя: точность заказа, ингредиенты, таймеры, аккуратность,
## напиток и скорость подачи. Возвращает полную расшифровку для экрана оценки.

const STAR_PAY_MULT := {1: 0.4, 2: 0.7, 3: 1.0, 4: 1.25, 5: 1.55}
const STAR_TIP_RATE := {1: 0.0, 2: 0.0, 3: 0.03, 4: 0.10, 5: 0.22}

var dishes_by_id: Dictionary
var drinks_by_id: Dictionary
var guests_by_id: Dictionary


func _init(p_dishes: Dictionary, p_drinks: Dictionary, p_guests: Dictionary) -> void:
	dishes_by_id = p_dishes
	drinks_by_id = p_drinks
	guests_by_id = p_guests


func evaluate(order: Dictionary, cook_results: Array, drink_result: Dictionary, comfort: int) -> Dictionary:
	var guest: GuestData = guests_by_id.get(order.get("guest_id", ""), null)
	var dishes_eval: Array = []
	var sum_accuracy := 0.0
	var sum_taste := 0.0
	var sum_timing := 0.0
	var sum_precision := 0.0
	var total_base := 0
	var wanted_total := 0
	var wanted_matched := 0
	var order_dishes: Array = order.get("dishes", [])

	for i in range(order_dishes.size()):
		var item: Dictionary = order_dishes[i]
		var dish: DishData = dishes_by_id.get(item.get("dish_id", ""), null)
		var cook: Dictionary = {}
		# Результаты готовки идут в том же порядке, что и блюда в заказе.
		if i < cook_results.size():
			cook = cook_results[i]
		if dish == null:
			continue
		var choice_map: Dictionary = cook.get("choice_map", {})
		var chosen_ids: Array = cook.get("chosen_ids", [])
		var chosen_names: Array = cook.get("chosen_names", [])

		# --- Точность заказа: все ли блюда приготовлены и угадан ли каприз ---
		var accuracy := 1.0
		var wanted_id: String = item.get("wanted_ingredient", "")
		var wanted_group: String = item.get("wanted_group_id", "")
		if wanted_id != "":
			wanted_total += 1
			if choice_map.get(wanted_group, "") == wanted_id:
				wanted_matched += 1
			else:
				accuracy -= 0.45

		# --- Вкус: выбранные ингредиенты + симпатии/антипатии гостя ---
		var taste_sum := 0.0
		var taste_count := 0
		var price := dish.base_price
		for group in dish.ingredient_groups:
			var gid: String = group.get("id", "")
			for opt in group.get("options", []):
				if choice_map.get(gid, "") == opt.get("id", ""):
					taste_sum += float(opt.get("taste", 0.8))
					taste_count += 1
					price += int(opt.get("price_bonus", 0))
		var taste: float = (taste_sum / float(maxi(1, taste_count))) if taste_count > 0 else 0.7
		if guest != null:
			for cid in chosen_ids:
				if guest.loved_ingredients.has(cid):
					taste += 0.05
				if guest.hated_ingredients.has(cid):
					taste -= 0.10
		taste = clampf(taste, 0.0, 1.0)

		var timing: float = clampf(float(cook.get("timing", 1.0)), 0.0, 1.0)
		var precision: float = clampf(float(cook.get("precision", 1.0)), 0.0, 1.0)

		sum_accuracy += accuracy
		sum_taste += taste
		sum_timing += timing
		sum_precision += precision
		total_base += price

		var stars_for_dish := _dish_stars(accuracy, taste, timing, precision)
		dishes_eval.append({
			"dish_id": dish.id,
			"name": dish.display_name,
			"icon_path": dish.icon_path,
			"chosen_ids": chosen_ids,
			"chosen_names": chosen_names,
			"taste": taste,
			"timing": timing,
			"precision": precision,
			"accuracy": accuracy,
			"price": price,
			"stars": stars_for_dish,
			"wanted_matched": wanted_id == "" or choice_map.get(wanted_group, "") == wanted_id
		})

	var count: int = maxi(1, dishes_eval.size())
	var score_accuracy := sum_accuracy / count
	var score_taste := sum_taste / count
	var score_timing := sum_timing / count
	var score_precision := sum_precision / count

	# --- Напиток ---
	var ordered_drink: DrinkData = drinks_by_id.get(order.get("drink_id", ""), null)
	var served_drink: DrinkData = drinks_by_id.get(drink_result.get("drink_id", ""), null)
	var drink_correct: bool = served_drink != null and ordered_drink != null and served_drink.id == ordered_drink.id
	var pour_quality := clampf(float(drink_result.get("pour_quality", 0.0)), 0.0, 1.0)
	var score_drink := 0.0
	if drink_correct:
		score_drink = 0.65 + 0.35 * pour_quality
	if ordered_drink != null:
		total_base += ordered_drink.base_price

	# --- Скорость подачи ---
	var patience_max: float = maxf(1.0, float(order.get("patience_max", 100.0)))
	var patience_left: float = clampf(float(order.get("patience_left", 0.0)), 0.0, patience_max)
	var speed_ratio := patience_left / patience_max
	var score_speed := clampf((speed_ratio - 0.12) / 0.42, 0.0, 1.0)

	# --- Итоговая «вкусность» заказа ---
	var composite := score_accuracy * 0.24 + score_taste * 0.20 + score_timing * 0.20 + score_precision * 0.16 + score_drink * 0.12 + score_speed * 0.08
	if not drink_correct:
		composite -= 0.10
	composite = clampf(composite, 0.0, 1.0)

	var stars := 1
	if composite >= 0.90:
		stars = 5
	elif composite >= 0.75:
		stars = 4
	elif composite >= 0.60:
		stars = 3
	elif composite >= 0.45:
		stars = 2
	# Неверный напиток не позволяет получить выше трёх звёзд.
	if not drink_correct:
		stars = mini(stars, 3)
	# Промах по капризу гостя тоже ограничивает восторг.
	if wanted_total > 0 and wanted_matched < wanted_total:
		stars = mini(stars, 4)
	composite = clampf(composite, 0.0, 1.0)

	# --- Деньги и чаевые ---
	var multiplier: float = STAR_PAY_MULT.get(stars, 1.0)
	var bill := int(round(float(total_base) * multiplier))
	var tip_rate: float = STAR_TIP_RATE.get(stars, 0.0)
	var tip_mult := 1.0
	if guest != null:
		tip_mult = guest.tip_multiplier
		if drink_correct and guest.favorite_drinks.has(order.get("drink_id", "")):
			tip_rate += 0.04
	var tip_f := float(total_base) * tip_rate * tip_mult
	if stars >= 4:
		tip_f += float(total_base) * float(comfort) * 0.0025
	if not drink_correct:
		tip_f *= 0.25
	var tip := maxi(0, int(round(tip_f)))
	var total := bill + tip
	var xp := 3 + stars + (1 if stars == 5 else 0)

	# --- Комментарий гостя ---
	var comment := ""
	if guest != null:
		if stars == 5:
			comment = guest.thanks
		elif stars == 4:
			comment = "Очень достойно! Пожалуй, я ещё вернусь."
		elif stars == 3:
			comment = "Неплохо, но до идеала далековато."
		elif stars == 2:
			comment = "Хм... Я ожидал(а) большего, честно говоря."
		else:
			comment = guest.angry_line
	else:
		comment = "Спасибо за заказ!"

	# Короткие подсказки, что именно понравилось или не очень.
	var notes: Array[String] = []
	if not drink_correct and ordered_drink != null and served_drink != null:
		notes.append("Напиток не тот: заказано «%s», подано «%s»." % [ordered_drink.display_name, served_drink.display_name])
	elif drink_correct and pour_quality < 0.65:
		notes.append("Напиток налит неаккуратно — пролили мимо идеальной отметки.")
	if wanted_total > 0 and wanted_matched < wanted_total:
		notes.append("Гость просил конкретный ингредиент — каприз не угадан.")
	if score_timing < 0.7:
		notes.append("Что-то подгорело или не доварилось: следите за таймером.")
	if score_precision < 0.7:
		notes.append("Аккуратность хромает: в следующий раз ведите палец точнее.")
	if score_speed < 0.5:
		notes.append("Гость успел заскучать: подавайте блюда побыстрее.")

	return {
		"stars": stars,
		"composite": composite,
		"bill": bill,
		"tip": tip,
		"total": total,
		"total_base": total_base,
		"xp": xp,
		"multiplier": multiplier,
		"tip_rate": tip_rate,
		"comfort": comfort,
		"scores": {
			"accuracy": score_accuracy,
			"taste": score_taste,
			"timing": score_timing,
			"precision": score_precision,
			"drink": score_drink,
			"speed": score_speed
		},
		"dishes": dishes_eval,
		"drink_correct": drink_correct,
		"ordered_drink_id": order.get("drink_id", ""),
		"served_drink_id": drink_result.get("drink_id", ""),
		"ordered_drink_name": ordered_drink.display_name if ordered_drink != null else "—",
		"served_drink_name": served_drink.display_name if served_drink != null else "—",
		"pour_quality": pour_quality,
		"guest_id": order.get("guest_id", ""),
		"guest_name": guest.display_name if guest != null else "Гость",
		"guest_comment": comment,
		"notes": notes,
		"wanted_total": wanted_total,
		"wanted_matched": wanted_matched,
		"level_before": 0,
		"level_after": 0,
		"leveled_up": false,
		"unlocked_names": [],
		"new_level_title": ""
	}


func _dish_stars(accuracy: float, taste: float, timing: float, precision: float) -> int:
	var score := accuracy * 0.35 + taste * 0.25 + timing * 0.22 + precision * 0.18
	if score >= 0.9:
		return 5
	if score >= 0.76:
		return 4
	if score >= 0.62:
		return 3
	if score >= 0.46:
		return 2
	return 1
