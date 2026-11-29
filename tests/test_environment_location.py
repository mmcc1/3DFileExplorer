import unittest

from dataclasses import FrozenInstanceError

from models.environment_type import EnvironmentType

from models.environment_location import EnvironmentLocation


class EnvironmentLocationTests(unittest.TestCase):

    def test_directory_environment_type_value(self):

        self.assertEqual(

            EnvironmentType.DIRECTORY.value,

            "directory"
        )


    def test_drive_hub_environment_type_value(self):

        self.assertEqual(

            EnvironmentType.DRIVE_HUB.value,

            "drive_hub"
        )


    def test_directory_location(self):

        location = EnvironmentLocation(

            environment_type=EnvironmentType.DIRECTORY,

            directory_path=r"C:\Users"
        )

        self.assertEqual(

            location.environment_type,

            EnvironmentType.DIRECTORY
        )

        self.assertEqual(

            location.directory_path,

            r"C:\Users"
        )


    def test_directory_factory(self):

        location = EnvironmentLocation.directory(
            r"C:\Users"
        )

        self.assertIsInstance(

            location,

            EnvironmentLocation
        )

        self.assertTrue(
            location.is_directory
        )

        self.assertFalse(
            location.is_drive_hub
        )


    def test_drive_hub_factory(self):

        location = EnvironmentLocation.drive_hub()

        self.assertEqual(

            location.environment_type,

            EnvironmentType.DRIVE_HUB
        )

        self.assertTrue(
            location.is_drive_hub
        )

        self.assertFalse(
            location.is_directory
        )

        self.assertIsNone(
            location.directory_path
        )

        self.assertIsNone(
            location.identity_path
        )


    def test_drive_hub_direct_construction(self):

        location = EnvironmentLocation(

            environment_type=EnvironmentType.DRIVE_HUB
        )

        self.assertEqual(

            location,

            EnvironmentLocation.drive_hub()
        )


    def test_invalid_environment_types(self):

        values = (

            None,

            "directory",

            "drive_hub",

            1,

            True
        )

        for value in values:

            with self.subTest(value=value):

                with self.assertRaises(ValueError):

                    EnvironmentLocation(
                        environment_type=value
                    )


    def test_directory_requires_path(self):

        with self.assertRaises(ValueError):

            EnvironmentLocation(
                environment_type=EnvironmentType.DIRECTORY
            )


    def test_invalid_directory_paths(self):

        values = (

            None,

            "",

            " ",

            "\t",

            123,

            True,

            r"C:\Users" + "\x00"
        )

        for value in values:

            with self.subTest(value=value):

                with self.assertRaises(ValueError):

                    EnvironmentLocation.directory(
                        value
                    )


    def test_relative_directory_paths_rejected(self):

        paths = (

            "Users",

            r"Users\Documents",

            ".",

            "..",

            r".\Users",

            r"..\Users"
        )

        for path in paths:

            with self.subTest(path=path):

                with self.assertRaises(ValueError):

                    EnvironmentLocation.directory(
                        path
                    )


    def test_drive_relative_paths_rejected(self):

        paths = (

            "C:",

            "C:Users",

            r"C:Users\Documents",

            "D:"
        )

        for path in paths:

            with self.subTest(path=path):

                with self.assertRaises(ValueError):

                    EnvironmentLocation.directory(
                        path
                    )


    def test_root_relative_paths_rejected(self):

        paths = (

            "\\",

            r"\Users",

            "/",

            "/Users"
        )

        for path in paths:

            with self.subTest(path=path):

                with self.assertRaises(ValueError):

                    EnvironmentLocation.directory(
                        path
                    )


    def test_drive_hub_rejects_directory_paths(self):

        paths = (

            "C:\\",

            r"C:\Users",

            "",

            " ",

            123
        )

        for path in paths:

            with self.subTest(path=path):

                with self.assertRaises(ValueError):

                    EnvironmentLocation(

                        environment_type=(
                            EnvironmentType.DRIVE_HUB
                        ),

                        directory_path=path
                    )


    def test_drive_root_location(self):

        location = EnvironmentLocation.directory(
            "C:\\"
        )

        self.assertTrue(
            location.is_directory
        )

        self.assertEqual(

            location.directory_path,

            "C:\\"
        )

        self.assertEqual(

            location.identity_path,

            "c:\\"
        )


    def test_directory_display_name(self):

        location = EnvironmentLocation.directory(
            r"C:\Users"
        )

        self.assertEqual(

            location.display_name,

            r"C:\Users"
        )


    def test_drive_hub_display_name(self):

        location = EnvironmentLocation.drive_hub()

        self.assertEqual(

            location.display_name,

            "Drive Hub"
        )


    def test_original_directory_path_preserved(self):

        path = r"C:\Users\Documents\..\Downloads"

        location = EnvironmentLocation.directory(
            path
        )

        self.assertEqual(

            location.directory_path,

            path
        )

        self.assertEqual(

            location.identity_path,

            r"c:\users\downloads"
        )


    def test_directory_identity_is_case_insensitive(self):

        first = EnvironmentLocation.directory(
            r"C:\Users"
        )

        second = EnvironmentLocation.directory(
            r"c:\USERS"
        )

        self.assertEqual(

            first,

            second
        )


    def test_directory_identity_normalises_separators(self):

        first = EnvironmentLocation.directory(
            r"C:\Users\Documents"
        )

        second = EnvironmentLocation.directory(
            "C:/Users/Documents"
        )

        self.assertEqual(

            first,

            second
        )


    def test_directory_identity_normalises_trailing_separator(self):

        first = EnvironmentLocation.directory(
            r"C:\Users"
        )

        second = EnvironmentLocation.directory(
            "C:\\Users\\"
        )

        self.assertEqual(

            first,

            second
        )


    def test_directory_identity_normalises_current_directory(self):

        first = EnvironmentLocation.directory(
            r"C:\Users"
        )

        second = EnvironmentLocation.directory(
            r"C:\.\Users"
        )

        self.assertEqual(

            first,

            second
        )


    def test_directory_identity_normalises_parent_directory(self):

        first = EnvironmentLocation.directory(
            r"C:\Users"
        )

        second = EnvironmentLocation.directory(
            r"C:\Users\Documents\.."
        )

        self.assertEqual(

            first,

            second
        )


    def test_different_directories_are_not_equal(self):

        first = EnvironmentLocation.directory(
            r"C:\Users"
        )

        second = EnvironmentLocation.directory(
            r"C:\Windows"
        )

        self.assertNotEqual(

            first,

            second
        )


    def test_different_drive_roots_are_not_equal(self):

        first = EnvironmentLocation.directory(
            "C:\\"
        )

        second = EnvironmentLocation.directory(
            "D:\\"
        )

        self.assertNotEqual(

            first,

            second
        )


    def test_drive_hub_locations_are_equal(self):

        first = EnvironmentLocation.drive_hub()

        second = EnvironmentLocation.drive_hub()

        self.assertEqual(

            first,

            second
        )

        self.assertIsNot(

            first,

            second
        )


    def test_directory_and_drive_hub_are_not_equal(self):

        directory = EnvironmentLocation.directory(
            "C:\\"
        )

        hub = EnvironmentLocation.drive_hub()

        self.assertNotEqual(

            directory,

            hub
        )


    def test_equivalent_directory_locations_have_equal_hashes(self):

        first = EnvironmentLocation.directory(
            r"C:\Users"
        )

        second = EnvironmentLocation.directory(
            "c:/USERS/"
        )

        self.assertEqual(

            hash(first),

            hash(second)
        )


    def test_drive_hub_locations_have_equal_hashes(self):

        first = EnvironmentLocation.drive_hub()

        second = EnvironmentLocation.drive_hub()

        self.assertEqual(

            hash(first),

            hash(second)
        )


    def test_locations_can_be_used_in_sets(self):

        locations = {

            EnvironmentLocation.directory(
                r"C:\Users"
            ),

            EnvironmentLocation.directory(
                r"c:\users"
            ),

            EnvironmentLocation.directory(
                "D:\\"
            ),

            EnvironmentLocation.drive_hub(),

            EnvironmentLocation.drive_hub()
        }

        self.assertEqual(

            len(locations),

            3
        )


    def test_locations_can_be_used_as_dictionary_keys(self):

        location = EnvironmentLocation.directory(
            r"C:\Users"
        )

        environments = {

            location: "Users environment"
        }

        equivalent = EnvironmentLocation.directory(
            "c:/users/"
        )

        self.assertEqual(

            environments[equivalent],

            "Users environment"
        )


    def test_unc_directory_location(self):

        path = r"\\server\share\Documents"

        location = EnvironmentLocation.directory(
            path
        )

        self.assertTrue(
            location.is_directory
        )

        self.assertEqual(

            location.directory_path,

            path
        )


    def test_unc_share_root_location(self):

        location = EnvironmentLocation.directory(
            r"\\server\share"
        )

        self.assertTrue(
            location.is_directory
        )


    def test_unc_share_root_identity(self):

        first = EnvironmentLocation.directory(
            r"\\server\share"
        )

        second = EnvironmentLocation.directory(
            "\\\\SERVER\\SHARE\\"
        )

        self.assertEqual(

            first,

            second
        )


    def test_unc_directory_identity(self):

        first = EnvironmentLocation.directory(
            r"\\server\share\Documents"
        )

        second = EnvironmentLocation.directory(
            r"\\SERVER\SHARE\documents"
        )

        self.assertEqual(

            first,

            second
        )


    def test_nonexistent_directory_location(self):

        path = (
            r"Z:\Nonexistent\Example\Directory"
        )

        location = EnvironmentLocation.directory(
            path
        )

        self.assertEqual(

            location.directory_path,

            path
        )


    def test_environment_type_is_immutable(self):

        location = EnvironmentLocation.drive_hub()

        with self.assertRaises(FrozenInstanceError):

            location.environment_type = (
                EnvironmentType.DIRECTORY
            )


    def test_directory_path_is_immutable(self):

        location = EnvironmentLocation.directory(
            r"C:\Users"
        )

        with self.assertRaises(FrozenInstanceError):

            location.directory_path = r"C:\Windows"


    def test_identity_path_is_immutable(self):

        location = EnvironmentLocation.directory(
            r"C:\Users"
        )

        with self.assertRaises(FrozenInstanceError):

            location.identity_path = r"c:\windows"


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )