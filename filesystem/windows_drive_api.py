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

import ctypes

import os

from ctypes import wintypes

from models.drive_type import DriveType

from models.drive_volume_information import (
    DriveVolumeInformation
)

from models.drive_storage_information import (
    DriveStorageInformation
)


class WindowsDriveApi:

    def __init__(
        self,
        kernel32=None
    ):

        if kernel32 is None:

            if os.name != "nt":

                raise OSError(
                    "Windows drive enumeration "
                    "requires Windows."
                )

            kernel32 = ctypes.WinDLL(
                "kernel32",
                use_last_error=True
            )

        self.kernel32 = kernel32

        self.configure_functions()


    def configure_functions(self):

        self.kernel32.GetLogicalDrives.argtypes = []

        self.kernel32.GetLogicalDrives.restype = (
            wintypes.DWORD
        )

        self.kernel32.GetDriveTypeW.argtypes = [
            wintypes.LPCWSTR
        ]

        self.kernel32.GetDriveTypeW.restype = (
            wintypes.UINT
        )

        self.kernel32.GetVolumeInformationW.argtypes = [

            wintypes.LPCWSTR,

            wintypes.LPWSTR,

            wintypes.DWORD,

            ctypes.POINTER(wintypes.DWORD),

            ctypes.POINTER(wintypes.DWORD),

            ctypes.POINTER(wintypes.DWORD),

            wintypes.LPWSTR,

            wintypes.DWORD
        ]

        self.kernel32.GetVolumeInformationW.restype = (
            wintypes.BOOL
        )

        self.kernel32.GetDiskFreeSpaceExW.argtypes = [

            wintypes.LPCWSTR,

            ctypes.POINTER(ctypes.c_ulonglong),

            ctypes.POINTER(ctypes.c_ulonglong),

            ctypes.POINTER(ctypes.c_ulonglong)
        ]

        self.kernel32.GetDiskFreeSpaceExW.restype = (
            wintypes.BOOL
        )


    def get_logical_drives(self):

        bitmask = self.kernel32.GetLogicalDrives()

        if bitmask == 0:

            error_number = ctypes.get_last_error()

            raise ctypes.WinError(
                error_number
            )

        letters = []

        for index in range(26):

            mask = 1 << index

            if bitmask & mask:

                letter = chr(
                    ord("A") + index
                )

                letters.append(
                    letter
                )

        return tuple(
            letters
        )


    def get_drive_type(
        self,
        root_path
    ):

        result = self.kernel32.GetDriveTypeW(
            root_path
        )

        drive_types = {
            0: DriveType.UNKNOWN,
            1: DriveType.NO_ROOT_DIRECTORY,
            2: DriveType.REMOVABLE,
            3: DriveType.FIXED,
            4: DriveType.NETWORK,
            5: DriveType.OPTICAL,
            6: DriveType.RAM_DISK
        }

        drive_type = drive_types.get(
            result,
            DriveType.UNKNOWN
        )

        return drive_type

    def get_volume_information(
        self,
        root_path
    ):

        buffer_length = 261

        volume_label = ctypes.create_unicode_buffer(
            buffer_length
        )

        filesystem_name = ctypes.create_unicode_buffer(
            buffer_length
        )

        serial_number = wintypes.DWORD()

        maximum_component_length = wintypes.DWORD()

        filesystem_flags = wintypes.DWORD()

        # Windows reports caller-relative capacity and
        # available free space, alongside volume-wide
        # free space. These values may differ when disk
        # quotas restrict the calling user.

        result = self.kernel32.GetVolumeInformationW(

            root_path,

            volume_label,

            buffer_length,

            ctypes.byref(serial_number),

            ctypes.byref(maximum_component_length),

            ctypes.byref(filesystem_flags),

            filesystem_name,

            buffer_length
        )

        if not result:

            error_number = ctypes.get_last_error()

            raise ctypes.WinError(
                error_number
            )

        information = DriveVolumeInformation(

            volume_label=volume_label.value,

            filesystem_name=filesystem_name.value,

            serial_number=serial_number.value,

            maximum_component_length=(
                maximum_component_length.value
            ),

            filesystem_flags=filesystem_flags.value
        )

        return information


    def get_storage_information(
        self,
        root_path
    ):

        available_free_bytes = ctypes.c_ulonglong()

        total_bytes = ctypes.c_ulonglong()

        total_free_bytes = ctypes.c_ulonglong()

        result = self.kernel32.GetDiskFreeSpaceExW(

            root_path,

            ctypes.byref(available_free_bytes),

            ctypes.byref(total_bytes),

            ctypes.byref(total_free_bytes)
        )

        if not result:

            error_number = ctypes.get_last_error()

            raise ctypes.WinError(
                error_number
            )

        information = DriveStorageInformation(

            total_bytes=total_bytes.value,

            total_free_bytes=total_free_bytes.value,

            available_free_bytes=(
                available_free_bytes.value
            )
        )

        return information