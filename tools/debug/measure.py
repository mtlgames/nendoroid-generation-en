"""Cold-boot a warp and capture the detail views opened from it.

measure.py [--iso ISO --out DIR] [scene[=steps] ...]; the default image is the marker build.
"""
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import warp

ROOT = warp.ROOT
WORK = Path(os.environ.get("MEASURE_OUT") or ROOT / "work/qa/marker")
ISO = Path(os.environ.get("MEASURE_ISO") or ROOT / "build/marker/marker.iso")
SCENES = {r[0]: r for r in warp.read_scenes(ROOT/"tools/debug/scenes.tsv")}
ROUTES = {
    "dance_menu": "circle:120 cross:120 down circle:120",
    "char_menu": "right right",
    "ndch_room": "circle:220 bubble",
    "obeya_equip": "circle square",
    "shop_buy": "circle circle",
    "battle_cmd": "circle circle circle",
    "battle_result": "880 2500 circle:100",
    "obeya_mission": "circle",
    "option_menu": "down down down down down circle",
    "chapter_card_ch1": "300 300 circle:150 circle:150 circle:150 circle:280 circle:280",
    "dlc_list": "60",
    "load_menu": "20",
}


def route(scene):
    name, _, steps = scene.partition("=")
    row = SCENES[name]
    folder = WORK / "detail"

    def shots(run):
        for i, step in enumerate((steps or ROUTES[name]).split()):
            if step == "bubble":
                # Her walk starts at a variable position. Wait for the ink
                # on the cream bubble instead of photographing an empty room.
                from PIL import Image

                for j in range(28):
                    run.run_to(run.frame() + 24)
                    shot = Path(run.shot(f"bubble{j}.png"))
                    with Image.open(shot) as im:
                        if im.getpixel((315, 42))[1] < 190:
                            continue
                        ink = sum(max(im.getpixel((x, y))[:3]) < 65
                                  for x in range(126, 385) for y in range(23, 34))
                    if ink > 590:
                        (folder / "room-talk.png").write_bytes(shot.read_bytes())
                        break
                else:
                    raise RuntimeError("room greeting was not rendered")
                continue
            key, _, wait = step.partition(":")
            key, _, hold = key.partition("+")
            if key.isdigit():
                run.run_to(run.frame() + int(key))
            else:
                warp.tap(run, key, int(wait or 55), int(hold or 6))
            shot = Path(run.shot(f"step{i:02}.png"))
            (folder / f"{name}_{i:02}.png").write_bytes(shot.read_bytes())

    seed = None
    dlc = ISO.parent / "ULJS00441"
    if name == "load_menu":
        seed = warp.savemod.capture_base_save(ISO, WORK / "save")
    error = warp.run_scene(ISO, folder, row, follow=shots, seed=seed,
                           dlc=dlc if name == "dlc_list" and dlc.is_dir() else None)
    if error:
        raise RuntimeError(error)
    return name


if __name__ == "__main__":
    args = sys.argv[1:]
    for flag, key in (("--iso", "MEASURE_ISO"), ("--out", "MEASURE_OUT")):
        if flag in args:
            i = args.index(flag)
            os.environ[key] = str(Path(args[i + 1]).resolve())  # the workers import this module again
            del args[i:i + 2]
            globals()[key.removeprefix("MEASURE_").replace("OUT", "WORK")] = Path(os.environ[key])
    with ProcessPoolExecutor(max_workers=4) as pool:
        for name in pool.map(route, args or ROUTES):
            print(name)
