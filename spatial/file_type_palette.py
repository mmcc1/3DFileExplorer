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

class FileTypePalette:

    def __init__(self):

        self.extension_colours = {

            # Documents

            "PDF": "#00E5FF",
            "DOC": "#2979FF",
            "DOCX": "#448AFF",
            "TXT": "#CFD8DC",
            "RTF": "#90A4AE",
            "MD": "#80DEEA",

            # Source code

            "PY": "#FF0099",
            "CS": "#B388FF",
            "JS": "#FFEA00",
            "TS": "#40C4FF",
            "HTML": "#FF6D00",
            "CSS": "#536DFE",
            "SQL": "#FF4081",
            "JSON": "#FFAB40",
            "XML": "#FFD740",
            "YAML": "#FF80AB",

            # Images

            "PNG": "#00E676",
            "JPG": "#76FF03",
            "JPEG": "#B2FF59",
            "GIF": "#00BFA5",
            "SVG": "#64FFDA",
            "WEBP": "#1DE9B6",
            "BMP": "#AEEA00",

            # Video

            "MP4": "#00FF41",
            "MKV": "#69F0AE",
            "AVI": "#00C853",
            "MOV": "#00FFAB",

            # Audio

            "MP3": "#D500F9",
            "WAV": "#E040FB",
            "FLAC": "#EA80FC",
            "OGG": "#AA00FF",

            # Data and spreadsheets

            "CSV": "#00B8D4",
            "XLS": "#009688",
            "XLSX": "#00BFA0",
            "DB": "#7C4DFF",
            "SQLITE": "#9575CD",

            # Archives

            "ZIP": "#FF9100",
            "RAR": "#FF3D00",
            "7Z": "#FFB300",
            "GZ": "#FF7043",

            # Executables and scripts

            "EXE": "#FF1744",
            "DLL": "#F50057",
            "MSI": "#FF5252",
            "BAT": "#FF8A80",
            "PS1": "#651FFF"
        }

        self.unknown_colour = "#78909C"

        self.extensionless_colour = "#546E7A"


    def get_hex_colour(
        self,
        extension
    ):

        if extension is None:

            return self.extensionless_colour

        normalised_extension = (
            extension.strip().lstrip(".").upper()
        )

        if not normalised_extension:

            return self.extensionless_colour

        return self.extension_colours.get(
            normalised_extension,
            self.unknown_colour
        )


    def get_colour(
        self,
        extension
    ):

        hex_colour = self.get_hex_colour(
            extension
        )

        return self.hex_to_rgba(
            hex_colour
        )


    @staticmethod
    def hex_to_rgba(
        hex_colour
    ):

        value = hex_colour.lstrip("#")

        red = int(
            value[0:2],
            16
        ) / 255.0

        green = int(
            value[2:4],
            16
        ) / 255.0

        blue = int(
            value[4:6],
            16
        ) / 255.0

        return (
            red,
            green,
            blue,
            1.0
        )