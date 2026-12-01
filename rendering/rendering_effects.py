#     3DFileExplorer - An immersive 3D file explorer for Windows
#     Copyright (C) 2026  Mark McCarron

#     This program is free software: you can redistribute it and/or modify
#     it under the terms of the GNU General Public License as published by
#     the Free Software Foundation, either version 3 of the License, or
#     (at your option) any later version.

#     This program is distributed in the hope that it will be useful,
#     but WITHOUT ANY WARRANTY; without even the implied warranty of
#     MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
#     GNU General Public License for more details.

#     You should have received a copy of the GNU General Public License
#     along with this program.  If not, see <https://www.gnu.org/licenses/>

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