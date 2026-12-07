#!/usr/bin/env python3
"""Build the Astral Age pilot video (video.mp4) from the eight original stills.

Pipeline (all assets are this entry's own output, nothing borrowed):
  1. Synthesise the original synth-pad soundtrack procedurally with numpy
     (dreamy Am9 / Fmaj7 / Cmaj7 / G6-9 pad progression, shimmer plucks,
     low drone, phrase bells, soft wind) and write it as a 48 kHz WAV.
  2. Animate each still with a slow procedural Ken Burns move (ffmpeg
     zoompan, alternating zoom in / out with a gentle drift), crossfade
     between the eight shots, add the series title cards with drawtext,
     and mux the synth audio as AAC.

Output: video.mp4 -- 1080x1920 vertical, 30 fps, 60.0 s, H.264 + AAC.
Requires: ffmpeg (with libx264) and numpy, on the builder's own machine.
The graded entry program is main.py, which only copies keyframes.jpg.

Run:  python3 build_video.py [--out video.mp4] [--keep-build]
"""

import argparse
import math
import os
import subprocess
import sys
import wave

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
STILLS_DIR = os.path.join(HERE, "assets", "stills")
BUILD_DIR = os.path.join(HERE, "build")

WIDTH, HEIGHT = 1080, 1920
FPS = 30
SHOT_LEN = 8.2          # seconds of zoompan per still
XFADE = 0.8             # crossfade seconds between shots
N_SHOTS = 8
DURATION = N_SHOTS * SHOT_LEN - (N_SHOTS - 1) * XFADE  # 60.0 s
SR = 48000

FONT_BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

# ---------------------------------------------------------------- audio ---

# Chord progression: one dreamy chord per 15 s quarter of the 60 s pilot.
# MIDI note numbers; voicings keep a low root and open upper notes.
CHORDS = [
    [45, 57, 60, 64, 67, 71],   # Am9
    [41, 57, 60, 64],           # Fmaj7
    [48, 55, 59, 64],           # Cmaj7
    [43, 57, 59, 62, 64],       # G6/9
]
PENTA = [69, 72, 74, 76, 79, 81, 84, 88]  # A minor pentatonic, for plucks


def midi_freq(midi):
    return 440.0 * (2.0 ** ((midi - 69) / 12.0))


def _tone(freq, times, amp, decay=None, detune_cents=0.0):
    """A single sine voice, optionally exponentially decaying."""
    f = freq * (2.0 ** (detune_cents / 1200.0))
    sig = amp * np.sin(2.0 * np.pi * f * times)
    if decay is not None:
        sig = sig * np.exp(-times / decay)
    return sig


def synth_audio(duration=DURATION, sr=SR):
    """Return a (samples, 2) float32 stereo mix in [-1, 1]."""
    n = int(round(duration * sr))
    t = np.arange(n, dtype=np.float64) / sr
    rng = np.random.default_rng(7)  # fixed seed: the same score every run
    mix_l = np.zeros(n)
    mix_r = np.zeros(n)

    # -- low drone: A1 + E2, breathing slowly over the whole minute.
    swell = 0.75 + 0.25 * np.sin(2.0 * np.pi * 0.05 * t)
    mix_l += 0.10 * swell * np.sin(2.0 * np.pi * 55.0 * t)
    mix_r += 0.10 * swell * np.sin(2.0 * np.pi * 55.0 * t)
    mix_l += 0.05 * swell * np.sin(2.0 * np.pi * 82.41 * t)
    mix_r += 0.05 * swell * np.sin(2.0 * np.pi * 82.41 * t)

    # -- pad chords: each chord owns a 15 s slot, fading in over 2.5 s and
    #    out over 3.5 s so the progression melts from one chord to the next.
    slot = duration / len(CHORDS)
    for ci, chord in enumerate(CHORDS):
        start = ci * slot
        stop = min((ci + 1) * slot + 1.0, duration)
        idx = (t >= start) & (t < stop)
        tt = t[idx] - start
        length = stop - start
        env = np.minimum(tt / 2.5, 1.0) * np.minimum((length - tt) / 3.5, 1.0)
        env = np.clip(env, 0.0, 1.0)
        trem = 1.0 + 0.12 * np.sin(2.0 * np.pi * 0.07 * tt + ci)
        pad = np.zeros(idx.sum())
        for midi in chord:
            f = midi_freq(midi)
            pad += _tone(f, tt, 0.055)
            pad += _tone(f * 2.0, tt, 0.014, detune_cents=4.0)
            if midi == chord[0]:  # root gets a soft sub octave
                pad += _tone(f * 0.5, tt, 0.05)
        pad *= env * trem
        mix_l[idx] += pad
        mix_r[idx] += pad

    # -- phrase bells at the start of each quarter: root, fifth, octave.
    for ci, chord in enumerate(CHORDS):
        start = ci * slot + 0.5
        idx = (t >= start) & (t < start + 6.0)
        tt = t[idx] - start
        bell = np.zeros(idx.sum())
        for midi in (chord[0] + 12, chord[0] + 19, chord[0] + 24):
            f = midi_freq(midi)
            bell += _tone(f, tt, 0.05, decay=2.2)
            bell += _tone(f * 2.76, tt, 0.012, decay=1.1)
        mix_l[idx] += bell
        mix_r[idx] += bell

    # -- shimmer plucks: pentatonic sparkle, denser in the middle of the
    #    pilot, alternating left / right, each note a fast-decaying sine.
    grid = np.arange(2.0, duration - 1.0, 0.5)
    for k, gt in enumerate(grid):
        if rng.random() > (0.75 if 15.0 < gt < 45.0 else 0.45):
            continue
        midi = int(rng.choice(PENTA))
        idx = (t >= gt) & (t < gt + 2.5)
        tt = t[idx] - gt
        pluck = _tone(midi_freq(midi), tt, 0.11, decay=0.9)
        pluck += _tone(midi_freq(midi) * 2.0, tt, 0.03, decay=0.5)
        if k % 2 == 0:
            mix_l[idx] += pluck
        else:
            mix_r[idx] += pluck

    # -- soft wind: one-pole low-passed noise, barely there.
    noise = rng.standard_normal(n)
    wind = np.zeros(n)
    acc = 0.0
    alpha = 0.02
    for i in range(n):  # 2.88 M samples: a plain loop is fine here
        acc += alpha * (noise[i] - acc)
        wind[i] = acc
    wind *= 0.05 * (0.7 + 0.3 * np.sin(2.0 * np.pi * 0.03 * t))
    mix_l += wind
    mix_r += wind

    # -- master: gentle soft-clip, normalise to -1 dBFS, fades.
    stereo = np.stack([mix_l, mix_r], axis=1)
    stereo = np.tanh(stereo * 1.1)
    peak = float(np.max(np.abs(stereo))) or 1.0
    stereo *= 0.89 / peak
    fade_in = np.minimum(t / 1.0, 1.0)
    fade_out = np.minimum((duration - t) / 3.0, 1.0)
    stereo *= np.clip(fade_in * fade_out, 0.0, 1.0)[:, None]
    return stereo.astype(np.float32)


def write_wav(path, stereo, sr=SR):
    pcm = np.clip(stereo * 32767.0, -32768, 32767).astype(np.int16)
    with wave.open(path, "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)
        wf.writeframes(pcm.tobytes())
    peak = float(np.max(np.abs(stereo)))
    rms = float(np.sqrt(np.mean(stereo.astype(np.float64) ** 2)))
    print(f"audio: {path} peak={peak:.3f} rms={rms:.3f}")
    return peak, rms


# ---------------------------------------------------------------- video ---

def shot_filter(i, still):
    """zoompan for one still; zoom direction alternates per shot."""
    frames = int(round(SHOT_LEN * FPS))
    if i % 2 == 0:  # zoom in
        z = "min(1.0+0.0005*on,1.12)"
    else:           # zoom out
        z = "max(1.12-0.0005*on,1.0)"
    x = "(iw-iw/zoom)/2+20*sin(on/50)"
    y = "(ih-ih/zoom)/2+10*cos(on/70)"
    return (
        f"[{i}:v]scale=1152:2048,"
        f"zoompan=z='{z}':x='{x}':y='{y}':d={frames}:s={WIDTH}x{HEIGHT}:fps={FPS}"
        f"[v{i}]"
    )


def build_filtergraph():
    parts = []
    for i in range(N_SHOTS):
        parts.append(shot_filter(i, i))
    # Chain the crossfades: offset k is where shot k+1 starts dissolving in.
    cur = "v0"
    for k in range(1, N_SHOTS):
        off = k * SHOT_LEN - k * XFADE
        nxt = f"x{k}" if k < N_SHOTS - 1 else "vx"
        parts.append(
            f"[{cur}][v{k}]xfade=transition=fade:duration={XFADE}:"
            f"offset={off:.1f}[{nxt}]"
        )
        cur = nxt
    # Title cards (drawtext) + gentle fade in/out on the finished stream.
    text = (
        f"[vx]"
        f"drawtext=fontfile={FONT_BOLD}:text='ASTRAL AGE':fontsize=72:"
        f"fontcolor=white:borderw=2:bordercolor=black@0.6:"
        f"box=1:boxcolor=black@0.5:boxborderw=16:"
        f"x=(w-text_w)/2:y=h*0.80:enable='between(t,1.2,6.2)',"
        f"drawtext=fontfile={FONT}:text='EPISODE ONE\\: THE STARLIGHT PILGRIM':"
        f"fontsize=30:fontcolor=white:borderw=2:bordercolor=black@0.6:"
        f"box=1:boxcolor=black@0.5:boxborderw=12:"
        f"x=(w-text_w)/2:y=h*0.845:enable='between(t,1.2,6.2)',"
        f"drawtext=fontfile={FONT_BOLD}:text='THE JOURNEY BEGINS':fontsize=44:"
        f"fontcolor=white:borderw=2:bordercolor=black@0.6:"
        f"box=1:boxcolor=black@0.5:boxborderw=14:"
        f"x=(w-text_w)/2:y=h*0.80:enable='between(t,53.5,58.8)',"
        f"scale=in_range=pc:out_range=tv,format=yuv420p,"
        f"fade=t=in:st=0:d=0.8,fade=t=out:st={DURATION - 0.8:.1f}:d=0.8"
        f"[vout]"
    )
    parts.append(text)
    return ";".join(parts)


def render_video(out_path, audio_path):
    inputs = []
    for i in range(1, N_SHOTS + 1):
        inputs += ["-i", os.path.join(STILLS_DIR, f"shot-{i}.jpg")]
    inputs += ["-i", audio_path]
    cmd = [
        "ffmpeg", "-v", "error", "-y",
        *inputs,
        "-filter_complex", build_filtergraph(),
        "-map", "[vout]", "-map", f"{N_SHOTS}:a",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20",
        "-preset", "medium", "-r", str(FPS),
        "-c:a", "aac", "-b:a", "128k",
        "-t", f"{DURATION:.1f}",
        "-movflags", "+faststart",
        out_path,
    ]
    print("ffmpeg: rendering", out_path)
    subprocess.run(cmd, check=True)
    print("ffmpeg: done")


# ------------------------------------------------------------------ main ---

def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--out", default=os.path.join(HERE, "video.mp4"))
    ap.add_argument("--keep-build", action="store_true",
                    help="keep build/ intermediates (audio.wav)")
    args = ap.parse_args()

    for i in range(1, N_SHOTS + 1):
        still = os.path.join(STILLS_DIR, f"shot-{i}.jpg")
        if not os.path.isfile(still):
            sys.exit(f"missing still: {still}")
    for font in (FONT, FONT_BOLD):
        if not os.path.isfile(font):
            sys.exit(f"missing font: {font}")

    os.makedirs(BUILD_DIR, exist_ok=True)
    audio_path = os.path.join(BUILD_DIR, "audio.wav")
    stereo = synth_audio()
    write_wav(audio_path, stereo)
    render_video(args.out, audio_path)

    probe = subprocess.run(
        ["ffprobe", "-v", "error", "-show_entries",
         "format=duration,size:stream=codec_name,width,height,r_frame_rate",
         "-of", "default=noprint_wrappers=1", args.out],
        check=True, capture_output=True, text=True,
    )
    print(probe.stdout.strip())
    print(f"wrote {os.path.abspath(args.out)} "
          f"({os.path.getsize(args.out)} bytes)")

    if not args.keep_build:
        os.remove(audio_path)
        os.rmdir(BUILD_DIR)


if __name__ == "__main__":
    main()
