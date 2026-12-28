"""State-only support for continuous shopping and medical trips.

The selector owns map browsing.  This module owns the committed trip state so
the same rules can be used from story labels and from the test-day flow.
"""

from __future__ import division


HOME = "家"
SOHO_ORIGINS = (
    "苏活商店街", "苏活室内集市", "超市", "日巴克咖啡·苏活店", "新天地家具城",
    "运动器材店", "服装店", "伊卡洛斯书店", "花店", "水果店", "蔬菜店", "肉店",
    "千禧年唱片店", "渔具店", "星月夜", "松树洞",
)
HOSPITALS = ("市立第一医院", "苏活社区诊所")
EXCURSIONS = ("博物馆岛", "白鹿堡")
SHOPPING_STOPS = (
    "822便利店·第十二街店", "旧天堂书店", "822便利店", "超市", "日巴克咖啡·苏活店",
    "新天地家具城", "运动器材店", "服装店", "伊卡洛斯书店", "花店", "水果店", "蔬菜店",
    "肉店", "千禧年唱片店", "渔具店", "星月夜", "松树洞",
)


def title(entry):
    if entry in HOSPITALS:
        return "就诊"
    if entry in EXCURSIONS:
        return "参观"
    if entry in SHOPPING_STOPS:
        return "逛店"
    return ""


def available(entry):
    return bool(title(entry))


def shop_limit(origin):
    return 3 if origin in SOHO_ORIGINS else 2


def start(origin, destination):
    if not available(destination):
        raise ValueError("Unsupported outing destination: {!r}".format(destination))
    round_trip = destination not in SHOPPING_STOPS
    return {
        "origin": origin,
        "current_place": HOME if round_trip else destination,
        "visited": (destination,),
        "limit": 1 if round_trip else shop_limit(origin),
        "closed": round_trip,
        "returned_home": round_trip,
    }


def can_continue(state):
    return not state["closed"] and len(state["visited"]) < state["limit"]


def visit(state, destination):
    if destination not in SHOPPING_STOPS:
        raise ValueError("Unsupported follow-up stop: {!r}".format(destination))
    if not can_continue(state):
        raise ValueError("This outing cannot continue")
    if destination in state["visited"]:
        raise ValueError("A shop cannot be visited twice in one outing")
    visited = tuple(state["visited"]) + (destination,)
    return dict(state, current_place=destination, visited=visited,
                closed=len(visited) >= state["limit"])


def return_home(state):
    return dict(state, current_place=HOME, returned_home=True, closed=True)


def summary(state):
    return {
        "place": state["current_place"],
        "visited": tuple(state["visited"]),
        "limit": state["limit"],
        "can_continue": can_continue(state),
        "returned_home": state["returned_home"],
    }
