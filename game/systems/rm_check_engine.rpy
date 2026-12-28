init -13 python:
    def rm_perform_mock_check(attribute="dex", requirement=5, character=None):
        character = character or rm_ensure_player()
        dice = character.dice_for(attribute)
        dice_ids = [dice[0].id] if dice else []
        return rm_core.perform_check(character, rm_core.CheckSpec(attribute, requirement, dice_ids), rng=renpy.random)

