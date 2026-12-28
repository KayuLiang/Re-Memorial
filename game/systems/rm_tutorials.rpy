# Tutorials follow the first actual operation in this playthrough.
default rm_tutorial_status_seen = False
default rm_tutorial_check_seen = False
default rm_tutorial_growth_seen = False
default rm_tutorial_degradation_seen = False

label rm_status_tutorial:
    if not rm_tutorial_status_seen:
        system "教程：上方的Mood与精力显示当前数值，右侧的状态区则列出正在影响弗洛的状态。"
        system "教程：状态可能影响行动、检定或恢复。将鼠标停在状态上，可以查看它的具体效果与说明。"
        system "教程：状态较多时，点击“展开”查看其余项目。数值旁的状态信息也会随生活中的变化更新。"
        $ rm_tutorial_status_seen = True
    return

label rm_check_tutorial:
    if not rm_tutorial_check_seen:
        system "教程：在剧情中，有些行动要求动用你的能力。"
        system "教程：你需要使用骰子进行【检定】，来决定你在这项行动中的表现。"
        system "教程：骰子被分类为五大基本属性：体质、力量、灵巧、智识和意志。不同的【检定】需要使用不同类型的骰子。"
        system "教程：不同的【检定】结果会影响行动的结果，有些甚至会对剧情产生深远的影响。"
        system "教程：请谨慎使用这些能力。"
        $ rm_tutorial_check_seen = True
    return

default rm_check_plan_hud_active = False

label rm_attribute_check_select(required_stat, min_dice=1, max_dice=3, requirement=None, check_kind=None, action_type="instant", allowed_stats=None, required_die_stats=None, thought=None, check_spec=None, plan=None):
    call rm_check_tutorial
    if requirement is None:
        $ requirement = rm_core.pass_check_requirement(rm_ensure_player().formal_attributes[required_stat])
    $ rm_check_plan_hud_active = bool(plan)
    call screen attribute_dice_select(required_stat, min_dice=min_dice, max_dice=max_dice, requirement=requirement, check_kind=check_kind, action_type=action_type, allowed_stats=allowed_stats, required_die_stats=required_die_stats, thought=thought, check_spec=check_spec, plan=plan)
    $ rm_check_plan_hud_active = False
    return _return

label rm_growth_settlement_tutorial(mode):
    if mode == "growth" and not rm_tutorial_growth_seen:
        system "教程：积累的成长进度会在小休时转为骰子成长奖励。现在有一项奖励等待你选择。"
        system "教程：先选择一张奖励卡，再按卡片要求选择目标骰子或骰面。部分效果会随机决定目标，请查看卡片与变化预览。"
        system "教程：最后确认才会应用效果并消耗这次奖励；选择目标时可以返回调整。"
        $ rm_tutorial_growth_seen = True
    elif mode == "degradation" and not rm_tutorial_degradation_seen:
        system "教程：退化进度达到结算条件后，会产生骰子退化惩罚。它与成长奖励分别记录。"
        system "教程：默认从三张惩罚卡中选择两项，依次结算。按卡片要求选择目标骰子或骰面；迷雾卡确认后揭示，额外效果随机结算。"
        system "教程：最后确认才会应用惩罚并消耗这次待结算次数；选择目标时可以返回调整。"
        $ rm_tutorial_degradation_seen = True
    return

label rm_attribute_check_resolve(result_dict, bonus_die_ids=()):
    call screen attribute_check_roll_animation(result_dict)
    call screen attribute_check_result(result_dict)
    while rm_core.mania_retry_limit(result_dict['_result']) > getattr(result_dict['_result'], 'retry_count', 0):
        menu:
            "追加检定":
                $ rm_story_retry_result = rm_core.perform_mania_retry(rm_opening_character(), result_dict['_result'], rng=renpy.random, bonus_die_ids=bonus_die_ids)
                if rm_story_retry_result is not None and rm_story_retry_result.available:
                    $ rm_story_retry_display = attribute_check_result_dict(rm_story_retry_result, result_dict['stat'], result_dict['die_ids'])
                    call screen attribute_check_roll_animation(rm_story_retry_display)
                    call screen attribute_check_result(rm_story_retry_display)
                else:
                    $ result_dict['_result'].retry_count = rm_core.mania_retry_limit(result_dict['_result'])
            "结束本次检定":
                $ result_dict['_result'].retry_count = rm_core.mania_retry_limit(result_dict['_result'])
    $ result_dict = finalize_attribute_check(result_dict)
    return result_dict
