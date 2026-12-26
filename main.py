import os
import shutil
from pathlib import Path

here = Path(__file__).resolve().parent
src = here / "entry.png"
if not src.exists():
    import draw

    draw.main()
out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
out_dir.mkdir(parents=True, exist_ok=True)
shutil.copyfile(src, out_dir / "entry.png")
