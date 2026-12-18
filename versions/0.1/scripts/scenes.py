from core import *
import river, architecture as arch, greenery, wharf, water
from camera import camera, sky


def town():
    sky()
    river.water()
    river.bank()
    wharf.landing()
    river.bridge()
    for s in (-1, 1):
        for i, y in enumerate(C["shops"]):
            arch.house((s * 20.7, y, 1.65), -s * pi / 2, [1, 2, 2, 1, 2][i], True, i + 5 * (s == 1))
        for y in range(26, 52, 9):
            arch.house((s * 20, y, 1.65), -s * pi / 2, random.choice([1, 2]), False)
        for y in range(-38, 55, 9):
            arch.house((s * 29, y, 1.65), 0.1, random.choice([2, 3]), False)
        for x in range(16, 50, 9):
            arch.house((x * s, 57, 1.65), 0, 2, False)
    # Close the alley seen behind the descending walkway, leaving a cross street.
    for side in (-1, 1):
        for k, y in enumerate((-13.6, -5, 3.6, 12.2, 20.8)):
            arch.house((side * 43.4, y, 1.65), -side * pi / 2, 2 + k % 2, False)
    arch.pagoda((2.4, 69.63, 2.44), 1.15)
    for s in (-1, 1):
        arch.house(((13.71 if s > 0 else -9.9), 65.27, 1.65), s * 0.08, 2, False)
    wharf.canal()
    boats = [river.boat(i, *p) for i, p in enumerate(C["boats"])]
    water.trailing_ripples(boats)
    greenery.landscape()
    greenery.swifts()
    for x in (-11.4, 11.4):
        greenery.willow((x, 54.1, 1.64), 1.16, x)
    if S.name != "environment":
        import props, people, ripples

        props.stalls()
        people.crowd(boats)
        ripples.bake()
    return boats


def build(shot):
    lens = {k: d for k, d, _ in json.loads((ROOT / "timeline.json").read_text())}
    S.frame_end = lens.get(shot, 10) * fps
    if shot == "coin":
        import macro

        return macro.coin()
    if shot in ("creek", "gate", "street", "shop"):
        import district

        return district.creek() if shot == "creek" else district.street(shot)
    if shot in ("fruit", "flour", "steam", "soup", "toast", "cups"):
        import kitchen

        return getattr(kitchen, shot)()
    if shot == "market":
        camera(
            [
                (1, -11, 0.04, 7.83, 0.55, 0, 7.65),
                (76, -6.2, -0.09, 8.86, 2, 0.01, 7.59),
                (144, -2, 0.08, 9.1, 6, 0.25, 6.84),
            ],
            26,
            name="Bridge market",
        )
    elif shot == "return":
        camera(
            [
                (1, -10, -19, 12.2, 2, 1, 4.47),
                (53, -15, -26, 16.11, 1.5, 2, 4.83),
                (96, -21, -33, 20.2, 0, 3, 5.57),
            ],
            24,
            name="Over the willows",
        )
    elif shot in ("city", "environment"):
        camera(C["bridge_path"])
    else:
        raise ValueError(shot)
    town()
    if shot == "return":
        greenery.willow((-24, -24, 1.65), 2.21, 2.6)
