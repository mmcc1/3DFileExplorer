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