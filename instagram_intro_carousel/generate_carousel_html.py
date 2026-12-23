"""Build & render 4 studio-grade HTML/CSS Instagram Carousel slides (1080x1350) with Sarkari Brief branding."""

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
    width: 1080px; height: 1350px; overflow: hidden;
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
    padding: 46px 58px 46px;
    display: flex; flex-direction: column; justify-content: space-between;
  }
  .topbar {
    display: flex; align-items: center; justify-content: space-between;
  }
  .top-left {
    display: flex; align-items: center; gap: 16px;
  }
  .brand-mini {
    width: 56px; height: 56px; border-radius: 14px;
    box-shadow: 0 8px 24px rgba(255, 216, 20, 0.25);
    border: 2px solid rgba(255, 230, 0, 0.55);
  }
  .slide-num {
    font-family: 'Consolas', monospace; font-weight: 700; font-size: 26px;
    color: #FFE600; background: rgba(20, 16, 19, 0.9);
    border: 1.5px solid rgba(255, 230, 0, 0.28);
    padding: 10px 20px; border-radius: 12px; letter-spacing: 1px;
  }
  .pill {
    font-family: 'Consolas', monospace; font-weight: 700; font-size: 24px;
    padding: 11px 24px; border-radius: 999px; letter-spacing: 1.2px;
    text-transform: uppercase;
    box-shadow: 0 8px 24px rgba(0, 0, 0, 0.35);
  }
  .footer {
    display: flex; align-items: center; justify-content: space-between;
    padding-top: 12px;
  }
  .dots { display: flex; align-items: center; gap: 12px; }
  .dot { width: 11px; height: 11px; border-radius: 50%; background: rgba(184, 184, 194, 0.28); }
  .dot.active { width: 32px; border-radius: 999px; background: #FFE600; box-shadow: 0 0 12px rgba(255, 230, 0, 0.5); }
  .swipe {
    font-family: 'Consolas', monospace; font-weight: 700; font-size: 24px;
    letter-spacing: 1.5px; color: #39FF14;
  }
  .eyebrow {
    font-family: 'Consolas', monospace; font-weight: 700; font-size: 26px;
    letter-spacing: 1.5px; margin-bottom: 10px;
  }
  .impact {
    font-family: 'Impact', 'Arial Black', sans-serif;
    letter-spacing: 1.2px; line-height: 1.03; text-transform: uppercase;
  }
  .stamp {
    display: inline-block;
    font-family: 'Impact', sans-serif; font-size: 36px; letter-spacing: 2px;
    color: #FF2E3B; background: rgba(20, 10, 12, 0.92);
    border: 5px solid #FF2E3B; border-radius: 14px;
    padding: 10px 26px; transform: rotate(-5deg);
    box-shadow: 0 12px 28px rgba(255, 46, 59, 0.25);
  }
  .mascot {
    position: absolute; z-index: 5;
    filter: drop-shadow(0 14px 24px rgba(0, 0, 0, 0.65));
  }
"""


def wrap_html(slide_num: int, pill_text: str, pill_bg: str, pill_fg: str, body_html: str, extra_css: str = "") -> str:
    dots_html = "".join(
        f'<span class="dot{" active" if i == slide_num else ""}"></span>' for i in range(1, 5)
    )
    footer_right = "SWIPE  &gt;&gt;&gt;" if slide_num < 4 else '<span style="color:#FFE600">FOLLOW • SAVE • SHARE</span>'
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
      border-radius: 28px;
      overflow: hidden;
      box-shadow: 0 28px 60px rgba(0, 0, 0, 0.65), inset 0 1px 0 rgba(255, 255, 255, 0.08);
    }
    .term-head {
      background: rgba(38, 22, 27, 0.95);
      padding: 16px 26px;
      display: flex; align-items: center; justify-content: space-between;
      border-bottom: 1px solid rgba(255, 255, 255, 0.08);
    }
    .term-dots { display: flex; gap: 10px; }
    .term-dots span { width: 15px; height: 15px; border-radius: 50%; display: inline-block; }
    .term-title { font-family: 'Consolas', monospace; font-size: 21px; color: #B8B8C2; }
    .hero-body { padding: 40px 44px 44px; }
    .brand-hero {
      display: flex; align-items: center; gap: 22px; margin-bottom: 28px;
      padding: 16px 22px; border-radius: 18px;
      background: rgba(255, 216, 20, 0.08);
      border: 1.5px solid rgba(255, 216, 20, 0.25);
      width: fit-content;
    }
    .brand-hero img { width: 82px; height: 82px; border-radius: 16px; }
    .brand-hero-txt .name { font-family: 'Impact', sans-serif; font-size: 38px; color: #FFE600; letter-spacing: 1.5px; }
    .brand-hero-txt .tag { font-family: 'Consolas', monospace; font-size: 20px; color: #39FF14; margin-top: 2px; }
    .big-h1 { font-size: 96px; margin-bottom: 24px; }
    .sub { font-size: 36px; font-weight: 700; line-height: 1.35; color: #F2F2F7; margin-bottom: 30px; }
    .sub span { color: #22A7F0; }
    .exam-row { display: flex; flex-wrap: wrap; gap: 14px; }
    .exam-chip {
      font-family: 'Consolas', monospace; font-weight: 700; font-size: 24px;
      color: #39FF14; background: rgba(57, 255, 20, 0.09);
      border: 1.5px solid rgba(57, 255, 20, 0.45);
      padding: 10px 20px; border-radius: 12px;
    }
    .bottom-stage {
      display: flex; align-items: center; justify-content: space-between;
      padding: 8px 18px 0;
    }
    """
    s1_body = f"""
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
    <img class="mascot" src="{(MASCOT_DIR / 'alert.png').as_uri()}" style="width:230px; right:48px; bottom:94px;" />
    """

    s2_css = """
    .sec-head { margin-bottom: 18px; }
    .cards { display: flex; flex-direction: column; gap: 22px; }
    .feat-card {
      display: flex; align-items: center; gap: 26px;
      background: linear-gradient(135deg, rgba(24, 18, 22, 0.95), rgba(16, 13, 16, 0.95));
      border-radius: 22px; padding: 26px 28px;
      border: 1.5px solid rgba(255, 255, 255, 0.10);
      box-shadow: 0 14px 32px rgba(0, 0, 0, 0.45);
      position: relative; overflow: hidden;
    }
    .feat-card::before {
      content: ""; position: absolute; left: 0; top: 0; bottom: 0; width: 9px;
      background: var(--accent);
    }
    .num-box {
      width: 78px; height: 78px; border-radius: 18px; flex-shrink: 0;
      display: flex; align-items: center; justify-content: center;
      font-family: 'Consolas', monospace; font-weight: 700; font-size: 34px;
      background: var(--accent); color: var(--num-fg, #0D090A);
      box-shadow: 0 8px 20px rgba(0, 0, 0, 0.35);
    }
    .feat-txt h2 { font-family: 'Impact', sans-serif; font-size: 44px; letter-spacing: 1px; margin-bottom: 6px; }
    .feat-txt p { font-size: 27px; font-weight: 600; color: #C8C8D2; }
    """
    s2_body = f"""
    <div>
      <div class="sec-head">
        <div class="eyebrow" style="color:#39FF14">&gt; SARKARI BRIEF PAR KYA MILEGA?</div>
        <div class="impact" style="font-size:66px;">HAR EXAM KA COMPLETE BREAKDOWN</div>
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
        <div class="feat-card" style="--accent:#FF2E3B; --num-fg:#FFFFFF; padding-right:200px;">
          <div class="num-box">04</div>
          <div class="feat-txt"><h2>CALL LETTERS &amp; RESULTS</h2><p>Sabse tez urgent alerts &amp; merit updates</p></div>
        </div>
      </div>
    </div>
    <img class="mascot" src="{(MASCOT_DIR / 'studying.png').as_uri()}" style="width:185px; right:42px; bottom:92px;" />
    """

    s3_css = """
    .promise-card {
      background: linear-gradient(155deg, rgba(24, 18, 22, 0.96), rgba(15, 11, 14, 0.96));
      border: 2px solid rgba(34, 167, 240, 0.30);
      border-radius: 26px; padding: 38px 40px;
      box-shadow: 0 24px 54px rgba(0, 0, 0, 0.55);
    }
    .p-row {
      display: flex; align-items: center; gap: 26px;
      padding: 24px 0;
      border-bottom: 1px solid rgba(255, 255, 255, 0.08);
    }
    .p-row:last-of-type { border-bottom: none; }
    .p-badge {
      width: 118px; height: 64px; border-radius: 14px; flex-shrink: 0;
      display: flex; align-items: center; justify-content: center;
      font-family: 'Consolas', monospace; font-weight: 700; font-size: 28px;
    }
    .p-txt { font-size: 35px; font-weight: 700; color: #FFFFFF; }
    .quote-box {
      margin-top: 26px; padding: 24px 28px; border-radius: 16px;
      background: rgba(57, 255, 20, 0.07);
      border: 1.5px solid rgba(57, 255, 20, 0.35);
    }
    .quote-box .q1 { font-size: 26px; color: #C8C8D2; margin-bottom: 8px; }
    .quote-box .q2 { font-family: 'Consolas', monospace; font-weight: 700; font-size: 27px; color: #39FF14; }
    """
    s3_body = f"""
    <div>
      <div style="margin-bottom:24px;">
        <div class="eyebrow" style="color:#22A7F0">&gt; KYUN FOLLOW KAREIN?</div>
        <div class="impact" style="font-size:74px; color:#FFE600;">SIRF OFFICIAL PDF PROOF.</div>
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
      <div style="padding: 26px 14px 0;">
        <div class="stamp">ZERO FAKE NEWS</div>
      </div>
    </div>
    <img class="mascot" src="{(MASCOT_DIR / 'thinking.png').as_uri()}" style="width:225px; right:48px; bottom:94px;" />
    """

    s4_css = """
    .outro-top { display: flex; align-items: center; gap: 26px; margin-bottom: 24px; }
    .outro-logo {
      width: 132px; height: 132px; border-radius: 26px;
      border: 3px solid #FFE600;
      box-shadow: 0 16px 38px rgba(255, 216, 20, 0.25);
    }
    .cta-card {
      background: linear-gradient(155deg, rgba(26, 19, 23, 0.96), rgba(16, 12, 14, 0.96));
      border: 2.5px solid #FFE600; border-radius: 26px;
      padding: 34px 38px;
      box-shadow: 0 24px 56px rgba(0, 0, 0, 0.6);
    }
    .a-row { display: flex; align-items: center; gap: 26px; margin-bottom: 28px; }
    .a-row:last-child { margin-bottom: 0; }
    .a-btn {
      width: 190px; height: 72px; border-radius: 16px; flex-shrink: 0;
      display: flex; align-items: center; justify-content: center;
      font-family: 'Impact', sans-serif; font-size: 40px; letter-spacing: 1.5px; color: #0D090A;
    }
    .a-sub { font-size: 31px; font-weight: 700; color: #FFFFFF; }
    .bio-bar {
      margin-top: 26px; width: 690px;
      padding: 22px 30px; border-radius: 18px;
      background: rgba(57, 255, 20, 0.10);
      border: 2px solid #39FF14;
      font-family: 'Consolas', monospace; font-weight: 700; font-size: 28px; color: #39FF14;
    }
    """
    s4_body = f"""
    <div>
      <div class="outro-top">
        <img class="outro-logo" src="{BRAND_BADGE_URI}" alt="Sarkari Brief" />
        <div>
          <div class="eyebrow" style="color:#39FF14">&gt; SARKARI BRIEF</div>
          <div class="impact" style="font-size:76px;">
            AGLI VACANCY<br/><span style="color:#FFE600">MISS MAT KARNA!</span>
          </div>
        </div>
      </div>
      <div class="cta-card">
        <div class="a-row">
          <div class="a-btn" style="background:#39FF14;">FOLLOW</div>
          <div class="a-sub">Daily govt job &amp; exam reels ke liye</div>
        </div>
        <div class="a-row">
          <div class="a-btn" style="background:#FFE600;">SAVE</div>
          <div class="a-sub">Syllabus &amp; deadline reminders ke liye</div>
        </div>
        <div class="a-row">
          <div class="a-btn" style="background:#22A7F0;">SHARE</div>
          <div class="a-sub">Apne aspirant dost ko tag karo</div>
        </div>
      </div>
      <div class="bio-bar">Official Links Bio Mein Hain &nbsp;&gt;&gt;&gt;</div>
    </div>
    <img class="mascot" src="{(MASCOT_DIR / 'celebrating.png').as_uri()}" style="width:235px; right:42px; bottom:94px;" />
    """

    return [
        ("slide_01_intro", wrap_html(1, "START HERE", "#FFE600", "#0D090A", s1_body, s1_css)),
        ("slide_02_what_we_cover", wrap_html(2, "WHAT WE COVER", "#39FF14", "#0D090A", s2_body, s2_css)),
        ("slide_03_promise", wrap_html(3, "OUR PROMISE", "#22A7F0", "#0D090A", s3_body, s3_css)),
        ("slide_04_outro", wrap_html(4, "JOIN NOW", "#FF2E3B", "#FFFFFF", s4_body, s4_css)),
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
                "--window-size=1080,1350",
                "--force-device-scale-factor=1",
                f"--screenshot={png_path}",
                html_path.as_uri(),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        print("Rendered:", png_path.name, png_path.stat().st_size)
