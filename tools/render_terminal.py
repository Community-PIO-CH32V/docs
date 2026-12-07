"""render_terminal.py <captured output with ANSI colors> <output .svg> <title> [max lines] [first line regex]

Renders real terminal output (e.g. `PLATFORMIO_FORCE_ANSI=true pio run > out.ansi`)
as an SVG "screenshot" for the docs. Local paths are replaced by generic ones,
and long runs of "Compiling ..." lines are shortened.
"""
import io
import re
import sys

from rich.console import Console
from rich.text import Text

src, out, title = sys.argv[1], sys.argv[2], sys.argv[3]
max_lines = int(sys.argv[4]) if len(sys.argv) > 4 else 60
start = sys.argv[5] if len(sys.argv) > 5 else None

text = open(src, encoding="utf-8", errors="replace").read()

# local paths -> generic ones
text = re.sub(r"symlink://[^;)\s]*", "ch32v", text)
text = re.sub(r"C:[\\/]Users[\\/][^\\/]+[\\/]\.pio-uiap-test", r"C:\\Users\\you\\.platformio", text)
text = re.sub(r"C:[\\/]Users[\\/][^\\/]+[\\/]AppData[\\/]Local[\\/]Temp[\\/]\S*?[\\/](cap_[a-z0-9_]+|dbg[a-z0-9_]+)",
              r"C:\\Users\\you\\Documents\\PlatformIO\\Projects\\blinky", text)

lines = text.replace("\r\n", "\n").split("\n")
plain = lambda l: re.sub(r"\x1b\[[0-9;]*m", "", l)
if start:
    first = next(i for i, l in enumerate(lines) if re.search(start, plain(l)))
    lines = ["\x1b[2m...\x1b[0m"] + lines[first:]
result, compiling = [], 0
for line in lines:
    p = plain(line)
    if p.startswith("Compiling ") or p.startswith("Archiving ") or p.startswith("Indexing "):
        compiling += 1
        if compiling > 4:
            continue
    elif compiling > 4:
        result.append("\x1b[2m... (%d more)\x1b[0m" % (compiling - 4))
        compiling = 0
    else:
        compiling = 0
    # the linker's RWX warning and the listing files are noise here
    if "LOAD segment with RWX" in p or (p.startswith("Building ") and ".lst" in p):
        continue
    result.append(line)
while result and not plain(result[-1]).strip():
    result.pop()
result = result[:max_lines]

console = Console(record=True, width=110, force_terminal=True, color_system="truecolor", file=io.StringIO())
for line in result:
    console.print(Text.from_ansi(line), no_wrap=True, crop=True)
console.save_svg(out, title=title)
print("wrote", out, len(result), "lines")
