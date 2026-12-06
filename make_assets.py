#!/usr/bin/env python3
"""아이콘·OG 이미지 생성 — 첫해 아기수첩 (단단콩)"""
import os
from PIL import Image, ImageDraw, ImageFilter, ImageFont

OUT = os.path.dirname(os.path.abspath(__file__))
PEACH = (240, 156, 120)
PEACH_D = (209, 122, 85)
MINT = (111, 195, 165)
LAV = (169, 139, 232)
PLUM = (74, 59, 66)
INK = (92, 74, 80)
SUB = (158, 140, 145)
FONT_B = "/workspace/fonts/NanumGothic-ExtraBold.ttf"
FONT_R = "/workspace/fonts/NanumGothic-Regular.ttf"


def grad(size, stops):
    """stops: [(t, (r,g,b)), ...] 대각선 그라데이션"""
    try:
        import numpy as np
    except Exception:
        return Image.new("RGB", size, stops[0][1])
    w, h = size
    yy, xx = np.mgrid[0:h, 0:w].astype(np.float32)
    t = np.clip(xx / max(1, w - 1) * 0.62 + yy / max(1, h - 1) * 0.38, 0, 1)
    ts = [s[0] for s in stops]
    cs = [np.array(s[1], dtype=np.float32) for s in stops]
    arr = np.zeros((h, w, 3), dtype=np.float32)
    for i in range(len(stops) - 1):
        lo, hi = ts[i], ts[i + 1]
        m = (t >= lo) & (t <= hi)
        k = np.clip((t - lo) / max(1e-6, hi - lo), 0, 1)[:, :, None]
        arr = np.where(m[:, :, None], cs[i][None, None, :] + (cs[i + 1] - cs[i])[None, None, :] * k, arr)
    return Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8), "RGB")


def bottle(layer, cx, cy, s, body=True):
    """아기 젖병 — s: 전체 높이 기준 스케일"""
    d = ImageDraw.Draw(layer)
    w = s * 0.40
    h = s * 0.60
    x0, y0 = cx - w / 2, cy - h / 2 + s * 0.08
    # 몸통
    d.rounded_rectangle([x0, y0, x0 + w, y0 + h], radius=w * 0.40, fill=(255, 255, 255, 245))
    # 우유
    d.rounded_rectangle([x0 + w * 0.09, y0 + h * 0.47, x0 + w * 0.91, y0 + h * 0.90],
                        radius=w * 0.22, fill=PEACH + (235,))
    # 눈금
    for i, ww in enumerate([0.44, 0.32, 0.4]):
        yy = y0 + h * (0.56 + i * 0.11)
        d.rounded_rectangle([x0 + w * 0.22, yy, x0 + w * 0.22 + w * ww * 0.5, yy + max(2, s * 0.012)],
                            radius=s * 0.006, fill=(255, 255, 255, 235))
    # 젖꼭지 캡
    d.rounded_rectangle([cx - w * 0.33, y0 - s * 0.10, cx + w * 0.33, y0 + s * 0.02],
                        radius=s * 0.035, fill=(226, 244, 236, 255))
    d.rounded_rectangle([cx - w * 0.16, y0 - s * 0.155, cx + w * 0.16, y0 - s * 0.075],
                        radius=s * 0.03, fill=PEACH + (255,))
    # 링
    d.rounded_rectangle([cx - w * 0.38, y0 + s * 0.005, cx + w * 0.38, y0 + s * 0.045],
                        radius=s * 0.02, fill=(247, 226, 210, 255))


def heart(d, cx, cy, r, col):
    d.ellipse([cx - r, cy - r * .9, cx + r * .05, cy + r * .15], fill=col)
    d.ellipse([cx - r * .05, cy - r * .9, cx + r, cy + r * .15], fill=col)
    d.polygon([(cx - r * .98, cy - r * .12), (cx + r * .98, cy - r * .12), (cx, cy + r * 1.05)], fill=col)


def make_icon(size, maskable=False):
    S = size * 4
    base = grad((S, S), [(0.0, (255, 252, 247)), (0.55, (255, 227, 206)), (1.0, (224, 244, 234))]).convert("RGBA")
    # 둥근 사각형 마스크 (maskable은 꽉 채움)
    mask = Image.new("L", (S, S), 0)
    md = ImageDraw.Draw(mask)
    if maskable:
        md.rectangle([0, 0, S, S], fill=255)
    else:
        md.rounded_rectangle([0, 0, S, S], radius=int(S * 0.235), fill=255)
    out = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    out.paste(base, (0, 0), mask)

    # 부드러운 빛
    glow = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([-S * .28, -S * .34, S * .66, S * .5], fill=(255, 255, 255, 120))
    glow = glow.filter(ImageFilter.GaussianBlur(S * .07))
    glow.putalpha(Image.composite(glow.getchannel("A"), Image.new("L", (S, S), 0), mask))
    out = Image.alpha_composite(out, glow)

    lyr = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    scale = 0.72 if maskable else 0.86
    bottle(lyr, S * 0.5, S * 0.52, S * scale)

    # 작은 하트·콩 장식
    d = ImageDraw.Draw(lyr)
    heart(d, S * (0.74 if not maskable else 0.70), S * (0.28 if not maskable else 0.30), S * 0.038, (240, 156, 120, 230))
    d.ellipse([S * 0.26 - S * .018, S * 0.24 - S * .018, S * 0.26 + S * .018, S * 0.24 + S * .018], fill=(111, 195, 165, 170))
    d.ellipse([S * 0.72 - S * .012, S * 0.72 - S * .012, S * 0.72 + S * .012, S * 0.72 + S * .012], fill=(169, 139, 232, 150))

    # 그림자
    sh = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    sd = ImageDraw.Draw(sh)
    sd.ellipse([S * .30, S * .74, S * .70, S * .83], fill=(190, 120, 90, 45))
    sh = sh.filter(ImageFilter.GaussianBlur(S * .02))
    out = Image.alpha_composite(out, sh)
    out = Image.alpha_composite(out, lyr)

    # 마스크 밖 정리
    final = Image.new("RGBA", (S, S), (0, 0, 0, 0))
    final.paste(out, (0, 0), mask)
    return final.resize((size, size), Image.LANCZOS)


def make_og():
    W, H = 1200, 630
    img = grad((W, H), [(0.0, (255, 252, 247)), (0.5, (255, 232, 214)), (1.0, (226, 246, 236))]).convert("RGBA")
    # 빛
    glow = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse([W * .55, -H * .45, W * 1.25, H * .75], fill=(255, 255, 255, 190))
    glow = glow.filter(ImageFilter.GaussianBlur(60))
    img = Image.alpha_composite(img, glow)

    d = ImageDraw.Draw(img)
    # 아이콘 카드
    icon = make_icon(300)
    card = Image.new("RGBA", (360, 360), (0, 0, 0, 0))
    cd = ImageDraw.Draw(card)
    cd.rounded_rectangle([0, 0, 360, 360], radius=70, fill=(255, 255, 255, 235))
    card.alpha_composite(icon.resize((300, 300), Image.LANCZOS).convert("RGBA"), (30, 30))
    img.alpha_composite(card, (86, 130))

    f_title = ImageFont.truetype(FONT_B, 86)
    f_sub = ImageFont.truetype(FONT_R, 36)
    f_small = ImageFont.truetype(FONT_R, 27)
    f_chip = ImageFont.truetype(FONT_B, 30)

    d.text((500, 170), "첫해 아기수첩", font=f_title, fill=PLUM)
    d.text((504, 286), "수유 · 수면 · 기저귀, 버튼 한 번이면 남아요", font=f_sub, fill=INK)
    d.text((504, 344), "생후 D+n · 백일 · 첫돌 자동 계산 · 1080 리포트 카드", font=f_small, fill=SUB)

    chips = ["🤱 모유", "🍼 분유", "😴 수면", "🧷 기저귀"]
    x = 504
    for c in chips:
        bb = d.textbbox((0, 0), c, font=f_chip)
        w = bb[2] - bb[0] + 44
        if x + w > W - 70:
            x = 504
        d.rounded_rectangle([x, 408, x + w, 470], radius=31, fill=(255, 255, 255, 225))
        d.text((x + 22, 424), c, font=f_chip, fill=PEACH_D)
        x += w + 12

    d.text((88, 540), "단단콩 · 무료 웹앱 · 광고 없음 · 기록은 내 폰에만", font=f_small, fill=SUB)
    return img.convert("RGB")


if __name__ == "__main__":
    os.makedirs(os.path.join(OUT, "icons"), exist_ok=True)
    make_icon(192).save(os.path.join(OUT, "icons", "icon-192.png"))
    make_icon(512).save(os.path.join(OUT, "icons", "icon-512.png"))
    make_icon(512, maskable=True).save(os.path.join(OUT, "icons", "icon-maskable-512.png"))
    make_icon(180).save(os.path.join(OUT, "apple-touch-icon.png"))
    make_og().save(os.path.join(OUT, "og.png"), optimize=True)
    print("done")
