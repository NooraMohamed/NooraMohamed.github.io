#!/usr/bin/env python3
"""Usage: python transcribe.py <video> [model=base.en]  -> transcripts/<name>.{txt,srt,json}"""
import sys, os, json, subprocess
from faster_whisper import WhisperModel
src = sys.argv[1]; model = sys.argv[2] if len(sys.argv) > 2 else "base.en"
name = os.path.splitext(os.path.basename(src))[0]
out = os.path.join(os.path.dirname(os.path.abspath(__file__)), "transcripts")
wav = f"/tmp/{name}.wav"
subprocess.run(["ffmpeg","-y","-loglevel","error","-i",src,"-ar","16000","-ac","1",wav],check=True)
m = WhisperModel(model, device="cpu", compute_type="int8")
segs, info = m.transcribe(wav, word_timestamps=True, vad_filter=True)
segs = list(segs)
ts = lambda t: f"{int(t//3600):02}:{int(t%3600//60):02}:{t%60:06.3f}".replace(".",",")
open(f"{out}/{name}.txt","w").write("\n".join(s.text.strip() for s in segs))
open(f"{out}/{name}.srt","w").write("\n".join(f"{i+1}\n{ts(s.start)} --> {ts(s.end)}\n{s.text.strip()}\n" for i,s in enumerate(segs)))
json.dump([{"start":s.start,"end":s.end,"text":s.text.strip(),"words":[{"w":w.word,"start":w.start,"end":w.end} for w in s.words]} for s in segs],open(f"{out}/{name}.json","w"),indent=1)
os.remove(wav); print(f"{name}: {len(segs)} segments, {info.duration:.0f}s")
