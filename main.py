import os
import re

in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
name = os.listdir(in_dir)[0]
with open(os.path.join(in_dir, name), "rb") as f:
    data = f.read()
out = bytearray()
for letter, count in re.findall(rb"([a-z])(\d+)", data):
    out += letter * int(count)
out += b"\n"
with open(os.path.join(out_dir, name[:-3] + ".out"), "wb") as f:
    f.write(out)
