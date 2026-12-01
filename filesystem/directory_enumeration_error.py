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

class DirectoryEnumerationError(Exception):

    def __init__(
        self,
        directory_path,
        original_exception
    ):

        self.directory_path = str(
            directory_path
        )

        self.original_exception = (
            original_exception
        )

        self.error_number = getattr(
            original_exception,
            "errno",
            None
        )

        self.windows_error = getattr(
            original_exception,
            "winerror",
            None
        )

        message = (
            f"Unable to enumerate directory "
            f"'{self.directory_path}': "
            f"{original_exception}"
        )

        super().__init__(
            message
        )