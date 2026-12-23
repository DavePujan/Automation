"""Render 4 crisp 1:1 (1080x1080) YouTube Community Post slides for Sarkari Brief."""

import subprocess
from pathlib import Path

OUT_DIR = Path(__file__).resolve().parent
ROOT = OUT_DIR.parent
CHROME = r"C:\Program Files\Google\Chrome\Application\chrome.exe"

BRAND_BADGE_URI = (ROOT / "assets" / "brand" / "sarkari_brief_badge.png").as_uri()
MASCOT_DIR = ROOT / "assets" / "mascot"

COMMON_CSS = """
  * { box-sizing: border-box; margin: 0; padding: 0; }
  html, body {
    width: 1080px; height: 1080px; overflow: hidden;
    background: #0D090A; color: #FFFFFF;
    font-family: 'Segoe UI', system-ui, -apple-system, sans-serif;
    position: relative;
  }
  .bg-grid {
    position: absolute; inset: 0;
    background-image:
      linear-gradient(to right, rgba(95, 22, 28, 0.42) 1px, transparent 1px),
      linear-gradient(to bottom, rgba(95, 22, 28, 0.42) 1px, transparent 1px);
    background-size: 54px 54px;
    z-index: 0;
  }
  .bg-glow {
    position: absolute; inset: 0;
    background:
      radial-gradient(circle at 22% 18%, rgba(255, 216, 20, 0.10), transparent 46%),
      radial-gradient(circle at 82% 76%, rgba(255, 46, 59, 0.14), transparent 50%),
      radial-gradient(circle at 50% 50%, transparent 45%, rgba(6, 4, 5, 0.78) 100%);
    z-index: 1;
  }
  .wrap {
    position: relative; z-index: 2;
    width: 100%; height: 100%;
    padding: 34px 52px 32px;
    display: flex; flex-direction: column; justify-content: space-between;
  }
  .topbar {
    display: flex; align-items: center; justify-content: space-between;
  }
  .top-left {
    display: flex; align-items: center; gap: 14px;
  }
  .brand-mini {
    width: 50px; height: 50px; border-radius: 12px;
    box-shadow: 0 8px 20px rgba(255, 216, 20, 0.25);
    border: 2px solid rgba(255, 230, 0, 0.55);
  }
  .slide-num {
    font-family: 'Consolas', monospace; font-weight: 700; font-size: 24px;
    color: #FFE600; background: rgba(20, 16, 19, 0.9);
    border: 1.5px solid rgba(255, 230, 0, 0.28);
    padding: 8px 18px; border-radius: 12px; letter-spacing: 1px;
  }
  .pill {
    font-family: 'Consolas', monospace; font-weight: 700; font-size: 22px;
    padding: 9px 22px; border-radius: 999px; letter-spacing: 1.2px;
    text-transform: uppercase;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.35);
  }
  .footer {
    display: flex; align-items: center; justify-content: space-between;
    padding-top: 6px;
  }
  .dots { display: flex; align-items: center; gap: 10px; }
  .dot { width: 10px; height: 10px; border-radius: 50%; background: rgba(184, 184, 194, 0.28); }
  .dot.active { width: 28px; border-radius: 999px; background: #FFE600; box-shadow: 0 0 12px rgba(255, 230, 0, 0.5); }
  .swipe {
    font-family: 'Consolas', monospace; font-weight: 700; font-size: 22px;
    letter-spacing: 1.4px; color: #39FF14;
  }
  .eyebrow {
    font-family: 'Consolas', monospace; font-weight: 700; font-size: 22px;
    letter-spacing: 1.4px; margin-bottom: 6px;
  }
  .impact {
    font-family: 'Impact', 'Arial Black', sans-serif;
    letter-spacing: 1.1px; line-height: 1.02; text-transform: uppercase;
  }
  .stamp {
    display: inline-block;
    font-family: 'Impact', sans-serif; font-size: 30px; letter-spacing: 1.8px;
    color: #FF2E3B; background: rgba(20, 10, 12, 0.92);
    border: 4px solid #FF2E3B; border-radius: 12px;
    padding: 8px 22px; transform: rotate(-4deg);
    box-shadow: 0 10px 24px rgba(255, 46, 59, 0.25);
  }
  .mascot {
    position: absolute; z-index: 5;
    filter: drop-shadow(0 12px 20px rgba(0, 0, 0, 0.65));
  }
"""


def wrap_html(slide_num: int, pill_text: str, pill_bg: str, pill_fg: str, body_html: str, extra_css: str = "") -> str:
    dots_html = "".join(
        f'<span class="dot{" active" if i == slide_num else ""}"></span>' for i in range(1, 5)
    )
    footer_right = "SWIPE  &gt;&gt;&gt;" if slide_num < 4 else '<span style="color:#FFE600">SUBSCRIBE • LIKE • SHARE</span>'
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8" />
<style>
{COMMON_CSS}
{extra_css}
</style>
</head>
<body>
  <div class="bg-grid"></div>
  <div class="bg-glow"></div>
  <div class="wrap">
    <div class="topbar">
      <div class="top-left">
        <img class="brand-mini" src="{BRAND_BADGE_URI}" alt="Sarkari Brief" />
        <div class="slide-num">{slide_num:02d} / 04</div>
      </div>
      <div class="pill" style="background:{pill_bg}; color:{pill_fg};">{pill_text}</div>
    </div>
    {body_html}
    <div class="footer">
      <div class="dots">{dots_html}</div>
      <div class="swipe">{footer_right}</div>
    </div>
  </div>
</body>
</html>"""


def build_slides() -> list[tuple[str, str]]:
    s1_css = """
    .hero-card {
      background: linear-gradient(155deg, rgba(26, 19, 23, 0.96), rgba(16, 12, 14, 0.96));
      border: 2px solid rgba(255, 216, 20, 0.28);
      border-radius: 24px; overflow: hidden;
      box-shadow: 0 24px 50px rgba(0, 0, 0, 0.65), inset 0 1px 0 rgba(255, 255, 255, 0.08);
    }
    .term-head {
      background: rgba(38, 22, 27, 0.95);
      padding: 13px 22px;
      display: flex; align-items: center; justify-content: space-between;
      border-bottom: 1px solid rgba(255, 255, 255, 0.08);
    }
    .term-dots { display: flex; gap: 8px; }
    .term-dots span { width: 13px; height: 13px; border-radius: 50%; display: inline-block; }
    .term-title { font-family: 'Consolas', monospace; font-size: 19px; color: #B8B8C2; }
    .hero-body { padding: 28px 36px 32px; }
    .brand-hero {
      display: flex; align-items: center; gap: 18px; margin-bottom: 20px;
      padding: 12px 18px; border-radius: 16px;
      background: rgba(255, 216, 20, 0.08);
      border: 1.5px solid rgba(255, 216, 20, 0.25);
      width: fit-content;
    }
    .brand-hero img { width: 68px; height: 68px; border-radius: 14px; }
    .brand-hero-txt .name { font-family: 'Impact', sans-serif; font-size: 32px; color: #FFE600; letter-spacing: 1.4px; }
    .brand-hero-txt .tag { font-family: 'Consolas', monospace; font-size: 18px; color: #39FF14; margin-top: 2px; }
    .big-h1 { font-size: 82px; margin-bottom: 16px; }
    .sub { font-size: 31px; font-weight: 700; line-height: 1.32; color: #F2F2F7; margin-bottom: 22px; }
    .sub span { color: #22A7F0; }
    .exam-row { display: flex; flex-wrap: wrap; gap: 12px; }
    .exam-chip {
      font-family: 'Consolas', monospace; font-weight: 700; font-size: 21px;
      color: #39FF14; background: rgba(57, 255, 20, 0.09);
      border: 1.5px solid rgba(57, 255, 20, 0.45);
      padding: 8px 18px; border-radius: 10px;
    }
    .bottom-stage { padding: 14px 10px 0; }
    """
    s1_body = f"""
    <div>
      <div class="hero-card">
        <div class="term-head">
          <div class="term-dots">
            <span style="background:#FF2E3B"></span>
            <span style="background:#FFE600"></span>
            <span style="background:#39FF14"></span>
          </div>
          <div class="term-title">sarkari_brief_terminal.exe</div>
        </div>
        <div class="hero-body">
          <div class="brand-hero">
            <img src="{BRAND_BADGE_URI}" alt="Sarkari Brief" />
            <div class="brand-hero-txt">
              <div class="name">SARKARI BRIEF</div>
              <div class="tag">&gt; VERIFIED GOVT JOB ALERTS</div>
            </div>
          </div>
          <div class="impact big-h1">
            GOVT JOBS,<br/>
            <span style="color:#FFE600">BINAA CONFUSION.</span>
          </div>
          <div class="sub">
            Gujarat + All India Sarkari Naukri<br/>
            <span>Ab Sirf 60 Seconds Mein!</span>
          </div>
          <div class="exam-row">
            <span class="exam-chip">OJAS</span>
            <span class="exam-chip">GPSC</span>
            <span class="exam-chip">GSSSB</span>
            <span class="exam-chip">UPSC</span>
            <span class="exam-chip">SSC</span>
          </div>
        </div>
      </div>
      <div class="bottom-stage">
        <div class="stamp">100% OFFICIAL PROOF</div>
      </div>
    </div>
    <img class="mascot" src="{(MASCOT_DIR / 'alert.png').as_uri()}" style="width:175px; right:46px; bottom:74px;" />
    """

    s2_css = """
    .sec-head { margin-bottom: 14px; }
    .cards { display: flex; flex-direction: column; gap: 15px; }
    .feat-card {
      display: flex; align-items: center; gap: 22px;
      background: linear-gradient(135deg, rgba(24, 18, 22, 0.95), rgba(16, 13, 16, 0.95));
      border-radius: 18px; padding: 18px 24px;
      border: 1.5px solid rgba(255, 255, 255, 0.10);
      box-shadow: 0 12px 26px rgba(0, 0, 0, 0.45);
      position: relative; overflow: hidden;
    }
    .feat-card::before {
      content: ""; position: absolute; left: 0; top: 0; bottom: 0; width: 8px;
      background: var(--accent);
    }
    .num-box {
      width: 64px; height: 64px; border-radius: 14px; flex-shrink: 0;
      display: flex; align-items: center; justify-content: center;
      font-family: 'Consolas', monospace; font-weight: 700; font-size: 28px;
      background: var(--accent); color: var(--num-fg, #0D090A);
    }
    .feat-txt h2 { font-family: 'Impact', sans-serif; font-size: 38px; letter-spacing: 0.8px; margin-bottom: 3px; }
    .feat-txt p { font-size: 24px; font-weight: 600; color: #C8C8D2; }
    """
    s2_body = f"""
    <div>
      <div class="sec-head">
        <div class="eyebrow" style="color:#39FF14">&gt; SARKARI BRIEF PAR KYA MILEGA?</div>
        <div class="impact" style="font-size:58px;">HAR EXAM KA COMPLETE BREAKDOWN</div>
      </div>
      <div class="cards">
        <div class="feat-card" style="--accent:#39FF14;">
          <div class="num-box">01</div>
          <div class="feat-txt"><h2>NEW VACANCIES</h2><p>OJAS, GPSC, GSSSB, UPSC, SSC &amp; Railway</p></div>
        </div>
        <div class="feat-card" style="--accent:#FFE600;">
          <div class="num-box">02</div>
          <div class="feat-txt"><h2>ELIGIBILITY &amp; FEES</h2><p>Age limit, qualification, fees &amp; apply steps</p></div>
        </div>
        <div class="feat-card" style="--accent:#22A7F0;">
          <div class="num-box">03</div>
          <div class="feat-txt"><h2>SYLLABUS &amp; PATTERN</h2><p>Marks, negative marking &amp; high-yield prep</p></div>
        </div>
        <div class="feat-card" style="--accent:#FF2E3B; --num-fg:#FFFFFF; padding-right:175px;">
          <div class="num-box">04</div>
          <div class="feat-txt"><h2>CALL LETTERS &amp; RESULTS</h2><p>Sabse tez urgent alerts &amp; merit updates</p></div>
        </div>
      </div>
    </div>
    <img class="mascot" src="{(MASCOT_DIR / 'studying.png').as_uri()}" style="width:148px; right:44px; bottom:74px;" />
    """

    s3_css = """
    .promise-card {
      background: linear-gradient(155deg, rgba(24, 18, 22, 0.96), rgba(15, 11, 14, 0.96));
      border: 2px solid rgba(34, 167, 240, 0.30);
      border-radius: 22px; padding: 24px 34px;
      box-shadow: 0 20px 44px rgba(0, 0, 0, 0.55);
    }
    .p-row {
      display: flex; align-items: center; gap: 22px;
      padding: 18px 0;
      border-bottom: 1px solid rgba(255, 255, 255, 0.08);
    }
    .p-row:last-of-type { border-bottom: none; }
    .p-badge {
      width: 104px; height: 56px; border-radius: 12px; flex-shrink: 0;
      display: flex; align-items: center; justify-content: center;
      font-family: 'Consolas', monospace; font-weight: 700; font-size: 25px;
    }
    .p-txt { font-size: 31px; font-weight: 700; color: #FFFFFF; }
    .quote-box {
      margin-top: 18px; padding: 18px 24px; border-radius: 14px;
      background: rgba(57, 255, 20, 0.07);
      border: 1.5px solid rgba(57, 255, 20, 0.35);
    }
    .quote-box .q1 { font-size: 23px; color: #C8C8D2; margin-bottom: 6px; }
    .quote-box .q2 { font-family: 'Consolas', monospace; font-weight: 700; font-size: 24px; color: #39FF14; }
    """
    s3_body = f"""
    <div>
      <div style="margin-bottom:16px;">
        <div class="eyebrow" style="color:#22A7F0">&gt; KYUN SUBSCRIBE KAREIN?</div>
        <div class="impact" style="font-size:66px; color:#FFE600;">SIRF OFFICIAL PDF PROOF.</div>
      </div>
      <div class="promise-card">
        <div class="p-row">
          <div class="p-badge" style="background:#FF2E3B; color:#FFFFFF;">NO</div>
          <div class="p-txt">No Clickbait. No Fake Dates.</div>
        </div>
        <div class="p-row">
          <div class="p-badge" style="background:#39FF14; color:#0D090A;">YES</div>
          <div class="p-txt">Verified Official Portal &amp; PDF Links.</div>
        </div>
        <div class="p-row">
          <div class="p-badge" style="background:#FFE600; color:#0D090A;">FAST</div>
          <div class="p-txt">Simple Hinglish mein 60-sec clarity.</div>
        </div>
        <div class="quote-box">
          <div class="q1">Missing detail? Hum seedha bolte hain:</div>
          <div class="q2">[NOT DISCLOSED IN OFFICIAL NOTICE]</div>
        </div>
      </div>
      <div style="padding: 18px 10px 0;">
        <div class="stamp">ZERO FAKE NEWS</div>
      </div>
    </div>
    <img class="mascot" src="{(MASCOT_DIR / 'thinking.png').as_uri()}" style="width:175px; right:48px; bottom:74px;" />
    """

    s4_css = """
    .outro-top { display: flex; align-items: center; gap: 22px; margin-bottom: 20px; }
    .outro-logo {
      width: 112px; height: 112px; border-radius: 22px;
      border: 3px solid #FFE600;
      box-shadow: 0 14px 32px rgba(255, 216, 20, 0.25);
    }
    .cta-card {
      background: linear-gradient(155deg, rgba(26, 19, 23, 0.96), rgba(16, 12, 14, 0.96));
      border: 2.5px solid #FFE600; border-radius: 22px;
      padding: 26px 34px;
      box-shadow: 0 20px 46px rgba(0, 0, 0, 0.6);
    }
    .a-row { display: flex; align-items: center; gap: 24px; margin-bottom: 22px; }
    .a-row:last-child { margin-bottom: 0; }
    .a-btn {
      width: 210px; height: 64px; border-radius: 14px; flex-shrink: 0;
      display: flex; align-items: center; justify-content: center;
      font-family: 'Impact', sans-serif; font-size: 36px; letter-spacing: 1.4px; color: #0D090A;
    }
    .a-sub { font-size: 28px; font-weight: 700; color: #FFFFFF; }
    .bio-bar {
      margin-top: 20px; width: 690px;
      padding: 18px 26px; border-radius: 16px;
      background: rgba(57, 255, 20, 0.10);
      border: 2px solid #39FF14;
      font-family: 'Consolas', monospace; font-weight: 700; font-size: 25px; color: #39FF14;
    }
    """
    s4_body = f"""
    <div>
      <div class="outro-top">
        <img class="outro-logo" src="{BRAND_BADGE_URI}" alt="Sarkari Brief" />
        <div>
          <div class="eyebrow" style="color:#39FF14">&gt; SARKARI BRIEF (@sarkaribrief)</div>
          <div class="impact" style="font-size:66px;">
            AGLI VACANCY <span style="color:#FFE600">MISS MAT KARNA!</span>
          </div>
        </div>
      </div>
      <div class="cta-card">
        <div class="a-row">
          <div class="a-btn" style="background:#39FF14;">SUBSCRIBE</div>
          <div class="a-sub">Daily govt job &amp; exam Shorts ke liye</div>
        </div>
        <div class="a-row">
          <div class="a-btn" style="background:#FFE600;">BELL ON</div>
          <div class="a-sub">Call letters &amp; last-date alerts ke liye</div>
        </div>
        <div class="a-row">
          <div class="a-btn" style="background:#22A7F0;">SHARE</div>
          <div class="a-sub">Apne aspirant dost ko share karo</div>
        </div>
      </div>
      <div class="bio-bar">Instagram: @sarkari_brief &nbsp;|&nbsp; Official Links</div>
    </div>
    <img class="mascot" src="{(MASCOT_DIR / 'celebrating.png').as_uri()}" style="width:185px; right:42px; bottom:72px;" />
    """

    return [
        ("yt_slide_01_intro", wrap_html(1, "START HERE", "#FFE600", "#0D090A", s1_body, s1_css)),
        ("yt_slide_02_what_we_cover", wrap_html(2, "WHAT WE COVER", "#39FF14", "#0D090A", s2_body, s2_css)),
        ("yt_slide_03_promise", wrap_html(3, "OUR PROMISE", "#22A7F0", "#0D090A", s3_body, s3_css)),
        ("yt_slide_04_outro", wrap_html(4, "JOIN NOW", "#FF2E3B", "#FFFFFF", s4_body, s4_css)),
    ]


if __name__ == "__main__":
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for stem, html in build_slides():
        html_path = OUT_DIR / f"{stem}.html"
        png_path = OUT_DIR / f"{stem}.png"
        html_path.write_text(html, encoding="utf-8")
        subprocess.run(
            [
                CHROME,
                "--headless=new",
                "--disable-gpu",
                "--hide-scrollbars",
                "--window-size=1080,1080",
                "--force-device-scale-factor=1",
                f"--screenshot={png_path}",
                html_path.as_uri(),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        html_path.unlink(missing_ok=True)
        print("Rendered 1:1:", png_path.name, png_path.stat().st_size)
