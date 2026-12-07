#!/usr/bin/env python3
"""Rough cut: reporter audio runs throughout; picture cuts between her (A-roll) and b-roll.
Edit SHOTS to change the cut, then:  python rough_cut.py   -> rough_cut.mp4"""
import subprocess
A = "7c69f46ed9134b698424158bc4d09a08.mov"
# (source, source_start, timeline_start, timeline_end)  -- matched to the transcript
SHOTS = [
 (A,           0.0,  0.0,  6.0),   # intro on camera
 ("IMG_3209.MOV", 0.0,  6.0,  9.4),   # "located in the Nebraska Union"
 ("IMG_3201.MOV", 3.5,  9.4, 12.1),   # Husker Gaming Center sign
 ("IMG_3205.MOV", 3.0, 12.1, 20.1),   # "40 games... computers, Xbox..."
 ("IMG_3204.MOV", 0.0, 20.1, 22.6),   # "different experience"
 ("IMG_3206.MOV", 0.0, 22.6, 29.7),   # treadmill / simulator
 ("IMG_3205.MOV", 12.0, 29.7, 34.1),  # virtual reality
 (A,          34.1, 34.1, 44.8),   # "relax, recharge... family" on camera
 ("IMG_3203.MOV", 0.5, 44.8, 56.9),   # free until Dec 19 / $3 an hour (front desk)
 (A,          56.9, 56.9, 62.0),   # on camera
 ("IMG_3205.MOV", 8.5, 62.0, 72.4),   # log in to computers
 (A,          72.4, 72.4, 83.8),   # sign-off on camera
]
cmd = ["ffmpeg","-y","-loglevel","error"]
for src,ss,t0,t1 in SHOTS: cmd += ["-ss",str(ss),"-t",str(round(t1-t0,3)),"-i",src]
cmd += ["-i",A]
vf = "".join(f"[{i}:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,fps=30,setsar=1,setpts=PTS-STARTPTS[v{i}];" for i in range(len(SHOTS)))
vf += "".join(f"[v{i}]" for i in range(len(SHOTS))) + f"concat=n={len(SHOTS)}:v=1:a=0[v];"
vf += f"[{len(SHOTS)}:a]loudnorm=I=-16:TP=-1.5[a]"
cmd += ["-filter_complex",vf,"-map","[v]","-map","[a]","-t",str(SHOTS[-1][3]),
        "-c:v","libx264","-crf","20","-preset","fast","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","rough_cut.mp4"]
subprocess.run(cmd, check=True); print("wrote rough_cut.mp4")
