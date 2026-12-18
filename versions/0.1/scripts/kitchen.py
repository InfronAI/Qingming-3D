"""Market close-ups. Vessel, food and hands share a carrier while in contact."""

from macro import *
from vapor import vapour
from steamer import steam
from orchard import pear, display
from costume import torso, bent_sleeve, elbow_position, cuffed_arm
import people


def fruit():
    table()
    display()
    hand = obj("Seller")
    receive(hand, cloths[2])
    hero = pear((-0.012, 0, 0.00001), 0.042, seed=10, focus=True, angle=-0.51)
    hero.parent = hand
    seller = obj("Pear vendor", None, (0.092, 0.45, -0.934), r=(0, 0, -pi / 2))
    g = Mesh()
    dye = fabric(cloths[2])
    trim = fabric(cloths[6])
    torso(g, dye, trim, people.skin, detail=True, idx=24)
    body = g.out("Robe", parent=seller)
    g = Mesh()
    people.head(g, (0, 0, 0), 24, True, people.skin)
    face = g.out("Vendor · gaze", (0.021, 0, 1.565), body)
    g = Mesh()
    cuffed_arm(g, dye, trim, people.skin, False, 24)
    rest = g.out("Sleeve · resting", (0, -0.209, 1.304), body)

    def present(f):
        t = ease((f - 4) / 45)
        pos = V((0.049 - 0.071 * t, 0.042 - 0.098 * t, 0.114 + 0.12 * t + 0.0028 * sin(f * 0.159)))
        yaw = 0.548 + 0.273 * t + 0.018 * sin(f * 0.106)
        return pos, yaw, t

    def pose(f):
        p, a, t = present(f)
        shoulder = V((0.301, 0.449 - 0.029 * t, 0.369 + 0.006 * sin(f * 0.061)))
        wrist = p + Matrix.Rotation(a, 3, "Z") @ V((0.119, 0, -0.0164))
        elbow = elbow_position(shoulder, wrist, (0.763, 0.264, -0.74))
        elbow.z = max(0.151, elbow.z)
        return shoulder, elbow, wrist, p + V((0, 0, -0.0164))

    bent_sleeve(None, "Merchant sleeve", pose, dye, trim, step=2, fitted=True)
    for f in range(0, S.frame_end + 3):
        pos, yaw, t = present(f)
        key(hand, f, location=pos, rotation_euler=(0, 0, yaw))
        key(
            body,
            f,
            location=(-0.021 * t, 0, 0.0056 * sin(0.061 * f)),
            rotation_euler=(0, 0.038 * t, -0.029 * t),
        )
        key(rest, f, rotation_euler=(-0.106, 0.042 + 0.054 * t, 0.082))
        key(face, f, rotation_euler=(0.026, 0.28 - 0.144 * t, 0.161 * sin(f * 0.037)))
    S.timeline_markers.new("Offer the pear", frame=49)
    focus = obj("Fruit focus", None, (0, 0, 0.043), hero)
    camera(
        [
            (1, -0.24, -0.72, 0.346, 0.015, -0.05, 0.157),
            (42, -0.16, -0.66, 0.378, 0, -0.06, 0.256),
            (72, -0.061, -0.63, 0.368, -0.014, -0.069, 0.279),
        ],
        44,
        focus,
        5.6,
        "Pear",
    )


def flour():
    from bakery import sprinkle

    sprinkle()


def soup():
    table()
    hand = obj("Tea bearer")
    receive(hand, cloths[4])
    cup = bowl((-0.012, 0, 0), 1.03)
    cup.parent = hand
    vapour((-0.012, 0, 0.071), 0.158, hand)
    for f in range(1, 73):
        t = ease((f - 1) / 68)
        key(
            hand,
            f,
            location=(
                0.094 - 0.142 * t,
                0.065 - 0.096 * t,
                0.073 + 0.052 * t + 0.003 * sin(f * 0.15),
            ),
            rotation_euler=(0, 0, 0.14 * sin(f * 0.04)),
        )
    focus = obj("Tea focus", None, (-0.012, 0, 0.068), hand)
    camera(
        [
            (1, -0.135, -0.42, 0.41, 0.065, 0.04, 0.136),
            (42, -0.16, -0.365, 0.344, 0, 0, 0.166),
            (72, -0.197, -0.354, 0.317, -0.05, -0.03, 0.19),
        ],
        54,
        focus,
        8,
        "Tea",
    )


def toast():
    from banquet import banquet

    banquet(False)


def cups():
    from banquet import banquet

    banquet(True)
