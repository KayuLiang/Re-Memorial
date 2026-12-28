init -11 python:
    def apply_fog_to_cards(cards):
        return rm_core.apply_fog_to_cards(cards, rng=renpy.random)

    def resolve_fog_reward(state, attr, reward_card):
        return rm_core.resolve_fog_reward(state, attr, reward_card, rng=renpy.random)

    def resolve_fog_penalty(state, attr, penalty_card):
        return rm_core.resolve_fog_penalty(state, attr, penalty_card, rng=renpy.random)

    def draw_visible_or_fogged_cards(pool, draw_count):
        return rm_core.draw_visible_or_fogged_cards(pool, draw_count, rng=renpy.random)

    def ensure_at_least_one_visible(cards):
        return rm_core.ensure_at_least_one_visible(cards, rng=renpy.random)


