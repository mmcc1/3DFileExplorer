import ctypes

import unittest

from ctypes import wintypes

from unittest.mock import Mock

from unittest.mock import patch

from models.drive_type import DriveType

from filesystem.windows_drive_api import WindowsDriveApi

from models.drive_volume_information import (
    DriveVolumeInformation
)

from models.drive_storage_information import (
    DriveStorageInformation
)


class WindowsDriveApiTests(unittest.TestCase):

    def setUp(self):

        self.kernel32 = Mock()

        self.api = WindowsDriveApi(
            kernel32=self.kernel32
        )


    def test_logical_drives_function_configuration(self):

        function = self.kernel32.GetLogicalDrives

        self.assertEqual(
            function.argtypes,
            []
        )

        self.assertIs(
            function.restype,
            wintypes.DWORD
        )


    def test_drive_type_function_configuration(self):

        function = self.kernel32.GetDriveTypeW

        self.assertEqual(
            function.argtypes,
            [wintypes.LPCWSTR]
        )

        self.assertIs(
            function.restype,
            wintypes.UINT
        )


    def test_single_drive(self):

        self.kernel32.GetLogicalDrives.return_value = (
            1 << 2
        )

        result = self.api.get_logical_drives()

        self.assertEqual(
            result,
            ("C",)
        )


    def test_multiple_drives(self):

        self.kernel32.GetLogicalDrives.return_value = (

            (1 << 2)

            | (1 << 3)

            | (1 << 4)
        )

        result = self.api.get_logical_drives()

        self.assertEqual(
            result,
            ("C", "D", "E")
        )


    def test_non_contiguous_drives(self):

        self.kernel32.GetLogicalDrives.return_value = (

            (1 << 0)

            | (1 << 2)

            | (1 << 25)
        )

        result = self.api.get_logical_drives()

        self.assertEqual(
            result,
            ("A", "C", "Z")
        )


    def test_all_drive_letters(self):

        self.kernel32.GetLogicalDrives.return_value = (

            (1 << 26)

            - 1
        )

        result = self.api.get_logical_drives()

        self.assertEqual(
            result,
            tuple("ABCDEFGHIJKLMNOPQRSTUVWXYZ")
        )


    def test_unused_bits_ignored(self):

        self.kernel32.GetLogicalDrives.return_value = (

            (1 << 2)

            | (1 << 31)
        )

        result = self.api.get_logical_drives()

        self.assertEqual(
            result,
            ("C",)
        )


    def test_logical_drive_discovery_failure(self):

        self.kernel32.GetLogicalDrives.return_value = 0

        exception = OSError(
            "Drive discovery failed."
        )

        with patch.object(
            ctypes,
            "get_last_error",
            return_value=5,
            create=True
        ):

            with patch.object(
                ctypes,
                "WinError",
                return_value=exception,
                create=True
            ) as error_factory:

                with self.assertRaises(OSError) as context:

                    self.api.get_logical_drives()

        self.assertIs(
            context.exception,
            exception
        )

        error_factory.assert_called_once_with(
            5
        )


    def test_all_native_drive_types(self):

        expected_types = {
            0: DriveType.UNKNOWN,
            1: DriveType.NO_ROOT_DIRECTORY,
            2: DriveType.REMOVABLE,
            3: DriveType.FIXED,
            4: DriveType.NETWORK,
            5: DriveType.OPTICAL,
            6: DriveType.RAM_DISK
        }

        for value, expected in expected_types.items():

            with self.subTest(value=value):

                self.kernel32.GetDriveTypeW.return_value = (
                    value
                )

                result = self.api.get_drive_type(
                    "C:\\"
                )

                self.assertIs(
                    result,
                    expected
                )


    def test_unrecognised_native_drive_type(self):

        self.kernel32.GetDriveTypeW.return_value = 999

        result = self.api.get_drive_type(
            "C:\\"
        )

        self.assertIs(
            result,
            DriveType.UNKNOWN
        )


    def test_root_path_passed_to_native_function(self):

        self.kernel32.GetDriveTypeW.return_value = 3

        self.api.get_drive_type(
            "D:\\"
        )

        self.kernel32.GetDriveTypeW.assert_called_once_with(
            "D:\\"
        )


    def test_native_library_loading(self):

        with patch(
            "filesystem.windows_drive_api.os.name",
            "nt"
        ):

            with patch.object(
                ctypes,
                "WinDLL",
                return_value=self.kernel32,
                create=True
            ) as library_factory:

                api = WindowsDriveApi()

        library_factory.assert_called_once_with(
            "kernel32",
            use_last_error=True
        )

        self.assertIs(
            api.kernel32,
            self.kernel32
        )


    def test_unsupported_platform(self):

        with patch(
            "filesystem.windows_drive_api.os.name",
            "posix"
        ):

            with self.assertRaises(OSError):

                WindowsDriveApi()


    def test_volume_function_configuration(self):

        function = self.kernel32.GetVolumeInformationW

        self.assertEqual(

            function.argtypes,

            [

                wintypes.LPCWSTR,

                wintypes.LPWSTR,

                wintypes.DWORD,

                ctypes.POINTER(wintypes.DWORD),

                ctypes.POINTER(wintypes.DWORD),

                ctypes.POINTER(wintypes.DWORD),

                wintypes.LPWSTR,

                wintypes.DWORD
            ]
        )

        self.assertIs(
            function.restype,
            wintypes.BOOL
        )


    def test_storage_function_configuration(self):

        function = self.kernel32.GetDiskFreeSpaceExW

        self.assertEqual(

            function.argtypes,

            [

                wintypes.LPCWSTR,

                ctypes.POINTER(ctypes.c_ulonglong),

                ctypes.POINTER(ctypes.c_ulonglong),

                ctypes.POINTER(ctypes.c_ulonglong)
            ]
        )

        self.assertIs(
            function.restype,
            wintypes.BOOL
        )


    def configure_volume_response(
        self,
        label="System",
        filesystem="NTFS"
    ):

        def native_function(

            root_path,

            volume_buffer,

            volume_buffer_length,

            serial_pointer,

            component_pointer,

            flags_pointer,

            filesystem_buffer,

            filesystem_buffer_length
        ):

            volume_buffer.value = label

            filesystem_buffer.value = filesystem

            ctypes.cast(

                serial_pointer,

                ctypes.POINTER(wintypes.DWORD)

            ).contents.value = 0x1234ABCD

            ctypes.cast(

                component_pointer,

                ctypes.POINTER(wintypes.DWORD)

            ).contents.value = 255

            ctypes.cast(

                flags_pointer,

                ctypes.POINTER(wintypes.DWORD)

            ).contents.value = 3

            return 1

        self.kernel32.GetVolumeInformationW.side_effect = (
            native_function
        )


    def configure_storage_response(

        self,

        total_bytes,

        total_free_bytes,

        available_free_bytes
    ):

        def native_function(

            root_path,

            available_pointer,

            total_pointer,

            free_pointer
        ):

            ctypes.cast(

                available_pointer,

                ctypes.POINTER(ctypes.c_ulonglong)

            ).contents.value = available_free_bytes

            ctypes.cast(

                total_pointer,

                ctypes.POINTER(ctypes.c_ulonglong)

            ).contents.value = total_bytes

            ctypes.cast(

                free_pointer,

                ctypes.POINTER(ctypes.c_ulonglong)

            ).contents.value = total_free_bytes

            return 1

        self.kernel32.GetDiskFreeSpaceExW.side_effect = (
            native_function
        )


    def test_volume_information_retrieval(self):

        self.configure_volume_response()

        information = self.api.get_volume_information(
            "C:\\"
        )

        self.assertIsInstance(
            information,
            DriveVolumeInformation
        )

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


    def test_volume_root_path(self):

        self.configure_volume_response()

        self.api.get_volume_information(
            "D:\\"
        )

        arguments = (
            self.kernel32.GetVolumeInformationW.call_args.args
        )

        self.assertEqual(
            arguments[0],
            "D:\\"
        )


    def test_volume_buffer_lengths(self):

        self.configure_volume_response()

        self.api.get_volume_information(
            "C:\\"
        )

        arguments = (
            self.kernel32.GetVolumeInformationW.call_args.args
        )

        self.assertEqual(
            len(arguments[1]),
            arguments[2]
        )

        self.assertEqual(
            len(arguments[6]),
            arguments[7]
        )


    def test_unicode_volume_information(self):

        self.configure_volume_response(
            label="Données"
        )

        information = self.api.get_volume_information(
            "C:\\"
        )

        self.assertEqual(
            information.volume_label,
            "Données"
        )


    def test_empty_volume_label(self):

        self.configure_volume_response(
            label=""
        )

        information = self.api.get_volume_information(
            "C:\\"
        )

        self.assertEqual(
            information.volume_label,
            ""
        )


    def test_volume_information_failure(self):

        self.kernel32.GetVolumeInformationW.return_value = 0

        exception = OSError(
            "Volume information failed."
        )

        with patch.object(

            ctypes,

            "get_last_error",

            return_value=21,

            create=True
        ):

            with patch.object(

                ctypes,

                "WinError",

                return_value=exception,

                create=True

            ) as error_factory:

                with self.assertRaises(OSError) as context:

                    self.api.get_volume_information(
                        "E:\\"
                    )

        self.assertIs(
            context.exception,
            exception
        )

        error_factory.assert_called_once_with(
            21
        )


    def test_storage_information_retrieval(self):

        self.configure_storage_response(

            total_bytes=1000,

            total_free_bytes=400,

            available_free_bytes=300
        )

        information = self.api.get_storage_information(
            "C:\\"
        )

        self.assertIsInstance(
            information,
            DriveStorageInformation
        )

        self.assertEqual(
            information.total_bytes,
            1000
        )

        self.assertEqual(
            information.total_free_bytes,
            400
        )

        self.assertEqual(
            information.available_free_bytes,
            300
        )


    def test_storage_root_path(self):

        self.configure_storage_response(

            total_bytes=1000,

            total_free_bytes=400,

            available_free_bytes=300
        )

        self.api.get_storage_information(
            "D:\\"
        )

        arguments = (
            self.kernel32.GetDiskFreeSpaceExW.call_args.args
        )

        self.assertEqual(
            arguments[0],
            "D:\\"
        )


    def test_large_storage_values(self):

        total_bytes = 16 * 1024 ** 4

        total_free_bytes = 8 * 1024 ** 4

        available_free_bytes = 4 * 1024 ** 4

        self.configure_storage_response(

            total_bytes=total_bytes,

            total_free_bytes=total_free_bytes,

            available_free_bytes=available_free_bytes
        )

        information = self.api.get_storage_information(
            "C:\\"
        )

        self.assertEqual(
            information.total_bytes,
            total_bytes
        )

        self.assertEqual(
            information.total_free_bytes,
            total_free_bytes
        )

        self.assertEqual(
            information.available_free_bytes,
            available_free_bytes
        )


    def test_storage_information_failure(self):

        self.kernel32.GetDiskFreeSpaceExW.return_value = 0

        exception = OSError(
            "Storage information failed."
        )

        with patch.object(

            ctypes,

            "get_last_error",

            return_value=5,

            create=True
        ):

            with patch.object(

                ctypes,

                "WinError",

                return_value=exception,

                create=True

            ) as error_factory:

                with self.assertRaises(OSError) as context:

                    self.api.get_storage_information(
                        "C:\\"
                    )

        self.assertIs(
            context.exception,
            exception
        )

        error_factory.assert_called_once_with(
            5
        )


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )