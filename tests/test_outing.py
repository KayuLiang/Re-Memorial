import unittest

from game.systems import rm_outing


class OutingTests(unittest.TestCase):
    def test_home_trip_allows_two_stops_then_remains_at_last_stop(self):
        state = rm_outing.start("家", "花店")
        self.assertTrue(rm_outing.can_continue(state))
        state = rm_outing.visit(state, "水果店")
        self.assertFalse(rm_outing.can_continue(state))
        self.assertEqual(rm_outing.summary(state)["place"], "水果店")

    def test_soho_trip_allows_three_stops(self):
        state = rm_outing.start("花店", "水果店")
        state = rm_outing.visit(state, "肉店")
        self.assertTrue(rm_outing.can_continue(state))
        state = rm_outing.visit(state, "千禧年唱片店")
        self.assertFalse(rm_outing.can_continue(state))

    def test_hospital_automatically_returns_home(self):
        state = rm_outing.start("家", "市立第一医院")
        summary = rm_outing.summary(state)
        self.assertTrue(summary["returned_home"])
        self.assertEqual(summary["place"], "家")
        self.assertFalse(summary["can_continue"])

    def test_only_defined_stops_are_available(self):
        self.assertTrue(rm_outing.available("花店"))
        self.assertTrue(rm_outing.available("市立第一医院"))
        self.assertFalse(rm_outing.available("大学艺术中心"))

    def test_same_shop_cannot_be_visited_twice(self):
        state = rm_outing.start("家", "花店")
        with self.assertRaises(ValueError):
            rm_outing.visit(state, "花店")


if __name__ == "__main__":
    unittest.main()
