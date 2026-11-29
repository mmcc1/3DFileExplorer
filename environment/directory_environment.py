from environment.environment import Environment

from models.environment_location import EnvironmentLocation

from models.directory_snapshot import DirectorySnapshot

from layout.environment_layout import EnvironmentLayout

from rendering.environment_renderer import EnvironmentRenderer


class DirectoryEnvironment(Environment):

    def __init__(
        self,
        snapshot: DirectorySnapshot,
        layout: EnvironmentLayout,
        renderer: EnvironmentRenderer,
        container
    ):

        location = EnvironmentLocation.directory(
            snapshot.directory_path
        )

        super().__init__(

            location=location,

            snapshot=snapshot,

            layout=layout,

            renderer=renderer,

            container=container
        )


    @property
    def directory_path(self):

        return (
            self.snapshot.directory_path
        )