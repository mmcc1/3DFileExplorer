import math

import unittest

from layout.environment_bounds import EnvironmentBounds

from layout.rotated_rectangle_bounds import (
    RotatedRectangleBounds
)


class RotatedRectangleBoundsTests(unittest.TestCase):

    def calculate_bounds(
        self,
        heading=0.0,
        position=(0.0, 0.0, 0.0),
        width=6.0,
        depth=2.0
    ):

        return RotatedRectangleBounds.calculate(

            position=position,

            width=width,

            depth=depth,

            heading=heading
        )


    def test_bounds_type(self):

        bounds = self.calculate_bounds()

        self.assertIsInstance(
            bounds,
            EnvironmentBounds
        )


    def test_zero_heading(self):

        bounds = self.calculate_bounds()

        self.assertEqual(
            bounds.minimum_x,
            -3.0
        )

        self.assertEqual(
            bounds.maximum_x,
            3.0
        )

        self.assertEqual(
            bounds.minimum_y,
            -1.0
        )

        self.assertEqual(
            bounds.maximum_y,
            1.0
        )


    def test_default_heading(self):

        bounds = RotatedRectangleBounds.calculate(

            position=(0.0, 0.0, 0.0),

            width=6.0,

            depth=2.0
        )

        expected = self.calculate_bounds(
            heading=0.0
        )

        self.assertEqual(
            bounds,
            expected
        )


    def test_ninety_degree_heading(self):

        bounds = self.calculate_bounds(
            heading=90.0
        )

        self.assertEqual(
            bounds.width,
            2.0
        )

        self.assertEqual(
            bounds.depth,
            6.0
        )


    def test_one_hundred_eighty_degree_heading(self):

        bounds = self.calculate_bounds(
            heading=180.0
        )

        expected = self.calculate_bounds(
            heading=0.0
        )

        self.assertEqual(
            bounds,
            expected
        )


    def test_two_hundred_seventy_degree_heading(self):

        bounds = self.calculate_bounds(
            heading=270.0
        )

        expected = self.calculate_bounds(
            heading=90.0
        )

        self.assertEqual(
            bounds,
            expected
        )


    def test_full_rotation(self):

        bounds = self.calculate_bounds(
            heading=360.0
        )

        expected = self.calculate_bounds(
            heading=0.0
        )

        self.assertEqual(
            bounds,
            expected
        )


    def test_negative_cardinal_heading(self):

        bounds = self.calculate_bounds(
            heading=-90.0
        )

        expected = self.calculate_bounds(
            heading=270.0
        )

        self.assertEqual(
            bounds,
            expected
        )


    def test_multiple_rotations(self):

        bounds = self.calculate_bounds(
            heading=810.0
        )

        expected = self.calculate_bounds(
            heading=90.0
        )

        self.assertEqual(
            bounds,
            expected
        )


    def test_forty_five_degree_heading(self):

        bounds = self.calculate_bounds(
            heading=45.0
        )

        expected_dimension = (
            8.0 / math.sqrt(2.0)
        )

        self.assertAlmostEqual(
            bounds.width,
            expected_dimension
        )

        self.assertAlmostEqual(
            bounds.depth,
            expected_dimension
        )


    def test_thirty_degree_heading(self):

        bounds = self.calculate_bounds(
            heading=30.0
        )

        expected_width = (

            3.0 * math.sqrt(3.0)

            + 1.0
        )

        expected_depth = (

            3.0

            + math.sqrt(3.0)
        )

        self.assertAlmostEqual(
            bounds.width,
            expected_width
        )

        self.assertAlmostEqual(
            bounds.depth,
            expected_depth
        )


    def test_negative_heading(self):

        positive = self.calculate_bounds(
            heading=35.0
        )

        negative = self.calculate_bounds(
            heading=-35.0
        )

        self.assertAlmostEqual(
            positive.width,
            negative.width
        )

        self.assertAlmostEqual(
            positive.depth,
            negative.depth
        )


    def test_translated_rectangle(self):

        bounds = self.calculate_bounds(
            position=(10.0, -20.0, 0.0)
        )

        self.assertEqual(
            bounds.minimum_x,
            7.0
        )

        self.assertEqual(
            bounds.maximum_x,
            13.0
        )

        self.assertEqual(
            bounds.minimum_y,
            -21.0
        )

        self.assertEqual(
            bounds.maximum_y,
            -19.0
        )


    def test_rotated_translated_rectangle(self):

        bounds = self.calculate_bounds(

            position=(10.0, -20.0, 0.0),

            heading=45.0
        )

        centre_x, centre_y, centre_z = (
            bounds.centre
        )

        self.assertAlmostEqual(
            centre_x,
            10.0
        )

        self.assertAlmostEqual(
            centre_y,
            -20.0
        )


    def test_elevation_does_not_affect_bounds(self):

        ground = self.calculate_bounds(
            position=(10.0, 20.0, 0.0)
        )

        elevated = self.calculate_bounds(
            position=(10.0, 20.0, 100.0)
        )

        self.assertEqual(
            ground,
            elevated
        )


    def test_square_rotation(self):

        bounds = self.calculate_bounds(

            width=4.0,

            depth=4.0,

            heading=45.0
        )

        expected_dimension = (
            4.0 * math.sqrt(2.0)
        )

        self.assertAlmostEqual(
            bounds.width,
            expected_dimension
        )

        self.assertAlmostEqual(
            bounds.depth,
            expected_dimension
        )


    def test_bounds_contain_rectangle_corners(self):

        position = (
            12.0,
            -8.0,
            0.0
        )

        width = 6.0

        depth = 2.0

        tolerance = 1e-9

        for heading in range(0, 360, 5):

            with self.subTest(heading=heading):

                bounds = self.calculate_bounds(

                    position=position,

                    width=width,

                    depth=depth,

                    heading=heading
                )

                radians = math.radians(
                    heading
                )

                cosine = math.cos(
                    radians
                )

                sine = math.sin(
                    radians
                )

                for local_x in (
                    -width / 2,
                    width / 2
                ):

                    for local_y in (
                        -depth / 2,
                        depth / 2
                    ):

                        world_x = (

                            position[0]

                            + local_x * cosine

                            - local_y * sine
                        )

                        world_y = (

                            position[1]

                            + local_x * sine

                            + local_y * cosine
                        )

                        self.assertGreaterEqual(

                            world_x,

                            bounds.minimum_x - tolerance
                        )

                        self.assertLessEqual(

                            world_x,

                            bounds.maximum_x + tolerance
                        )

                        self.assertGreaterEqual(

                            world_y,

                            bounds.minimum_y - tolerance
                        )

                        self.assertLessEqual(

                            world_y,

                            bounds.maximum_y + tolerance
                        )


    def test_invalid_width(self):

        values = (

            0.0,

            -1.0,

            math.inf,

            -math.inf,

            math.nan
        )

        for value in values:

            with self.subTest(value=value):

                with self.assertRaises(ValueError):

                    self.calculate_bounds(
                        width=value
                    )


    def test_invalid_depth(self):

        values = (

            0.0,

            -1.0,

            math.inf,

            -math.inf,

            math.nan
        )

        for value in values:

            with self.subTest(value=value):

                with self.assertRaises(ValueError):

                    self.calculate_bounds(
                        depth=value
                    )


    def test_invalid_heading(self):

        values = (

            math.inf,

            -math.inf,

            math.nan
        )

        for value in values:

            with self.subTest(value=value):

                with self.assertRaises(ValueError):

                    self.calculate_bounds(
                        heading=value
                    )


    def test_invalid_position(self):

        for index in range(3):

            for value in (
                math.inf,
                -math.inf,
                math.nan
            ):

                position = [
                    0.0,
                    0.0,
                    0.0
                ]

                position[index] = value

                with self.subTest(
                    index=index,
                    value=value
                ):

                    with self.assertRaises(ValueError):

                        self.calculate_bounds(
                            position=tuple(position)
                        )


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )