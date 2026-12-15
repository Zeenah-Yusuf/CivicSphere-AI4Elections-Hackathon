"""Makes the CivicSphere NG QR codes.
A QR code can hold only one link that phones open with a tap, so the main code points to the
"Live" list in the README, which shows all the web app addresses. Separate codes are made for
each address too, plus one sheet with all of them and their labels.
  pip install "qrcode[pil]"
  python make_qr.py            (fill in the addresses below first; empty ones are skipped)
Files are written to docs/project/qr/."""
import pathlib

import qrcode
from PIL import Image, ImageDraw, ImageFont

HUB = ("All links", "https://github.com/Zeenah-Yusuf/CivicSphere-AI4Elections-Hackathon#live")
SITES = [
    ("Microsoft Azure", "https://civicsphere-ng.southafricanorth.cloudapp.azure.com"),   # fill in when deployed
    ("Cloudflare", "https://civicsphere-ng.nexus-safesphere.workers.dev"),
    ("Lovable", "https://civicsphere-ng.lovable.app"),
]
GREEN = (11, 107, 58)
# logo for the middle of each code: the original PNG if it is still in Downloads, else the app's copy
LOGO_FILES = [pathlib.Path.home() / "Downloads" / "civicsphere-logo-emblem.png",
              pathlib.Path("frontend/public/brand/civicsphere-logo-emblem.webp")]
LOGO = next((p for p in LOGO_FILES if p.exists()), None)
OUT = pathlib.Path("docs/project/qr")
OUT.mkdir(parents=True, exist_ok=True)


def make(url, size=600):
    # highest error correction, so the code still scans with the logo covering its middle
    qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_H, box_size=10, border=4)
    qr.add_data(url)
    qr.make(fit=True)
    img = qr.make_image(fill_color=GREEN, back_color="white").convert("RGB").resize((size, size), Image.NEAREST)
    if LOGO:
        side = int(size * 0.22)                       # logo covers about 5% of the code
        logo = Image.open(LOGO).convert("RGBA")
        logo.thumbnail((side, side), Image.LANCZOS)
        pad = int(side * 0.12)
        box = Image.new("RGBA", (logo.width + 2 * pad, logo.height + 2 * pad), "white")
        box.paste(logo, (pad, pad), logo)
        img.paste(box, ((size - box.width) // 2, (size - box.height) // 2), box)
    return img


def font(size, bold=False):
    for name in (["arialbd.ttf", "DejaVuSans-Bold.ttf"] if bold else ["arial.ttf", "DejaVuSans.ttf"]):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


def slug(label):
    return label.lower().replace(" ", "_")


print(f"logo in the middle: {LOGO}" if LOGO else "logo not found: codes made without it")
codes = [HUB] + [(label, url) for label, url in SITES if url]
for label, url in codes:
    path = OUT / f"qr_{slug(label)}.png"
    make(url).save(path)
    print(f"{path}  ->  {url}")

# one sheet with every code and its label
cell, pad, head = 420, 40, 120
w = pad + len(codes) * (cell + pad)
h = head + cell + 130
sheet = Image.new("RGB", (w, h), "white")
d = ImageDraw.Draw(sheet)
d.text((w // 2, 55), "CivicSphere NG: scan to open", fill=GREEN, font=font(44, True), anchor="mm")
for i, (label, url) in enumerate(codes):
    x = pad + i * (cell + pad)
    sheet.paste(make(url, cell), (x, head))
    d.text((x + cell // 2, head + cell + 30), label, fill=(30, 30, 30), font=font(30, True), anchor="mm")
    short = url.replace("https://", "")
    d.text((x + cell // 2, head + cell + 72), short if len(short) <= 44 else short[:41] + "...",
           fill=(90, 90, 90), font=font(18), anchor="mm")
sheet.save(OUT / "qr_sheet.png")
print(f"{OUT / 'qr_sheet.png'}  (all codes with labels)")
