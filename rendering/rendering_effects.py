from direct.filter.CommonFilters import CommonFilters


class RenderingEffects:

    def __init__(
        self,
        app,
        bloom_enabled=True,
        bloom_intensity=1.5,
        bloom_min_trigger=0.3,
        bloom_max_trigger=0.8,
        bloom_desaturation=0.0,
        bloom_size="medium"
    ):

        self.app = app

        self.bloom_enabled = False

        self.bloom_intensity = bloom_intensity

        self.bloom_min_trigger = bloom_min_trigger

        self.bloom_max_trigger = bloom_max_trigger

        self.bloom_desaturation = bloom_desaturation

        self.bloom_size = bloom_size

        self.filters = CommonFilters(
            self.app.win,
            self.app.cam
        )

        if bloom_enabled:

            self.enable_bloom()


    def enable_bloom(self):

        result = self.filters.setBloom(
            blend=(0.3, 0.4, 0.3, 0.0),
            mintrigger=self.bloom_min_trigger,
            maxtrigger=self.bloom_max_trigger,
            desat=self.bloom_desaturation,
            intensity=self.bloom_intensity,
            size=self.bloom_size
        )

        self.bloom_enabled = bool(result)

        if self.bloom_enabled:

            print(
                "Bloom enabled."
            )

        else:

            print(
                "Unable to enable bloom."
            )

            self.filters.delBloom()

        return self.bloom_enabled


    def disable_bloom(self):

        self.filters.delBloom()

        self.bloom_enabled = False

        print(
            "Bloom disabled."
        )


    def toggle_bloom(self):

        if self.bloom_enabled:

            self.disable_bloom()

        else:

            self.enable_bloom()


    def destroy(self):

        self.filters.cleanup()

        self.bloom_enabled = False