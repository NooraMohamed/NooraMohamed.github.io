#!/usr/bin/env python3
"""Builds index.html: rough_cut.mp4 + word-timed captions from the Whisper transcript.
Run from this folder:  python3 make_captions.py"""
import json, re, html
T = "../../transcripts/7c69f46ed9134b698424158bc4d09a08.json"
words = [{"w": w["w"].strip(), "s": w["start"], "e": w["end"]} for seg in json.load(open(T)) for w in seg["words"]]
# hand corrections of Whisper mistakes
for i, w in enumerate(words):
    nxt = words[i+1]["w"].lower() if i+1 < len(words) else ""
    if w["w"].lower() == "past" and nxt.startswith("ticket"): w["w"] = "pass"
    if w["w"].lower() == "in" and nxt.startswith("campus"): w["w"] = "on"
    if w["w"] == "serious,": w["w"] = "serious"
DUR = 83.8
# group into phrases: <=4 words, break after punctuation or on a pause
phrases, cur = [], []
for i, w in enumerate(words):
    cur.append(w)
    gap = words[i+1]["s"] - w["e"] if i+1 < len(words) else 9
    if len(cur) >= 4 or re.search(r"[.?!,]$", w["w"]) or gap > 0.45:
        phrases.append(cur); cur = []
if cur: phrases.append(cur)

els, js = [], []
for n, p in enumerate(phrases):
    s = max(0, p[0]["s"] - 0.05)
    nxt = phrases[n+1][0]["s"] - 0.05 if n+1 < len(phrases) else DUR
    e = min(p[-1]["e"] + 0.25, nxt - 0.03, DUR)
    spans = "".join(f'<span class="w" id="p{n}w{j}">{html.escape(w["w"])}</span> ' for j, w in enumerate(p))
    els.append(f'<div class="cap clip" id="p{n}" data-start="{s:.2f}" data-duration="{e-s:.2f}" data-track-index="1">{spans}</div>')
    js.append(f'tl.fromTo("#p{n}",{{opacity:0,y:14}},{{opacity:1,y:0,duration:0.12,ease:"power2.out"}},{s:.2f});')
    for j, w in enumerate(p):
        js.append(f'tl.to("#p{n}w{j}",{{color:"#FFD83B",duration:0.05}},{w["s"]:.2f});')

open("index.html", "w").write(f"""<!doctype html>
<html lang="en"><head><meta charset="UTF-8" />
<meta name="viewport" content="width=1080, height=1920" />
<script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
<style>
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{width:1080px;height:1920px;overflow:hidden;background:#000}}
#root{{position:relative;width:1080px;height:1920px}}
#v{{position:absolute;inset:0;width:1080px;height:1920px;object-fit:cover}}
.cap{{position:absolute;left:60px;right:60px;top:1330px;text-align:center;font:900 84px/1.12 "Helvetica Neue",Arial,sans-serif;
  text-transform:uppercase;color:#fff;letter-spacing:-0.01em;
  -webkit-text-stroke:10px #000;paint-order:stroke fill;text-shadow:0 6px 18px rgba(0,0,0,.55)}}
</style></head><body>
<div id="root" data-composition-id="main" data-start="0" data-duration="{DUR}" data-width="1080" data-height="1920">
<video id="v" class="clip" src="assets/rough_cut.mp4" data-start="0" data-duration="{DUR}" data-track-index="0" data-has-audio="true" playsinline></video>
{chr(10).join(els)}
</div>
<script>
window.__timelines = window.__timelines || {{}};
const tl = gsap.timeline({{ paused: true }});
{chr(10).join(js)}
window.__timelines["main"] = tl;
tl.seek(0);
</script></body></html>
""")
print(len(phrases), "caption phrases")
