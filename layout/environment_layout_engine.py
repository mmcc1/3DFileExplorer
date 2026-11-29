from layout.environment_bounds import EnvironmentBounds

from layout.environment_layout import EnvironmentLayout


class EnvironmentLayoutEngine:

    def __init__(
        self,
        city_layout_engine,
        gateway_district_planner
    ):

        self.city_layout_engine = city_layout_engine

        self.gateway_district_planner = (
            gateway_district_planner
        )


    def create_layout(
        self,
        files,
        gateway_items
    ):

        city = self.city_layout_engine.create_layout(
            files
        )

        district = (
            self.gateway_district_planner.create_district(
                city_bounds=city.bounds,
                gateway_items=gateway_items
            )
        )

        bounds = self.calculate_environment_bounds(
            city,
            district
        )

        layout = EnvironmentLayout(
            city=city,
            gateway_district=district,
            bounds=bounds
        )

        return layout


    def calculate_environment_bounds(
        self,
        city,
        district
    ):

        if district is None:

            return city.bounds

        regions = (

            city.bounds,

            district.bounds,

            district.connecting_street_bounds
        )

        minimum_x = min(
            region.minimum_x
            for region in regions
        )

        maximum_x = max(
            region.maximum_x
            for region in regions
        )

        minimum_y = min(
            region.minimum_y
            for region in regions
        )

        maximum_y = max(
            region.maximum_y
            for region in regions
        )

        bounds = EnvironmentBounds(
            minimum_x=minimum_x,
            maximum_x=maximum_x,
            minimum_y=minimum_y,
            maximum_y=maximum_y
        )

        return bounds