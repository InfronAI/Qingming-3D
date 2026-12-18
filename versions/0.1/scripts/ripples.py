"""Short, expanding surface crests and ballistic drops at the actual waterline."""

from core import Mesh, S, fps, key, mat, random, tau, cos, sin
from surface import Surface, crossing, feelers, read
import numpy as np


class Splash:
    def __init__(self, o, kind, f, p, water):
        self.start = f
        self.end = f + (26 if "duck" in kind else 32)
        self.origin = tuple(p)
        self.kind = kind
        self.actor = o.name
        self.power = {"duck_dip": 0.71, "duck_lift": 0.43, "entry": 1, "drip": 0.61}[kind]
        self.phase = f * 0.67
        rng = random.Random(782 + f * 1205 + sum(map(ord, o.name)))
        n = 64
        self.angle = np.arange(n)[:, None] * tau / n
        self.edge = np.array([[-1.0, -0.44, 0, 0.42, 1.0]])
        self.drops = []
        self.shapes = {}
        self.geom = g = Mesh()
        # Two wave fronts, each with submerged edges so no seam is visible.
        for _ in range(2):
            g.part(
                [(0, 0, 0)] * (n * 5),
                [
                    (i * 5 + j, i * 5 + j + 1, (i + 1) % n * 5 + j + 1, (i + 1) % n * 5 + j)
                    for i in range(n)
                    for j in range(4)
                ],
                water,
                True,
            )
        spec = mat("Foam · silver beads", "92c0b9", 0.081)
        for i in range(round(8 * self.power)):
            a = tau * (i * 0.381 + rng.random() * 0.131)
            r = rng.uniform(0.0034, 0.0085) * self.power**0.52
            speed = rng.uniform(0.191, 0.762) * self.power**0.5
            vel = np.array(
                [cos(a) * speed, sin(a) * speed, rng.uniform(0.523, 1.11) * self.power**0.5]
            )
            self.drops.append((len(g.verts), vel))
            g.ball((0, 0, 0), (r, r, r * 1.22), spec, 7, 4)
        self.base = np.array(g.verts)

    def sample(self, f, level):
        if not self.start <= f <= self.end:
            return
        # A finite-depth ring loses amplitude and catches the current as it travels.
        age = (f - self.start) / fps
        t = (f - self.start) / (self.end - self.start)
        p = self.power
        x, y, z = self.origin
        a, u = self.angle, self.edge
        data = self.base.copy()
        for i in range(2):
            delay = max(0.0, age - 0.103 * i)
            radius = 0.023 + 0.825 * delay**0.78 * p**0.61
            r = radius * (1 + 0.022 * np.sin(a * 5 + self.phase) + 0.031 * np.cos(a * 3 + t * 3))
            r = r + u * (0.009 + delay * 0.049) * p**0.45
            X = x + r * np.cos(a)
            Y = y + r * np.sin(a) + 0.083 * delay
            height = 0.022 * p * min(1, 21 * delay) * (1 - t) ** 1.45 * (1 - i * 0.24)
            height *= 1 + 0.22 * np.sin(a * 7 + t * 5.75) + 0.126 * np.cos(a * 13)
            Z = level.z(X, Y) - 0.0019 - 0.006 * u**4 + height * np.exp(-3.72 * u**2)
            data[i * 320 : (i + 1) * 320] = np.stack([X, Y, Z], axis=-1).reshape(-1, 3)
        for j, vel in self.drops:
            drop = np.array(self.origin) + vel * age
            drop[2] -= 4.905 * age**2
            drop[2] = min(drop[2], z - 0.012) if not age else max(z - 0.081, drop[2])
            data[j : j + 35] += drop
        self.shapes[f] = (data - self.origin).astype(np.float32)

    def save(self):
        g = self.geom
        # Rest below the surface on both sides of the impulse. No simulation state
        # or frame callbacks are needed to render an isolated frame.
        g.verts = self.shapes[self.start].copy()
        g.verts[:, 2] -= 0.07
        o = g.out(f"Ripple · {self.kind} {self.start:03}", self.origin)
        o["trigger"] = self.start
        o["event"] = self.kind
        o["source"] = self.actor
        o["last"] = max(self.shapes)
        o["droplets"] = len(self.drops)
        o.shape_key_add(name="Rest below water")
        for f, coords in self.shapes.items():
            shape = o.shape_key_add(name=f"Wave {f:03}", from_mix=False)
            shape.data.foreach_set("co", coords.reshape(-1))
            for k, v in ((f - 1, 0), (f, 1), (f + 1, 0)):
                key(shape, k, value=v)
        for fc in o.data.shape_keys.animation_data.action.fcurves:
            for point in fc.keyframe_points:
                point.interpolation = "LINEAR"


def bake():
    water = S.objects["Current"]
    level = Surface(water)
    sensors = feelers(S)
    prev = {}
    splashes = []
    for frame in range(1, S.frame_end + 2):
        S.frame_set(frame)
        level.update()
        if frame <= S.frame_end:
            for o, sensor in sensors.items():
                depth, tip = read(sensor, level)
                event = crossing(o, prev.get(o, depth), depth)
                if event:
                    tip.z += depth
                    splashes.append(Splash(o, event, frame, tip, water.data.materials[0]))
                prev[o] = depth
        for splash in splashes:
            splash.sample(frame, level)
    S.frame_set(1)
    for splash in splashes:
        splash.save()
    print("Water contacts", [(q.kind, q.start, q.actor) for q in splashes])
