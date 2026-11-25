from pathlib import Path
import subprocess
from PIL import Image, ImageDraw

try:
    import cairosvg
except OSError:
    cairosvg = None

OUT_DIR = Path("_preview_solar_logo")
OUT_DIR.mkdir(parents=True, exist_ok=True)

SVG_PATH = OUT_DIR / "logo_source.svg"
PNG_PATH = OUT_DIR / "logo_preview.png"
SHEET_PATH = OUT_DIR / "logo_preview_sheet.png"

# 1:1 Vector Logo (1024x1024) | True Transparent Background | Gold #D4AF37
# Balanced stroke weights for dual legibility on #0E0D0C header & #FFFFFF A4 invoice
SVG_CODE = """<svg xmlns="http://www.w3.org/2000/svg" width="1024" height="1024" viewBox="0 0 1024 1024">
  <g fill="none" stroke="#D4AF37" stroke-linecap="round" stroke-linejoin="round">
    <!-- Minimalist Solar Rays (Crown) -->
    <line x1="512" y1="262" x2="512" y2="206" stroke-width="10"/>
    <line x1="409" y1="290" x2="381" y2="242" stroke-width="10"/>
    <line x1="615" y1="290" x2="643" y2="242" stroke-width="10"/>
    <line x1="334" y1="365" x2="294" y2="342" stroke-width="9"/>
    <line x1="690" y1="365" x2="730" y2="342" stroke-width="9"/>

    <!-- Rising Sun Semicircle + Inner Solar Halo -->
    <path d="M 342 468 A 170 170 0 0 1 682 468" stroke-width="14"/>
    <path d="M 392 468 A 120 120 0 0 1 632 468" stroke-width="9"/>

    <!-- Flowing Silky Hair Strands (Horizon Curves) -->
    <path d="M 228 498 C 340 442, 434 522, 542 484 C 632 453, 712 468, 796 498" stroke-width="14"/>
    <path d="M 274 538 C 374 492, 464 560, 568 524 C 648 497, 712 508, 762 528" stroke-width="9.5"/>
    <path d="M 348 572 C 438 540, 518 588, 622 556 C 674 540, 712 544, 738 552" stroke-width="6.5"/>
  </g>

  <!-- Latin Wordmark: Solar (Refined Modern Serif, Open Tracking) -->
  <text
    x="512"
    y="742"
    text-anchor="middle"
    fill="#D4AF37"
    font-family="Didot, 'Bodoni MT', 'Playfair Display', Georgia, 'Times New Roman', serif"
    font-size="144"
    font-weight="500"
    letter-spacing="20">Solar</text>
</svg>
"""

SVG_PATH.write_text(SVG_CODE, encoding="utf-8")

# Render SVG -> True Transparent Alpha PNG (1024x1024)
if cairosvg is not None:
    cairosvg.svg2png(
        bytestring=SVG_CODE.encode("utf-8"),
        write_to=str(PNG_PATH),
        output_width=1024,
        output_height=1024,
    )
else:
    browser_candidates = [
        Path(r"C:\Program Files\Google\Chrome\Application\chrome.exe"),
        Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"),
    ]
    browser = next((b for b in browser_candidates if b.exists()), None)
    if browser is None:
        raise RuntimeError("Neither cairosvg native DLL nor Chrome/Edge found.")

    html_path = OUT_DIR / "_render_tmp.html"
    html_path.write_text(
        f"""<!DOCTYPE html>
<html>
<head>
<meta charset="utf-8">
<style>
  html, body {{ margin: 0; padding: 0; width: 1024px; height: 1024px; overflow: hidden; background: transparent; }}
  svg {{ display: block; width: 1024px; height: 1024px; }}
</style>
</head>
<body>{SVG_CODE}</body>
</html>""",
        encoding="utf-8",
    )
    subprocess.run(
        [
            str(browser),
            "--headless=new",
            "--disable-gpu",
            "--hide-scrollbars",
            "--force-device-scale-factor=1",
            "--default-background-color=00000000",
            "--window-size=1024,1024",
            f"--screenshot={PNG_PATH.resolve()}",
            html_path.resolve().as_uri(),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    html_path.unlink(missing_ok=True)

# Verify True Alpha Transparency
logo_img = Image.open(PNG_PATH).convert("RGBA")
corners = [
    logo_img.getpixel((0, 0))[3],
    logo_img.getpixel((1023, 0))[3],
    logo_img.getpixel((0, 1023))[3],
    logo_img.getpixel((1023, 1023))[3],
]
assert all(a == 0 for a in corners), f"Transparency check failed! Corner alphas: {corners}"

# Build Pre-Render Preview Gate Sheet (Dark #0E0D0C vs White #FFFFFF)
panel_size = 1024
sheet = Image.new("RGB", (panel_size * 2, panel_size), "#0E0D0C")
draw = ImageDraw.Draw(sheet)

# Left panel: Dark Header (#0E0D0C)
dark_panel = Image.new("RGBA", (panel_size, panel_size), (14, 13, 12, 255))
dark_panel.alpha_composite(logo_img)
sheet.paste(dark_panel.convert("RGB"), (0, 0))

# Right panel: White A4 Invoice (#FFFFFF)
white_panel = Image.new("RGBA", (panel_size, panel_size), (255, 255, 255, 255))
white_panel.alpha_composite(logo_img)
sheet.paste(white_panel.convert("RGB"), (panel_size, 0))

# Subtle center divider for preview clarity
draw.line([(panel_size, 0), (panel_size, panel_size)], fill="#888888", width=2)
sheet.save(SHEET_PATH, format="PNG")

print("PREVIEW GATE READY:")
print(f"- Transparent PNG: {PNG_PATH.resolve()}")
print(f"- Dual-Background Preview Sheet (#0E0D0C | #FFFFFF): {SHEET_PATH.resolve()}")
print("STOP: Awaiting explicit user & Room 6 approval before final delivery.")
