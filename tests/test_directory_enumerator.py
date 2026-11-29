import errno
import os
import stat
import unittest

from datetime import datetime

from pathlib import Path

from tempfile import TemporaryDirectory

from types import SimpleNamespace

from unittest.mock import Mock
from unittest.mock import patch

from filesystem.directory_enumerator import DirectoryEnumerator

from filesystem.directory_enumeration_error import (
    DirectoryEnumerationError
)

from models.filesystem_entry_type import FilesystemEntryType


class DirectoryEnumeratorTests(unittest.TestCase):

    def setUp(self):

        self.temporary_directory = TemporaryDirectory()

        self.addCleanup(
            self.temporary_directory.cleanup
        )

        self.root = Path(
            self.temporary_directory.name
        )

        self.enumerator = DirectoryEnumerator()


    def create_file(
        self,
        name,
        size_bytes=1024
    ):

        path = self.root / name

        path.write_bytes(
            b"x" * size_bytes
        )

        return path


    def create_directory(
        self,
        name
    ):

        path = self.root / name

        path.mkdir()

        return path


    def create_stat_result(
        self,
        mode,
        attributes=None,
        reparse_tag=None
    ):

        result = SimpleNamespace(
            st_mode=mode,
            st_size=1024,
            st_birthtime=1700000000.0,
            st_ctime=1700000000.0,
            st_mtime=1700000100.0
        )

        if attributes is not None:

            result.st_file_attributes = (
                attributes
            )

        if reparse_tag is not None:

            result.st_reparse_tag = (
                reparse_tag
            )

        return result


    def create_mock_entry(
        self,
        name,
        entry_stat
    ):

        entry = Mock()

        entry.name = name

        entry.path = str(
            self.root / name
        )

        entry.stat.return_value = (
            entry_stat
        )

        return entry


    def process_mock_entry(
        self,
        entry
    ):

        files = []

        directories = []

        warnings = []

        self.enumerator.process_entry(
            entry=entry,
            files=files,
            directories=directories,
            warnings=warnings
        )

        return (

            files,

            directories,

            warnings
        )


    def test_empty_directory(self):

        snapshot = self.enumerator.enumerate(
            self.root
        )

        self.assertTrue(
            snapshot.is_empty
        )

        self.assertFalse(
            snapshot.has_warnings
        )


    def test_single_file(self):

        self.create_file(
            "README.txt"
        )

        snapshot = self.enumerator.enumerate(
            self.root
        )

        self.assertEqual(
            snapshot.file_count,
            1
        )

        self.assertEqual(
            snapshot.files[0].name,
            "README.txt"
        )


    def test_multiple_files(self):

        self.create_file("first.txt")

        self.create_file("second.txt")

        self.create_file("third.txt")

        snapshot = self.enumerator.enumerate(
            self.root
        )

        self.assertEqual(
            snapshot.file_count,
            3
        )


    def test_file_size(self):

        self.create_file(
            "example.bin",
            size_bytes=4096
        )

        snapshot = self.enumerator.enumerate(
            self.root
        )

        self.assertEqual(
            snapshot.files[0].size_bytes,
            4096
        )


    def test_empty_file(self):

        self.create_file(
            "empty.txt",
            size_bytes=0
        )

        snapshot = self.enumerator.enumerate(
            self.root
        )

        self.assertEqual(
            snapshot.files[0].size_bytes,
            0
        )


    def test_total_file_size(self):

        self.create_file("first.txt", 1024)

        self.create_file("second.txt", 2048)

        self.create_file("third.txt", 4096)

        snapshot = self.enumerator.enumerate(
            self.root
        )

        self.assertEqual(
            snapshot.total_file_size_bytes,
            7168
        )


    def test_single_directory(self):

        self.create_directory(
            "Documents"
        )

        snapshot = self.enumerator.enumerate(
            self.root
        )

        self.assertEqual(
            snapshot.directory_count,
            1
        )

        self.assertEqual(
            snapshot.directories[0].name,
            "Documents"
        )


    def test_mixed_entries(self):

        self.create_file("README.txt")

        self.create_file("application.py")

        self.create_directory("Documents")

        self.create_directory("Images")

        snapshot = self.enumerator.enumerate(
            self.root
        )

        self.assertEqual(
            snapshot.file_count,
            2
        )

        self.assertEqual(
            snapshot.directory_count,
            2
        )

        self.assertEqual(
            snapshot.entry_count,
            4
        )


    def test_non_recursive_enumeration(self):

        child = self.create_directory(
            "Documents"
        )

        nested_file = child / "report.pdf"

        nested_file.write_bytes(
            b"test"
        )

        nested_directory = child / "Archive"

        nested_directory.mkdir()

        snapshot = self.enumerator.enumerate(
            self.root
        )

        self.assertEqual(
            snapshot.file_count,
            0
        )

        self.assertEqual(
            snapshot.directory_count,
            1
        )

        self.assertEqual(
            snapshot.directories[0].name,
            "Documents"
        )


    def test_absolute_file_path(self):

        path = self.create_file(
            "README.txt"
        )

        snapshot = self.enumerator.enumerate(
            self.root
        )

        self.assertEqual(
            Path(snapshot.files[0].absolute_path),
            path.absolute()
        )


    def test_absolute_directory_path(self):

        path = self.create_directory(
            "Documents"
        )

        snapshot = self.enumerator.enumerate(
            self.root
        )

        self.assertEqual(
            Path(snapshot.directories[0].absolute_path),
            path.absolute()
        )


    def test_snapshot_directory_path(self):

        snapshot = self.enumerator.enumerate(
            self.root
        )

        self.assertEqual(
            Path(snapshot.directory_path),
            self.root.absolute()
        )


    def test_parent_path(self):

        snapshot = self.enumerator.enumerate(
            self.root
        )

        self.assertEqual(
            Path(snapshot.parent_path),
            self.root.absolute().parent
        )


    def test_root_parent_path(self):

        root = Path(
            self.root.anchor
        )

        parent = self.enumerator.get_parent_path(
            root
        )

        self.assertIsNone(
            parent
        )


    def test_relative_path(self):

        relative_path = os.path.relpath(
            self.root,
            Path.cwd()
        )

        snapshot = self.enumerator.enumerate(
            relative_path
        )

        self.assertEqual(
            Path(snapshot.directory_path),
            self.root.absolute()
        )


    def test_unicode_file_name(self):

        name = "研究報告.pdf"

        self.create_file(
            name
        )

        snapshot = self.enumerator.enumerate(
            self.root
        )

        self.assertEqual(
            snapshot.files[0].name,
            name
        )


    def test_unicode_directory_name(self):

        name = "資料"

        self.create_directory(
            name
        )

        snapshot = self.enumerator.enumerate(
            self.root
        )

        self.assertEqual(
            snapshot.directories[0].name,
            name
        )


    def test_file_sorting(self):

        names = (

            "zebra.txt",

            "Apple.txt",

            "banana.txt"
        )

        for name in names:

            self.create_file(
                name
            )

        snapshot = self.enumerator.enumerate(
            self.root
        )

        actual_names = [

            metadata.name

            for metadata in snapshot.files
        ]

        self.assertEqual(
            actual_names,
            [
                "Apple.txt",
                "banana.txt",
                "zebra.txt"
            ]
        )


    def test_directory_sorting(self):

        names = (

            "Zebra",

            "Apple",

            "banana"
        )

        for name in names:

            self.create_directory(
                name
            )

        snapshot = self.enumerator.enumerate(
            self.root
        )

        actual_names = [

            metadata.name

            for metadata in snapshot.directories
        ]

        self.assertEqual(
            actual_names,
            [
                "Apple",
                "banana",
                "Zebra"
            ]
        )


    def test_file_timestamps(self):

        path = self.create_file(
            "example.txt"
        )

        entry_stat = path.stat()

        snapshot = self.enumerator.enumerate(
            self.root
        )

        metadata = snapshot.files[0]

        creation_timestamp = getattr(
            entry_stat,
            "st_birthtime",
            entry_stat.st_ctime
        )

        self.assertEqual(
            metadata.created_at,
            datetime.fromtimestamp(
                creation_timestamp
            )
        )

        self.assertEqual(
            metadata.modified_at,
            datetime.fromtimestamp(
                entry_stat.st_mtime
            )
        )


    def test_snapshot_timestamp(self):

        before = datetime.now()

        snapshot = self.enumerator.enumerate(
            self.root
        )

        after = datetime.now()

        self.assertGreaterEqual(
            snapshot.enumerated_at,
            before
        )

        self.assertLessEqual(
            snapshot.enumerated_at,
            after
        )


    def test_missing_directory(self):

        missing = self.root / "Missing"

        with self.assertRaises(
            DirectoryEnumerationError
        ) as context:

            self.enumerator.enumerate(
                missing
            )

        self.assertEqual(
            Path(context.exception.directory_path),
            missing.absolute()
        )

        self.assertIsInstance(
            context.exception.original_exception,
            OSError
        )


    def test_file_as_directory(self):

        path = self.create_file(
            "example.txt"
        )

        with self.assertRaises(
            DirectoryEnumerationError
        ):

            self.enumerator.enumerate(
                path
            )


    def test_empty_path(self):

        with self.assertRaises(ValueError):

            self.enumerator.enumerate(
                ""
            )


    def test_directory_access_denied(self):

        exception = PermissionError(
            errno.EACCES,
            "Access denied."
        )

        with patch(
            "filesystem.directory_enumerator.os.scandir",
            side_effect=exception
        ):

            with self.assertRaises(
                DirectoryEnumerationError
            ) as context:

                self.enumerator.enumerate(
                    self.root
                )

        self.assertEqual(
            context.exception.error_number,
            errno.EACCES
        )


    def test_entry_access_denied(self):

        entry = Mock()

        entry.path = str(
            self.root / "protected.txt"
        )

        entry.stat.side_effect = PermissionError(
            errno.EACCES,
            "Access denied."
        )

        files, directories, warnings = (
            self.process_mock_entry(entry)
        )

        self.assertEqual(
            len(files),
            0
        )

        self.assertEqual(
            len(directories),
            0
        )

        self.assertEqual(
            len(warnings),
            1
        )

        self.assertEqual(
            warnings[0].operation,
            "stat"
        )

        self.assertEqual(
            warnings[0].error_number,
            errno.EACCES
        )


    def test_disappearing_entry(self):

        entry = Mock()

        entry.path = str(
            self.root / "missing.txt"
        )

        entry.stat.side_effect = FileNotFoundError(
            errno.ENOENT,
            "File not found."
        )

        files, directories, warnings = (
            self.process_mock_entry(entry)
        )

        self.assertEqual(
            len(files),
            0
        )

        self.assertEqual(
            len(directories),
            0
        )

        self.assertEqual(
            len(warnings),
            1
        )

        self.assertEqual(
            warnings[0].error_number,
            errno.ENOENT
        )


    def test_stat_does_not_follow_links(self):

        entry_stat = self.create_stat_result(
            mode=stat.S_IFREG
        )

        entry = self.create_mock_entry(
            "example.txt",
            entry_stat
        )

        self.process_mock_entry(
            entry
        )

        entry.stat.assert_called_once_with(
            follow_symlinks=False
        )


    def test_regular_file_classification(self):

        entry_stat = self.create_stat_result(
            mode=stat.S_IFREG,
            attributes=stat.FILE_ATTRIBUTE_ARCHIVE
        )

        entry_type = self.enumerator.classify_entry(
            entry_stat
        )

        self.assertEqual(
            entry_type,
            FilesystemEntryType.FILE
        )


    def test_regular_directory_classification(self):

        entry_stat = self.create_stat_result(
            mode=stat.S_IFDIR,
            attributes=stat.FILE_ATTRIBUTE_DIRECTORY
        )

        entry_type = self.enumerator.classify_entry(
            entry_stat
        )

        self.assertEqual(
            entry_type,
            FilesystemEntryType.DIRECTORY
        )


    def test_file_symbolic_link_classification(self):

        entry_stat = self.create_stat_result(
            mode=stat.S_IFLNK,
            attributes=stat.FILE_ATTRIBUTE_REPARSE_POINT,
            reparse_tag=stat.IO_REPARSE_TAG_SYMLINK
        )

        entry_type = self.enumerator.classify_entry(
            entry_stat
        )

        self.assertEqual(
            entry_type,
            FilesystemEntryType.FILE_SYMBOLIC_LINK
        )


    def test_directory_symbolic_link_classification(self):

        attributes = (
            stat.FILE_ATTRIBUTE_DIRECTORY
            | stat.FILE_ATTRIBUTE_REPARSE_POINT
        )

        entry_stat = self.create_stat_result(
            mode=stat.S_IFLNK,
            attributes=attributes,
            reparse_tag=stat.IO_REPARSE_TAG_SYMLINK
        )

        entry_type = self.enumerator.classify_entry(
            entry_stat
        )

        self.assertEqual(
            entry_type,
            FilesystemEntryType.DIRECTORY_SYMBOLIC_LINK
        )


    def test_junction_classification(self):

        attributes = (
            stat.FILE_ATTRIBUTE_DIRECTORY
            | stat.FILE_ATTRIBUTE_REPARSE_POINT
        )

        entry_stat = self.create_stat_result(
            mode=stat.S_IFDIR,
            attributes=attributes,
            reparse_tag=stat.IO_REPARSE_TAG_MOUNT_POINT
        )

        entry_type = self.enumerator.classify_entry(
            entry_stat
        )

        self.assertEqual(
            entry_type,
            FilesystemEntryType.JUNCTION
        )


    def test_other_reparse_point_classification(self):

        entry_stat = self.create_stat_result(
            mode=stat.S_IFREG,
            attributes=stat.FILE_ATTRIBUTE_REPARSE_POINT,
            reparse_tag=0x9000001A
        )

        entry_type = self.enumerator.classify_entry(
            entry_stat
        )

        self.assertEqual(
            entry_type,
            FilesystemEntryType.OTHER_REPARSE_POINT
        )


    def test_unknown_entry_classification(self):

        entry_stat = self.create_stat_result(
            mode=stat.S_IFIFO
        )

        entry_type = self.enumerator.classify_entry(
            entry_stat
        )

        self.assertEqual(
            entry_type,
            FilesystemEntryType.UNKNOWN
        )


    def test_junction_metadata(self):

        attributes = (
            stat.FILE_ATTRIBUTE_DIRECTORY
            | stat.FILE_ATTRIBUTE_REPARSE_POINT
        )

        entry_stat = self.create_stat_result(
            mode=stat.S_IFDIR,
            attributes=attributes,
            reparse_tag=stat.IO_REPARSE_TAG_MOUNT_POINT
        )

        entry = self.create_mock_entry(
            "Archive",
            entry_stat
        )

        files, directories, warnings = (
            self.process_mock_entry(entry)
        )

        self.assertEqual(
            len(files),
            0
        )

        self.assertEqual(
            len(directories),
            1
        )

        self.assertEqual(
            len(warnings),
            0
        )

        self.assertEqual(
            directories[0].entry_type,
            FilesystemEntryType.JUNCTION
        )

        self.assertEqual(
            directories[0].file_attributes,
            attributes
        )

        self.assertEqual(
            directories[0].reparse_tag,
            stat.IO_REPARSE_TAG_MOUNT_POINT
        )


    def test_hidden_file_included(self):

        attributes = (
            stat.FILE_ATTRIBUTE_HIDDEN
            | stat.FILE_ATTRIBUTE_ARCHIVE
        )

        entry_stat = self.create_stat_result(
            mode=stat.S_IFREG,
            attributes=attributes
        )

        entry = self.create_mock_entry(
            "hidden.txt",
            entry_stat
        )

        files, directories, warnings = (
            self.process_mock_entry(entry)
        )

        self.assertEqual(
            len(files),
            1
        )

        self.assertEqual(
            len(warnings),
            0
        )

        self.assertEqual(
            files[0].file_attributes,
            attributes
        )


    def test_system_file_included(self):

        entry_stat = self.create_stat_result(
            mode=stat.S_IFREG,
            attributes=stat.FILE_ATTRIBUTE_SYSTEM
        )

        entry = self.create_mock_entry(
            "system.dat",
            entry_stat
        )

        files, directories, warnings = (
            self.process_mock_entry(entry)
        )

        self.assertEqual(
            len(files),
            1
        )

        self.assertEqual(
            len(warnings),
            0
        )


    def test_unsupported_entry_warning(self):

        entry_stat = self.create_stat_result(
            mode=stat.S_IFIFO
        )

        entry = self.create_mock_entry(
            "unsupported",
            entry_stat
        )

        files, directories, warnings = (
            self.process_mock_entry(entry)
        )

        self.assertEqual(
            len(files),
            0
        )

        self.assertEqual(
            len(directories),
            0
        )

        self.assertEqual(
            len(warnings),
            1
        )

        self.assertEqual(
            warnings[0].operation,
            "classify"
        )


    def test_creation_time_prefers_birthtime(self):

        entry_stat = SimpleNamespace(
            st_birthtime=1700000000.0,
            st_ctime=1800000000.0
        )

        result = self.enumerator.get_creation_time(
            entry_stat
        )

        self.assertEqual(
            result,
            datetime.fromtimestamp(
                1700000000.0
            )
        )


    def test_creation_time_fallback(self):

        entry_stat = SimpleNamespace(
            st_ctime=1700000000.0
        )

        result = self.enumerator.get_creation_time(
            entry_stat
        )

        self.assertEqual(
            result,
            datetime.fromtimestamp(
                1700000000.0
            )
        )


    def test_directory_iteration_failure(self):

        iterator = Mock()

        iterator.__iter__ = Mock(
            side_effect=OSError(
                errno.EIO,
                "Directory iteration failed."
            )
        )

        context_manager = Mock()

        context_manager.__enter__ = Mock(
            return_value=iterator
        )

        context_manager.__exit__ = Mock(
            return_value=False
        )

        with patch(
            "filesystem.directory_enumerator.os.scandir",
            return_value=context_manager
        ):

            with self.assertRaises(
                DirectoryEnumerationError
            ):

                self.enumerator.enumerate(
                    self.root
                )

        context_manager.__exit__.assert_called_once()


    def test_entry_failure_does_not_abort_enumeration(self):

        valid_stat = self.create_stat_result(
            mode=stat.S_IFREG
        )

        valid_entry = self.create_mock_entry(
            "valid.txt",
            valid_stat
        )

        missing_entry = Mock()

        missing_entry.path = str(
            self.root / "missing.txt"
        )

        missing_entry.stat.side_effect = FileNotFoundError(
            errno.ENOENT,
            "File not found."
        )

        context_manager = Mock()

        context_manager.__enter__ = Mock(
            return_value=iter(
                (
                    missing_entry,
                    valid_entry
                )
            )
        )

        context_manager.__exit__ = Mock(
            return_value=False
        )

        with patch(
            "filesystem.directory_enumerator.os.scandir",
            return_value=context_manager
        ):

            snapshot = self.enumerator.enumerate(
                self.root
            )

        self.assertEqual(
            snapshot.file_count,
            1
        )

        self.assertEqual(
            snapshot.warning_count,
            1
        )

        self.assertEqual(
            snapshot.files[0].name,
            "valid.txt"
        )


if __name__ == "__main__":

    unittest.main(
        verbosity=2
    )