#     3DFileExplorer - An immersive 3D file explorer for Windows
#     Copyright (C) 2026  Mark McCarron

#     This program is free software: you can redistribute it and/or modify
#     it under the terms of the GNU General Public License as published by
#     the Free Software Foundation, either version 3 of the License, or
#     (at your option) any later version.

#     This program is distributed in the hope that it will be useful,
#     but WITHOUT ANY WARRANTY; without even the implied warranty of
#     MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#     GNU General Public License for more details.

#     You should have received a copy of the GNU General Public License
#     along with this program.  If not, see <https://www.gnu.org/licenses/>

import math
import unittest

from dataclasses import FrozenInstanceError
from dataclasses import replace

from datetime import datetime

from layout.file_placement import FilePlacement

from models.file_metadata import FileMetadata

from rendering.file_monolith_geometry import FileMonolithGeometry

from spatial.file_spatial_bounds import FileSpatialBounds

from spatial.file_visual_properties import FileVisualProperties


class FileSpatialBoundsTests(unittest.TestCase):

    def setUp(self):

        self.bounds = FileSpatialBounds(

            minimum_x=-2.0,

            maximum_x=2.0,

            minimum_y=-3.0,

            maximum_y=3.0,

            minimum_z=0.0,

            maximum_z=8.0
        )

        self.metadata = FileMetadata(

            name="Example.pdf",

            size_bytes=2048,

            created_at=datetime(2026, 1, 1),

            modified_at=datetime(2026, 2, 1)
        )

        self.visual_properties = FileVisualProperties(

            width=4.0,

            depth=6.0,

            height=8.0,

            colour=(0.0, 0.8, 1.0, 1.0)
        )

        self.placement = FilePlacement(

            metadata=self.metadata,

            visual_properties=self.visual_properties,

            position=(10.0, 20.0, 5.0)
        )


    def test_dimensions(self):

        self.assertEqual(
            self.bounds.width,
            4.0
        )

        self.assertEqual(
            self.bounds.depth,
            6.0
        )

        self.assertEqual(
            self.bounds.height,
            8.0
        )


    def test_volume(self):

        self.assertEqual(
            self.bounds.volume,
            192.0
        )


    def test_centre(self):

        self.assertEqual(
            self.bounds.centre,
            (0.0, 0.0, 4.0)
        )


    def test_translated_centre(self):

        bounds = FileSpatialBounds(

            minimum_x=10.0,

            maximum_x=14.0,

            minimum_y=20.0,

            maximum_y=26.0,

            minimum_z=5.0,

            maximum_z=13.0
        )

        self.assertEqual(
            bounds.centre,
            (12.0, 23.0, 9.0)
        )


    def test_invalid_boundary_coordinates(self):

        names = (

            "minimum_x",

            "maximum_x",

            "minimum_y",

            "maximum_y",

            "minimum_z",

            "maximum_z"
        )

        values = (

            float("nan"),

            float("inf"),

            float("-inf"),

            True,

            False,

            None,

            "1.0",

            (),

            10 ** 1000
        )

        for name in names:

            for value in values:

                with self.subTest(
                    name=name,
                    value=value
                ):

                    with self.assertRaises(ValueError):

                        replace(
                            self.bounds,
                            **{name: value}
                        )


    def test_invalid_x_boundaries(self):

        for maximum in (-2.0, -3.0):

            with self.subTest(maximum=maximum):

                with self.assertRaisesRegex(

                    ValueError,

                    "Invalid X spatial boundaries"
                ):

                    replace(
                        self.bounds,
                        maximum_x=maximum
                    )


    def test_invalid_y_boundaries(self):

        for maximum in (-3.0, -4.0):

            with self.subTest(maximum=maximum):

                with self.assertRaisesRegex(

                    ValueError,

                    "Invalid Y spatial boundaries"
                ):

                    replace(
                        self.bounds,
                        maximum_y=maximum
                    )


    def test_invalid_z_boundaries(self):

        for maximum in (0.0, -1.0):

            with self.subTest(maximum=maximum):

                with self.assertRaisesRegex(

                    ValueError,

                    "Invalid Z spatial boundaries"
                ):

                    replace(
                        self.bounds,
                        maximum_z=maximum
                    )


    def test_bounds_are_immutable(self):

        with self.assertRaises(
            FrozenInstanceError
        ):

            self.bounds.minimum_x = -10.0


    def test_equivalent_bounds(self):

        equivalent = replace(
            self.bounds
        )

        self.assertEqual(
            self.bounds,
            equivalent
        )

        self.assertEqual(
            hash(self.bounds),
            hash(equivalent)
        )


    def test_contains_interior_position(self):

        self.assertTrue(
            self.bounds.contains(
                (0.0, 0.0, 4.0)
            )
        )


    def test_contains_boundary_positions(self):

        positions = (

            (-2.0, 0.0, 4.0),

            (2.0, 0.0, 4.0),

            (0.0, -3.0, 4.0),

            (0.0, 3.0, 4.0),

            (0.0, 0.0, 0.0),

            (0.0, 0.0, 8.0)
        )

        for position in positions:

            with self.subTest(position=position):

                self.assertTrue(
                    self.bounds.contains(
                        position
                    )
                )


    def test_contains_corner_positions(self):

        for x in (-2.0, 2.0):

            for y in (-3.0, 3.0):

                for z in (0.0, 8.0):

                    position = (
                        x,
                        y,
                        z
                    )

                    with self.subTest(position=position):

                        self.assertTrue(
                            self.bounds.contains(
                                position
                            )
                        )


    def test_does_not_contain_exterior_positions(self):

        positions = (

            (-2.1, 0.0, 4.0),

            (2.1, 0.0, 4.0),

            (0.0, -3.1, 4.0),

            (0.0, 3.1, 4.0),

            (0.0, 0.0, -0.1),

            (0.0, 0.0, 8.1)
        )

        for position in positions:

            with self.subTest(position=position):

                self.assertFalse(
                    self.bounds.contains(
                        position
                    )
                )


    def test_invalid_positions(self):

        positions = (

            None,

            1.0,

            (),

            (1.0, 2.0),

            (1.0, 2.0, 3.0, 4.0),

            (float("nan"), 0.0, 0.0),

            (0.0, float("inf"), 0.0),

            (0.0, 0.0, float("-inf")),

            (True, 0.0, 0.0),

            (0.0, "1.0", 0.0),

            (0.0, 0.0, None),

            (10 ** 1000, 0.0, 0.0)
        )

        operations = (

            self.bounds.contains,

            self.bounds.distance,

            self.bounds.distance_squared,

            self.bounds.distance_components
        )

        for operation in operations:

            for position in positions:

                with self.subTest(

                    operation=operation.__name__,

                    position=position
                ):

                    with self.assertRaises(ValueError):

                        operation(
                            position
                        )


    def test_normalise_integer_position(self):

        position = self.bounds.normalise_position(
            (1, 2, 3)
        )

        self.assertEqual(
            position,
            (1.0, 2.0, 3.0)
        )

        for coordinate in position:

            self.assertIsInstance(
                coordinate,
                float
            )


    def test_normalise_list_position(self):

        position = self.bounds.normalise_position(
            [1.0, 2.0, 3.0]
        )

        self.assertEqual(
            position,
            (1.0, 2.0, 3.0)
        )


    def test_distance_inside_bounds(self):

        self.assertEqual(

            self.bounds.distance(
                (0.0, 0.0, 4.0)
            ),

            0.0
        )

        self.assertEqual(

            self.bounds.distance_squared(
                (0.0, 0.0, 4.0)
            ),

            0.0
        )


    def test_distance_on_boundary(self):

        positions = (

            (-2.0, 0.0, 4.0),

            (2.0, 0.0, 4.0),

            (0.0, -3.0, 4.0),

            (0.0, 3.0, 4.0),

            (0.0, 0.0, 0.0),

            (0.0, 0.0, 8.0),

            (2.0, 3.0, 8.0)
        )

        for position in positions:

            with self.subTest(position=position):

                self.assertEqual(

                    self.bounds.distance_squared(
                        position
                    ),

                    0.0
                )


    def test_distance_along_positive_x(self):

        self.assertEqual(

            self.bounds.distance_squared(
                (7.0, 0.0, 4.0)
            ),

            25.0
        )


    def test_distance_along_negative_x(self):

        self.assertEqual(

            self.bounds.distance_squared(
                (-7.0, 0.0, 4.0)
            ),

            25.0
        )


    def test_distance_along_positive_y(self):

        self.assertEqual(

            self.bounds.distance_squared(
                (0.0, 7.0, 4.0)
            ),

            16.0
        )


    def test_distance_along_negative_y(self):

        self.assertEqual(

            self.bounds.distance_squared(
                (0.0, -7.0, 4.0)
            ),

            16.0
        )


    def test_distance_above_bounds(self):

        self.assertEqual(

            self.bounds.distance_squared(
                (0.0, 0.0, 11.0)
            ),

            9.0
        )


    def test_distance_below_bounds(self):

        self.assertEqual(

            self.bounds.distance_squared(
                (0.0, 0.0, -3.0)
            ),

            9.0
        )


    def test_distance_outside_two_axes(self):

        self.assertEqual(

            self.bounds.distance_squared(
                (5.0, 7.0, 4.0)
            ),

            25.0
        )

        self.assertEqual(

            self.bounds.distance(
                (5.0, 7.0, 4.0)
            ),

            5.0
        )


    def test_distance_outside_three_axes(self):

        position = (
            5.0,
            7.0,
            20.0
        )

        self.assertEqual(

            self.bounds.distance_squared(
                position
            ),

            169.0
        )

        self.assertEqual(

            self.bounds.distance(
                position
            ),

            13.0
        )


    def test_distance_components(self):

        components = self.bounds.distance_components(
            (5.0, -7.0, 20.0)
        )

        self.assertEqual(
            components,
            (3.0, 4.0, 12.0)
        )


    def test_distance_to_tall_monolith(self):

        bounds = replace(

            self.bounds,

            maximum_z=100.0
        )

        position = (
            0.0,
            0.0,
            105.0
        )

        self.assertEqual(

            bounds.distance(
                position
            ),

            5.0
        )


    def test_distance_translation_invariance(self):

        translated = FileSpatialBounds(

            minimum_x=98.0,

            maximum_x=102.0,

            minimum_y=197.0,

            maximum_y=203.0,

            minimum_z=50.0,

            maximum_z=58.0
        )

        original_distance = self.bounds.distance_squared(
            (5.0, 7.0, 20.0)
        )

        translated_distance = translated.distance_squared(
            (105.0, 207.0, 70.0)
        )

        self.assertEqual(
            original_distance,
            translated_distance
        )


    def test_distance_squared_agrees_with_distance(self):

        position = (
            4.5,
            8.2,
            11.7
        )

        distance = self.bounds.distance(
            position
        )

        squared_distance = self.bounds.distance_squared(
            position
        )

        self.assertAlmostEqual(

            squared_distance,

            distance * distance
        )


    def test_sphere_centre_inside_bounds(self):

        self.assertTrue(

            self.bounds.intersects_sphere(

                position=(0.0, 0.0, 4.0),

                radius=1.0
            )
        )


    def test_sphere_intersects_bounds(self):

        self.assertTrue(

            self.bounds.intersects_sphere(

                position=(5.0, 0.0, 4.0),

                radius=4.0
            )
        )


    def test_sphere_touches_face(self):

        self.assertTrue(

            self.bounds.intersects_sphere(

                position=(5.0, 0.0, 4.0),

                radius=3.0
            )
        )


    def test_sphere_touches_edge(self):

        self.assertTrue(

            self.bounds.intersects_sphere(

                position=(5.0, 7.0, 4.0),

                radius=5.0
            )
        )


    def test_sphere_touches_corner(self):

        self.assertTrue(

            self.bounds.intersects_sphere(

                position=(5.0, 7.0, 20.0),

                radius=13.0
            )
        )


    def test_sphere_outside_bounds(self):

        self.assertFalse(

            self.bounds.intersects_sphere(

                position=(5.0, 0.0, 4.0),

                radius=2.99
            )
        )


    def test_sphere_outside_corner(self):

        self.assertFalse(

            self.bounds.intersects_sphere(

                position=(5.0, 7.0, 20.0),

                radius=12.99
            )
        )


    def test_zero_radius_sphere_inside(self):

        self.assertTrue(

            self.bounds.intersects_sphere(

                position=(0.0, 0.0, 4.0),

                radius=0.0
            )
        )


    def test_zero_radius_sphere_outside(self):

        self.assertFalse(

            self.bounds.intersects_sphere(

                position=(3.0, 0.0, 4.0),

                radius=0.0
            )
        )


    def test_invalid_sphere_radius(self):

        values = (

            -1.0,

            float("nan"),

            float("inf"),

            float("-inf"),

            True,

            False,

            None,

            "5.0",

            10 ** 1000
        )

        for radius in values:

            with self.subTest(radius=radius):

                with self.assertRaises(ValueError):

                    self.bounds.intersects_sphere(

                        position=(0.0, 0.0, 4.0),

                        radius=radius
                    )


    def test_large_distance_sphere_intersection(self):

        self.assertFalse(

            self.bounds.intersects_sphere(

                position=(1e200, 0.0, 4.0),

                radius=1e199
            )
        )


    def test_small_distance_sphere_intersection(self):

        bounds = FileSpatialBounds(

            minimum_x=0.0,

            maximum_x=1.0,

            minimum_y=0.0,

            maximum_y=1.0,

            minimum_z=0.0,

            maximum_z=1.0
        )

        self.assertFalse(

            bounds.intersects_sphere(

                position=(-1e-200, 0.5, 0.5),

                radius=1e-201
            )
        )


    def test_from_placement(self):

        bounds = FileSpatialBounds.from_placement(
            self.placement
        )

        expected = FileSpatialBounds(

            minimum_x=8.0,

            maximum_x=12.0,

            minimum_y=17.0,

            maximum_y=23.0,

            minimum_z=5.0,

            maximum_z=13.0
        )

        self.assertEqual(
            bounds,
            expected
        )


    def test_from_placement_at_origin(self):

        placement = replace(

            self.placement,

            position=(0.0, 0.0, 0.0)
        )

        bounds = FileSpatialBounds.from_placement(
            placement
        )

        self.assertEqual(
            bounds,
            self.bounds
        )


    def test_from_placement_negative_coordinates(self):

        placement = replace(

            self.placement,

            position=(-10.0, -20.0, -5.0)
        )

        bounds = FileSpatialBounds.from_placement(
            placement
        )

        self.assertEqual(
            bounds.minimum_x,
            -12.0
        )

        self.assertEqual(
            bounds.maximum_x,
            -8.0
        )

        self.assertEqual(
            bounds.minimum_y,
            -23.0
        )

        self.assertEqual(
            bounds.maximum_y,
            -17.0
        )

        self.assertEqual(
            bounds.minimum_z,
            -5.0
        )

        self.assertEqual(
            bounds.maximum_z,
            3.0
        )


    def test_bounds_match_monolith_geometry(self):

        geometry = FileMonolithGeometry(

            position=self.placement.position,

            dimensions=self.visual_properties.dimensions
        )

        bounds = FileSpatialBounds.from_placement(
            self.placement
        )

        for corner in geometry.corners:

            with self.subTest(corner=corner):

                self.assertTrue(
                    bounds.contains(
                        corner
                    )
                )

                self.assertEqual(

                    bounds.distance_squared(
                        corner
                    ),

                    0.0
                )


    def test_from_invalid_placement(self):

        with self.assertRaises(TypeError):

            FileSpatialBounds.from_placement(
                None
            )


    def test_from_placement_invalid_dimensions(self):

        for width in (

            0.0,

            -1.0,

            float("nan"),

            float("inf")
        ):

            with self.subTest(width=width):

                properties = replace(

                    self.visual_properties,

                    width=width
                )

                placement = replace(

                    self.placement,

                    visual_properties=properties
                )

                with self.assertRaises(ValueError):

                    FileSpatialBounds.from_placement(
                        placement
                    )


    def test_from_placement_invalid_position(self):

        placement = replace(

            self.placement,

            position=(0.0, float("nan"), 0.0)
        )

        with self.assertRaises(ValueError):

            FileSpatialBounds.from_placement(
                placement
            )


    def test_combine_single_bounds(self):

        combined = FileSpatialBounds.combine(
            (self.bounds,)
        )

        self.assertEqual(
            combined,
            self.bounds
        )


    def test_combine_disjoint_bounds(self):

        second = FileSpatialBounds(

            minimum_x=10.0,

            maximum_x=14.0,

            minimum_y=-10.0,

            maximum_y=-4.0,

            minimum_z=2.0,

            maximum_z=20.0
        )

        combined = FileSpatialBounds.combine(

            (
                self.bounds,
                second
            )
        )

        expected = FileSpatialBounds(

            minimum_x=-2.0,

            maximum_x=14.0,

            minimum_y=-10.0,

            maximum_y=3.0,

            minimum_z=0.0,

            maximum_z=20.0
        )

        self.assertEqual(
            combined,
            expected
        )


    def test_combine_overlapping_bounds(self):

        second = FileSpatialBounds(

            minimum_x=0.0,

            maximum_x=5.0,

            minimum_y=0.0,

            maximum_y=6.0,

            minimum_z=4.0,

            maximum_z=12.0
        )

        combined = FileSpatialBounds.combine(

            (
                self.bounds,
                second
            )
        )

        expected = FileSpatialBounds(

            minimum_x=-2.0,

            maximum_x=5.0,

            minimum_y=-3.0,

            maximum_y=6.0,

            minimum_z=0.0,

            maximum_z=12.0
        )

        self.assertEqual(
            combined,
            expected
        )


    def test_combine_contained_bounds(self):

        second = FileSpatialBounds(

            minimum_x=-1.0,

            maximum_x=1.0,

            minimum_y=-2.0,

            maximum_y=2.0,

            minimum_z=1.0,

            maximum_z=7.0
        )

        combined = FileSpatialBounds.combine(

            (
                self.bounds,
                second
            )
        )

        self.assertEqual(
            combined,
            self.bounds
        )


    def test_combine_generator(self):

        items = (

            self.bounds,

            replace(
                self.bounds,
                maximum_z=20.0
            )
        )

        generator = (

            bounds

            for bounds in items
        )

        combined = FileSpatialBounds.combine(
            generator
        )

        self.assertEqual(
            combined.maximum_z,
            20.0
        )


    def test_combine_empty_iterable(self):

        with self.assertRaises(ValueError):

            FileSpatialBounds.combine(
                ()
            )


    def test_combine_invalid_iterable(self):

        with self.assertRaises(TypeError):

            FileSpatialBounds.combine(
                None
            )


    def test_combine_invalid_first_item(self):

        with self.assertRaises(TypeError):

            FileSpatialBounds.combine(

                (
                    None,
                    self.bounds
                )
            )


    def test_combine_invalid_subsequent_item(self):

        with self.assertRaises(TypeError):

            FileSpatialBounds.combine(

                (
                    self.bounds,
                    None
                )
            )


    def test_combine_preserves_original_bounds(self):

        original = replace(
            self.bounds
        )

        second = replace(

            self.bounds,

            maximum_z=100.0
        )

        FileSpatialBounds.combine(

            (
                self.bounds,
                second
            )
        )

        self.assertEqual(
            self.bounds,
            original
        )


    def test_combined_bounds_contain_all_file_corners(self):

        positions = (

            (10.0, 20.0, 0.0),

            (-10.0, 15.0, 2.0),

            (30.0, -20.0, 5.0)
        )

        geometries = []

        bounds = []

        for position in positions:

            placement = replace(

                self.placement,

                position=position
            )

            geometry = FileMonolithGeometry(

                position=position,

                dimensions=self.visual_properties.dimensions
            )

            geometries.append(
                geometry
            )

            bounds.append(

                FileSpatialBounds.from_placement(
                    placement
                )
            )

        combined = FileSpatialBounds.combine(
            bounds
        )

        for geometry in geometries:

            for corner in geometry.corners:

                self.assertTrue(

                    combined.contains(
                        corner
                    )
                )


    def test_combined_distance_is_lower_bound(self):

        second = FileSpatialBounds(

            minimum_x=10.0,

            maximum_x=14.0,

            minimum_y=10.0,

            maximum_y=16.0,

            minimum_z=0.0,

            maximum_z=20.0
        )

        items = (

            self.bounds,

            second
        )

        combined = FileSpatialBounds.combine(
            items
        )

        positions = (

            (0.0, 0.0, 4.0),

            (12.0, 13.0, 10.0),

            (5.0, 5.0, 10.0),

            (-20.0, -20.0, -20.0),

            (50.0, 50.0, 50.0),

            (0.0, 0.0, 100.0)
        )

        for position in positions:

            combined_distance = combined.distance_squared(
                position
            )

            for bounds in items:

                with self.subTest(position=position):

                    individual_distance = bounds.distance_squared(
                        position
                    )

                    self.assertLessEqual(

                        combined_distance,

                        individual_distance
                    )


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )