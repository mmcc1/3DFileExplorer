import unittest

from spatial.gateway_energy_properties import GatewayEnergyProperties


class GatewayEnergyTests(unittest.TestCase):

    def test_default_configuration(self):

        properties = GatewayEnergyProperties()

        self.assertTrue(
            properties.enabled
        )

        self.assertEqual(
            properties.opacity,
            0.25
        )

        self.assertEqual(
            properties.animation_speed,
            1.0
        )


    def test_disabled_energy_field(self):

        properties = GatewayEnergyProperties(
            enabled=False
        )

        self.assertFalse(
            properties.enabled
        )


    def test_zero_animation_speed(self):

        properties = GatewayEnergyProperties(
            animation_speed=0.0
        )

        self.assertEqual(
            properties.animation_speed,
            0.0
        )


    def test_invalid_negative_animation_speed(self):

        with self.assertRaises(ValueError):

            GatewayEnergyProperties(
                animation_speed=-1.0
            )


    def test_invalid_opacity(self):

        for opacity in (-0.1, 1.1):

            with self.subTest(opacity=opacity):

                with self.assertRaises(ValueError):

                    GatewayEnergyProperties(
                        opacity=opacity
                    )


    def test_invalid_scan_line_density(self):

        for density in (0, -1):

            with self.subTest(density=density):

                with self.assertRaises(ValueError):

                    GatewayEnergyProperties(
                        scan_line_density=density
                    )


    def test_invalid_scan_line_intensity(self):

        with self.assertRaises(ValueError):

            GatewayEnergyProperties(
                scan_line_intensity=1.5
            )


    def test_invalid_energy_band_intensity(self):

        with self.assertRaises(ValueError):

            GatewayEnergyProperties(
                energy_band_intensity=-0.5
            )


    def test_invalid_energy_band_width(self):

        for width in (0, -0.1, 0.6):

            with self.subTest(width=width):

                with self.assertRaises(ValueError):

                    GatewayEnergyProperties(
                        energy_band_width=width
                    )


    def test_invalid_edge_intensity(self):

        with self.assertRaises(ValueError):

            GatewayEnergyProperties(
                edge_intensity=1.5
            )


    def test_invalid_pulse_intensity(self):

        with self.assertRaises(ValueError):

            GatewayEnergyProperties(
                pulse_intensity=-0.1
            )


    def test_invalid_chevron_intensity(self):

        with self.assertRaises(ValueError):

            GatewayEnergyProperties(
                chevron_intensity=1.5
            )


    def test_non_finite_values(self):

        invalid_values = (
            float("nan"),
            float("inf"),
            float("-inf")
        )

        for value in invalid_values:

            with self.subTest(value=value):

                with self.assertRaises(ValueError):

                    GatewayEnergyProperties(
                        animation_speed=value
                    )


    def test_custom_configuration(self):

        properties = GatewayEnergyProperties(
            opacity=0.4,
            animation_speed=2.0,
            scan_line_density=48.0,
            energy_band_width=0.05,
            chevron_intensity=0.8
        )

        self.assertEqual(
            properties.opacity,
            0.4
        )

        self.assertEqual(
            properties.animation_speed,
            2.0
        )

        self.assertEqual(
            properties.scan_line_density,
            48.0
        )

        self.assertEqual(
            properties.energy_band_width,
            0.05
        )

        self.assertEqual(
            properties.chevron_intensity,
            0.8
        )


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )