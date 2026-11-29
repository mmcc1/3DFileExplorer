import math

import unittest

from dataclasses import FrozenInstanceError

from layout.oriented_rectangle import OrientedRectangle

from layout.rotated_rectangle_bounds import (
    RotatedRectangleBounds
)


class OrientedRectangleTests(unittest.TestCase):

    def create_rectangle(
        self,
        **overrides
    ):

        arguments = {

            "position": (0.0, 0.0, 0.0),

            "width": 6.0,

            "depth": 2.0,

            "heading": 0.0
        }

        arguments.update(
            overrides
        )

        return OrientedRectangle(
            **arguments
        )


    def assert_point_equal(
        self,
        actual,
        expected
    ):

        self.assertAlmostEqual(
            actual[0],
            expected[0]
        )

        self.assertAlmostEqual(
            actual[1],
            expected[1]
        )


    def test_half_dimensions(self):

        rectangle = self.create_rectangle()

        self.assertEqual(
            rectangle.half_width,
            3.0
        )

        self.assertEqual(
            rectangle.half_depth,
            1.0
        )


    def test_position_preserved(self):

        position = (
            10.0,
            20.0,
            3.0
        )

        rectangle = self.create_rectangle(
            position=position
        )

        self.assertEqual(
            rectangle.position,
            position
        )


    def test_position_converted_to_tuple(self):

        position = [
            10.0,
            20.0,
            3.0
        ]

        rectangle = self.create_rectangle(
            position=position
        )

        position[0] = 100.0

        self.assertEqual(

            rectangle.position,

            (10.0, 20.0, 3.0)
        )


    def test_zero_heading_corners(self):

        rectangle = self.create_rectangle()

        self.assertEqual(

            rectangle.corners,

            (
                (-3.0, -1.0),
                (3.0, -1.0),
                (3.0, 1.0),
                (-3.0, 1.0)
            )
        )


    def test_ninety_degree_corners(self):

        rectangle = self.create_rectangle(
            heading=90.0
        )

        self.assertEqual(

            rectangle.corners,

            (
                (1.0, -3.0),
                (1.0, 3.0),
                (-1.0, 3.0),
                (-1.0, -3.0)
            )
        )


    def test_one_hundred_eighty_degree_corners(self):

        rectangle = self.create_rectangle(
            heading=180.0
        )

        self.assertEqual(

            rectangle.corners,

            (
                (3.0, 1.0),
                (-3.0, 1.0),
                (-3.0, -1.0),
                (3.0, -1.0)
            )
        )


    def test_two_hundred_seventy_degree_corners(self):

        rectangle = self.create_rectangle(
            heading=270.0
        )

        self.assertEqual(

            rectangle.corners,

            (
                (-1.0, 3.0),
                (-1.0, -3.0),
                (1.0, -3.0),
                (1.0, 3.0)
            )
        )


    def test_forty_five_degree_corner(self):

        rectangle = self.create_rectangle(
            heading=45.0
        )

        expected = (

            -math.sqrt(2.0),

            -2.0 * math.sqrt(2.0)
        )

        self.assert_point_equal(

            rectangle.corners[0],

            expected
        )


    def test_negative_heading(self):

        first = self.create_rectangle(
            heading=-90.0
        )

        second = self.create_rectangle(
            heading=270.0
        )

        self.assertEqual(

            first.corners,

            second.corners
        )


    def test_multiple_rotations(self):

        first = self.create_rectangle(
            heading=810.0
        )

        second = self.create_rectangle(
            heading=90.0
        )

        self.assertEqual(

            first.corners,

            second.corners
        )


    def test_translated_corners(self):

        rectangle = self.create_rectangle(
            position=(10.0, 20.0, 0.0)
        )

        self.assertEqual(

            rectangle.corners,

            (
                (7.0, 19.0),
                (13.0, 19.0),
                (13.0, 21.0),
                (7.0, 21.0)
            )
        )


    def test_elevation_does_not_affect_corners(self):

        first = self.create_rectangle()

        second = self.create_rectangle(
            position=(0.0, 0.0, 100.0)
        )

        self.assertEqual(

            first.corners,

            second.corners
        )


    def test_local_to_world(self):

        rectangle = self.create_rectangle(

            position=(10.0, 20.0, 0.0),

            heading=90.0
        )

        point = rectangle.local_to_world(
            2.0,
            3.0
        )

        self.assertEqual(

            point,

            (7.0, 22.0)
        )


    def test_world_to_local(self):

        rectangle = self.create_rectangle(

            position=(10.0, 20.0, 0.0),

            heading=90.0
        )

        point = rectangle.world_to_local(
            7.0,
            22.0
        )

        self.assertEqual(

            point,

            (2.0, 3.0)
        )


    def test_coordinate_round_trip(self):

        for heading in range(0, 360, 5):

            with self.subTest(
                heading=heading
            ):

                rectangle = self.create_rectangle(

                    position=(12.0, -8.0, 0.0),

                    heading=heading
                )

                original = (
                    2.5,
                    -0.75
                )

                world = rectangle.local_to_world(
                    *original
                )

                local = rectangle.world_to_local(
                    *world
                )

                self.assert_point_equal(

                    local,

                    original
                )


    def test_bounds_match_existing_utility(self):

        for heading in range(0, 360, 5):

            with self.subTest(
                heading=heading
            ):

                rectangle = self.create_rectangle(

                    position=(12.0, -8.0, 0.0),

                    heading=heading
                )

                expected = (
                    RotatedRectangleBounds.calculate(

                        position=rectangle.position,

                        width=rectangle.width,

                        depth=rectangle.depth,

                        heading=rectangle.heading
                    )
                )

                self.assertEqual(

                    rectangle.bounds,

                    expected
                )


    def test_corners_are_counterclockwise(self):

        for heading in range(0, 360, 5):

            with self.subTest(
                heading=heading
            ):

                rectangle = self.create_rectangle(
                    heading=heading
                )

                corners = rectangle.corners

                double_area = 0.0

                for index in range(4):

                    first = corners[index]

                    second = corners[
                        (index + 1) % 4
                    ]

                    double_area += (

                        first[0] * second[1]

                        - second[0] * first[1]
                    )

                self.assertGreater(

                    double_area,

                    0.0
                )

                self.assertAlmostEqual(

                    double_area / 2,

                    rectangle.width * rectangle.depth
                )


    def test_contains_centre(self):

        rectangle = self.create_rectangle(
            heading=35.0
        )

        self.assertTrue(

            rectangle.contains(
                0.0,
                0.0
            )
        )


    def test_contains_all_corners(self):

        for heading in range(0, 360, 5):

            with self.subTest(
                heading=heading
            ):

                rectangle = self.create_rectangle(

                    position=(12.0, -8.0, 0.0),

                    heading=heading
                )

                for corner in rectangle.corners:

                    self.assertTrue(

                        rectangle.contains(
                            *corner
                        )
                    )


    def test_contains_rotated_interior_point(self):

        rectangle = self.create_rectangle(
            heading=35.0
        )

        point = rectangle.local_to_world(
            2.5,
            0.5
        )

        self.assertTrue(

            rectangle.contains(
                *point
            )
        )


    def test_rejects_point_outside_local_width(self):

        rectangle = self.create_rectangle(
            heading=35.0
        )

        point = rectangle.local_to_world(
            3.1,
            0.0
        )

        self.assertFalse(

            rectangle.contains(
                *point
            )
        )


    def test_rejects_point_outside_local_depth(self):

        rectangle = self.create_rectangle(
            heading=35.0
        )

        point = rectangle.local_to_world(
            0.0,
            1.1
        )

        self.assertFalse(

            rectangle.contains(
                *point
            )
        )


    def test_bounding_box_is_not_exact_containment(self):

        rectangle = self.create_rectangle(
            heading=45.0
        )

        point = (
            2.5,
            -2.5
        )

        self.assertTrue(

            rectangle.bounds.contains(
                *point
            )
        )

        self.assertFalse(

            rectangle.contains(
                *point
            )
        )


    def test_custom_containment_tolerance(self):

        rectangle = self.create_rectangle()

        self.assertFalse(

            rectangle.contains(
                3.01,
                0.0
            )
        )

        self.assertTrue(

            rectangle.contains(

                3.01,

                0.0,

                tolerance=0.02
            )
        )


    def test_invalid_containment_tolerance(self):

        rectangle = self.create_rectangle()

        for tolerance in (
            -1.0,
            math.inf,
            math.nan
        ):

            with self.subTest(
                tolerance=tolerance
            ):

                with self.assertRaises(ValueError):

                    rectangle.contains(

                        0.0,

                        0.0,

                        tolerance=tolerance
                    )


    def test_non_finite_containment_coordinates(self):

        rectangle = self.create_rectangle()

        for value in (
            math.inf,
            -math.inf,
            math.nan
        ):

            self.assertFalse(

                rectangle.contains(
                    value,
                    0.0
                )
            )

            self.assertFalse(

                rectangle.contains(
                    0.0,
                    value
                )
            )


    def test_invalid_width(self):

        for width in (
            0.0,
            -1.0,
            math.inf,
            math.nan
        ):

            with self.subTest(width=width):

                with self.assertRaises(ValueError):

                    self.create_rectangle(
                        width=width
                    )


    def test_invalid_depth(self):

        for depth in (
            0.0,
            -1.0,
            math.inf,
            math.nan
        ):

            with self.subTest(depth=depth):

                with self.assertRaises(ValueError):

                    self.create_rectangle(
                        depth=depth
                    )


    def test_invalid_heading(self):

        for heading in (
            math.inf,
            -math.inf,
            math.nan
        ):

            with self.subTest(
                heading=heading
            ):

                with self.assertRaises(ValueError):

                    self.create_rectangle(
                        heading=heading
                    )


    def test_invalid_position_length(self):

        for position in (
            (),
            (0.0, 0.0),
            (0.0, 0.0, 0.0, 0.0)
        ):

            with self.subTest(
                position=position
            ):

                with self.assertRaises(ValueError):

                    self.create_rectangle(
                        position=position
                    )


    def test_non_finite_position(self):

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

                with self.assertRaises(ValueError):

                    self.create_rectangle(
                        position=position
                    )


    def test_rectangle_is_immutable(self):

        rectangle = self.create_rectangle()

        with self.assertRaises(FrozenInstanceError):

            rectangle.heading = 90.0


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )