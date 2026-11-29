import unittest

from dataclasses import FrozenInstanceError

from models.drive_volume_information import (
    DriveVolumeInformation
)


class DriveVolumeInformationTests(unittest.TestCase):

    def create_information(
        self,
        **overrides
    ):

        arguments = {

            "volume_label": "System",

            "filesystem_name": "NTFS",

            "serial_number": 0x1234ABCD,

            "maximum_component_length": 255,

            "filesystem_flags": 0x00000003
        }

        arguments.update(
            overrides
        )

        return DriveVolumeInformation(
            **arguments
        )


    def test_volume_information(self):

        information = self.create_information()

        self.assertEqual(
            information.volume_label,
            "System"
        )

        self.assertEqual(
            information.filesystem_name,
            "NTFS"
        )

        self.assertEqual(
            information.serial_number,
            0x1234ABCD
        )

        self.assertEqual(
            information.maximum_component_length,
            255
        )

        self.assertEqual(
            information.filesystem_flags,
            3
        )


    def test_volume_has_label(self):

        information = self.create_information()

        self.assertTrue(
            information.has_volume_label
        )


    def test_empty_volume_label(self):

        information = self.create_information(
            volume_label=""
        )

        self.assertFalse(
            information.has_volume_label
        )


    def test_whitespace_volume_label(self):

        information = self.create_information(
            volume_label="   "
        )

        self.assertFalse(
            information.has_volume_label
        )


    def test_unicode_volume_label(self):

        information = self.create_information(
            volume_label="Données"
        )

        self.assertEqual(
            information.volume_label,
            "Données"
        )


    def test_formatted_serial_number(self):

        information = self.create_information()

        self.assertEqual(
            information.formatted_serial_number,
            "1234-ABCD"
        )


    def test_serial_number_leading_zeroes(self):

        information = self.create_information(
            serial_number=1
        )

        self.assertEqual(
            information.formatted_serial_number,
            "0000-0001"
        )


    def test_invalid_volume_label(self):

        with self.assertRaises(ValueError):

            self.create_information(
                volume_label=None
            )


    def test_invalid_filesystem_name(self):

        for value in ("", " ", None, 123):

            with self.subTest(value=value):

                with self.assertRaises(ValueError):

                    self.create_information(
                        filesystem_name=value
                    )


    def test_invalid_numeric_properties(self):

        properties = (

            "serial_number",

            "maximum_component_length",

            "filesystem_flags"
        )

        values = (

            -1,

            0x100000000,

            None,

            True,

            1.5,

            "123"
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


    def test_maximum_dword_values(self):

        information = self.create_information(

            serial_number=0xFFFFFFFF,

            maximum_component_length=0xFFFFFFFF,

            filesystem_flags=0xFFFFFFFF
        )

        self.assertEqual(
            information.serial_number,
            0xFFFFFFFF
        )


    def test_immutable_information(self):

        information = self.create_information()

        with self.assertRaises(FrozenInstanceError):

            information.volume_label = "Changed"


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )