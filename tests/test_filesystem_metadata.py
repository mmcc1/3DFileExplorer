import errno
import unittest

from dataclasses import FrozenInstanceError

from datetime import datetime

from models.file_metadata import FileMetadata

from models.directory_metadata import DirectoryMetadata

from models.directory_snapshot import DirectorySnapshot

from models.filesystem_entry_type import FilesystemEntryType

from models.filesystem_warning import FilesystemWarning


class FilesystemMetadataTests(unittest.TestCase):

    def setUp(self):

        self.timestamp = datetime(
            2026,
            11,
            28,
            10,
            0
        )


    def create_file(
        self,
        name="README.txt",
        size_bytes=1024
    ):

        metadata = FileMetadata(
            name=name,
            size_bytes=size_bytes,
            created_at=self.timestamp,
            modified_at=self.timestamp,
            absolute_path=(
                f"C:\\Projects\\Example\\{name}"
            )
        )

        return metadata


    def create_directory(
        self,
        name="Documents",
        entry_type=FilesystemEntryType.DIRECTORY
    ):

        metadata = DirectoryMetadata(
            name=name,
            absolute_path=(
                f"C:\\Projects\\Example\\{name}"
            ),
            created_at=self.timestamp,
            modified_at=self.timestamp,
            entry_type=entry_type
        )

        return metadata


    def create_warning(self):

        warning = FilesystemWarning(
            path=r"C:\Projects\Example\missing.txt",
            operation="stat",
            message="File not found.",
            error_number=errno.ENOENT,
            windows_error=2
        )

        return warning


    def create_snapshot(
        self,
        files=(),
        directories=(),
        warnings=()
    ):

        snapshot = DirectorySnapshot(
            directory_path=r"C:\Projects\Example",
            parent_path=r"C:\Projects",
            enumerated_at=self.timestamp,
            files=files,
            directories=directories,
            warnings=warnings
        )

        return snapshot


    def test_existing_file_metadata_compatibility(self):

        metadata = FileMetadata(
            name="README.txt",
            size_bytes=1024,
            created_at=self.timestamp,
            modified_at=self.timestamp
        )

        self.assertIsNone(
            metadata.absolute_path
        )

        self.assertIsNone(
            metadata.file_attributes
        )

        self.assertIsNone(
            metadata.reparse_tag
        )

        self.assertEqual(
            metadata.entry_type,
            FilesystemEntryType.FILE
        )

        self.assertEqual(
            metadata.extension,
            "TXT"
        )

        self.assertEqual(
            metadata.formatted_size,
            "1.0 KiB"
        )


    def test_extended_file_metadata(self):

        metadata = FileMetadata(
            name="example.txt",
            size_bytes=2048,
            created_at=self.timestamp,
            modified_at=self.timestamp,
            absolute_path=r"C:\Projects\example.txt",
            entry_type=FilesystemEntryType.FILE,
            file_attributes=32
        )

        self.assertEqual(
            metadata.absolute_path,
            r"C:\Projects\example.txt"
        )

        self.assertEqual(
            metadata.file_attributes,
            32
        )


    def test_file_symbolic_link_metadata(self):

        metadata = FileMetadata(
            name="link.txt",
            size_bytes=0,
            created_at=self.timestamp,
            modified_at=self.timestamp,
            absolute_path=r"C:\Projects\link.txt",
            entry_type=FilesystemEntryType.FILE_SYMBOLIC_LINK,
            file_attributes=1024,
            reparse_tag=0xA000000C
        )

        self.assertTrue(
            metadata.entry_type.is_symbolic_link
        )

        self.assertEqual(
            metadata.reparse_tag,
            0xA000000C
        )


    def test_directory_metadata(self):

        metadata = self.create_directory()

        self.assertEqual(
            metadata.name,
            "Documents"
        )

        self.assertEqual(
            metadata.absolute_path,
            r"C:\Projects\Example\Documents"
        )

        self.assertEqual(
            metadata.entry_type,
            FilesystemEntryType.DIRECTORY
        )


    def test_directory_symbolic_link(self):

        metadata = self.create_directory(
            name="LinkedDirectory",
            entry_type=FilesystemEntryType.DIRECTORY_SYMBOLIC_LINK
        )

        self.assertTrue(
            metadata.entry_type.is_symbolic_link
        )

        self.assertTrue(
            metadata.entry_type.is_directory
        )


    def test_directory_junction(self):

        metadata = DirectoryMetadata(
            name="Archive",
            absolute_path=r"C:\Projects\Archive",
            created_at=self.timestamp,
            modified_at=self.timestamp,
            entry_type=FilesystemEntryType.JUNCTION,
            file_attributes=1040,
            reparse_tag=0xA0000003
        )

        self.assertTrue(
            metadata.entry_type.is_directory
        )

        self.assertFalse(
            metadata.entry_type.is_symbolic_link
        )

        self.assertEqual(
            metadata.reparse_tag,
            0xA0000003
        )


    def test_directory_other_reparse_point(self):

        metadata = self.create_directory(
            entry_type=FilesystemEntryType.OTHER_REPARSE_POINT
        )

        self.assertEqual(
            metadata.entry_type,
            FilesystemEntryType.OTHER_REPARSE_POINT
        )


    def test_directory_unknown_entry_type(self):

        metadata = self.create_directory(
            entry_type=FilesystemEntryType.UNKNOWN
        )

        self.assertEqual(
            metadata.entry_type,
            FilesystemEntryType.UNKNOWN
        )


    def test_invalid_directory_name(self):

        with self.assertRaises(ValueError):

            self.create_directory(
                name=""
            )


    def test_invalid_directory_path(self):

        with self.assertRaises(ValueError):

            DirectoryMetadata(
                name="Documents",
                absolute_path="",
                created_at=self.timestamp,
                modified_at=self.timestamp
            )


    def test_invalid_directory_entry_type(self):

        with self.assertRaises(ValueError):

            self.create_directory(
                entry_type="directory"
            )


    def test_directory_rejects_file_types(self):

        entry_types = (

            FilesystemEntryType.FILE,

            FilesystemEntryType.FILE_SYMBOLIC_LINK
        )

        for entry_type in entry_types:

            with self.subTest(entry_type=entry_type):

                with self.assertRaises(ValueError):

                    self.create_directory(
                        entry_type=entry_type
                    )


    def test_entry_type_classifications(self):

        classifications = (

            (
                FilesystemEntryType.FILE,
                True,
                False,
                False
            ),

            (
                FilesystemEntryType.DIRECTORY,
                False,
                True,
                False
            ),

            (
                FilesystemEntryType.FILE_SYMBOLIC_LINK,
                True,
                False,
                True
            ),

            (
                FilesystemEntryType.DIRECTORY_SYMBOLIC_LINK,
                False,
                True,
                True
            ),

            (
                FilesystemEntryType.JUNCTION,
                False,
                True,
                False
            ),

            (
                FilesystemEntryType.OTHER_REPARSE_POINT,
                False,
                False,
                False
            ),

            (
                FilesystemEntryType.UNKNOWN,
                False,
                False,
                False
            )
        )

        for classification in classifications:

            entry_type, is_file, is_directory, is_link = (
                classification
            )

            with self.subTest(entry_type=entry_type):

                self.assertEqual(
                    entry_type.is_file,
                    is_file
                )

                self.assertEqual(
                    entry_type.is_directory,
                    is_directory
                )

                self.assertEqual(
                    entry_type.is_symbolic_link,
                    is_link
                )


    def test_filesystem_warning(self):

        warning = self.create_warning()

        self.assertEqual(
            warning.operation,
            "stat"
        )

        self.assertEqual(
            warning.error_number,
            errno.ENOENT
        )

        self.assertEqual(
            warning.windows_error,
            2
        )


    def test_warning_from_exception(self):

        exception = FileNotFoundError(
            errno.ENOENT,
            "File not found.",
            r"C:\Projects\missing.txt"
        )

        warning = FilesystemWarning.from_exception(
            path=r"C:\Projects\missing.txt",
            operation="stat",
            exception=exception
        )

        self.assertEqual(
            warning.path,
            r"C:\Projects\missing.txt"
        )

        self.assertEqual(
            warning.operation,
            "stat"
        )

        self.assertEqual(
            warning.error_number,
            errno.ENOENT
        )

        self.assertIn(
            "File not found.",
            warning.message
        )


    def test_warning_from_windows_exception(self):

        exception = PermissionError(
            errno.EACCES,
            "Access denied."
        )

        exception.winerror = 5

        warning = FilesystemWarning.from_exception(
            path=r"C:\Projects\protected.txt",
            operation="stat",
            exception=exception
        )

        self.assertEqual(
            warning.error_number,
            errno.EACCES
        )

        self.assertEqual(
            warning.windows_error,
            5
        )


    def test_warning_rejects_non_filesystem_exception(self):

        with self.assertRaises(TypeError):

            FilesystemWarning.from_exception(
                path=r"C:\Projects\example.txt",
                operation="stat",
                exception=ValueError("Invalid value.")
            )


    def test_invalid_warning_properties(self):

        properties = {

            "path": r"C:\Projects\example.txt",

            "operation": "stat",

            "message": "Access denied."
        }

        for name in properties:

            with self.subTest(property=name):

                invalid_properties = properties.copy()

                invalid_properties[name] = ""

                with self.assertRaises(ValueError):

                    FilesystemWarning(
                        **invalid_properties
                    )


    def test_empty_snapshot(self):

        snapshot = self.create_snapshot()

        self.assertTrue(
            snapshot.is_empty
        )

        self.assertEqual(
            snapshot.entry_count,
            0
        )

        self.assertFalse(
            snapshot.has_warnings
        )

        self.assertEqual(
            snapshot.total_file_size_bytes,
            0
        )


    def test_snapshot_file_count(self):

        files = (

            self.create_file("first.txt"),

            self.create_file("second.txt"),

            self.create_file("third.txt")
        )

        snapshot = self.create_snapshot(
            files=files
        )

        self.assertEqual(
            snapshot.file_count,
            3
        )


    def test_snapshot_directory_count(self):

        directories = (

            self.create_directory("Documents"),

            self.create_directory("Images")
        )

        snapshot = self.create_snapshot(
            directories=directories
        )

        self.assertEqual(
            snapshot.directory_count,
            2
        )


    def test_snapshot_entry_count(self):

        snapshot = self.create_snapshot(
            files=(self.create_file(),),
            directories=(self.create_directory(),)
        )

        self.assertEqual(
            snapshot.entry_count,
            2
        )

        self.assertFalse(
            snapshot.is_empty
        )


    def test_snapshot_total_file_size(self):

        files = (

            self.create_file(
                name="first.txt",
                size_bytes=1024
            ),

            self.create_file(
                name="second.txt",
                size_bytes=2048
            ),

            self.create_file(
                name="third.txt",
                size_bytes=4096
            )
        )

        snapshot = self.create_snapshot(
            files=files,
            directories=(self.create_directory(),)
        )

        self.assertEqual(
            snapshot.total_file_size_bytes,
            7168
        )


    def test_snapshot_warnings(self):

        snapshot = self.create_snapshot(
            warnings=(self.create_warning(),)
        )

        self.assertTrue(
            snapshot.has_warnings
        )

        self.assertEqual(
            snapshot.warning_count,
            1
        )

        self.assertEqual(
            snapshot.entry_count,
            0
        )

        self.assertTrue(
            snapshot.is_empty
        )


    def test_snapshot_parent(self):

        snapshot = self.create_snapshot()

        self.assertTrue(
            snapshot.has_parent
        )

        self.assertFalse(
            snapshot.is_root
        )

        self.assertEqual(
            snapshot.parent_path,
            r"C:\Projects"
        )


    def test_root_snapshot(self):

        snapshot = DirectorySnapshot(
            directory_path="C:\\",
            parent_path=None,
            enumerated_at=self.timestamp
        )

        self.assertTrue(
            snapshot.is_root
        )

        self.assertFalse(
            snapshot.has_parent
        )


    def test_snapshot_timestamp(self):

        snapshot = self.create_snapshot()

        self.assertEqual(
            snapshot.enumerated_at,
            self.timestamp
        )


    def test_snapshot_collection_conversion(self):

        files = [
            self.create_file()
        ]

        directories = [
            self.create_directory()
        ]

        warnings = [
            self.create_warning()
        ]

        snapshot = self.create_snapshot(
            files=files,
            directories=directories,
            warnings=warnings
        )

        self.assertIsInstance(
            snapshot.files,
            tuple
        )

        self.assertIsInstance(
            snapshot.directories,
            tuple
        )

        self.assertIsInstance(
            snapshot.warnings,
            tuple
        )

        files.clear()

        directories.clear()

        warnings.clear()

        self.assertEqual(
            snapshot.file_count,
            1
        )

        self.assertEqual(
            snapshot.directory_count,
            1
        )

        self.assertEqual(
            snapshot.warning_count,
            1
        )


    def test_snapshot_immutability(self):

        snapshot = self.create_snapshot()

        with self.assertRaises(FrozenInstanceError):

            snapshot.directory_path = r"D:\Projects"


    def test_metadata_immutability(self):

        file_metadata = self.create_file()

        directory_metadata = self.create_directory()

        warning = self.create_warning()

        with self.assertRaises(FrozenInstanceError):

            file_metadata.name = "modified.txt"

        with self.assertRaises(FrozenInstanceError):

            directory_metadata.name = "Modified"

        with self.assertRaises(FrozenInstanceError):

            warning.message = "Modified warning."


    def test_invalid_snapshot_directory_path(self):

        with self.assertRaises(ValueError):

            DirectorySnapshot(
                directory_path="",
                parent_path=None,
                enumerated_at=self.timestamp
            )


    def test_invalid_snapshot_parent_path(self):

        with self.assertRaises(ValueError):

            DirectorySnapshot(
                directory_path=r"C:\Projects",
                parent_path="",
                enumerated_at=self.timestamp
            )


    def test_invalid_snapshot_timestamp(self):

        with self.assertRaises(ValueError):

            DirectorySnapshot(
                directory_path=r"C:\Projects",
                parent_path="C:\\",
                enumerated_at=None
            )


    def test_invalid_snapshot_file_metadata(self):

        with self.assertRaises(TypeError):

            self.create_snapshot(
                files=(self.create_directory(),)
            )


    def test_invalid_snapshot_directory_metadata(self):

        with self.assertRaises(TypeError):

            self.create_snapshot(
                directories=(self.create_file(),)
            )


    def test_invalid_snapshot_warning(self):

        with self.assertRaises(TypeError):

            self.create_snapshot(
                warnings=("Invalid warning",)
            )


    def test_unicode_metadata(self):

        file_metadata = self.create_file(
            name="研究報告.pdf"
        )

        directory_metadata = self.create_directory(
            name="資料"
        )

        snapshot = self.create_snapshot(
            files=(file_metadata,),
            directories=(directory_metadata,)
        )

        self.assertEqual(
            snapshot.files[0].name,
            "研究報告.pdf"
        )

        self.assertEqual(
            snapshot.directories[0].name,
            "資料"
        )

        self.assertEqual(
            snapshot.files[0].extension,
            "PDF"
        )


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )