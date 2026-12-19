from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "assets"
OUT.mkdir(parents=True, exist_ok=True)
S = 512
im = Image.new("RGBA", (S, S), (0, 0, 0, 0))
d = ImageDraw.Draw(im)

# Two overlapping speech bubbles.
d.rounded_rectangle((42, 105, 330, 370), radius=76, fill=(5, 75, 48, 255), outline=(176, 255, 211, 255), width=13)
d.polygon([(95, 340), (65, 438), (185, 365)], fill=(5, 75, 48, 255))
d.rounded_rectangle((185, 185, 470, 430), radius=72, fill=(18, 174, 103, 255), outline=(220, 255, 233, 255), width=13)
d.polygon([(365, 405), (440, 478), (430, 390)], fill=(18, 174, 103, 255))

font_path = "C:/Windows/Fonts/arialbd.ttf"
try:
    font = ImageFont.truetype(font_path, 172)
except OSError:
    font = ImageFont.load_default()
d.text((105, 135), "A", font=font, fill=(255, 255, 255, 255), stroke_width=2, stroke_fill=(255,255,255,255))
d.text((258, 225), "S", font=font, fill=(255, 255, 255, 255), stroke_width=2, stroke_fill=(255,255,255,255))

# Exchange arrows above and below the bubbles.
d.arc((205, 25, 460, 230), start=195, end=330, fill=(255, 255, 255, 255), width=20)
d.polygon([(430, 82), (485, 112), (432, 137)], fill=(255, 255, 255, 255))
d.arc((30, 310, 290, 500), start=15, end=150, fill=(255, 255, 255, 255), width=20)
d.polygon([(62, 430), (18, 392), (79, 379)], fill=(255, 255, 255, 255))

im.save(OUT / "offline_tarjumaa.png", optimize=True)
im.save(OUT / "offline_tarjumaa.ico", format="ICO", sizes=[(16,16),(24,24),(32,32),(48,48),(64,64),(128,128),(256,256)])
print("Created assets/offline_tarjumaa.png and .ico")
