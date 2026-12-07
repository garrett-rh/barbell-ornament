from build123d import Cylinder, fillet
import build123d
from ocp_viewer import show


def main() -> None:
    """Build the barbell ornament STL."""

    #show(buildPlate())
    show(buildBar())


def buildPlate() -> build123d.Compound:
    plate_radius, plate_height, plate_hole_radius = 12.5, 4, 2.65
    plate = Cylinder(
        radius=plate_radius,
        height=plate_height
    )

    rounded_plate = fillet(plate.edges(), radius=.5)

    rounded_plate -= Cylinder(
        radius=plate_hole_radius, height=plate_height
    )

    return rounded_plate

def buildSleeve() -> None:
    bearing_sleeve_radius, bearing_sleeve_height = 3.5, 3
    sleeve_radius, sleeve_height = 2.5, 20

def buildBar() -> build123d.Part:
    bar_length, bar_radius = 64, 1.75
    return Cylinder(
        radius=bar_radius,
        height=bar_length
    )
