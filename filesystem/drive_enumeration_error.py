class DriveEnumerationError(Exception):

    def __init__(
        self,
        original_exception
    ):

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
            f"Unable to enumerate logical drives: "
            f"{original_exception}"
        )

        super().__init__(
            message
        )