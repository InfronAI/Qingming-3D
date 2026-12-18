"""Compare camera and boat transforms of the blocking and production flythroughs."""

from pathlib import Path
import bpy, json, numpy as np

sequences = []
duration = 240
names = ["Camera", "Sampan 0", "Sampan 1", "Sampan 2"]
for shot in ("gray", "environment", "city"):
    bpy.ops.wm.open_mainfile(filepath=str(Path(shot + ".blend").resolve()))
    s = bpy.context.scene
    assert s.frame_end == duration and s.render.fps == 24 and s.camera.data.lens == 23
    frames = []
    subjects = [s.camera] + [s.objects[name] for name in names[1:]]
    for j in range(2, 2 * duration + 1):
        s.frame_set(j // 2, subframe=(j % 2) * 0.5)
        frames.append([np.array(o.matrix_world) for o in subjects])
    sequences.append(np.array(frames))
maxima = [np.max(np.abs(seq - sequences[-1]), axis=(0, 2, 3)) for seq in sequences[:-1]]
errors = np.maximum.reduce(maxima)
data = {
    "frames": duration,
    "poses": len(sequences[0]),
    "max_world_error": dict(zip(names, errors)),
    "by_stage": {
        stage: dict(zip(names, row)) for stage, row in zip(("gray", "environment"), maxima)
    },
}
print("BLOCKING", data)
Path("review/blocking.json").write_text(json.dumps(data, indent=2))
assert max(errors) < 0.00002
