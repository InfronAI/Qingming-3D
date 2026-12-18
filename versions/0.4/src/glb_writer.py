"""Vertex-colour glTF 2.0 writer for the bridge and boat study.

The catalogues contain only our own triangles, node transforms, and keyframes.
Use one primitive per object so the same asset can be picked apart on the web.
"""

import json
import struct
import numpy as np


def axes(values):
    """Blender Z up, river +Y to glTF right-handed Y up, river -Z."""
    src = np.asarray(values, dtype=np.float32)
    return np.ascontiguousarray(src[..., (0, 2, 1)] * np.array((1, 1, -1), np.float32))


def quats(rows):
    # Blender quaternions store W first. Use matching signs at each key.
    values = np.asarray(rows, dtype=np.float64)[:, (1, 3, 2, 0)].copy()
    values[:, 2] *= -1
    values /= np.linalg.norm(values, axis=1)[:, None]
    flips = (values[1:] * values[:-1]).sum(axis=1) < 0
    values[1:] *= (1 - 2 * (np.cumsum(flips) % 2))[:, None]
    return values.astype("<f4")


def padded(data, pad=b"\0"):
    return data + pad * (-len(data) % 4)


class Binary:
    def __init__(self, title, motion, extra):
        self.title = title
        self.buffer = bytearray()
        self.views, self.access, self.nodes, self.meshes = [], [], [], []
        self.animation = {"name": motion, "samplers": [], "channels": []}
        self.extra = extra

    def array(self, values, path, usage=None, scaled=False):
        v = np.ascontiguousarray(values)
        if v.ndim == 1:
            v = v[:, None]
        assert v.ndim == 2 and v.shape[0] and np.isfinite(v).all(), path
        view = {"buffer": 0, "byteOffset": len(self.buffer), "byteLength": v.nbytes}
        self.buffer.extend(padded(v.tobytes()))
        if usage is not None:
            view["target"] = usage
        item = dict(
            bufferView=len(self.views),
            componentType={"float32": 5126, "uint16": 5123, "uint32": 5125}[
                v.dtype.name
            ],
            count=len(v),
            type={1: "SCALAR", 3: "VEC3", 4: "VEC4"}[v.shape[1]],
        )
        if scaled:
            item["normalized"] = True
        if path in ("POSITION", "TIME"):
            item.update(min=v.min(axis=0).tolist(), max=v.max(axis=0).tolist())
        self.views.append(view)
        self.access.append(item)
        return len(self.access) - 1

    def add(
        self, name, mesh, extras, morph=None, offset=(0, 0, 0), rotation=(0, 0, 0, 1)
    ):
        pos, normals, colors, indices = mesh
        assert len(pos) == len(normals) == len(colors)
        assert len(indices) % 3 == 0 and max(indices) < len(pos)
        attrib = dict(
            POSITION=self.array(pos, "POSITION", 34962),
            NORMAL=self.array(normals, "NORMAL", 34962),
            COLOR_0=self.array(colors, "COLOR_0", 34962, True),
        )
        prim = dict(
            attributes=attrib,
            indices=self.array(indices, "INDEX", 34963),
            material=0,
        )
        asset = dict(name=name, primitives=[prim])
        if morph:
            prim["targets"] = [
                {
                    "POSITION": self.array(points - pos, "POSITION", 34962),
                    "NORMAL": self.array(surface - normals, "NORMAL", 34962),
                }
                for points, surface in morph
            ]
            asset["weights"] = [0.0] * len(morph)
        node = dict(
            name=name,
            mesh=len(self.meshes),
            extras=extras,
            translation=list(map(float, offset)),
            rotation=list(map(float, rotation)),
        )
        self.meshes.append(asset)
        self.nodes.append(node)
        return len(self.nodes) - 1

    def animate(self, node, path, times, values):
        x = np.array(times, "<f4")
        assert np.all(x[1:] > x[:-1]) and len(x) == len(values)
        y = np.asarray(values, dtype="<f4")
        if path == "weights":
            assert np.max(np.sum(y, axis=1)) < 1.000001 and np.min(y) >= 0
            y = y.ravel()
        s = dict(
            input=self.array(x, "TIME"),
            interpolation="LINEAR",
            output=self.array(y, path),
        )
        c = dict(
            sampler=len(self.animation["samplers"]), target=dict(node=node, path=path)
        )
        self.animation["channels"].append(c)
        self.animation["samplers"].append(s)

    def save(self, file):
        material = dict(
            name="材色 · Timber & cloth",
            doubleSided=True,
            pbrMetallicRoughness={"metallicFactor": 0, "roughnessFactor": 0.72},
        )
        document = dict(
            asset={"generator": "Bian River / Qingming-3D", "version": "2.0"},
            scene=0,
            scenes=[
                dict(
                    name=self.title,
                    nodes=list(range(len(self.nodes))),
                    extras=self.extra,
                )
            ],
            nodes=self.nodes,
            meshes=self.meshes,
            materials=[material],
            accessors=self.access,
            bufferViews=self.views,
            buffers=[dict(byteLength=len(self.buffer))],
        )
        if self.animation["channels"]:
            document["animations"] = [self.animation]
        data = padded(
            json.dumps(
                document, ensure_ascii=False, separators=(",", ":"), allow_nan=False
            ).encode(),
            b" ",
        )
        total = 12 + 16 + len(data) + len(self.buffer)
        with file.open("wb") as fh:
            fh.write(struct.pack("<4sII", b"glTF", 2, total))
            fh.write(struct.pack("<I4s", len(data), b"JSON"))
            fh.write(data)
            fh.write(struct.pack("<I4s", len(self.buffer), b"BIN\0"))
            fh.write(self.buffer)
        assert file.stat().st_size == total
        out = dict(
            bytes=total,
            objects=len(self.nodes),
            channels=len(self.animation["channels"]),
            verts=sum(
                self.access[m["primitives"][0]["attributes"]["POSITION"]]["count"]
                for m in self.meshes
            ),
            triangles=sum(
                self.access[m["primitives"][0]["indices"]]["count"] // 3
                for m in self.meshes
            ),
        )
        print("Wrote", file.name, out, flush=True)
        return out
