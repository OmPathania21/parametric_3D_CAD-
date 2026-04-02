from __future__ import annotations

from typing import List, Sequence, Tuple

from OCC.Core.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCC.Core.Quantity import Quantity_Color, Quantity_TOC_RGB
from OCC.Core.TopoDS import TopoDS_Shape
from OCC.Core.gp import gp_Trsf, gp_Vec
from OCC.Display.SimpleGui import init_display

from part1_core_component_factories import create_i_section, create_rectangular_prism


def _validate_positive(value: float, name: str) -> None:
    if value <= 0.0:
        raise ValueError(f"{name} must be greater than 0.0, got {value}.")


def _translate_shape(shape: TopoDS_Shape, dx: float, dy: float, dz: float) -> TopoDS_Shape:
    trsf = gp_Trsf()
    trsf.SetTranslation(gp_Vec(dx, dy, dz))
    return BRepBuilderAPI_Transform(shape, trsf, True).Shape()


def build_girders(
    n_girders: int,
    span_length: float,
    girder_spacing: float,
    girder_section: Sequence[float],
) -> List[TopoDS_Shape]:
    if n_girders < 1:
        raise ValueError("n_girders must be at least 1.")

    _validate_positive(span_length, "span_length")
    _validate_positive(girder_spacing, "girder_spacing")

    if len(girder_section) != 4:
        raise ValueError("girder_section must contain (d, bf, tf, tw).")

    d, bf, tf, tw = (float(girder_section[0]), float(girder_section[1]), float(girder_section[2]), float(girder_section[3]))
    _validate_positive(d, "girder depth d")
    _validate_positive(bf, "girder flange width bf")
    _validate_positive(tf, "girder flange thickness tf")
    _validate_positive(tw, "girder web thickness tw")

    base_girder = create_i_section(
        length=span_length,
        width=bf,
        depth=d,
        flange_thickness=tf,
        web_thickness=tw,
    )

    x_offset = -0.5 * span_length
    y_center_start = -0.5 * (n_girders - 1) * girder_spacing
    y_start = y_center_start - 0.5 * bf

    girders: List[TopoDS_Shape] = []
    for i in range(n_girders):
        y_offset = y_start + i * girder_spacing
        girder = _translate_shape(base_girder, dx=x_offset, dy=y_offset, dz=0.0)
        girders.append(girder)

    return girders


def build_deck(
    deck_width: float,
    span_length: float,
    deck_thickness: float,
    girder_depth: float,
) -> TopoDS_Shape:
    _validate_positive(deck_width, "deck_width")
    _validate_positive(span_length, "span_length")
    _validate_positive(deck_thickness, "deck_thickness")
    _validate_positive(girder_depth, "girder_depth")

    base_deck = create_rectangular_prism(
        length=span_length,
        breadth=deck_width,
        height=deck_thickness,
    )

    return _translate_shape(
        base_deck,
        dx=-0.5 * span_length,
        dy=-0.5 * deck_width,
        dz=girder_depth,
    )


def build_crossframes(
    n_girders: int,
    span_length: float,
    girder_spacing: float,
    girder_depth: float,
    n_frames: int = 6,
    frame_width_x: float = 250.0,
    frame_depth_z: float = 120.0,
) -> List[TopoDS_Shape]:
    if n_girders < 2 or n_frames < 1:
        return []

    _validate_positive(span_length, "span_length")
    _validate_positive(girder_spacing, "girder_spacing")
    _validate_positive(girder_depth, "girder_depth")
    _validate_positive(frame_width_x, "frame_width_x")
    _validate_positive(frame_depth_z, "frame_depth_z")

    base_crossframe = create_rectangular_prism(
        length=frame_width_x,
        breadth=girder_spacing,
        height=frame_depth_z,
    )

    x_start = -0.5 * span_length
    y_start = -0.5 * (n_girders - 1) * girder_spacing
    z_level = max(0.0, 0.5 * girder_depth - 0.5 * frame_depth_z)
    frame_spacing_x = span_length / (n_frames + 1)

    crossframes: List[TopoDS_Shape] = []
    for i in range(1, n_frames + 1):
        x_center = x_start + i * frame_spacing_x
        x_offset = x_center - 0.5 * frame_width_x
        for j in range(n_girders - 1):
            y_offset = y_start + j * girder_spacing
            crossframe = _translate_shape(base_crossframe, dx=x_offset, dy=y_offset, dz=z_level)
            crossframes.append(crossframe)

    return crossframes


def main() -> None:
    span_length = 12000.0
    n_girders = 3
    girder_spacing = 3000.0
    girder_depth = 900.0
    deck_width = 7000.0
    deck_thickness = 200.0

    girder_section: Tuple[float, float, float, float] = (
        girder_depth,
        450.0,
        25.0,
        16.0,
    )

    girders = build_girders(
        n_girders=n_girders,
        span_length=span_length,
        girder_spacing=girder_spacing,
        girder_section=girder_section,
    )
    deck = build_deck(
        deck_width=deck_width,
        span_length=span_length,
        deck_thickness=deck_thickness,
        girder_depth=girder_depth,
    )
    crossframes = build_crossframes(
        n_girders=n_girders,
        span_length=span_length,
        girder_spacing=girder_spacing,
        girder_depth=girder_depth,
        n_frames=6,
    )

    display, start_display, _, _ = init_display()

    steel_color = Quantity_Color(0.30, 0.34, 0.40, Quantity_TOC_RGB)
    concrete_color = Quantity_Color(0.74, 0.74, 0.74, Quantity_TOC_RGB)

    for girder in girders:
        display.DisplayShape(girder, update=False, color=steel_color)

    for crossframe in crossframes:
        display.DisplayShape(crossframe, update=False, color=steel_color)

    display.DisplayShape(deck, update=False, color=concrete_color, transparency=0.3)

    display.FitAll()
    start_display()


if __name__ == "__main__":
    main()