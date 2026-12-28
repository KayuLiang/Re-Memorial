"""Run with python -m unittest tools.test_outline_sprite."""

import unittest

import numpy as np
from PIL import Image

from tools.outline_sprite import outline


class OutlineTest(unittest.TestCase):
    def test_uneven_sides_and_acute_tip(self):
        y, x = np.mgrid[:320, :200]
        half_width = np.minimum(0.48 * (y - 38), 55 + 2 * ((y // 11) % 2))
        solid = (abs(x - 100) < half_width) & (y < 300)
        sprite = Image.new("RGBA", (200, 320), "#506070")
        sprite.putalpha(Image.fromarray(solid.astype(np.uint8) * 255))

        raw = np.asarray(outline(sprite, 8, "#00f2c1", raw=True))
        result = np.asarray(outline(sprite, 8, "#00f2c1"))
        np.testing.assert_array_equal(result[solid], np.asarray(sprite)[solid])
        before, after = raw[:, :, 3], result[:, :, 3]
        self.assertLess(np.where(after >= 128)[0].min(), np.where(before >= 128)[0].min())
        self.assertLess(after[180:275, :90].sum(axis=1).std(),
                        before[180:275, :90].sum(axis=1).std())
