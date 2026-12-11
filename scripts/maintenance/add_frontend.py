"""Adds the Lovable frontend to the repo as frontend/, so it runs outside Lovable.
Run from the backend folder:
  python scripts/maintenance/add_frontend.py <unzipped Lovable folder> <folder with the 3 logo PNGs>
Example:
  python scripts/maintenance/add_frontend.py C:/Users/zee/Desktop/frontend_zip C:/Users/zee/Downloads

What it does:
- copies the code into frontend/ (leaves out .env, node_modules, build output and Lovable's own notes)
- the 3 logos live on Lovable's servers and do not load anywhere else: converts your downloaded
  copies to small WebP files in frontend/public/brand/ and points the app at them
- names the app civicsphere-ng, adds frontend/.env.example and frontend/README.md
Safe to run twice."""
import json
import pathlib
import shutil
import sys

from PIL import Image

if len(sys.argv) != 3:
    sys.exit(__doc__)
SRC = pathlib.Path(sys.argv[1]).expanduser().resolve()
LOGOS = pathlib.Path(sys.argv[2]).expanduser().resolve()
DST = pathlib.Path("frontend").resolve()

if not (SRC / "package.json").exists():
    sys.exit(f"No package.json in {SRC}. Give the folder you unzipped (the one with package.json and src).")
if not pathlib.Path(".git").exists():
    sys.exit("Run this from the backend folder (the one with .git).")

# name -> width in pixels (twice the largest size the app shows it)
LOGO_FILES = {
    "civicsphere-logo-emblem.png": 128,
    "civicsphere-logo-full.png": 480,
    "nexus-safesphere-team-logo.png": 480,
}
missing = [n for n in LOGO_FILES if not (LOGOS / n).exists()]
if missing:
    sys.exit("Logo files not found in " + str(LOGOS) + ": " + ", ".join(missing))

# ---- 1. copy the code
SKIP = {".env", "node_modules", "dist", ".output", ".wrangler", ".lovable", ".tanstack", ".nitro", ".vinxi"}
DST.mkdir(exist_ok=True)
for item in SRC.iterdir():
    if item.name in SKIP:
        continue
    target = DST / item.name
    if item.is_dir():
        shutil.copytree(item, target, dirs_exist_ok=True)
    else:
        shutil.copy2(item, target)
print("copied code into frontend/ (without .env, node_modules, build output, .lovable)")

# ---- 2. logos: WebP copies in public/brand, asset files point at them
brand = DST / "public" / "brand"
brand.mkdir(parents=True, exist_ok=True)
for name, width in LOGO_FILES.items():
    im = Image.open(LOGOS / name)
    im = im.convert("RGBA")
    if im.width > width:
        im = im.resize((width, round(im.height * width / im.width)), Image.LANCZOS)
    out = brand / name.replace(".png", ".webp")
    im.save(out, "WEBP", quality=85, method=6)
    before = (LOGOS / name).stat().st_size // 1024
    print(f"logo {name}: {before} KB -> {out.stat().st_size // 1024} KB ({out.name})")

    asset = DST / "src" / "assets" / f"{name}.asset.json"
    data = json.loads(asset.read_text(encoding="utf-8"))
    data["url"] = f"/brand/{out.name}"
    data["content_type"] = "image/webp"
    data["size"] = out.stat().st_size
    asset.write_text(json.dumps(data, indent=2) + "\n", encoding="utf-8")

# precache the new logos for offline use
vc = DST / "vite.config.ts"
s = vc.read_text(encoding="utf-8")
s = s.replace('includeAssets: ["favicon.png", "icons/apple-touch-icon.png"]',
              'includeAssets: ["favicon.png", "icons/apple-touch-icon.png", "brand/*.webp"]')
s = s.replace('"**/*.{js,css,png,svg,webmanifest,woff2}"', '"**/*.{js,css,png,webp,svg,webmanifest,woff2}"')
vc.write_text(s, encoding="utf-8")

# ---- 3. app name (also the Cloudflare worker name)
pj = DST / "package.json"
p = json.loads(pj.read_text(encoding="utf-8"))
p["name"] = "civicsphere-ng"
pj.write_text(json.dumps(p, indent=2) + "\n", encoding="utf-8")

# ---- 4. .env.example and README
(DST / ".env.example").write_text(
    "# Address of the CivicSphere backend (no slash at the end)\n"
    "VITE_API_BASE_URL=https://civicsphere-ng.duckdns.org\n", encoding="utf-8")

(DST / "README.md").write_text("""# CivicSphere NG: web app

React app (TanStack Start, Vite, Tailwind) for CivicSphere NG. It was first built in Lovable and is now
maintained in this folder. It works on any phone browser and installs as an app (PWA).

## Run on your computer

Needs Node.js 20 or later.

```
cd frontend
copy .env.example .env      # Windows (macOS or Linux: cp .env.example .env)
npm install
npm run dev
```

Open the address it prints. `VITE_API_BASE_URL` in `.env` is the backend address.

## Test

```
npm test
```

## Build and deploy

The address of the backend is fixed when you build, so set `VITE_API_BASE_URL` first.

- **Cloudflare Workers** (default build): `npm run build`, then `npx wrangler deploy --config .output/server/wrangler.json`.
- **Node server** (for example an Azure virtual machine): build with the environment variable
  `NITRO_PRESET=node-server`, then run `node .output/server/index.mjs` (port 3000 by default; set `PORT` to change it).

After deploying to a new address, add that address to the backend's allowed origins (CORS).

## Logos

The logos are in `public/brand/` as WebP files. `src/assets/*.asset.json` point to them.
""", encoding="utf-8")

# ---- 5. root .gitignore
gi = pathlib.Path(".gitignore")
have = gi.read_text(encoding="utf-8").splitlines() if gi.exists() else []
add = [x for x in ["frontend/node_modules/", "frontend/dist/", "frontend/.output/", "frontend/.wrangler/",
                   "frontend/.env"] if x not in have]
if add:
    with gi.open("a", encoding="utf-8") as fh:
        fh.write("\n" + "\n".join(add) + "\n")
print("done. Next: cd frontend; npm install; npm test; npm run build")
