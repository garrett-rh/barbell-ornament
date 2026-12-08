from build123d import Align, Cylinder, Pos, export_stl, fillet, Axis, offset, Text, extrude, Compound, Wire, Part, Edge, Curve
from ocp_viewer import show, show_all

FIT_CLEARANCE = 0.15
BAR_RADIUS = 1.75
BAR_EXPOSED_LENGTH = 64
SOCKET_DEPTH = 4
BEARING_SLEEVE_RADIUS = 3.5
BEARING_SLEEVE_HEIGHT = 4
SLEEVE_RADIUS = 2.5
SLEEVE_HEIGHT = 20
PLATE_RADIUS = 12.5
PLATE_HEIGHT = 4


def main() -> None:
    """Build the barbell ornament STL."""

    export_stl(buildPlate(), "blue_plate.stl")
    export_stl(buildBar(), "bar_shaft.stl")
    export_stl(buildSleeve(), "bar_sleeve.stl")
    export_stl(buildPlateWithText(buildPlate()), "green_plate.stl")
    export_stl(buildHanger(), "hanger.stl")


def buildPlate() -> Compound:
    plate_hole_radius = SLEEVE_RADIUS + FIT_CLEARANCE
    plate = Cylinder(
        radius=PLATE_RADIUS,
        height=PLATE_HEIGHT,
    )

    rounded_plate = fillet(plate.edges(), radius=0.5)

    rounded_plate -= Cylinder(
        radius=plate_hole_radius,
        height=PLATE_HEIGHT,
    )

    return rounded_plate


def buildSleeve() ->Compound | Wire:
    bearing_sleeve = Cylinder(
        radius=BEARING_SLEEVE_RADIUS,
        height=BEARING_SLEEVE_HEIGHT,
        align=(Align.CENTER, Align.CENTER, Align.MIN),
    )

    sleeve = Pos(Z=BEARING_SLEEVE_HEIGHT) * Cylinder(
        radius=SLEEVE_RADIUS,
        height=SLEEVE_HEIGHT,
        align=(Align.CENTER, Align.CENTER, Align.MIN),
    )

    socket = Cylinder(
        radius=BAR_RADIUS + FIT_CLEARANCE,
        height=SOCKET_DEPTH,
        align=(Align.CENTER, Align.CENTER, Align.MIN),
    )

    return (bearing_sleeve + sleeve) - socket


def buildBar() -> Part:
    bar_length = BAR_EXPOSED_LENGTH + 2 * SOCKET_DEPTH
    return Cylinder(
        radius=BAR_RADIUS,
        height=bar_length,
    )

def buildPlateWithText(plate: Compound) -> Compound | Wire | Edge | Curve:
    top = plate.faces().sort_by(Axis.Z)[-1]
    text_path = top.outer_wire().offset_2d(-3)

    text = Text("P O W E R H O U S E", font_size=2.5, path=text_path, position_on_path=.45)

    embossed_text = extrude(text, .5)
    opposite_text = embossed_text.rotate(Axis.Z, 180)
    
    return plate + embossed_text + opposite_text


def buildHanger() -> Compound | Wire:
    collar_outer_radius = 3.0
    collar_inner_radius = BAR_RADIUS + FIT_CLEARANCE
    eyelet_outer_radius = 3.0
    eyelet_hole_radius = 1.5
    hanger_height = 3.0
    eyelet_offset = collar_outer_radius + eyelet_outer_radius - 1.0

    collar = Cylinder(radius=collar_outer_radius, height=hanger_height)
    eyelet = Pos(Y=eyelet_offset) * Cylinder(
        radius=eyelet_outer_radius, height=hanger_height
    )

    bar_hole = Cylinder(radius=collar_inner_radius, height=hanger_height)
    eyelet_hole = Pos(Y=eyelet_offset) * Cylinder(
        radius=eyelet_hole_radius, height=hanger_height
    )

    return (collar + eyelet) - (bar_hole + eyelet_hole)
