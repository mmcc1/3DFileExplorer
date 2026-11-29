from enum import Enum


class FilesystemEntryType(Enum):

    FILE = "file"

    DIRECTORY = "directory"

    FILE_SYMBOLIC_LINK = "file_symbolic_link"

    DIRECTORY_SYMBOLIC_LINK = "directory_symbolic_link"

    JUNCTION = "junction"

    OTHER_REPARSE_POINT = "other_reparse_point"

    UNKNOWN = "unknown"


    @property
    def is_symbolic_link(self):

        return self in (

            FilesystemEntryType.FILE_SYMBOLIC_LINK,

            FilesystemEntryType.DIRECTORY_SYMBOLIC_LINK
        )


    @property
    def is_directory(self):

        return self in (

            FilesystemEntryType.DIRECTORY,

            FilesystemEntryType.DIRECTORY_SYMBOLIC_LINK,

            FilesystemEntryType.JUNCTION
        )


    @property
    def is_file(self):

        return self in (

            FilesystemEntryType.FILE,

            FilesystemEntryType.FILE_SYMBOLIC_LINK
        )