from panda3d.core import LineSegs


class GroundGrid:

    def __init__(
        self,
        parent,
        width=100,
        depth=100,
        spacing=1,
        major_interval=5,
        position=(0.0, 0.0, 0.0)
    ):

        if width <= 0 or depth <= 0:

            raise ValueError(
                "Grid dimensions must be positive."
            )

        if spacing <= 0:

            raise ValueError(
                "Grid spacing must be positive."
            )

        if major_interval < 1:

            raise ValueError(
                "Major interval must be at least one."
            )

        self.parent = parent

        self.width = width

        self.depth = depth

        self.spacing = spacing

        self.major_interval = major_interval

        self.position = position

        self.minor_colour = (
            0.02,
            0.15,
            0.20,
            1.0
        )

        self.major_colour = (
            0.0,
            0.35,
            0.45,
            1.0
        )

        self.perimeter_colour = (
            0.0,
            0.65,
            0.80,
            1.0
        )

        self.node = None

        self.create()


    def create(self):

        self.destroy()

        half_width = self.width / 2

        half_depth = self.depth / 2

        lines = LineSegs("ground_grid")

        lines.setThickness(1.0)

        # Position the grid slightly below ground level
        # to avoid overlapping the base of file tiles.

        z = -0.01

        x_steps = int(
            half_width / self.spacing
        )

        y_steps = int(
            half_depth / self.spacing
        )

        for index in range(-x_steps, x_steps + 1):

            x = index * self.spacing

            self.set_line_colour(
                lines,
                index
            )

            lines.moveTo(
                x,
                -half_depth,
                z
            )

            lines.drawTo(
                x,
                half_depth,
                z
            )

        for index in range(-y_steps, y_steps + 1):

            y = index * self.spacing

            self.set_line_colour(
                lines,
                index
            )

            lines.moveTo(
                -half_width,
                y,
                z
            )

            lines.drawTo(
                half_width,
                y,
                z
            )

        self.create_perimeter(
            lines,
            half_width,
            half_depth,
            z
        )

        geometry = lines.create()

        self.node = self.parent.attachNewNode(
            geometry
        )

        self.node.setPos(
            *self.position
        )


    def set_line_colour(
        self,
        lines,
        index
    ):

        if index % self.major_interval == 0:

            lines.setColor(
                *self.major_colour
            )

        else:

            lines.setColor(
                *self.minor_colour
            )


    def create_perimeter(
        self,
        lines,
        half_width,
        half_depth,
        z
    ):

        lines.setColor(
            *self.perimeter_colour
        )

        lines.moveTo(
            -half_width,
            -half_depth,
            z
        )

        lines.drawTo(
            half_width,
            -half_depth,
            z
        )

        lines.drawTo(
            half_width,
            half_depth,
            z
        )

        lines.drawTo(
            -half_width,
            half_depth,
            z
        )

        lines.drawTo(
            -half_width,
            -half_depth,
            z
        )


    def destroy(self):

        if self.node is not None:

            self.node.removeNode()

            self.node = None