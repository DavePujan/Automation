"""Generate clean YouTube Channel Banner (2560x1440, 1546x423 mobile-safe) for Sarkari Brief."""

import subprocess
from collections import deque
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent.parent
OUT_DIR = Path(__file__).resolve().parent
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

ORIG_NEWSPAPER = ROOT / "assets" / "brand" / "uploaded_newspaper" / "8000_3_02.jpg"
TRANS_NEWSPAPER = ROOT / "assets" / "brand" / "floating_newspaper.png"
BRAND_BADGE = ROOT / "assets" / "brand" / "sarkari_brief_badge.png"


def extract_transparent_newspaper() -> None:
    """Flood-fill remove solid pink backdrop + drop shadow cleanly."""
    im = Image.open(ORIG_NEWSPAPER).convert("RGBA")
    w, h = im.size
    px = im.load()
    # Crop bottom shadow area (below y=1480 where pink/lavender shadow sits)
    visited = bytearray(w * h)
    q = deque()
    for x in range(w):
        q.append((x, 0))
        q.append((x, h - 1))
    for y in range(h):
        q.append((0, y))
        q.append((w - 1, y))

    while q:
        x, y = q.popleft()
        idx = y * w + x
        if visited[idx]:
            continue
        visited[idx] = 1
        r, g, b, _ = px[x, y]
        # Pink backdrop & lavender floor shadow: high R & B relative to G, or bright pastel
        is_pink_bg = (r > 185 and b > 180 and r - g > 20)
        if is_pink_bg:
            px[x, y] = (r, g, b, 0)
            if x > 0:
                q.append((x - 1, y))
            if x + 1 < w:
                q.append((x + 1, y))
            if y > 0:
                q.append((x, y - 1))
            if y + 1 < h:
                q.append((x, y + 1))

    # Remove faint bottom oval shadow if isolated below y > int(h*0.72)
    for y in range(int(h * 0.72), h):
        for x in range(w):
            r, g, b, a = px[x, y]
            if a > 0 and r > 175 and b > 185 and (r - g > 15):
                px[x, y] = (r, g, b, 0)

    bbox = im.getbbox()
    if bbox:
        im = im.crop(bbox)
    im.save(TRANS_NEWSPAPER)


def build_banner_html() -> str:
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    width: 2560px; height: 1440px; overflow: hidden;
    background: #0F172A;
    font-family: 'Segoe UI', system-ui, -apple-system, sans-serif;
    color: #F8FAFC;
    position: relative;
  }}
  /* Fresh Editorial Navy + Warm Gold Accent Palette (distinct from dark-red Reels grid) */
  .bg-base {{
    position: absolute; inset: 0;
    background:
      radial-gradient(ellipse 70% 55% at 50% 50%, rgba(30, 58, 138, 0.45), transparent 72%),
      radial-gradient(circle at 24% 50%, rgba(255, 216, 20, 0.10), transparent 42%),
      radial-gradient(circle at 78% 50%, rgba(56, 189, 248, 0.10), transparent 42%),
      linear-gradient(135deg, #0B1120 0%, #131E35 50%, #0B1120 100%);
  }}
  .subtle-lines {{
    position: absolute; inset: 0;
    background-image:
      linear-gradient(to right, rgba(148, 163, 184, 0.05) 1px, transparent 1px),
      linear-gradient(to bottom, rgba(148, 163, 184, 0.05) 1px, transparent 1px);
    background-size: 80px 80px;
  }}
  /* Horizontal desktop band highlight (2560 x 423 centered vertically) */
  .desktop-band {{
    position: absolute;
    left: 0; right: 0; top: 508px; height: 424px;
    border-top: 1px solid rgba(255, 216, 20, 0.20);
    border-bottom: 1px solid rgba(255, 216, 20, 0.20);
    background: rgba(15, 23, 42, 0.42);
    display: flex; align-items: center; justify-content: center;
  }}
  /* Exact 1546 x 423 Mobile + Desktop Safe Zone */
  .safe-zone {{
    width: 1546px; height: 423px;
    padding: 0 48px;
    display: flex; align-items: center; justify-content: space-between; gap: 44px;
  }}
  .logo-wrap {{
    flex-shrink: 0;
    display: flex; align-items: center; justify-content: center;
  }}
  .logo-img {{
    width: 240px; height: 240px; border-radius: 42px;
    border: 4px solid rgba(255, 216, 20, 0.85);
    box-shadow: 0 20px 48px rgba(0, 0, 0, 0.45), 0 0 40px rgba(255, 216, 20, 0.16);
  }}
  .center-col {{
    flex: 1;
    display: flex; flex-direction: column; justify-content: center; gap: 14px;
  }}
  .title-row {{
    display: flex; align-items: center; gap: 20px; flex-wrap: nowrap;
  }}
  .brand-title {{
    font-size: 68px; font-weight: 900; letter-spacing: 1px; line-height: 1.0;
    color: #FFFFFF; white-space: nowrap;
  }}
  .brand-title span {{ color: #FFD814; }}
  .verified-pill {{
    font-size: 17px; font-weight: 800; letter-spacing: 1.2px;
    color: #0F172A; background: #FFD814; white-space: nowrap;
    padding: 8px 18px; border-radius: 999px;
    text-transform: uppercase;
  }}
  .tagline {{
    font-size: 34px; font-weight: 700; color: #E2E8F0; line-height: 1.25;
  }}
  .tagline strong {{ color: #38BDF8; font-weight: 800; }}
  .meta-row {{
    display: flex; align-items: center; gap: 22px; margin-top: 6px;
  }}
  .topics {{
    font-size: 24px; font-weight: 600; color: #CBD5E1; letter-spacing: 0.4px;
  }}
  .ig-pill {{
    display: inline-flex; align-items: center; gap: 10px;
    background: rgba(255, 255, 255, 0.08);
    border: 1.5px solid rgba(255, 216, 20, 0.55);
    padding: 8px 20px; border-radius: 999px;
    font-size: 24px; font-weight: 700; color: #FFD814;
  }}
  .ig-pill svg {{ width: 24px; height: 24px; flex-shrink: 0; }}
  .right-art {{
    flex-shrink: 0;
    display: flex; align-items: center; justify-content: center;
  }}
  .news-art {{
    width: 245px; height: auto;
    transform: rotate(5deg);
    filter: drop-shadow(0 18px 34px rgba(0, 0, 0, 0.55));
  }}
</style>
</head>
<body>
  <div class="bg-base"></div>
  <div class="subtle-lines"></div>
  <div class="desktop-band">
    <div class="safe-zone">
      <div class="logo-wrap">
        <img class="logo-img" src="{BRAND_BADGE.as_uri()}" alt="Sarkari Brief" />
      </div>
      <div class="center-col">
        <div class="title-row">
          <div class="brand-title">SARKARI <span>BRIEF</span></div>
          <div class="verified-pill">Official PDF Proof</div>
        </div>
        <div class="tagline">Gujarat &amp; India Govt Jobs — <strong>60 Sec Clarity</strong></div>
        <div class="meta-row">
          <div class="topics">Vacancy &bull; Eligibility &bull; Syllabus &bull; Results</div>
          <div class="ig-pill">
            <svg viewBox="0 0 24 24" fill="none" stroke="#FFD814" stroke-width="2.2" stroke-linecap="round" stroke-linejoin="round">
              <rect x="2" y="2" width="20" height="20" rx="5" ry="5"></rect>
              <path d="M16 11.37A4 4 0 1 1 12.63 8 4 4 0 0 1 16 11.37z"></path>
              <line x1="17.5" y1="6.5" x2="17.51" y2="6.5"></line>
            </svg>
            @sarkari_brief
          </div>
        </div>
      </div>
      <div class="right-art">
        <img class="news-art" src="{TRANS_NEWSPAPER.as_uri()}" alt="News" />
      </div>
    </div>
  </div>
</body>
</html>"""


if __name__ == "__main__":
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    if TRANS_NEWSPAPER.exists():
        # Tight-crop any leftover transparent margin cleanly
        np_im = Image.open(TRANS_NEWSPAPER).convert("RGBA")
        np_im = np_im.crop((0, 0, np_im.width, int(np_im.height * 0.72)))
        bb = np_im.getbbox()
        if bb:
            np_im.crop(bb).save(TRANS_NEWSPAPER)
    else:
        extract_transparent_newspaper()
    html_path = OUT_DIR / "youtube_banner.html"
    png_path = OUT_DIR / "youtube_banner_2560x1440.png"
    html_path.write_text(build_banner_html(), encoding="utf-8")
    subprocess.run(
        [
            CHROME,
            "--headless=new",
            "--disable-gpu",
            "--hide-scrollbars",
            "--window-size=2560,1440",
            "--force-device-scale-factor=1",
            f"--screenshot={png_path}",
            html_path.as_uri(),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    im = Image.open(png_path)
    print("Generated:", png_path.name, im.size, png_path.stat().st_size)
