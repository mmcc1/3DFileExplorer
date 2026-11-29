import unittest

from dataclasses import FrozenInstanceError

from models.drive_storage_information import (
    DriveStorageInformation
)


class DriveStorageInformationTests(unittest.TestCase):

    def create_information(
        self,
        **overrides
    ):

        arguments = {

            "total_bytes": 1024 ** 4,

            "total_free_bytes": 256 * 1024 ** 3,

            "available_free_bytes": 128 * 1024 ** 3
        }

        arguments.update(
            overrides
        )

        return DriveStorageInformation(
            **arguments
        )


    def test_storage_information(self):

        information = self.create_information()

        self.assertEqual(
            information.total_bytes,
            1024 ** 4
        )

        self.assertEqual(
            information.total_free_bytes,
            256 * 1024 ** 3
        )

        self.assertEqual(
            information.available_free_bytes,
            128 * 1024 ** 3
        )


    def test_used_bytes(self):

        information = self.create_information()

        self.assertEqual(

            information.used_bytes,

            896 * 1024 ** 3
        )


    def test_utilisation_percentage(self):

        information = self.create_information()

        self.assertAlmostEqual(

            information.utilisation_percentage,

            87.5
        )


    def test_empty_volume(self):

        information = self.create_information(

            total_bytes=1000,

            total_free_bytes=1000,

            available_free_bytes=1000
        )

        self.assertEqual(
            information.used_bytes,
            0
        )

        self.assertEqual(
            information.utilisation_percentage,
            0.0
        )


    def test_full_volume(self):

        information = self.create_information(

            total_bytes=1000,

            total_free_bytes=0,

            available_free_bytes=0
        )

        self.assertEqual(
            information.used_bytes,
            1000
        )

        self.assertEqual(
            information.utilisation_percentage,
            100.0
        )


    def test_zero_capacity(self):

        information = self.create_information(

            total_bytes=0,

            total_free_bytes=0,

            available_free_bytes=0
        )

        self.assertIsNone(
            information.utilisation_percentage
        )


    def test_quota_limited_capacity(self):

        information = self.create_information(

            total_bytes=100,

            total_free_bytes=1000,

            available_free_bytes=50
        )

        self.assertEqual(

            information.total_free_bytes,

            1000
        )

        self.assertEqual(

            information.used_bytes,

            50
        )

        self.assertAlmostEqual(

            information.utilisation_percentage,

            50.0
        )

        self.assertEqual(

            information.formatted_used_size,

            "50 B"
        )


    def test_formatted_total_size(self):

        information = self.create_information()

        self.assertEqual(
            information.formatted_total_size,
            "1.0 TiB"
        )


    def test_formatted_free_size(self):

        information = self.create_information()

        self.assertEqual(
            information.formatted_free_size,
            "256.0 GiB"
        )


    def test_formatted_available_size(self):

        information = self.create_information()

        self.assertEqual(
            information.formatted_available_size,
            "128.0 GiB"
        )


    def test_formatted_used_size(self):

        information = self.create_information()

        self.assertEqual(

            information.formatted_used_size,

            "896.0 GiB"
        )


    def test_size_formatting(self):

        expected_sizes = {

            0: "0 B",

            512: "512 B",

            1024: "1.0 KiB",

            1024 ** 2: "1.0 MiB",

            1024 ** 3: "1.0 GiB",

            1024 ** 4: "1.0 TiB",

            1024 ** 5: "1.0 PiB",

            1024 ** 6: "1.0 EiB"
        }

        for size, expected in expected_sizes.items():

            with self.subTest(size=size):

                result = (
                    DriveStorageInformation.format_size(
                        size
                    )
                )

                self.assertEqual(
                    result,
                    expected
                )


    def test_invalid_storage_values(self):

        properties = (

            "total_bytes",

            "total_free_bytes",

            "available_free_bytes"
        )

        values = (

            -1,

            2 ** 64,

            True,

            None,

            1.5,

            "100"
        )

        for name in properties:

            for value in values:

                with self.subTest(
                    name=name,
                    value=value
                ):

                    with self.assertRaises(ValueError):

                        self.create_information(
                            **{name: value}
                        )


    def test_maximum_unsigned_64_bit_value(self):

        information = self.create_information(
            total_bytes=(2 ** 64) - 1
        )

        self.assertEqual(
            information.total_bytes,
            (2 ** 64) - 1
        )

    
    def test_caller_capacity_bytes(self):

        information = self.create_information()

        self.assertEqual(

            information.caller_capacity_bytes,

            1024 ** 4
        )


    def test_caller_free_bytes(self):

        information = self.create_information()

        self.assertEqual(

            information.caller_free_bytes,

            128 * 1024 ** 3
        )


    def test_volume_free_bytes(self):

        information = self.create_information()

        self.assertEqual(

            information.volume_free_bytes,

            256 * 1024 ** 3
        )


    def test_caller_used_bytes(self):

        information = self.create_information()

        self.assertEqual(

            information.caller_used_bytes,

            896 * 1024 ** 3
        )


    def test_caller_utilisation_percentage(self):

        information = self.create_information()

        self.assertAlmostEqual(

            information.caller_utilisation_percentage,

            87.5
        )


    def test_unrestricted_storage(self):

        information = self.create_information(

            total_bytes=1000,

            total_free_bytes=250,

            available_free_bytes=250
        )

        self.assertEqual(

            information.caller_used_bytes,

            750
        )

        self.assertAlmostEqual(

            information.caller_utilisation_percentage,

            75.0
        )


    def test_exhausted_caller_allocation(self):

        information = self.create_information(

            total_bytes=100,

            total_free_bytes=1000,

            available_free_bytes=0
        )

        self.assertEqual(

            information.caller_used_bytes,

            100
        )

        self.assertAlmostEqual(

            information.caller_utilisation_percentage,

            100.0
        )


    def test_unused_caller_allocation(self):

        information = self.create_information(

            total_bytes=100,

            total_free_bytes=1000,

            available_free_bytes=100
        )

        self.assertEqual(

            information.caller_used_bytes,

            0
        )

        self.assertAlmostEqual(

            information.caller_utilisation_percentage,

            0.0
        )


    def test_available_space_exceeds_caller_capacity(self):

        information = self.create_information(

            total_bytes=100,

            total_free_bytes=1000,

            available_free_bytes=150
        )

        self.assertIsNone(
            information.caller_used_bytes
        )

        self.assertIsNone(
            information.caller_utilisation_percentage
        )

        self.assertIsNone(
            information.formatted_caller_used_size
        )

        self.assertIsNone(
            information.used_bytes
        )

        self.assertIsNone(
            information.utilisation_percentage
        )

        self.assertIsNone(
            information.formatted_used_size
        )


    def test_zero_caller_capacity_with_volume_free_space(self):

        information = self.create_information(

            total_bytes=0,

            total_free_bytes=1000,

            available_free_bytes=0
        )

        self.assertEqual(

            information.caller_used_bytes,

            0
        )

        self.assertIsNone(
            information.caller_utilisation_percentage
        )

        self.assertEqual(

            information.volume_free_bytes,

            1000
        )


    def test_formatted_caller_capacity(self):

        information = self.create_information()

        self.assertEqual(

            information.formatted_caller_capacity,

            "1.0 TiB"
        )


    def test_formatted_caller_free_size(self):

        information = self.create_information()

        self.assertEqual(

            information.formatted_caller_free_size,

            "128.0 GiB"
        )


    def test_formatted_volume_free_size(self):

        information = self.create_information()

        self.assertEqual(

            information.formatted_volume_free_size,

            "256.0 GiB"
        )


    def test_formatted_caller_used_size(self):

        information = self.create_information()

        self.assertEqual(

            information.formatted_caller_used_size,

            "896.0 GiB"
        )


    def test_compatibility_accessors(self):

        information = self.create_information()

        self.assertEqual(

            information.used_bytes,

            information.caller_used_bytes
        )

        self.assertEqual(

            information.utilisation_percentage,

            information.caller_utilisation_percentage
        )

        self.assertEqual(

            information.formatted_used_size,

            information.formatted_caller_used_size
        )

        self.assertEqual(

            information.formatted_total_size,

            information.formatted_caller_capacity
        )

        self.assertEqual(

            information.formatted_free_size,

            information.formatted_volume_free_size
        )

        self.assertEqual(

            information.formatted_available_size,

            information.formatted_caller_free_size
        )


    def test_immutable_information(self):

        information = self.create_information()

        with self.assertRaises(FrozenInstanceError):

            information.total_bytes = 0


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )