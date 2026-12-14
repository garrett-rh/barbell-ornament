from collections.abc import Iterable

from build123d import Align, Axis, Compound, Curve, Cylinder, Edge, Face, FontStyle, Part, Pos, Rot, Sketch, Text, Wire, chamfer, export_stl, extrude, fillet, Plane, Rot
#from ocp_viewer import show, show_all

FIT_CLEARANCE = 0.15
BORE_CHAMFER = 0.25
BAR_RADIUS = 1.75
BAR_EXPOSED_LENGTH = 64
SOCKET_DEPTH = 4
BEARING_SLEEVE_RADIUS = 3.5
BEARING_SLEEVE_HEIGHT = 4
SLEEVE_RADIUS = 2.5
SLEEVE_HEIGHT = 16
PLATE_RADIUS = 12.5


def main() -> None:
    """Build the barbell ornament STL."""

    export_stl(buildPlateWithText(buildPlate(height=4)), "blue_plate.stl")
    export_stl(buildBar(), "bar_shaft.stl")
    export_stl(buildSleeve(), "bar_sleeve.stl")
    export_stl(buildPlateWithText(buildPlate(height=2.5)), "green_plate.stl")
    export_stl(buildHanger(), "hanger.stl")


def buildPlate(height: float) -> Compound:
    plate_hole_radius = SLEEVE_RADIUS + FIT_CLEARANCE
    plate = Cylinder(
        radius=PLATE_RADIUS,
        height=height,
    )

    rounded_plate = fillet(plate.edges(), radius=0.5)

    rounded_plate -= Cylinder(
        radius=plate_hole_radius,
        height=height,
    )

    return _chamfer_bores(rounded_plate.faces().filter_by(Axis.Z))


def buildSleeve() -> Compound:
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

    sleeve_part = (bearing_sleeve + sleeve) - socket
    return _chamfer_bores([sleeve_part.faces().sort_by(Axis.Z)[0]])


def buildBar() -> Part:
    bar_length = BAR_EXPOSED_LENGTH + 2 * SOCKET_DEPTH
    return Rot(Y=90) * Cylinder(
        radius=BAR_RADIUS,
        height=bar_length,
    )

def buildPlateWithText(plate: Compound) -> Compound | Wire | Edge | Curve:
    top = plate.faces().sort_by(Axis.Z)[-1]
    text_path = Edge.make_circle(PLATE_RADIUS - 3.5, Plane(top)).reversed()

    text = Text(
        "POWERHOUSE",
        font_size=2.8,
        font="DejaVu Sans",
        font_style=FontStyle.BOLD,
        path=text_path,
        position_on_path=0.75,
    )

    # Sink 0.2 mm into the plate so faces aren't coplanar and leave 0.6 mm (3 layers) proud
    embossed_text = Pos(Z=-0.2) * extrude(text, .8, clean=False)
    opposite_text = embossed_text.rotate(Axis.Z, 180)

    return plate + [embossed_text, opposite_text]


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

    hanger = (collar + eyelet) - (bar_hole + eyelet_hole)
    return _chamfer_bores(hanger.faces().filter_by(Axis.Z))


def _chamfer_bores(faces: Iterable[Face], length: float = BORE_CHAMFER) -> Part | Sketch:
    """Chamfer inner bore edges on the given faces to ease 3D-print assembly."""
    bore_edges = [
        edge for face in faces for wire in face.inner_wires() for edge in wire.edges()
    ]
    return chamfer(bore_edges, length=length)
