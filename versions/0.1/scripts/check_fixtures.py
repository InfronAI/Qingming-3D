"""Confirm suspension, ribs and hoops are uniformly scaled across all lantern sizes."""

from pathlib import Path
import sys, json, numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from core import Mesh
from frontage import lantern

base = Mesh()
lantern(base, 0, 0, 0, 1)
template = np.array(base.verts)
checks = []
for i, size in enumerate((0.282, 0.531, 0.703, 0.707, 1.103, 1.52)):
    offset = np.array((3.18 * (-1) ** i, -4.318, 2.704 + i * 1.1))
    lamp = Mesh()
    lantern(lamp, *offset, size)
    error = np.max(np.abs(np.array(lamp.verts) - (template * size + offset))) * 1000
    assert error < 0.002 and lamp.faces == base.faces
    checks.append({"scale": size, "max_error_mm": float(error)})
print("LANTERNS", checks)
Path("review/lanterns.json").write_text(json.dumps(checks, indent=2))
