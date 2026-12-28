default rm_cooking_stock = []
default rm_cooking_pending = None
default rm_cooking_mastery = {}
default rm_cooking_xp_deltas = []
default rm_cooking_session_serial = 0

default rm_cooking_journal = None

init -17 python:
    from renpy.revertable import RevertableDict, RevertableList
    from game.systems import cooking_core

    from game.systems.cooking_core import consumption as rm_food
    RM_COOK_ITEMS, RM_COOK_RECIPES, RM_COOK_RULES = cooking_core.load_tables()

    def rm_test_kitchen_reset():
        # Trial supplies belong exclusively to the test character.
        basics = ["米饭", "蛋", "水", "方便面", "苹果", "鱼肉", "禽肉", "胡萝卜", "普通蘑菇",
                  "番茄", "茶叶", "辣椒", "螃蟹", "面粉", "兽奶", "糖", "青菜", "冰"]
        other = [k for k,v in RM_COOK_ITEMS.items() if k not in basics and v["fixed"] is not None
                 and (not v["processed"] or v.get("sandbox_available"))]
        store.rm_cooking_stock = RevertableList((basics + other) * 3)
        store.rm_cooking_pending = None
        store.rm_cooking_mastery = RevertableDict()
        store.rm_cooking_xp_deltas = RevertableList()
        store.rm_cooking_journal = None
        store.rm_cooking_session_serial = 0

    def rm_cooking_add_ingredient(item):
        """Inventory grant hook for authored shops, gathering and events."""
        name = item if isinstance(item, str) else item["id"]
        if name not in RM_COOK_ITEMS:
            raise ValueError("Unknown cooking ingredient: {}".format(name))
        store.rm_cooking_stock.append(item)

    def rm_cooking_preview(items):
        return cooking_core.preview(items, RM_COOK_ITEMS, RM_COOK_RECIPES, RM_COOK_RULES)

    def rm_cooking_start(items):
        """Keep one pending pot across menu exits and Ren'Py save/load."""
        if store.rm_cooking_pending is not None:
            return store.rm_cooking_pending
        remaining = list(store.rm_cooking_stock)
        for item in items:
            if item not in remaining:
                raise ValueError("Ingredient unavailable: {}".format(item))
            remaining.remove(item)
        store.rm_cooking_session_serial += 1
        store.rm_cooking_pending = RevertableDict(
            id="cook_{}".format(store.rm_cooking_session_serial),
            ingredients=RevertableList(items), saved_random=RevertableDict())
        return store.rm_cooking_pending

    def rm_cooking_commit(dice_ids, cooking_level=None, skill_fixed=0):
        pending = store.rm_cooking_pending
        if pending is None:
            raise ValueError("No pending cooking instance")
        if cooking_level is None:
            return {"status": "configuration_pending", "reason": "Cooking initial level"}
        player = rm_ensure_player()
        dice = [player.find_die(die_id) for die_id in dice_ids]
        if any(die is None or die.attribute not in ("dex", "int") or die.is_sealed() for die in dice):
            raise ValueError("Cooking accepts only usable DEX/INT dice")
        if len(set(dice_ids)) != len(dice_ids):
            raise ValueError("A die may be selected once")
        result = cooking_core.cook(
            pending, [die.faces for die in dice], cooking_level,
            skill_fixed=skill_fixed, energy=player.energy, rng=renpy.random)
        if result["status"] == "cooked":
            pending.setdefault("dice_ids",list(dice_ids))
        return rm_cooking_apply_result(result, player)

    def rm_cooking_commit_quick(recipe_id, quality="普通的"):
        pending = store.rm_cooking_pending
        if pending is None:
            raise ValueError("No pending cooking instance")
        player = rm_ensure_player()
        result = cooking_core.quick_cook(
            pending, recipe_id, store.rm_cooking_mastery, quality,
            energy=player.energy, rng=renpy.random)
        return rm_cooking_apply_result(result, player)

    def rm_cooking_apply_result(result, player):
        pending = store.rm_cooking_pending
        if result["status"] in ("cooked", "processed") and not pending.get("applied"):
            for item in pending["ingredients"]:
                store.rm_cooking_stock.remove(item)
            player.energy -= result["energy_cost"]
            if result.get("produced_item"):
                store.rm_cooking_stock.append(result["produced_item"])
            if result["status"] == "cooked":
                store.rm_cooking_xp_deltas.append(result["xp_delta"])
                if result["recipe_id"] is not None:
                    recipe_id = result["recipe_id"]
                    entry = dict(store.rm_cooking_mastery.get(recipe_id, {}))
                    entry["total"] = entry.get("total", 0) + 1
                    entry[result["quality"]] = entry.get(result["quality"], 0) + 1
                    store.rm_cooking_mastery[recipe_id] = entry
            pending["applied"] = True
        return result

    def rm_cooking_close():
        """Close the settled pot; uncommitted pots remain pending."""
        if store.rm_cooking_pending and store.rm_cooking_pending.get("applied"):
            store.rm_cooking_pending = None

    def rm_kitchen_food(result):
        if result.get("produced_item") and not result.get("effects",{}).get("fullness"):
            name = result["produced_item"]["id"]
            row = RM_COOK_ITEMS[name]
            if not row.get("edible"):
                return None
            effect = RM_COOK_RULES["item_effects"].get(row.get("effect_id"), {})
            # Single-ingredient preserves, sauces and cooked produce give one point.
            return dict(effect.get("base_effect", {}), fullness=1,
                        mood=-1 if name=="辣椒酱" else effect.get("base_effect",{}).get("mood",0))
        return result["effects"]

    def rm_kitchen_eat(result, items):
        player = rm_ensure_player()
        food = rm_kitchen_food(result)
        if result.get("produced_item"):
            store.rm_cooking_stock.remove(result["produced_item"])
        rules = RM_COOK_RULES["fast_food_risk"]
        journal = dict(store.rm_cooking_journal or rm_food.new_journal(),
                       day=player.day, meal_id=(player.day,player.current_time_slot))
        risk = rm_food.is_risk_food(result.get("recipe_id"), None, items, RM_COOK_ITEMS, rules)
        name = result.get("name") or result["item"]["id"]
        store.rm_cooking_journal, receipt = rm_food.taste(journal,name,food,risk,rules,renpy.random)
        effects = receipt["effects"]
        player.energy = min(rm_core.energy_max(player), player.energy + (effects["energy"] or 0))
        if effects["mood"]:
            rm_core.apply_mood_delta(player,effects["mood"])
        for key,amount in effects["positive_layers"].items():
            if key in rm_core.EMOTION_LABELS:
                rm_core.add_emotion(player,key,amount)
        for key in effects["special_effects"]:
            if key in rm_core.EMOTION_LABELS:
                rm_core.add_emotion(player,key)
            elif key=="tea_focus":
                rm_core.remove_emotion(player,rm_core.EMOTION_DISTRACTION,1)
        if effects["negative_effects"].get("palpitations"):
            player.palpitations = True
        if effects["negative_effects"].get("dissipation"):
            rm_core.add_emotion(player,rm_core.EMOTION_DISTRACTION)
        if receipt["risk_hit"] and player.malnutrition is None:
            player.malnutrition = RevertableDict(layers=1,last_trigger_day=player.day)
        rm_core.choose_meal(player, True, food_type=result.get("spec") or "饮料",
                            satiety=effects["fullness"], rng=renpy.random)

label rm_kitchen_flow:
    $ rm_kitchen_show_room = not renpy.showing("bg")
    if rm_kitchen_show_room:
        show bg bedroomfro_home
    call rm_kitchen_pots
    if rm_kitchen_show_room:
        hide bg
    return

label rm_kitchen_pots:
    if rm_cooking_pending and rm_cooking_pending.get("applied"):
        $ rm_pot_result = rm_cooking_pending["result"]
        $ rm_pot_dice = rm_cooking_pending.get("dice_ids", [])
    else:
        call screen rm_kitchen
        if not _return:
            return
        $ rm_pot_items, rm_pot_dice, rm_quick_recipe = _return
        # A previously unrolled pot is editable until the player confirms a replacement.
        if rm_cooking_pending and rm_cooking_pending["ingredients"] != rm_pot_items:
            $ rm_cooking_pending = None
        $ rm_cooking_start(rm_pot_items)
        if rm_quick_recipe:
            $ rm_pot_result = rm_cooking_commit_quick(rm_quick_recipe)
        else:
            $ rm_pot_result = rm_cooking_commit(rm_pot_dice, cooking_level=0)
    $ rm_pot_items = rm_cooking_pending["ingredients"]
    call screen rm_kitchen_result(rm_pot_result,rm_pot_items,rm_pot_dice)
    if _return == "eat":
        $ rm_kitchen_eat(rm_pot_result,rm_pot_items)
        $ rm_cooking_close()
        return
    $ rm_cooking_close()
    jump rm_kitchen_pots
