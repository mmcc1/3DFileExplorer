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