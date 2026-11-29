from models.environment_location import EnvironmentLocation


class Environment:

    def __init__(
        self,
        location: EnvironmentLocation,
        snapshot,
        layout,
        renderer,
        container
    ):

        if not isinstance(
            location,
            EnvironmentLocation
        ):

            raise TypeError(
                "Expected an environment location."
            )

        self._location = location

        self.snapshot = snapshot

        self.layout = layout

        self.renderer = renderer

        self.container = container

        self.destroyed = False


    @property
    def location(self):

        return self._location


    @property
    def is_materialised(self):

        if self.destroyed:

            return False

        return (
            self.renderer.is_materialised
        )


    @property
    def is_visible(self):

        if not self.is_materialised:

            return False

        return not (
            self.container.isHidden()
        )


    def show(self):

        if not self.is_materialised:

            raise RuntimeError(
                "Cannot show an unmaterialised environment."
            )

        self.container.show()


    def hide(self):

        if self.destroyed:

            return

        self.container.hide()


    def get_directory_gateways(self):

        if not self.is_materialised:

            return ()

        gateways = (
            self.renderer.get_directory_gateways()
        )

        return gateways


    def destroy(self):

        if self.destroyed:

            return

        try:

            self.renderer.destroy()

        finally:

            self.container.removeNode()

            self.destroyed = True