"""Small, editable Geometry Nodes fields. All inputs are ordinary keyframes,
geometry sockets, or an object reference; no Python drivers or frame handlers.
"""

from form import *


def plug(tree, dest, value):
    if isinstance(value, bpy.types.NodeSocket):
        tree.links.new(value, dest)
    else:
        dest.default_value = value


class Field:
    def __init__(self, name, inputs=()):
        g = self.tree = bpy.data.node_groups.new(name, "GeometryNodeTree")
        g.interface.new_socket(name="Geometry", in_out="INPUT", socket_type="NodeSocketGeometry")
        g.interface.new_socket(name="Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry")
        self.sockets = {}
        for n, typ, val in inputs:
            p = g.interface.new_socket(name=n, in_out="INPUT", socket_type="NodeSocket" + typ)
            p.default_value = val
            self.sockets[n] = p.identifier
        self.group_in = self.node("NodeGroupInput")
        self.io = self.group_in.outputs
        self.output = self.node("NodeGroupOutput")
        self.position = self.node("GeometryNodeInputPosition").outputs[0]
        self.xyz = self.split(self.position)

    def node(self, kind, *values, name=""):
        n = self.tree.nodes.new(kind)
        if name:
            n.label = name
        for inp, v in zip(n.inputs, values):
            if v is not None:
                plug(self.tree, inp, v)
        return n

    def split(self, v):
        return tuple(self.node("ShaderNodeSeparateXYZ", v).outputs)

    def combine(self, *xyz):
        return self.node("ShaderNodeCombineXYZ", *xyz).outputs[0]

    def op(self, kind, *values, label=""):
        n = self.node("ShaderNodeMath", name=label)
        n.operation = kind
        for inp, v in zip(n.inputs, values):
            plug(self.tree, inp, v)
        return n.outputs[0]

    def vector(self, kind, *values):
        n = self.node("ShaderNodeVectorMath")
        n.operation = kind
        for inp, v in zip(n.inputs, values):
            plug(self.tree, inp, v)
        return n.outputs[0]

    def add(self, a, b):
        return self.op("ADD", a, b)

    def sub(self, a, b):
        return self.op("SUBTRACT", a, b)

    def mul(self, a, b):
        return self.op("MULTIPLY", a, b)

    def fit(self, a, scale, offset):
        return self.op("MULTIPLY_ADD", a, scale, offset)

    def sq(self, x):
        return self.mul(x, x)

    def saturate(self, x):
        return self.op("MAXIMUM", 0, self.op("MINIMUM", x, 1))

    def finish(self, offset, attributes=None):
        source = self.io[0]
        for name, value in (attributes or {}).items():
            tag = self.node("GeometryNodeStoreNamedAttribute", name=name)
            tag.data_type = "FLOAT"
            tag.domain = "POINT"
            for key, val in [("Name", name), ("Value", value), ("Geometry", source)]:
                plug(self.tree, tag.inputs[key], val)
            source = tag.outputs[0]
        modifier = self.node("GeometryNodeSetPosition", source, name="Surface displacement")
        plug(self.tree, modifier.inputs["Offset"], offset)
        plug(self.tree, self.output.inputs[0], modifier.outputs[0])
        self.layout()

    def layout(self):
        # Place the chain in columns so the live file opens with readable nodes.
        seen = {}
        counts = {}

        def arrange(n):
            if n in seen:
                return seen[n]
            k = max([arrange(conn.from_node) + 1 for s in n.inputs for conn in s.links] + [0])
            seen[n] = k
            n.location = (k * 232, -counts.get(k, 0) * 266)
            counts[k] = counts.get(k, 0) + 1
            return k

        arrange(self.output)

    def bind(self, o, label, **values):
        mod = o.modifiers.new(label, "NODES")
        mod.node_group = self.tree
        for k, v in values.items():
            mod[self.sockets[k]] = v
        return mod

    def keys(self, mod, frames, pose, cycle=False):
        for f in frames:
            for k, v in pose(seconds(f)).items():
                name = self.sockets[k]
                mod[name] = float(v)
                mod.keyframe_insert(data_path='["' + name + '"]', frame=f)
        linear(mod.id_data, cycle)
