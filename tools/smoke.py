"""Cold-boot an image to the title menu: python -X utf8 tools/smoke.py [rom]

No argument: the built ISO (fails when there is no build). `rom`: the original dump, to prove emulator and route.
Exit code is emu.py's. Shots land in work/qa/smoke/ (or work/qa/smoke_rom/)."""
import subprocess
import sys

from paths import BUILD, ROM, ROOT
from skill import require

if __name__ == "__main__":
    if sys.argv[1:] not in ([], ["rom"]):
        sys.exit(__doc__)
    image, out = (ROM, "work/qa/smoke_rom") if sys.argv[1:] else (BUILD, "work/qa/smoke")
    if not image.is_file():
        sys.exit(f"missing {image.relative_to(ROOT)}")
    sys.exit(subprocess.run([sys.executable, "-X", "utf8", f"{require()}/emu.py", str(image), "--out", out,
                             "--route", "tools/routes/boot.txt", "--smoke"],
                            cwd=ROOT, stdin=subprocess.DEVNULL).returncode)
