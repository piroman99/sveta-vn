# -*- coding: utf-8 -*-
"""wav -> mp3 локально, без ffmpeg и без станции (lameenc в workspace/.pylibs).

    PYTHONPATH=../../.pylibs python3 tools/_sveta_mp3_local.py [--all]

Параметры те же, что давал ffmpeg на станции: моно, 24 кГц, 64 кбит/с.
Пропускает mp3, которые уже не старше своего wav.
"""
import os
import sys
import wave

import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))))), '.pylibs'))
import lameenc  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
SV = os.path.dirname(HERE)
RAW = os.path.join(SV, '_vo', 'raw')
MP3 = os.path.join(SV, '_vo', 'mp3')
RATE = 24000
BITRATE = 64


def read_wav(path):
    with wave.open(path, 'rb') as w:
        ch, sw, sr, n = w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getnframes()
        data = w.readframes(n)
    if sw != 2:
        raise SystemExit('ожидался 16-битный wav: %s (%d байт на сэмпл)' % (path, sw))
    a = np.frombuffer(data, dtype='<i2').astype(np.float32) / 32768.0
    if ch > 1:
        a = a.reshape(-1, ch).mean(axis=1)
    return a, sr


def resample(a, sr, to=RATE):
    if sr == to:
        return a
    n_out = int(round(len(a) * to / float(sr)))
    x = np.linspace(0, len(a) - 1, n_out, dtype=np.float64)
    i = np.floor(x).astype(np.int64)
    i = np.clip(i, 0, len(a) - 2)
    frac = x - i
    return (a[i] * (1 - frac) + a[i + 1] * frac).astype(np.float32)


def encode(a):
    pcm = (np.clip(a, -1, 1) * 32767.0).astype('<i2').tobytes()
    enc = lameenc.Encoder()
    enc.set_bit_rate(BITRATE)
    enc.set_in_sample_rate(RATE)
    enc.set_channels(1)
    enc.set_quality(2)
    return enc.encode(pcm) + enc.flush()


def main():
    force = '--all' in sys.argv
    os.makedirs(MP3, exist_ok=True)
    todo = []
    for w in sorted(f for f in os.listdir(RAW) if f.endswith('.wav')):
        src = os.path.join(RAW, w)
        dst = os.path.join(MP3, w[:-4] + '.mp3')
        if force or not os.path.exists(dst) or os.path.getmtime(dst) < os.path.getmtime(src):
            todo.append((w, src, dst))
    print('wav: %d, к конвертации: %d' % (len(os.listdir(RAW)), len(todo)))
    for w, src, dst in todo:
        a, sr = read_wav(src)
        mp3 = encode(resample(a, sr))
        with open(dst, 'wb') as fh:
            fh.write(mp3)
        print('  %-24s %5.1f с -> %6d Б' % (w[:-4], len(a) / float(sr), len(mp3)))


if __name__ == '__main__':
    main()
