import unittest

from models.gateway_crossing_direction import GatewayCrossingDirection

from navigation.gateway_crossing_detector import GatewayCrossingDetector


class GatewayCrossingTests(unittest.TestCase):

    def setUp(self):

        self.detector = GatewayCrossingDetector()

        self.entrance_width = 4.8

        self.entrance_height = 5.2


    def detect(
        self,
        previous_position,
        current_position
    ):

        return self.detector.detect(
            previous_position=previous_position,
            current_position=current_position,
            entrance_width=self.entrance_width,
            entrance_height=self.entrance_height
        )


    def test_front_to_back_crossing(self):

        intersection = self.detect(
            (0, -2, 1.7),
            (0, 2, 1.7)
        )

        self.assertIsNotNone(
            intersection
        )

        self.assertEqual(
            intersection.direction,
            GatewayCrossingDirection.FRONT_TO_BACK
        )

        self.assertEqual(
            intersection.position,
            (0.0, 0.0, 1.7)
        )


    def test_back_to_front_crossing(self):

        intersection = self.detect(
            (0, 2, 1.7),
            (0, -2, 1.7)
        )

        self.assertIsNotNone(
            intersection
        )

        self.assertEqual(
            intersection.direction,
            GatewayCrossingDirection.BACK_TO_FRONT
        )


    def test_diagonal_crossing(self):

        intersection = self.detect(
            (-2, -2, 1),
            (2, 2, 3)
        )

        self.assertIsNotNone(
            intersection
        )

        self.assertEqual(
            intersection.position,
            (0.0, 0.0, 2.0)
        )


    def test_segment_fraction(self):

        intersection = self.detect(
            (0, -1, 1.7),
            (0, 3, 1.7)
        )

        self.assertIsNotNone(
            intersection
        )

        self.assertAlmostEqual(
            intersection.segment_fraction,
            0.25
        )


    def test_high_speed_crossing(self):

        intersection = self.detect(
            (0, -100, 1.7),
            (0, 100, 1.7)
        )

        self.assertIsNotNone(
            intersection
        )


    def test_approaching_without_crossing(self):

        intersection = self.detect(
            (0, -10, 1.7),
            (0, -0.1, 1.7)
        )

        self.assertIsNone(
            intersection
        )


    def test_moving_away_from_gateway(self):

        intersection = self.detect(
            (0, -1, 1.7),
            (0, -10, 1.7)
        )

        self.assertIsNone(
            intersection
        )


    def test_parallel_movement(self):

        intersection = self.detect(
            (-2, -1, 1.7),
            (2, -1, 1.7)
        )

        self.assertIsNone(
            intersection
        )


    def test_stationary_camera(self):

        intersection = self.detect(
            (0, -1, 1.7),
            (0, -1, 1.7)
        )

        self.assertIsNone(
            intersection
        )


    def test_crossing_left_of_entrance(self):

        intersection = self.detect(
            (-3, -2, 1.7),
            (-3, 2, 1.7)
        )

        self.assertIsNone(
            intersection
        )


    def test_crossing_right_of_entrance(self):

        intersection = self.detect(
            (3, -2, 1.7),
            (3, 2, 1.7)
        )

        self.assertIsNone(
            intersection
        )


    def test_crossing_above_entrance(self):

        intersection = self.detect(
            (0, -2, 6),
            (0, 2, 6)
        )

        self.assertIsNone(
            intersection
        )


    def test_crossing_below_entrance(self):

        intersection = self.detect(
            (0, -2, -1),
            (0, 2, -1)
        )

        self.assertIsNone(
            intersection
        )


    def test_crossing_entrance_boundaries(self):

        positions = (
            (-2.4, 1.7),
            (2.4, 1.7),
            (0, 0),
            (0, 5.2)
        )

        for x, z in positions:

            with self.subTest(x=x, z=z):

                intersection = self.detect(
                    (x, -2, z),
                    (x, 2, z)
                )

                self.assertIsNone(
                    intersection
                )


    def test_crossing_near_entrance_boundary(self):

        intersection = self.detect(
            (2.39, -2, 5.19),
            (2.39, 2, 5.19)
        )

        self.assertIsNotNone(
            intersection
        )


    def test_ending_on_gateway_plane(self):

        intersection = self.detect(
            (0, -2, 1.7),
            (0, 0, 1.7)
        )

        self.assertIsNone(
            intersection
        )


    def test_starting_on_gateway_plane(self):

        intersection = self.detect(
            (0, 0, 1.7),
            (0, 2, 1.7)
        )

        self.assertIsNone(
            intersection
        )


    def test_movement_along_gateway_plane(self):

        intersection = self.detect(
            (-2, 0, 1.7),
            (2, 0, 1.7)
        )

        self.assertIsNone(
            intersection
        )


    def test_intersection_outside_entrance(self):

        intersection = self.detect(
            (0, -1, 1.7),
            (8, 1, 1.7)
        )

        self.assertIsNone(
            intersection
        )


    def test_endpoints_outside_entrance(self):

        intersection = self.detect(
            (-10, -2, 1.7),
            (10, 2, 1.7)
        )

        self.assertIsNotNone(
            intersection
        )

        self.assertEqual(
            intersection.position,
            (0.0, 0.0, 1.7)
        )


    def test_invalid_entrance_width(self):

        with self.assertRaises(ValueError):

            self.detector.detect(
                previous_position=(0, -2, 1.7),
                current_position=(0, 2, 1.7),
                entrance_width=0,
                entrance_height=5.2
            )


    def test_invalid_entrance_height(self):

        with self.assertRaises(ValueError):

            self.detector.detect(
                previous_position=(0, -2, 1.7),
                current_position=(0, 2, 1.7),
                entrance_width=4.8,
                entrance_height=0
            )


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )