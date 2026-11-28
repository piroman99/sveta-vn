#!/usr/bin/env python3
"""Временные заглушки логотипа и эмблемы перехода (пока нет своего знака).

    python3 tools/_sveta_logo_stub.py
Пишет vn/img/logo.png и vn/img/trans_logo.png — тёмный диск с «С».
Настоящий знак заменит их, движок читает по этим же путям.
"""
import os

from PIL import Image, ImageDraw, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
IMG = os.path.join(os.path.dirname(HERE), 'vn', 'img')

FONT_CANDIDATES = [
    '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf',
    '/usr/share/fonts/truetype/liberation/LiberationSerif-Bold.ttf',
]


def font(size):
    for p in FONT_CANDIDATES:
        if os.path.exists(p):
            return ImageFont.truetype(p, size)
    return ImageFont.load_default()


def make(size, path):
    im = Image.new('RGBA', (size, size), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse((10, 10, size - 10, size - 10), fill=(22, 26, 34, 255),
              outline=(214, 196, 160, 255), width=max(6, size // 48))
    f = font(int(size * 0.52))
    box = d.textbbox((0, 0), 'С', font=f)
    d.text(((size - (box[2] - box[0])) / 2 - box[0], (size - (box[3] - box[1])) / 2 - box[1]),
           'С', font=f, fill=(214, 196, 160, 255))
    im.save(path)
    print(path, os.path.getsize(path), 'Б')


if __name__ == '__main__':
    os.makedirs(IMG, exist_ok=True)
    make(512, os.path.join(IMG, 'logo.png'))
    make(512, os.path.join(IMG, 'trans_logo.png'))
