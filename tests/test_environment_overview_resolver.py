import math

import unittest

from dataclasses import FrozenInstanceError

from panda3d.core import NodePath

from panda3d.core import Vec3

from layout.city_layout import CityLayout

from layout.environment_bounds import EnvironmentBounds

from layout.environment_layout import EnvironmentLayout

from models.camera_pose import CameraPose

from navigation.environment_overview_resolver import (
    EnvironmentOverviewResolver
)

from filesystem.synthetic_drive_filesystem import (
    SyntheticDriveFilesystem
)

from filesystem.drive_hub_environment_builder import (
    DriveHubEnvironmentBuilder
)

from layout.drive_hub_layout import DriveHubLayout

from layout.drive_hub_layout_engine import (
    DriveHubLayoutEngine
)


class EnvironmentOverviewResolverTests(unittest.TestCase):

    def setUp(self):

        self.resolver = EnvironmentOverviewResolver()


    def create_layout(
        self,
        minimum_x=-52.0,
        maximum_x=52.0,
        minimum_y=-52.0,
        maximum_y=52.0,
        navigation_origin=(0.0, 0.0, 0.0),
        ring_count=1
    ):

        bounds = EnvironmentBounds(
            minimum_x=minimum_x,
            maximum_x=maximum_x,
            minimum_y=minimum_y,
            maximum_y=maximum_y
        )

        city = CityLayout(
            blocks=(),
            streets=(),
            bounds=bounds,
            ring_count=ring_count,
            navigation_origin=navigation_origin
        )

        layout = EnvironmentLayout(
            city=city,
            gateway_district=None,
            bounds=bounds
        )

        return layout


    def create_drive_hub_layout(
        self,
        drive_count
    ):

        filesystem = SyntheticDriveFilesystem()

        snapshot = filesystem.create_snapshot(
            drive_count
        )

        layout_engine = DriveHubLayoutEngine()

        builder = DriveHubEnvironmentBuilder(
            layout_engine=layout_engine
        )

        layout = builder.build(
            snapshot
        )

        return layout


    def assert_position(
        self,
        pose,
        x,
        y,
        z
    ):

        self.assertAlmostEqual(
            pose.position[0],
            x,
            places=6
        )

        self.assertAlmostEqual(
            pose.position[1],
            y,
            places=6
        )

        self.assertAlmostEqual(
            pose.position[2],
            z,
            places=6
        )


    def assert_orientation(
        self,
        pose,
        heading,
        pitch,
        roll
    ):

        self.assertAlmostEqual(
            pose.orientation[0],
            heading,
            places=6
        )

        self.assertAlmostEqual(
            pose.orientation[1],
            pitch,
            places=6
        )

        self.assertAlmostEqual(
            pose.orientation[2],
            roll,
            places=6
        )


    def assert_panda3d_compatibility(
        self,
        layout,
        resolver
    ):

        root = NodePath(
            "overview_test_root"
        )

        original_camera = root.attachNewNode(
            "original_camera"
        )

        resolved_camera = root.attachNewNode(
            "resolved_camera"
        )

        try:

            pose = resolver.resolve(
                layout
            )

            centre_x, centre_y, centre_z = (
                layout.bounds.centre
            )

            extent = max(
                layout.width,
                layout.depth
            )

            original_camera.setPos(
                centre_x,
                centre_y - extent * resolver.distance_multiplier,
                centre_z + extent * resolver.elevation_multiplier
            )

            original_camera.lookAt(
                centre_x,
                centre_y,
                centre_z
            )

            resolved_camera.setPos(
                *pose.position
            )

            resolved_camera.setHpr(
                *pose.orientation
            )

            original_position = (
                original_camera.getPos()
            )

            resolved_position = (
                resolved_camera.getPos()
            )

            for index in range(3):

                self.assertAlmostEqual(
                    original_position[index],
                    resolved_position[index],
                    places=5
                )

            original_forward = (
                original_camera.getQuat().getForward()
            )

            resolved_forward = (
                resolved_camera.getQuat().getForward()
            )

            original_up = (
                original_camera.getQuat().getUp()
            )

            resolved_up = (
                resolved_camera.getQuat().getUp()
            )

            for index in range(3):

                self.assertAlmostEqual(
                    original_forward[index],
                    resolved_forward[index],
                    places=5
                )

                self.assertAlmostEqual(
                    original_up[index],
                    resolved_up[index],
                    places=5
                )

        finally:

            root.removeNode()


    def test_default_properties(self):

        self.assertEqual(
            self.resolver.distance_multiplier,
            0.8
        )

        self.assertEqual(
            self.resolver.elevation_multiplier,
            0.8
        )


    def test_custom_properties(self):

        resolver = EnvironmentOverviewResolver(
            distance_multiplier=1.2,
            elevation_multiplier=0.5
        )

        self.assertEqual(
            resolver.distance_multiplier,
            1.2
        )

        self.assertEqual(
            resolver.elevation_multiplier,
            0.5
        )


    def test_invalid_distance_multiplier(self):

        for value in (
            0.0,
            -1.0,
            float("nan"),
            float("inf"),
            float("-inf")
        ):

            with self.subTest(value=value):

                with self.assertRaises(ValueError):

                    EnvironmentOverviewResolver(
                        distance_multiplier=value
                    )


    def test_invalid_elevation_multiplier(self):

        for value in (
            0.0,
            -1.0,
            float("nan"),
            float("inf"),
            float("-inf")
        ):

            with self.subTest(value=value):

                with self.assertRaises(ValueError):

                    EnvironmentOverviewResolver(
                        elevation_multiplier=value
                    )


    def test_invalid_layout(self):

        for layout in (
            None,
            object(),
            "invalid"
        ):

            with self.subTest(layout=layout):

                with self.assertRaises(TypeError):

                    self.resolver.resolve(
                        layout
                    )


    def test_resolve_returns_camera_pose(self):

        layout = self.create_layout()

        pose = self.resolver.resolve(
            layout
        )

        self.assertIsInstance(
            pose,
            CameraPose
        )


    def test_camera_pose_is_immutable(self):

        layout = self.create_layout()

        pose = self.resolver.resolve(
            layout
        )

        with self.assertRaises(FrozenInstanceError):

            pose.position = (
                0.0,
                0.0,
                0.0
            )


    def test_square_environment_extent(self):

        layout = self.create_layout()

        extent = self.resolver.calculate_extent(
            layout
        )

        self.assertEqual(
            extent,
            104.0
        )


    def test_width_dominant_environment_extent(self):

        layout = self.create_layout(
            minimum_x=-100.0,
            maximum_x=100.0,
            minimum_y=-50.0,
            maximum_y=50.0
        )

        extent = self.resolver.calculate_extent(
            layout
        )

        self.assertEqual(
            extent,
            200.0
        )


    def test_depth_dominant_environment_extent(self):

        layout = self.create_layout(
            minimum_x=-50.0,
            maximum_x=50.0,
            minimum_y=-100.0,
            maximum_y=100.0
        )

        extent = self.resolver.calculate_extent(
            layout
        )

        self.assertEqual(
            extent,
            200.0
        )


    def test_default_overview_position(self):

        layout = self.create_layout()

        pose = self.resolver.resolve(
            layout
        )

        self.assert_position(
            pose,
            0.0,
            -83.2,
            83.2
        )


    def test_default_overview_orientation(self):

        layout = self.create_layout()

        pose = self.resolver.resolve(
            layout
        )

        self.assert_orientation(
            pose,
            0.0,
            -45.0,
            0.0
        )


    def test_width_dominant_overview_position(self):

        layout = self.create_layout(
            minimum_x=-100.0,
            maximum_x=100.0,
            minimum_y=-50.0,
            maximum_y=50.0
        )

        pose = self.resolver.resolve(
            layout
        )

        self.assert_position(
            pose,
            0.0,
            -160.0,
            160.0
        )


    def test_depth_dominant_overview_position(self):

        layout = self.create_layout(
            minimum_x=-50.0,
            maximum_x=50.0,
            minimum_y=-100.0,
            maximum_y=100.0
        )

        pose = self.resolver.resolve(
            layout
        )

        self.assert_position(
            pose,
            0.0,
            -160.0,
            160.0
        )


    def test_asymmetrical_environment(self):

        layout = self.create_layout(
            minimum_x=-52.0,
            maximum_x=52.0,
            minimum_y=-152.0,
            maximum_y=52.0
        )

        pose = self.resolver.resolve(
            layout
        )

        self.assert_position(
            pose,
            0.0,
            -213.2,
            163.2
        )


    def test_environment_offset_from_origin(self):

        layout = self.create_layout(
            minimum_x=100.0,
            maximum_x=200.0,
            minimum_y=200.0,
            maximum_y=300.0
        )

        pose = self.resolver.resolve(
            layout
        )

        self.assert_position(
            pose,
            150.0,
            170.0,
            80.0
        )


    def test_negative_environment_coordinates(self):

        layout = self.create_layout(
            minimum_x=-200.0,
            maximum_x=-100.0,
            minimum_y=-300.0,
            maximum_y=-200.0
        )

        pose = self.resolver.resolve(
            layout
        )

        self.assert_position(
            pose,
            -150.0,
            -330.0,
            80.0
        )


    def test_empty_environment(self):

        layout = self.create_layout(
            minimum_x=-4.0,
            maximum_x=4.0,
            minimum_y=-4.0,
            maximum_y=4.0,
            ring_count=0
        )

        pose = self.resolver.resolve(
            layout
        )

        self.assert_position(
            pose,
            0.0,
            -6.4,
            6.4
        )

        self.assert_orientation(
            pose,
            0.0,
            -45.0,
            0.0
        )


    def test_small_environment(self):

        layout = self.create_layout(
            minimum_x=-0.5,
            maximum_x=0.5,
            minimum_y=-0.5,
            maximum_y=0.5
        )

        pose = self.resolver.resolve(
            layout
        )

        self.assert_position(
            pose,
            0.0,
            -0.8,
            0.8
        )


    def test_large_environment(self):

        layout = self.create_layout(
            minimum_x=-5000.0,
            maximum_x=5000.0,
            minimum_y=-10000.0,
            maximum_y=10000.0
        )

        pose = self.resolver.resolve(
            layout
        )

        self.assert_position(
            pose,
            0.0,
            -16000.0,
            16000.0
        )


    def test_custom_distance_multiplier(self):

        resolver = EnvironmentOverviewResolver(
            distance_multiplier=1.0
        )

        layout = self.create_layout()

        pose = resolver.resolve(
            layout
        )

        self.assert_position(
            pose,
            0.0,
            -104.0,
            83.2
        )


    def test_custom_elevation_multiplier(self):

        resolver = EnvironmentOverviewResolver(
            elevation_multiplier=1.0
        )

        layout = self.create_layout()

        pose = resolver.resolve(
            layout
        )

        self.assert_position(
            pose,
            0.0,
            -83.2,
            104.0
        )


    def test_custom_distance_and_elevation(self):

        resolver = EnvironmentOverviewResolver(
            distance_multiplier=1.5,
            elevation_multiplier=0.5
        )

        layout = self.create_layout()

        pose = resolver.resolve(
            layout
        )

        self.assert_position(
            pose,
            0.0,
            -156.0,
            52.0
        )


    def test_equal_custom_multipliers_preserve_pitch(self):

        resolver = EnvironmentOverviewResolver(
            distance_multiplier=1.5,
            elevation_multiplier=1.5
        )

        layout = self.create_layout()

        pose = resolver.resolve(
            layout
        )

        self.assert_orientation(
            pose,
            0.0,
            -45.0,
            0.0
        )


    def test_shallow_overview_pitch(self):

        resolver = EnvironmentOverviewResolver(
            distance_multiplier=1.0,
            elevation_multiplier=0.5
        )

        layout = self.create_layout()

        pose = resolver.resolve(
            layout
        )

        self.assert_orientation(
            pose,
            0.0,
            -26.565051177,
            0.0
        )


    def test_steep_overview_pitch(self):

        resolver = EnvironmentOverviewResolver(
            distance_multiplier=0.5,
            elevation_multiplier=1.0
        )

        layout = self.create_layout()

        pose = resolver.resolve(
            layout
        )

        self.assert_orientation(
            pose,
            0.0,
            -63.434948823,
            0.0
        )


    def test_navigation_origin_does_not_affect_overview(self):

        first_layout = self.create_layout()

        second_layout = self.create_layout(
            navigation_origin=(10.0, 20.0, 0.0)
        )

        first_pose = self.resolver.resolve(
            first_layout
        )

        second_pose = self.resolver.resolve(
            second_layout
        )

        self.assertEqual(
            first_pose,
            second_pose
        )


    def test_complete_environment_bounds_used(self):

        city_bounds = EnvironmentBounds(
            minimum_x=-52.0,
            maximum_x=52.0,
            minimum_y=-52.0,
            maximum_y=52.0
        )

        environment_bounds = EnvironmentBounds(
            minimum_x=-52.0,
            maximum_x=52.0,
            minimum_y=-152.0,
            maximum_y=52.0
        )

        city = CityLayout(
            blocks=(),
            streets=(),
            bounds=city_bounds,
            ring_count=1
        )

        layout = EnvironmentLayout(
            city=city,
            gateway_district=None,
            bounds=environment_bounds
        )

        pose = self.resolver.resolve(
            layout
        )

        self.assert_position(
            pose,
            0.0,
            -213.2,
            163.2
        )


    def test_repeated_resolution_is_deterministic(self):

        layout = self.create_layout()

        first_pose = self.resolver.resolve(
            layout
        )

        second_pose = self.resolver.resolve(
            layout
        )

        self.assertEqual(
            first_pose,
            second_pose
        )


    def test_resolution_does_not_modify_layout(self):

        layout = self.create_layout()

        original_bounds = layout.bounds

        original_city = layout.city

        original_origin = layout.navigation_origin

        self.resolver.resolve(
            layout
        )

        self.assertIs(
            layout.bounds,
            original_bounds
        )

        self.assertIs(
            layout.city,
            original_city
        )

        self.assertEqual(
            layout.navigation_origin,
            original_origin
        )


    def test_non_finite_extent_rejected(self):

        layout = self.create_layout(
            minimum_x=-1e308,
            maximum_x=1e308
        )

        with self.assertRaises(ValueError):

            self.resolver.resolve(
                layout
            )


    def test_distance_overflow_rejected(self):

        resolver = EnvironmentOverviewResolver(
            distance_multiplier=1e308
        )

        layout = self.create_layout()

        with self.assertRaises(ValueError):

            resolver.resolve(
                layout
            )


    def test_elevation_overflow_rejected(self):

        resolver = EnvironmentOverviewResolver(
            elevation_multiplier=1e308
        )

        layout = self.create_layout()

        with self.assertRaises(ValueError):

            resolver.resolve(
                layout
            )


    def test_position_overflow_rejected(self):

        layout = self.create_layout(
            minimum_x=1e308,
            maximum_x=1.1e308
        )

        with self.assertRaises(ValueError):

            self.resolver.resolve(
                layout
            )


    def test_default_panda3d_compatibility(self):

        layout = self.create_layout()

        self.assert_panda3d_compatibility(
            layout=layout,
            resolver=self.resolver
        )


    def test_asymmetrical_panda3d_compatibility(self):

        layout = self.create_layout(
            minimum_x=-52.0,
            maximum_x=52.0,
            minimum_y=-152.0,
            maximum_y=52.0
        )

        self.assert_panda3d_compatibility(
            layout=layout,
            resolver=self.resolver
        )


    def test_offset_panda3d_compatibility(self):

        layout = self.create_layout(
            minimum_x=100.0,
            maximum_x=200.0,
            minimum_y=200.0,
            maximum_y=300.0
        )

        self.assert_panda3d_compatibility(
            layout=layout,
            resolver=self.resolver
        )


    def test_custom_multiplier_panda3d_compatibility(self):

        resolver = EnvironmentOverviewResolver(
            distance_multiplier=1.2,
            elevation_multiplier=0.4
        )

        layout = self.create_layout()

        self.assert_panda3d_compatibility(
            layout=layout,
            resolver=resolver
        )


    def test_camera_faces_environment_centre(self):

        layout = self.create_layout(
            minimum_x=-52.0,
            maximum_x=52.0,
            minimum_y=-152.0,
            maximum_y=52.0
        )

        pose = self.resolver.resolve(
            layout
        )

        camera = NodePath(
            "overview_camera"
        )

        try:

            camera.setPos(
                *pose.position
            )

            camera.setHpr(
                *pose.orientation
            )

            centre_x, centre_y, centre_z = (
                layout.bounds.centre
            )

            target_direction = Vec3(

                centre_x - pose.position[0],

                centre_y - pose.position[1],

                centre_z - pose.position[2]
            )

            target_direction.normalize()

            camera_forward = (
                camera.getQuat().getForward()
            )

            alignment = camera_forward.dot(
                target_direction
            )

            self.assertAlmostEqual(
                alignment,
                1.0,
                places=6
            )

        finally:

            camera.removeNode()


    def test_calculated_pitch_is_finite(self):

        pitch = self.resolver.calculate_pitch(
            distance=100.0,
            elevation=80.0
        )

        self.assertTrue(
            math.isfinite(pitch)
        )


    def test_drive_hub_returns_camera_pose(self):

        layout = self.create_drive_hub_layout(
            6
        )

        self.assertIsInstance(
            layout,
            DriveHubLayout
        )

        pose = self.resolver.resolve(
            layout
        )

        self.assertIsInstance(
            pose,
            CameraPose
        )


    def test_empty_drive_hub_overview(self):

        layout = self.create_drive_hub_layout(
            0
        )

        pose = self.resolver.resolve(
            layout
        )

        self.assertTrue(
            layout.is_empty
        )

        self.assert_position(
            pose,
            0.0,
            -19.2,
            19.2
        )

        self.assert_orientation(
            pose,
            0.0,
            -45.0,
            0.0
        )


    def test_single_drive_hub_overview(self):

        layout = self.create_drive_hub_layout(
            1
        )

        pose = self.resolver.resolve(
            layout
        )

        extent = max(
            layout.width,
            layout.depth
        )

        self.assertEqual(
            layout.drive_count,
            1
        )

        self.assert_position(
            pose,
            0.0,
            -extent * 0.8,
            extent * 0.8
        )

        self.assert_orientation(
            pose,
            0.0,
            -45.0,
            0.0
        )


    def test_six_drive_hub_overview(self):

        layout = self.create_drive_hub_layout(
            6
        )

        pose = self.resolver.resolve(
            layout
        )

        extent = max(
            layout.width,
            layout.depth
        )

        self.assertEqual(
            layout.drive_count,
            6
        )

        self.assert_position(
            pose,
            0.0,
            -extent * 0.8,
            extent * 0.8
        )

        self.assert_orientation(
            pose,
            0.0,
            -45.0,
            0.0
        )


    def test_maximum_drive_hub_overview(self):

        layout = self.create_drive_hub_layout(
            26
        )

        pose = self.resolver.resolve(
            layout
        )

        extent = max(
            layout.width,
            layout.depth
        )

        self.assertEqual(
            layout.drive_count,
            26
        )

        self.assert_position(
            pose,
            0.0,
            -extent * 0.8,
            extent * 0.8
        )

        self.assert_orientation(
            pose,
            0.0,
            -45.0,
            0.0
        )


    def test_drive_hub_custom_multipliers(self):

        resolver = EnvironmentOverviewResolver(
            distance_multiplier=1.0,
            elevation_multiplier=0.5
        )

        layout = self.create_drive_hub_layout(
            6
        )

        pose = resolver.resolve(
            layout
        )

        extent = max(
            layout.width,
            layout.depth
        )

        self.assert_position(
            pose,
            0.0,
            -extent,
            extent * 0.5
        )

        self.assert_orientation(
            pose,
            0.0,
            -26.565051177,
            0.0
        )


    def test_drive_hub_overview_scales_with_extent(self):

        smaller_layout = self.create_drive_hub_layout(
            1
        )

        larger_layout = self.create_drive_hub_layout(
            26
        )

        smaller_pose = self.resolver.resolve(
            smaller_layout
        )

        larger_pose = self.resolver.resolve(
            larger_layout
        )

        self.assertGreater(

            abs(larger_pose.position[1]),

            abs(smaller_pose.position[1])
        )

        self.assertGreater(

            larger_pose.position[2],

            smaller_pose.position[2]
        )


    def test_drive_hub_resolution_is_deterministic(self):

        layout = self.create_drive_hub_layout(
            6
        )

        first_pose = self.resolver.resolve(
            layout
        )

        second_pose = self.resolver.resolve(
            layout
        )

        self.assertEqual(
            first_pose,
            second_pose
        )


    def test_drive_hub_resolution_does_not_modify_layout(self):

        layout = self.create_drive_hub_layout(
            6
        )

        original_bounds = layout.bounds

        original_placements = layout.placements

        original_plaza_radius = layout.plaza_radius

        original_ring_radius = layout.ring_radius

        original_origin = layout.navigation_origin

        self.resolver.resolve(
            layout
        )

        self.assertIs(
            layout.bounds,
            original_bounds
        )

        self.assertIs(
            layout.placements,
            original_placements
        )

        self.assertEqual(
            layout.plaza_radius,
            original_plaza_radius
        )

        self.assertEqual(
            layout.ring_radius,
            original_ring_radius
        )

        self.assertEqual(
            layout.navigation_origin,
            original_origin
        )


    def test_drive_hub_panda3d_compatibility(self):

        for drive_count in (0, 1, 6, 26):

            with self.subTest(drive_count=drive_count):

                layout = self.create_drive_hub_layout(
                    drive_count
                )

                self.assert_panda3d_compatibility(
                    layout=layout,
                    resolver=self.resolver
                )


    def test_drive_hub_custom_panda3d_compatibility(self):

        resolver = EnvironmentOverviewResolver(
            distance_multiplier=1.2,
            elevation_multiplier=0.4
        )

        layout = self.create_drive_hub_layout(
            6
        )

        self.assert_panda3d_compatibility(
            layout=layout,
            resolver=resolver
        )


    def test_drive_hub_distance_overflow_rejected(self):

        resolver = EnvironmentOverviewResolver(
            distance_multiplier=1e308
        )

        layout = self.create_drive_hub_layout(
            6
        )

        with self.assertRaises(ValueError):

            resolver.resolve(
                layout
            )


    def test_drive_hub_elevation_overflow_rejected(self):

        resolver = EnvironmentOverviewResolver(
            elevation_multiplier=1e308
        )

        layout = self.create_drive_hub_layout(
            6
        )

        with self.assertRaises(ValueError):

            resolver.resolve(
                layout
            )


    def test_equivalent_environment_bounds_produce_same_pose(self):

        hub_layout = self.create_drive_hub_layout(
            6
        )

        bounds = hub_layout.bounds

        directory_layout = self.create_layout(

            minimum_x=bounds.minimum_x,

            maximum_x=bounds.maximum_x,

            minimum_y=bounds.minimum_y,

            maximum_y=bounds.maximum_y
        )

        hub_pose = self.resolver.resolve(
            hub_layout
        )

        directory_pose = self.resolver.resolve(
            directory_layout
        )

        self.assertEqual(
            hub_pose,
            directory_pose
        )


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )