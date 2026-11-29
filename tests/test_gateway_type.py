import unittest

from models.gateway_type import GatewayType


class GatewayTypeTests(unittest.TestCase):

    def test_child_directory_value(self):

        self.assertEqual(

            GatewayType.CHILD_DIRECTORY.value,

            "child_directory"
        )


    def test_parent_directory_value(self):

        self.assertEqual(

            GatewayType.PARENT_DIRECTORY.value,

            "parent_directory"
        )


    def test_drive_value(self):

        self.assertEqual(

            GatewayType.DRIVE.value,

            "drive"
        )


    def test_drive_hub_value(self):

        self.assertEqual(

            GatewayType.DRIVE_HUB.value,

            "drive_hub"
        )


    def test_supported_gateway_types(self):

        expected = {

            GatewayType.CHILD_DIRECTORY,

            GatewayType.PARENT_DIRECTORY,

            GatewayType.DRIVE,

            GatewayType.DRIVE_HUB
        }

        self.assertEqual(

            set(GatewayType),

            expected
        )


    def test_gateway_values_are_unique(self):

        values = [

            gateway_type.value

            for gateway_type in GatewayType
        ]

        self.assertEqual(

            len(values),

            len(set(values))
        )


    def test_gateway_type_lookup(self):

        for gateway_type in GatewayType:

            with self.subTest(
                gateway_type=gateway_type
            ):

                result = GatewayType(
                    gateway_type.value
                )

                self.assertIs(

                    result,

                    gateway_type
                )


    def test_invalid_gateway_type_value(self):

        with self.assertRaises(ValueError):

            GatewayType(
                "invalid"
            )


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )