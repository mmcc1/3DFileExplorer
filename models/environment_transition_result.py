from dataclasses import dataclass

from models.environment_location import EnvironmentLocation

from models.gateway_arrival import GatewayArrival


@dataclass(frozen=True)
class EnvironmentTransitionResult:

    successful: bool

    previous_location: EnvironmentLocation | None = None

    destination_location: EnvironmentLocation | None = None

    active_location: EnvironmentLocation | None = None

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