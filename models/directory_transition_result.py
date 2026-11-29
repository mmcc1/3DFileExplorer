from dataclasses import dataclass

from models.gateway_arrival import GatewayArrival


@dataclass(frozen=True)
class DirectoryTransitionResult:

    successful: bool

    previous_directory_path: str | None = None

    destination_directory_path: str | None = None

    active_directory_path: str | None = None

    arrival: GatewayArrival | None = None

    rejected: bool = False

    recovery_failed: bool = False

    destination_committed: bool = False

    error_message: str | None = None

    recovery_errors: tuple[str, ...] = ()


    @property
    def failed(self):

        return (
            not self.successful
            and not self.rejected
        )


    @property
    def used_fallback_arrival(self):

        if self.arrival is None:

            return False

        return self.arrival.is_fallback