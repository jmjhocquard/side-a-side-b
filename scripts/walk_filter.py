"""ffmpeg filter graph for the walkthrough overlay: which key plan is shown when, then the moving dot and captions on top."""
import json, sys
T, FD = sys.argv[1:3]; K = json.load(open("animation/titles/key/key.json")); IDX = {"loft": 1, "sidea": 2, "sideb": 3}; g, last = ["[0:v]scale=in_range=full:in_color_matrix=bt601,format=gbrp[v0]"], "v0"
for k, i in IDX.items(): g.append(f"[{i}:v]scale={K['w']}:-1,format=rgba[k{i}]")
for k, i in IDX.items():
    on = "+".join(f"between(n,{a - 1},{b - 2})" for n, a, b in K["runs"] if n == k); g.append(f"[{last}][k{i}]overlay=x={K['x']}:y={K['y']}:enable='{on}':format=gbrp:shortest=0[v{i}]"); last = f"v{i}"
print(";\n".join(g) + f";\n[{last}]fade=t=in:d=0.5,ass={T}/walkthrough.ass:fontsdir={FD},scale=out_range=tv:out_color_matrix=bt709,format=yuv420p[out]")
