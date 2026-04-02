from __future__ import annotations

from typing import Iterable, Tuple

from OCC.Core.BRepBuilderAPI import BRepBuilderAPI_Transform
from OCC.Core.BRepCheck import BRepCheck_Analyzer
from OCC.Core.BRepPrimAPI import BRepPrimAPI_MakeBox, BRepPrimAPI_MakeCylinder
from OCC.Core.Quantity import Quantity_Color, Quantity_TOC_RGB
from OCC.Core.TopoDS import TopoDS_Shape
from OCC.Core.gp import gp_Pnt, gp_Trsf, gp_Vec
from OCC.Display.SimpleGui import init_display


def _validate_positive(value: float, name: str) -> None:
    if value <= 0.0:
        raise ValueError(f"{name} must be greater than 0.0, got {value}.")


def _validate_base_point(base_point: Iterable[float]) -> Tuple[float, float, float]:
    values = tuple(base_point)
    if len(values) != 3:
        raise ValueError("base_point must contain exactly 3 numeric values (x, y, z).")
    return float(values[0]), float(values[1]), float(values[2])


def _ensure_valid_shape(shape: TopoDS_Shape, context: str) -> TopoDS_Shape:
    if shape.IsNull():
        raise RuntimeError(f"{context} resulted in a null shape.")
    if not BRepCheck_Analyzer(shape).IsValid():
        raise RuntimeError(f"{context} produced an invalid TopoDS_Shape.")
    return shape


def _translate_shape(shape: TopoDS_Shape, dx: float, dy: float, dz: float) -> TopoDS_Shape:
    trsf = gp_Trsf()
    trsf.SetTranslation(gp_Vec(dx, dy, dz))
    transformed = BRepBuilderAPI_Transform(shape, trsf, True).Shape()
    return _ensure_valid_shape(transformed, "Shape translation")


def create_circular_pier(diameter: float, height: float) -> TopoDS_Shape:
    _validate_positive(diameter, "diameter")
    _validate_positive(height, "height")
    radius = diameter * 0.5
    shape = BRepPrimAPI_MakeCylinder(radius, height).Shape()
    return _ensure_valid_shape(shape, "Circular pier creation")


def create_pile(diameter: float, length: float) -> TopoDS_Shape:
    _validate_positive(diameter, "diameter")
    _validate_positive(length, "length")
    radius = diameter * 0.5
    shape = BRepPrimAPI_MakeCylinder(radius, length).Shape()
    return _ensure_valid_shape(shape, "Pile creation")


def create_pile_cap(length: float, width: float, depth: float) -> TopoDS_Shape:
    _validate_positive(length, "length")
    _validate_positive(width, "width")
    _validate_positive(depth, "depth")
    origin = gp_Pnt(0.0, 0.0, 0.0)
    shape = BRepPrimAPI_MakeBox(origin, length, width, depth).Shape()
    return _ensure_valid_shape(shape, "Pile cap creation")


def create_circular_rebar(radius: float, height: float, base_point: tuple) -> TopoDS_Shape:
    _validate_positive(radius, "radius")
    _validate_positive(height, "height")
    x, y, z = _validate_base_point(base_point)

    base_rebar = BRepPrimAPI_MakeCylinder(radius, height).Shape()
    _ensure_valid_shape(base_rebar, "Base rebar creation")

    origin = gp_Pnt(0.0, 0.0, 0.0)
    target = gp_Pnt(x, y, z)
    trsf = gp_Trsf()
    trsf.SetTranslation(gp_Vec(origin, target))

    translated_rebar = BRepBuilderAPI_Transform(base_rebar, trsf, True).Shape()
    return _ensure_valid_shape(translated_rebar, "Rebar translation")


if __name__ == "__main__":
    pier = create_circular_pier(diameter=2.4, height=10.0)
    pile = create_pile(diameter=1.0, length=8.0)
    pile_cap = create_pile_cap(length=6.0, width=3.2, depth=1.4)
    rebar = create_circular_rebar(radius=0.06, height=10.0, base_point=(0.55, 0.0, 0.0))

    pile_display = _translate_shape(pile, dx=4.0, dy=0.0, dz=0.0)
    pile_cap_display = _translate_shape(pile_cap, dx=-3.0, dy=-1.6, dz=0.0)

    display, start_display, _, _ = init_display()

    concrete_color = Quantity_Color(0.64, 0.64, 0.64, Quantity_TOC_RGB)
    steel_color = Quantity_Color(0.80, 0.12, 0.12, Quantity_TOC_RGB)

    display.DisplayShape(pier, update=False, color=concrete_color, transparency=0.4)
    display.DisplayShape(pile_display, update=False, color=concrete_color, transparency=0.4)
    display.DisplayShape(pile_cap_display, update=False, color=concrete_color, transparency=0.4)
    display.DisplayShape(rebar, update=False, color=steel_color, transparency=0.0)

    display.FitAll()
    start_display()