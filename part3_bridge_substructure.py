from __future__ import annotations

from typing import List, Tuple

from OCC.Core.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCC.Core.Quantity import Quantity_Color, Quantity_TOC_RGB
from OCC.Core.TopoDS import TopoDS_Shape
from OCC.Core.gp import gp_Trsf, gp_Vec
from OCC.Display.SimpleGui import init_display

from part1_core_component_factories import (
    create_circular_pier,
    create_pile,
    create_pile_cap,
    create_rectangular_prism,
)


def _validate_positive(value: float, name: str) -> None:
    if value <= 0.0:
        raise ValueError(f"{name} must be greater than 0.0, got {value}.")


def _translate_shape(shape: TopoDS_Shape, dx: float, dy: float, dz: float) -> TopoDS_Shape:
    trsf = gp_Trsf()
    trsf.SetTranslation(gp_Vec(dx, dy, dz))
    return BRepBuilderAPI_Transform(shape, trsf, True).Shape()


def build_pier_system(
    pier_diameter: float,
    pier_height: float,
    pier_cap_length: float,
    pier_cap_width: float,
    pier_cap_depth: float,
) -> Tuple[TopoDS_Shape, TopoDS_Shape]:
    _validate_positive(pier_diameter, "pier_diameter")
    _validate_positive(pier_height, "pier_height")
    _validate_positive(pier_cap_length, "pier_cap_length")
    _validate_positive(pier_cap_width, "pier_cap_width")
    _validate_positive(pier_cap_depth, "pier_cap_depth")

    pier = create_circular_pier(diameter=pier_diameter, height=pier_height)

    pier_cap = create_rectangular_prism(
        length=pier_cap_length,
        breadth=pier_cap_width,
        height=pier_cap_depth,
    )
    pier_cap = _translate_shape(
        pier_cap,
        dx=-0.5 * pier_cap_length,
        dy=-0.5 * pier_cap_width,
        dz=pier_height,
    )

    return pier, pier_cap


def build_foundation(
    pile_diameter: float,
    pile_length: float,
    pile_cap_length: float,
    pile_cap_width: float,
    pile_cap_depth: float,
    pile_spacing: float,
    n_piles_x: int,
    n_piles_y: int,
) -> Tuple[TopoDS_Shape, List[TopoDS_Shape]]:
    _validate_positive(pile_diameter, "pile_diameter")
    _validate_positive(pile_length, "pile_length")
    _validate_positive(pile_cap_length, "pile_cap_length")
    _validate_positive(pile_cap_width, "pile_cap_width")
    _validate_positive(pile_cap_depth, "pile_cap_depth")
    _validate_positive(pile_spacing, "pile_spacing")

    if n_piles_x < 1 or n_piles_y < 1:
        raise ValueError("n_piles_x and n_piles_y must be at least 1.")

    pile_cap = create_pile_cap(
        length=pile_cap_length,
        width=pile_cap_width,
        depth=pile_cap_depth,
    )
    pile_cap = _translate_shape(
        pile_cap,
        dx=-0.5 * pile_cap_length,
        dy=-0.5 * pile_cap_width,
        dz=-pile_cap_depth,
    )

    base_pile = create_pile(diameter=pile_diameter, length=pile_length)
    x_start = -0.5 * (n_piles_x - 1) * pile_spacing
    y_start = -0.5 * (n_piles_y - 1) * pile_spacing

    piles: List[TopoDS_Shape] = []
    for i in range(n_piles_x):
        x_offset = x_start + i * pile_spacing
        for j in range(n_piles_y):
            y_offset = y_start + j * pile_spacing
            pile = _translate_shape(base_pile, dx=x_offset, dy=y_offset, dz=-pile_length)
            piles.append(pile)

    return pile_cap, piles


def assemble_substructure(
    pier_diameter: float,
    pier_height: float,
    pier_cap_length: float,
    pier_cap_width: float,
    pier_cap_depth: float,
    pile_diameter: float,
    pile_length: float,
    pile_cap_length: float,
    pile_cap_width: float,
    pile_cap_depth: float,
    pile_spacing: float,
    n_piles_x: int,
    n_piles_y: int,
) -> Tuple[TopoDS_Shape, TopoDS_Shape, TopoDS_Shape, List[TopoDS_Shape]]:
    pier, pier_cap = build_pier_system(
        pier_diameter=pier_diameter,
        pier_height=pier_height,
        pier_cap_length=pier_cap_length,
        pier_cap_width=pier_cap_width,
        pier_cap_depth=pier_cap_depth,
    )

    pile_cap, piles = build_foundation(
        pile_diameter=pile_diameter,
        pile_length=pile_length,
        pile_cap_length=pile_cap_length,
        pile_cap_width=pile_cap_width,
        pile_cap_depth=pile_cap_depth,
        pile_spacing=pile_spacing,
        n_piles_x=n_piles_x,
        n_piles_y=n_piles_y,
    )

    return pier, pier_cap, pile_cap, piles


def main() -> None:
    pier_diameter = 800.0
    pier_height = 3000.0

    pier_cap_length = 3000.0
    pier_cap_width = 1200.0
    pier_cap_depth = 600.0

    pile_diameter = 400.0
    pile_length = 5000.0

    pile_cap_length = 2200.0
    pile_cap_width = 1200.0
    pile_cap_depth = 600.0

    pile_spacing = 600.0
    n_piles_x = 2
    n_piles_y = 2

    pier, pier_cap, pile_cap, piles = assemble_substructure(
        pier_diameter=pier_diameter,
        pier_height=pier_height,
        pier_cap_length=pier_cap_length,
        pier_cap_width=pier_cap_width,
        pier_cap_depth=pier_cap_depth,
        pile_diameter=pile_diameter,
        pile_length=pile_length,
        pile_cap_length=pile_cap_length,
        pile_cap_width=pile_cap_width,
        pile_cap_depth=pile_cap_depth,
        pile_spacing=pile_spacing,
        n_piles_x=n_piles_x,
        n_piles_y=n_piles_y,
    )

    display, start_display, _, _ = init_display()

    concrete_color = Quantity_Color(0.65, 0.65, 0.65, Quantity_TOC_RGB)
    pile_color = Quantity_Color(0.25, 0.25, 0.25, Quantity_TOC_RGB)

    display.DisplayShape(pier, update=False, color=concrete_color, transparency=0.4)
    display.DisplayShape(pier_cap, update=False, color=concrete_color, transparency=0.4)
    display.DisplayShape(pile_cap, update=False, color=concrete_color, transparency=0.4)

    for pile in piles:
        display.DisplayShape(pile, update=False, color=pile_color, transparency=0.0)

    display.FitAll()
    start_display()


if __name__ == "__main__":
    main()
