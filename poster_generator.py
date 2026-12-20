"""3840x2160 (4K, 300 DPI) print-ready romantic poster generator for Our Love, Our Forever."""

from __future__ import annotations

import random
from pathlib import Path
from typing import Any, Dict

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont

POSTER_W, POSTER_H = 3840, 2160


def _load_font(fonts_dir: Path, candidates: list[str], size: int) -> ImageFont.FreeTypeFont:
    for name in candidates:
        fp = fonts_dir / name
        if fp.exists():
            try:
                return ImageFont.truetype(str(fp), size)
            except OSError:
                continue
    for sys_cand in ["C:/Windows/Fonts/georgiai.ttf", "C:/Windows/Fonts/georgia.ttf", "arial.ttf"]:
        if Path(sys_cand).exists():
            try:
                return ImageFont.truetype(sys_cand, size)
            except OSError:
                continue
    return ImageFont.load_default()


def _draw_glow_heart(
    base_rgba: Image.Image,
    cx: float,
    cy: float,
    scale: float,
    fill_color=(255, 130, 185, 245),
    outline_color=(255, 225, 240, 255),
    glow_radius: int = 16,
) -> Image.Image:
    layer = Image.new("RGBA", base_rgba.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(layer)
    t = np.linspace(0, 2 * np.pi, 180)
    hx = 16 * (np.sin(t) ** 3)
    hy = -(13 * np.cos(t) - 5 * np.cos(2 * t) - 2 * np.cos(3 * t) - np.cos(4 * t))
    pts = [(cx + x * scale, cy + y * scale) for x, y in zip(hx, hy)]
    draw.polygon(pts, fill=fill_color)
    draw.line(pts + [pts[0]], fill=outline_color, width=max(2, int(scale * 0.9)), joint="curve")
    glow = layer.filter(ImageFilter.GaussianBlur(radius=glow_radius))
    out = Image.alpha_composite(base_rgba, glow)
    return Image.alpha_composite(out, layer)


def _draw_glow_text(
    base_rgba: Image.Image,
    pos: tuple[float, float],
    text: str,
    font: ImageFont.FreeTypeFont,
    fill=(255, 236, 245, 255),
    glow_color=(255, 95, 165, 175),
    anchor: str = "mm",
    glow_radius: int = 14,
) -> Image.Image:
    glow_layer = Image.new("RGBA", base_rgba.size, (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow_layer)
    gd.text(pos, text, font=font, fill=glow_color, anchor=anchor)
    glow_layer = glow_layer.filter(ImageFilter.GaussianBlur(radius=glow_radius))

    crisp_layer = Image.new("RGBA", base_rgba.size, (0, 0, 0, 0))
    cd = ImageDraw.Draw(crisp_layer)
    cd.text(pos, text, font=font, fill=fill, anchor=anchor)

    out = Image.alpha_composite(base_rgba, glow_layer)
    return Image.alpha_composite(out, crisp_layer)


def generate_4k_poster(
    original_photo_path: str | Path,
    outline_transparent_path: str | Path,
    fonts_dir: str | Path,
    generated_dir: str | Path,
    web_images_dir: str | Path,
    title: str = "MY DAPPU",
    subtitle: str = "A Thousand Languages, One Love.",
    footer_quote: str = "Wherever you are, I will always be there with you.",
    footer_subline: str = "Different languages. One heart. One forever.  •  Forever Yours, Your Chitti",
    seed: int = 77,
) -> Dict[str, Any]:
    """Compose a 3840x2160 (300 DPI) print-ready romantic keepsake poster using Pillow."""
    original_photo_path = Path(original_photo_path)
    outline_transparent_path = Path(outline_transparent_path)
    fonts_dir = Path(fonts_dir)
    generated_dir = Path(generated_dir)
    web_images_dir = Path(web_images_dir)
    generated_dir.mkdir(parents=True, exist_ok=True)
    web_images_dir.mkdir(parents=True, exist_ok=True)

    yy, xx = np.mgrid[0:POSTER_H, 0:POSTER_W]
    d_left = np.hypot((xx - POSTER_W * 0.28) / (POSTER_W * 0.55), (yy - POSTER_H * 0.50) / (POSTER_H * 0.65))
    d_right = np.hypot((xx - POSTER_W * 0.72) / (POSTER_W * 0.55), (yy - POSTER_H * 0.50) / (POSTER_H * 0.65))
    glow_bg = np.clip(1.0 - np.minimum(d_left, d_right), 0.0, 1.0)
    vig = np.clip(1.0 - np.hypot((xx - POSTER_W * 0.5) / (POSTER_W * 0.68), (yy - POSTER_H * 0.5) / (POSTER_H * 0.68)), 0.0, 1.0)

    bg = np.zeros((POSTER_H, POSTER_W, 3), dtype=np.uint8)
    bg[:, :, 0] = np.clip(6 + glow_bg * 34 + vig * 10, 0, 255).astype(np.uint8)
    bg[:, :, 1] = np.clip(2 + glow_bg * 6 + vig * 3, 0, 255).astype(np.uint8)
    bg[:, :, 2] = np.clip(10 + glow_bg * 22 + vig * 8, 0, 255).astype(np.uint8)
    canvas = Image.fromarray(bg, mode="RGB").convert("RGBA")

    rng = random.Random(seed)
    stars = Image.new("RGBA", (POSTER_W, POSTER_H), (0, 0, 0, 0))
    sd = ImageDraw.Draw(stars)
    for _ in range(420):
        px = rng.randint(40, POSTER_W - 40)
        py = rng.randint(40, POSTER_H - 40)
        r = rng.choice([1, 2, 2, 3, 4])
        col = rng.choice([
            (255, 200, 228, 120),
            (242, 208, 148, 110),
            (244, 196, 162, 115),
            (255, 245, 250, 155),
        ])
        sd.ellipse([px - r, py - r, px + r, py + r], fill=col)
    canvas = Image.alpha_composite(canvas, stars)

    frame_layer = Image.new("RGBA", (POSTER_W, POSTER_H), (0, 0, 0, 0))
    fd = ImageDraw.Draw(frame_layer)
    fd.rounded_rectangle([58, 58, POSTER_W - 58, POSTER_H - 58], radius=26, outline=(228, 185, 132, 130), width=3)
    fd.rounded_rectangle([78, 78, POSTER_W - 78, POSTER_H - 78], radius=20, outline=(255, 152, 198, 95), width=2)
    for cx, cy in [(78, 78), (POSTER_W - 78, 78), (78, POSTER_H - 78), (POSTER_W - 78, POSTER_H - 78)]:
        fd.polygon([(cx, cy - 12), (cx + 12, cy), (cx, cy + 12), (cx - 12, cy)], fill=(242, 202, 145, 210))
    canvas = Image.alpha_composite(canvas, frame_layer)

    font_title = _load_font(fonts_dir, ["CormorantGaramond-Regular.ttf", "PlusJakartaSans.ttf"], 124)
    font_script_md = _load_font(fonts_dir, ["GreatVibes-Regular.ttf", "DancingScript.ttf"], 104)
    font_serif_sub = _load_font(fonts_dir, ["CormorantGaramond-Italic.ttf", "CormorantGaramond-Regular.ttf"], 66)
    font_caption = _load_font(fonts_dir, ["CormorantGaramond-Italic.ttf", "CormorantGaramond-Regular.ttf"], 42)
    font_micro = _load_font(fonts_dir, ["PlusJakartaSans.ttf", "CormorantGaramond-Regular.ttf"], 30)

    raw_title = title.replace("❤️", "").strip().upper()
    spaced_title = "  ".join(raw_title) if len(raw_title) <= 12 else raw_title
    tmp_draw = ImageDraw.Draw(canvas)
    tbbox = tmp_draw.textbbox((0, 0), spaced_title, font=font_title)
    tw = tbbox[2] - tbbox[0]
    title_cx = POSTER_W // 2 - 42
    title_cy = 200
    canvas = _draw_glow_text(
        canvas,
        (title_cx, title_cy),
        spaced_title,
        font_title,
        fill=(255, 240, 248, 255),
        glow_color=(255, 102, 170, 175),
        anchor="mm",
        glow_radius=18,
    )
    canvas = _draw_glow_heart(
        canvas,
        cx=title_cx + tw * 0.5 + 72,
        cy=title_cy + 4,
        scale=2.8,
        fill_color=(255, 118, 178, 245),
        outline_color=(255, 232, 244, 255),
        glow_radius=14,
    )
    canvas = _draw_glow_text(
        canvas,
        (POSTER_W // 2, 338),
        subtitle,
        font_serif_sub,
        fill=(246, 198, 222, 248),
        glow_color=(230, 115, 175, 110),
        anchor="mm",
        glow_radius=10,
    )

    panel_w, panel_h = 1600, 900
    panel_y = 515
    left_x = 185
    right_x = POSTER_W - 185 - panel_w

    orig = Image.open(original_photo_path).convert("RGBA")
    orig_fit = orig.resize((panel_w, panel_h), Image.Resampling.LANCZOS)

    photo_card = Image.new("RGBA", (POSTER_W, POSTER_H), (0, 0, 0, 0))
    p_glow = Image.new("RGBA", (POSTER_W, POSTER_H), (0, 0, 0, 0))
    ImageDraw.Draw(p_glow).rounded_rectangle(
        [left_x - 16, panel_y - 16, left_x + panel_w + 16, panel_y + panel_h + 16],
        radius=24,
        fill=(255, 120, 178, 70),
    )
    p_glow = p_glow.filter(ImageFilter.GaussianBlur(radius=28))
    canvas = Image.alpha_composite(canvas, p_glow)

    rmask = Image.new("L", (panel_w, panel_h), 0)
    ImageDraw.Draw(rmask).rounded_rectangle([0, 0, panel_w, panel_h], radius=18, fill=255)
    photo_card.paste(orig_fit, (left_x, panel_y), rmask)
    pd = ImageDraw.Draw(photo_card)
    pd.rounded_rectangle(
        [left_x - 6, panel_y - 6, left_x + panel_w + 6, panel_y + panel_h + 6],
        radius=20,
        outline=(235, 194, 140, 210),
        width=3,
    )
    pd.rounded_rectangle(
        [left_x - 16, panel_y - 16, left_x + panel_w + 16, panel_y + panel_h + 16],
        radius=26,
        outline=(255, 152, 198, 120),
        width=2,
    )
    canvas = Image.alpha_composite(canvas, photo_card)

    r_glow = Image.new("RGBA", (POSTER_W, POSTER_H), (0, 0, 0, 0))
    ImageDraw.Draw(r_glow).rounded_rectangle(
        [right_x - 14, panel_y - 14, right_x + panel_w + 14, panel_y + panel_h + 14],
        radius=24,
        fill=(255, 110, 175, 58),
    )
    r_glow = r_glow.filter(ImageFilter.GaussianBlur(radius=28))
    canvas = Image.alpha_composite(canvas, r_glow)

    outline_panel = Image.new("RGBA", (POSTER_W, POSTER_H), (0, 0, 0, 0))
    op_bg = Image.new("RGBA", (panel_w, panel_h), (12, 4, 14, 210))
    op_mask = Image.new("L", (panel_w, panel_h), 0)
    ImageDraw.Draw(op_mask).rounded_rectangle([0, 0, panel_w, panel_h], radius=18, fill=255)
    outline_panel.paste(op_bg, (right_x, panel_y), op_mask)

    outline_art = Image.open(outline_transparent_path).convert("RGBA").resize((panel_w, panel_h), Image.Resampling.LANCZOS)
    outline_panel.paste(outline_art, (right_x, panel_y), outline_art)
    od = ImageDraw.Draw(outline_panel)
    od.rounded_rectangle(
        [right_x - 6, panel_y - 6, right_x + panel_w + 6, panel_y + panel_h + 6],
        radius=20,
        outline=(255, 165, 208, 195),
        width=3,
    )
    od.rounded_rectangle(
        [right_x - 16, panel_y - 16, right_x + panel_w + 16, panel_y + panel_h + 16],
        radius=26,
        outline=(235, 194, 140, 110),
        width=2,
    )
    canvas = Image.alpha_composite(canvas, outline_panel)

    div_layer = Image.new("RGBA", (POSTER_W, POSTER_H), (0, 0, 0, 0))
    dd = ImageDraw.Draw(div_layer)
    cx_mid = POSTER_W // 2
    dd.line([(cx_mid, panel_y + 40), (cx_mid, panel_y + panel_h // 2 - 48)], fill=(235, 194, 140, 120), width=2)
    dd.line([(cx_mid, panel_y + panel_h // 2 + 48), (cx_mid, panel_y + panel_h - 40)], fill=(235, 194, 140, 120), width=2)
    canvas = Image.alpha_composite(canvas, div_layer)
    canvas = _draw_glow_heart(
        canvas,
        cx=cx_mid,
        cy=panel_y + panel_h // 2,
        scale=1.7,
        fill_color=(255, 145, 198, 235),
        outline_color=(255, 235, 245, 255),
        glow_radius=12,
    )

    canvas = _draw_glow_text(
        canvas,
        (left_x + panel_w // 2, panel_y + panel_h + 56),
        "Our Original Moment  •  Real & Forever",
        font_caption,
        fill=(242, 206, 224, 225),
        glow_color=(255, 120, 180, 70),
        anchor="mm",
        glow_radius=6,
    )
    canvas = _draw_glow_text(
        canvas,
        (right_x + panel_w // 2, panel_y + panel_h + 56),
        "117 Languages, One Outline  •  Empty Interior",
        font_caption,
        fill=(242, 206, 224, 225),
        glow_color=(255, 120, 180, 70),
        anchor="mm",
        glow_radius=6,
    )

    foot_line = Image.new("RGBA", (POSTER_W, POSTER_H), (0, 0, 0, 0))
    fld = ImageDraw.Draw(foot_line)
    fld.line([(420, 1650), (cx_mid - 42, 1650)], fill=(235, 194, 140, 115), width=2)
    fld.line([(cx_mid + 42, 1650), (POSTER_W - 420, 1650)], fill=(235, 194, 140, 115), width=2)
    canvas = Image.alpha_composite(canvas, foot_line)
    canvas = _draw_glow_heart(
        canvas,
        cx=cx_mid,
        cy=1650,
        scale=1.15,
        fill_color=(235, 194, 140, 230),
        outline_color=(255, 240, 248, 240),
        glow_radius=8,
    )

    clean_footer = footer_quote.replace("❤️", "").strip()
    qbbox = tmp_draw.textbbox((0, 0), clean_footer, font=font_script_md)
    qw = qbbox[2] - qbbox[0]
    fq_cx = POSTER_W // 2 - 30
    fq_cy = 1805
    canvas = _draw_glow_text(
        canvas,
        (fq_cx, fq_cy),
        clean_footer,
        font_script_md,
        fill=(255, 238, 246, 255),
        glow_color=(255, 108, 175, 165),
        anchor="mm",
        glow_radius=14,
    )
    canvas = _draw_glow_heart(
        canvas,
        cx=fq_cx + qw * 0.5 + 52,
        cy=fq_cy - 4,
        scale=2.1,
        fill_color=(255, 128, 185, 240),
        outline_color=(255, 235, 245, 255),
        glow_radius=10,
    )

    canvas = _draw_glow_text(
        canvas,
        (POSTER_W // 2, 1935),
        footer_subline,
        font_caption,
        fill=(228, 188, 206, 230),
        glow_color=(200, 90, 150, 70),
        anchor="mm",
        glow_radius=6,
    )
    canvas = _draw_glow_text(
        canvas,
        (POSTER_W // 2, 2025),
        "OUR LOVE, OUR FOREVER  •  3840 × 2160  •  300 DPI KEEPSAKE",
        font_micro,
        fill=(215, 178, 138, 180),
        glow_color=(0, 0, 0, 0),
        anchor="mm",
        glow_radius=1,
    )

    poster_4k_path = generated_dir / "poster_4k_love.png"
    poster_rgb = canvas.convert("RGB")
    poster_rgb.save(str(poster_4k_path), format="PNG", dpi=(300, 300))

    poster_preview_path = web_images_dir / "poster_preview.png"
    poster_rgb.resize((1600, 900), Image.Resampling.LANCZOS).save(str(poster_preview_path), optimize=True)

    return {
        "poster_4k": str(poster_4k_path),
        "poster_preview": str(poster_preview_path),
        "resolution": f"{POSTER_W}x{POSTER_H}",
        "dpi": 300,
    }
