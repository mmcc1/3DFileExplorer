from environment.environment import Environment

from models.environment_location import EnvironmentLocation

from models.drive_snapshot import DriveSnapshot

from layout.drive_hub_layout import DriveHubLayout

from rendering.drive_hub_renderer import DriveHubRenderer


class DriveHubEnvironment(Environment):

    def __init__(
        self,
        snapshot: DriveSnapshot,
        layout: DriveHubLayout,
        renderer: DriveHubRenderer,
        container
    ):

        location = EnvironmentLocation.drive_hub()

        super().__init__(

            location=location,

            snapshot=snapshot,

            layout=layout,

            renderer=renderer,

            container=container
        )