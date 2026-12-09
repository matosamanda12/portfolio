import sys
sys.path.insert(0, "/Users/amandamatoscosta/Documents/claude/teste1/divulgacao/scroll-infinito/_script")
import numpy as np, imageio_ffmpeg
from PIL import Image
import clique as c
pasta = c.OUT / "quadros"
W, H = c.W, c.H
out = "/private/tmp/claude-501/s/857418686120/scratchpad/clique_sem_frase_1080x1350.mp4"
w = imageio_ffmpeg.write_frames(out, (W, H), fps=c.FPS, codec="libx264", pix_fmt_out="yuv420p", macro_block_size=1,
        output_params=["-crf", "18", "-preset", "slow", "-tune", "animation", "-movflags", "+faststart"])
w.send(None)
def manda(img):
    w.send(np.ascontiguousarray(np.asarray(img.convert("RGB").resize((W, H), Image.LANCZOS))))
for i in range(c.A_N):
    manda(Image.open(pasta / f"a{i:03d}.png"))
a_fim = Image.open(pasta / f"a{c.A_N-1:03d}.png").convert("RGB")
for j in range(c.Z_N):
    u = (j + 1) / c.Z_N
    u = 4 * u ** 3 if u < 0.5 else 1 - (-2 * u + 2) ** 3 / 2
    manda(c.zoom(a_fim, Image.open(pasta / f"b{j:03d}.png").convert("RGB"), u))
for f in range(c.Z_N, c.B_N):
    manda(Image.open(pasta / f"b{f:03d}.png"))
w.close(); print("ok")
