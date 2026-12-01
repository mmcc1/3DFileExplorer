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

from dataclasses import dataclass


@dataclass(frozen=True)
class FilesystemWarning:

    path: str

    operation: str

    message: str

    error_number: int | None = None

    windows_error: int | None = None


    def __post_init__(self):

        if not isinstance(
            self.path,
            str
        ) or not self.path.strip():

            raise ValueError(
                "Warning path cannot be empty."
            )

        if not isinstance(
            self.operation,
            str
        ) or not self.operation.strip():

            raise ValueError(
                "Warning operation cannot be empty."
            )

        if not isinstance(
            self.message,
            str
        ) or not self.message.strip():

            raise ValueError(
                "Warning message cannot be empty."
            )


    @classmethod
    def from_exception(
        cls,
        path,
        operation,
        exception
    ):

        if not isinstance(
            exception,
            OSError
        ):

            raise TypeError(
                "Expected a filesystem exception."
            )

        warning = cls(
            path=str(path),
            operation=operation,
            message=str(exception),
            error_number=exception.errno,
            windows_error=getattr(
                exception,
                "winerror",
                None
            )
        )

        return warning