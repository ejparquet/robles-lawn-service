"""Builds the inner pages of the Robles site as static HTML.

Run from the project root:  python3 tools/build_pages.py
Outputs: about/, contact/, services/*/, privacy-policy/, terms/ (each an index.html).
Also rewrites the shared menu + footer inside index.html so every page matches.
"""
import html
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PHONE = "(682) 551-1511"
TEL = "tel:6825511511"
EMAIL = "Robleslawnservicee@gmail.com"

SERVICES = [
    ("lawn-care", "Lawn care", "Weekly and bi-weekly mowing", "/brand_assets/IMG_9228.jpg"),
    ("landscaping", "Landscaping", "Sod, flowers, trees and clean-ups", "/brand_assets/services/land-drone.jpg"),
    ("permanent-lighting", "Permanent lighting", "Year-round roofline LEDs", "/brand_assets/IMG_ED3629A5957C-1.jpeg"),
    ("christmas-lights", "Christmas lights", "Installed, maintained, taken down", "/brand_assets/IMG_6217-768x576.jpeg"),
    ("commercial-lighting", "Commercial lighting", "Holiday and year-round lights for business", "/brand_assets/zoom.jpg"),
]

# ---------------------------------------------------------------- icons
ARROW_UR = '<svg width="12" height="12" viewBox="0 0 12 12" fill="none" stroke="currentColor" stroke-width="1.8"><path d="M2 10 10 2M4 2h6v6"/></svg>'
PHONE_IC = '<svg width="13" height="13" viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.6"><path d="M3 2h3l1.5 3.5-2 1.2a8 8 0 0 0 3.8 3.8l1.2-2L14 10v3a1 1 0 0 1-1 1A11 11 0 0 1 2 3a1 1 0 0 1 1-1Z"/></svg>'
CHECK = '<svg width="16" height="16" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="2"><path d="M4 10.5 8 14.5 16 6"/></svg>'
LEAF = '<svg width="26" height="20" viewBox="0 0 26 20" aria-hidden="true"><path d="M7 19C1 15 1 7 6 1c3 5 4 12 1 18Z" fill="#00E94A"/><path d="M9 18c3-7 9-10 16-9-3 6-9 10-16 9Z" fill="#00E94A" opacity=".85"/></svg>'
ICONS = {
    "star": '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6"><path d="m12 3 2.6 5.6 6 .7-4.5 4.1 1.2 6L12 16.5 6.7 19.4l1.2-6L3.4 9.3l6-.7Z"/></svg>',
    "home": '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6"><path d="M3 11 12 4l9 7M5 10v10h14V10"/><path d="M10 20v-5h4v5"/></svg>',
    "sliders": '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6"><path d="M4 6h10M18 6h2M4 12h4M12 12h8M4 18h12M20 18h0"/><circle cx="16" cy="6" r="2"/><circle cx="10" cy="12" r="2"/><circle cx="18" cy="18" r="2"/></svg>',
    "phone": '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6"><rect x="6" y="2.5" width="12" height="19" rx="2.5"/><path d="M11 18h2"/></svg>',
    "shield": '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6"><path d="M12 3 5 6v5c0 4.5 3 8 7 9.5 4-1.5 7-5 7-9.5V6Z"/><path d="m9 12 2 2 4-4"/></svg>',
    "calendar": '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6"><rect x="3.5" y="5" width="17" height="15" rx="2"/><path d="M3.5 10h17M8 3v4M16 3v4"/></svg>',
    "bulb": '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6"><path d="M9 18h6M10 21h4M12 3a6 6 0 0 0-3.5 10.9c.6.5 1 1.2 1 2V17h5v-1.1c0-.8.4-1.5 1-2A6 6 0 0 0 12 3Z"/></svg>',
    "wrench": '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6"><path d="M14.5 6.5a4 4 0 0 0 5 5l-8 8a2.1 2.1 0 0 1-3-3l8-8a4 4 0 0 1-2-2Z"/></svg>',
    "box": '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6"><path d="M3.5 7.5 12 3l8.5 4.5v9L12 21l-8.5-4.5Z"/><path d="M3.5 7.5 12 12l8.5-4.5M12 12v9"/></svg>',
    "store": '<svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6"><path d="M4 9h16l-1.5-5h-13ZM5 9v11h14V9M10 20v-5h4v5"/></svg>',
}


def esc(s):
    return html.escape(s, quote=True)


# ---------------------------------------------------------------- shared chrome
def head(title, desc):
    return f"""<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="icon" href="/brand_assets/ROBLES--768x768.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Archivo:wdth,wght@62..125,500..900&family=Hanken+Grotesk:wght@400;500;600&family=Montserrat:wght@800;900&display=swap" rel="stylesheet">
<script src="https://cdn.tailwindcss.com"></script>
<link rel="stylesheet" href="/assets/site.css">
</head>
<body>
"""


def menu(current):
    def a(href, label):
        cur = ' aria-current="page"' if href == current else ""
        return f'<a href="{href}"{cur}>{label}</a>'
    main = "".join(f"<li>{a(h, l)}</li>" for h, l in [("/", "Home"), ("/about/", "About"), ("/contact/", "Contact")])
    subs = "".join(f"<li>{a(f'/services/{slug}/', name)}</li>" for slug, name, *_ in SERVICES)
    return f"""<!-- Menu overlay -->
<div class="menu" id="menu" aria-hidden="true">
  <button class="close" id="menuClose" aria-label="Close menu">✕</button>
  <nav class="menu-inner" aria-label="Main">
    <ul class="menu-main">{main}<li><a href="/contact/#quote">Free quote</a></li></ul>
    <ul class="menu-sub"><li><h2>Services</h2></li>{subs}</ul>
  </nav>
</div>
"""


def nav(quote_href="/contact/#quote"):
    return f"""  <div class="nav">
    <div class="wrap">
      <button class="burger" id="menuOpen" aria-label="Open menu" aria-controls="menu" aria-expanded="false"><span></span><span></span></button>
      <a class="brand" href="/" aria-label="Robles Lawn Service home">
        {LEAF}
        <b>ROBLES</b>
      </a>
      <a class="btn btn-dark cta" href="{quote_href}"><span class="lbl">Get a quote</span><span class="ico">{ARROW_UR.replace('1.8', '1.6')}</span></a>
    </div>
  </div>
"""


def footer():
    svc = "".join(f'<li><a href="/services/{slug}/">{name}</a></li>' for slug, name, *_ in SERVICES)
    return f"""<footer class="site-footer">
  <div class="wrap">
    <div class="foot-grid">
      <div class="foot-brand">
        <img src="/brand_assets/ROBLES-2.png" alt="Robles Lawn Service">
        <p>Lawn care, landscaping and lighting for Waxahachie and Ellis County since 2016. Licensed and insured.</p>
      </div>
      <div><h2>Services</h2><ul>{svc}</ul></div>
      <div><h2>Company</h2><ul><li><a href="/about/">About</a></li><li><a href="/contact/">Contact</a></li><li><a href="/contact/#quote">Free quote</a></li><li><a href="https://www.facebook.com/RoblesLawnService">Facebook</a></li></ul></div>
      <div><h2>Get in touch</h2><ul><li><a href="{TEL}">{PHONE}</a></li><li><a href="mailto:{EMAIL}">{EMAIL}</a></li><li><p>Waxahachie, TX 75165</p></li><li><p>Mon–Fri, 8:00 AM – 5:00 PM</p></li></ul></div>
    </div>
    <div class="foot-base">
      <span>© 2026 Robles Lawn Service</span>
      <nav aria-label="Legal"><a href="/privacy-policy/">Privacy policy</a><a href="/terms/">Terms and conditions</a></nav>
    </div>
  </div>
</footer>
"""


def tail():
    return '<script src="/assets/site.js"></script>\n</body>\n</html>\n'


def buttons(primary="Get a free quote", href="/contact/#quote"):
    return f"""<div class="hero-actions">
        <a class="btn btn-green" href="{href}">{primary}<span class="ico">{ARROW_UR}</span></a>
        <a class="btn btn-ghost" href="{TEL}">Call {PHONE}<span class="ico">{PHONE_IC}</span></a>
      </div>"""


def page_hero(h1, lede, img, crumbs, pos="50% 50%", short=False, actions=True):
    cr = "".join(f'<li><a href="{h}">{l}</a></li>' if h else f'<li aria-current="page">{l}</li>' for h, l in crumbs)
    return nav().replace("\n  ", "\n")[2:] + f"""<header class="page-hero{' short' if short else ''}">
  <div class="bg"><img src="{img}" alt="" style="object-position:{pos}" fetchpriority="high"></div>
  <div class="wrap">
    <ol class="crumbs">{cr}</ol>
    <h1 class="display">{h1}</h1>
    {f'<p class="lede">{lede}</p>' if lede else ''}
    {buttons() if actions else ''}
  </div>
</header>
"""


def steps(title, sub, items):
    lis = "".join(f'<li class="step"><b>{i}</b><h3>{t}</h3><p>{d}</p></li>' for i, (t, d) in enumerate(items, 1))
    return f"""<section class="process">
    <div class="wrap">
      <div class="sec-head"><h2 class="display">{title}</h2><p>{sub}</p></div>
      <ol class="steps">{lis}</ol>
    </div>
  </section>
"""


def cta(title, text, primary="Get a free quote"):
    return f"""<section class="block">
    <div class="wrap">
      <div class="cta-band grain">
        <h2 class="display">{title}</h2>
        <p>{text}</p>
        {buttons(primary)}
      </div>
    </div>
  </section>
"""


def more_services(current):
    items = "".join(
        f'<a href="/services/{slug}/"><img src="{img}" alt="" loading="lazy"><span><b>{name}</b><span>{blurb}</span></span></a>'
        for slug, name, blurb, img in SERVICES if slug != current)
    return f"""<section class="block oak">
    <div class="wrap">
      <h2 class="h2 display">More from Robles</h2>
      <div class="more">{items}</div>
    </div>
  </section>
"""


def write(path, content):
    full = os.path.join(ROOT, path)
    os.makedirs(os.path.dirname(full), exist_ok=True)
    with open(full, "w") as f:
        f.write(content)
    print("wrote", path)


# ---------------------------------------------------------------- service pages
def service_page(slug, d):
    name = next(n for s, n, *_ in SERVICES if s == slug)
    out = head(d["title"], d["desc"]) + menu(f"/services/{slug}/")
    out += page_hero(d["h1"], d["lede"], d["hero"], [("/", "Home"), ("/#services", "Services"), (None, name)], d.get("hero_pos", "50% 50%"))
    out += "<main>\n"

    # Pain points
    pains = "".join(f"<li>{CHECK}<span>{p}</span></li>" for p in d["pains"])
    if d.get("pain_img"):
        out += f"""  <section class="block">
    <div class="wrap split">
      <div><h2 class="h2 display">{d['pain_title']}</h2><ul class="pains" style="grid-template-columns:1fr">{pains}</ul></div>
      <figure class="photo"><img src="{d['pain_img']}" alt="{esc(d['pain_alt'])}" loading="lazy"></figure>
    </div>
  </section>
"""
    else:
        out += f"""  <section class="block">
    <div class="wrap">
      <h2 class="h2 display">{d['pain_title']}</h2>
      <ul class="pains">{pains}</ul>
    </div>
  </section>
"""

    # Features
    feats = "".join(f'<div class="feat"><div class="ic">{ICONS[ic]}</div><h3>{t}</h3><p>{p}</p></div>' for ic, t, p in d["features"])
    out += f"""  <section class="block alt">
    <div class="wrap">
      <h2 class="h2 display">{d['feat_title']}</h2>
      <div class="body-copy"><p>{d['feat_intro']}</p></div>
      <div class="features">{feats}</div>
    </div>
  </section>
"""

    # Gallery (lighting pages) or reasons-with-photos (lawn, landscaping, commercial)
    if d.get("gallery"):
        figs = "".join(f'<figure><img src="{src}" alt="{esc(cap)}" loading="lazy"><figcaption>{cap}</figcaption></figure>' for src, cap in d["gallery"])
        out += f"""  <section class="block">
    <div class="wrap">
      <h2 class="h2 display">{d['gallery_title']}</h2>
      <div class="body-copy"><p>{d['gallery_intro']}</p></div>
      <div class="shots">{figs}</div>
    </div>
  </section>
"""
    if d.get("reasons"):
        cls = "reasons three" if len(d["reasons"]) == 3 else "reasons"
        rs = "".join(f'<article class="reason"><div class="ph"><img src="{src}" alt="{esc(alt)}" loading="lazy"></div><div class="tx"><h3>{t}</h3><p>{p}</p></div></article>' for src, alt, t, p in d["reasons"])
        out += f"""  <section class="block">
    <div class="wrap">
      <h2 class="h2 display">{d['reasons_title']}</h2>
      <div class="{cls}">{rs}</div>
    </div>
  </section>
"""
    if d.get("notes"):
        ns = "".join(f"<div><h3>{t}</h3><p>{p}</p></div>" for t, p in d["notes"])
        out += f"""  <section class="block oak">
    <div class="wrap">
      <h2 class="h2 display">{d['notes_title']}</h2>
      <div class="notes">{ns}</div>
    </div>
  </section>
"""
    out += steps(d["steps_title"], d["steps_sub"], d["steps"])
    out += cta(d["cta_title"], d["cta_text"])
    out += more_services(slug)
    out += "</main>\n" + footer() + tail()
    write(f"services/{slug}/index.html", out)


QUOTE_STEPS = [
    ("Get a free estimate", "Call, email or send the quote form. Tell us what you have in mind, and we'll give you a clear price."),
    ("Schedule your service", "Pick a time that works for you. We treat your property like our own."),
    ("We handle the rest", "Our crew does the work right, on schedule, so you don't have to think about it."),
]

PAGES = {
    "lawn-care": dict(
        title="Lawn Care in Waxahachie, TX | Robles Lawn Service",
        desc="Weekly and bi-weekly lawn maintenance in Waxahachie, Midlothian, Red Oak, Maypearl and across Ellis County. Licensed and insured. Free estimates.",
        h1="Lawn care in Waxahachie, Texas",
        lede="Weekly and bi-weekly lawn maintenance in Waxahachie, Midlothian, Red Oak, Maypearl and across Ellis County.",
        hero="/brand_assets/IMG_6043.jpg", hero_pos="50% 60%",
        pain_title="Need expert lawn care in Ellis County?",
        pains=[
            "Want a trustworthy company to take care of your property",
            "Need your lawn maintained weekly or bi-weekly",
            "Feel overwhelmed by garden upkeep",
            "Need a licensed and insured company for a home or business",
            "Want lawn care that meets your expectations every visit",
            "Want a simple way to pay, with several payment options",
        ],
        feat_title="The best lawn service in Ellis County",
        feat_intro="A well-kept yard makes a strong first impression. We keep yours looking sharp all season, on a schedule that suits you.",
        features=[
            ("star", "Expertise and experience", "We bring years of hands-on experience, so you get the right advice and the right service for your yard."),
            ("home", "Better property value", "A well-maintained yard boosts curb appeal and makes a strong impression on visitors and buyers."),
            ("sliders", "Tailored to you", "Low-maintenance or showpiece, we plan your lawn care around what you want from your outdoor space."),
        ],
        reasons_title="Why neighbors choose our lawn maintenance",
        reasons=[
            ("/brand_assets/IMG_9228.jpg", "Freshly mowed lawn with clean edges along the sidewalk", "Expert care and precision", "From soil health to seasonal needs, every part of your lawn is looked after by people who know turf."),
            ("/brand_assets/IMG_6062.jpg", "Crew member edging a front yard", "Reliable, consistent service", "We show up on time and deliver the same high-quality result every visit."),
            ("/brand_assets/IMG_9290.jpg", "Striped lawn in front of a stone house", "Custom maintenance plans", "Weekly or bi-weekly, we build a mowing schedule around your lawn and your life."),
            ("/brand_assets/IMG_9442.jpg", "Zero-turn mower at a commercial property", "Top-notch equipment", "Commercial-grade mowers and up-to-date techniques for an efficient, precise cut."),
        ],
        steps_title="Three steps to a better lawn", steps_sub="You're three steps away from the best lawn maintenance in Ellis County.",
        steps=QUOTE_STEPS,
        cta_title="Ready for a lawn the neighbors notice?",
        cta_text="Contact us today for a free estimate. Your perfect lawn is just a phone call away.",
    ),
    "landscaping": dict(
        title="Landscaping in Waxahachie & Ellis County | Robles Lawn Service",
        desc="Sod installation, flower beds, tree planting and trimming, and yard clean-ups in Waxahachie and across Ellis County. Free estimates.",
        h1="Landscaping in Ellis County",
        lede="Sod, flower beds, trees and yard clean-ups in Waxahachie and the surrounding areas of Ellis County.",
        hero="/brand_assets/services/land-drone.jpg", hero_pos="50% 40%",
        pain_title="Need expert landscaping in Ellis County?",
        pains=[
            "Want new sod installed",
            "Want to plant new flowers",
            "Need trees trimmed",
            "Want professional help with landscaping",
            "Looking for a reliable company",
            "Prefer to hire a local company",
        ],
        feat_title="Landscaping across all of Ellis County",
        feat_intro="Good landscaping raises property value and gives you an outdoor space you'll actually enjoy. We plan it with you and build it right.",
        features=[
            ("star", "Expertise and experience", "We bring years of experience, so you get the best advice and service for your landscaping project."),
            ("home", "Better property value", "Fresh sod, clean beds and healthy trees boost curb appeal and leave a strong impression on buyers."),
            ("sliders", "Tailored to you", "Want a low-maintenance garden or a vibrant outdoor space? We'll design and build what you have in mind."),
        ],
        reasons_title="Why people choose Robles for landscaping",
        reasons=[
            ("/brand_assets/services/land-sod.jpg", "Pallets of sod ready to install", "Reliable, consistent service", "We show up on time and finish what we start, with results that look great long after we leave."),
            ("/brand_assets/services/land-2.jpg", "Trimmed shrubs and fresh beds in front of a home", "Expert care and precision", "From soil to plant choice, every detail of your yard is handled by people who know Texas landscapes."),
            ("/brand_assets/services/land-3.jpg", "Curved flower bed with fresh mulch along a walkway", "Plans that fit your yard", "Flower bed clean-ups, new sod or regular upkeep, we build a plan that fits your yard and your schedule."),
            ("/brand_assets/IMG_8046-1.jpg", "Robles trailer and skid steer planting a palm tree", "The right equipment", "Skid steers, trailers and the right tools for the job, so big projects get done quickly and cleanly."),
        ],
        steps_title="Three steps to your dream yard", steps_sub="You're three steps away from the yard you've been picturing.",
        steps=QUOTE_STEPS,
        cta_title="Ready to upgrade your outdoor space?",
        cta_text="Contact us today for a free consultation, and let's make your yard the envy of the neighborhood.",
    ),
    "permanent-lighting": dict(
        title="Permanent Lights in Waxahachie, TX | Robles Lawn Service",
        desc="Year-round, color-changing permanent roofline lights for homes and businesses in Waxahachie, Ellis County and Dallas-Fort Worth. App controlled, lifetime warranty.",
        h1="Permanent lights in Waxahachie, TX",
        lede="Year-round, color-changing lights for every season and every celebration. Hassle-free, and controlled from your phone.",
        hero="/brand_assets/services/perm-laborday.jpg", hero_pos="50% 55%",
        pain_title="Brighten your holidays all year round",
        pain_img="/brand_assets/services/perm-security.jpg", pain_alt="Home lit with warm white permanent security lighting",
        pains=[
            "Lights that stay up year-round, with no ladders every season",
            "Energy-efficient LEDs built for durability",
            "Custom designs that highlight your home's best features",
            "For homes and commercial properties across Dallas-Fort Worth",
            "Seasonal themes for holidays, birthdays and game days",
            "Installed and serviced by our own trained team",
        ],
        feat_title="Affordable permanent holiday lighting",
        feat_intro="Our permanent lighting is built to last, saves energy, and looks great all year.",
        features=[
            ("phone", "Control it from your phone", "Use the app to turn your lights on and off and to change the colors and patterns. The options are endless."),
            ("shield", "Lifetime warranty", "We use high-quality lighting built to last, and we service and warranty all of our work."),
            ("calendar", "A look for every season", "Birthdays, holidays or a regular Tuesday, celebrate every day with different colors."),
        ],
        gallery_title="Residential permanent lighting in Dallas-Fort Worth",
        gallery_intro="One install, every holiday. Here's how the same lights look through the year.",
        gallery=[
            ("/brand_assets/services/perm-july4.jpeg", "4th of July"),
            ("/brand_assets/services/perm-security.jpg", "Security lighting"),
            ("/brand_assets/services/perm-christmas.jpg", "Christmas"),
            ("/brand_assets/services/perm-laborday.jpg", "Labor Day"),
            ("/brand_assets/services/perm-easter.jpg", "Easter"),
            ("/brand_assets/services/perm-birthday.jpg", "Birthday party"),
        ],
        notes_title="Year-round lights by Robles",
        notes=[
            ("Expert service at your door", "From the first consultation through installation and maintenance, our team makes sure you're completely happy with the result."),
            ("Built around your home", "We learn what you want first, then design lighting that makes your home or business both safer and better looking."),
            ("Security lighting from your phone", "Our high-quality, energy-efficient products are built to last. Going out of town? Control your porch and security lights from your phone."),
            ("Trained installers", "Our installers are trained and pay attention to the details, so every install looks clean and works the way it should."),
        ],
        steps_title="How it works", steps_sub="Three steps from first call to first light-up.",
        steps=[
            ("Request a design consultation", "Reach out to schedule a free quote. We'll learn what you have in mind so we can bring it to life."),
            ("Schedule your install", "Pick a time that's convenient for you. We take care of your home like it's our own."),
            ("Enjoy the lighting", "You picture it, and we light it up. Your new display is sure to bring family and friends together."),
        ],
        cta_title="Ready to light up your home for good?",
        cta_text="Contact us today for a free consultation, and see how we can bring your vision to life.",
    ),
    "christmas-lights": dict(
        title="Christmas Light Installation in Waxahachie, TX | Robles Lawn Service",
        desc="Professional Christmas light installation, in-season maintenance, take-down and storage in Waxahachie and across Ellis County.",
        h1="Christmas lights in Waxahachie, TX",
        lede="Professional installation, in-season maintenance, then take-down and storage. You enjoy the season, and we handle the ladders.",
        hero="/brand_assets/services/xmas-hero.jpg", hero_pos="50% 60%",
        pain_title="Need expert Christmas light installers in Ellis County?",
        pain_img="/brand_assets/services/xmas-warm-red-green.jpeg", pain_alt="Two-story home outlined in warm white, red and green Christmas lights",
        pains=[
            "Struggling to find a reliable installer",
            "Tired of putting up holiday lights yourself",
            "Want a hassle-free way to light up the season",
            "Want a custom display designed and installed for you",
            "Fed up with tangled lights and sagging strands",
            "Need lights that stand up to winter weather",
        ],
        feat_title="Everything included, start to finish",
        feat_intro="One service covers your whole holiday display, from the first strand to storing everything after New Year's.",
        features=[
            ("bulb", "Installation", "Professional setup with careful placement, all on a single timer, for a complete display with no hassle."),
            ("wrench", "Maintenance", "If a bulb or strand goes out during the season, we fix it at no extra cost."),
            ("box", "Take-down and storage", "After the season we take everything down and pack it away safely until next year."),
        ],
        gallery_title="Pick your colors",
        gallery_intro="Every display is custom. Here are a few color combinations Ellis County homes have chosen.",
        gallery=[
            ("/brand_assets/services/xmas-cool-white.jpeg", "Cool white"),
            ("/brand_assets/services/xmas-warm-white.jpeg", "Warm white"),
            ("/brand_assets/services/xmas-warm-red.jpeg", "Warm white and red"),
            ("/brand_assets/services/xmas-warm-red-green.jpeg", "Warm white, red and green"),
            ("/brand_assets/services/xmas-cool-red.jpeg", "Cool white and red"),
            ("/brand_assets/services/xmas-cool-red-green.jpeg", "Cool white, red and green"),
        ],
        notes_title="Christmas lights by Robles",
        notes=[
            ("Experience that shows", "Years of landscaping and holiday lighting mean we know how to make a display look cohesive and hold up through winter weather."),
            ("Hassle-free installation and removal", "We handle design, setup, take-down and storage. You get to relax and enjoy the season."),
            ("A display designed with you", "We work with you on a design that fits your vision and suits your home's architecture and landscaping."),
            ("Service you can reach", "Have a question or want something changed? We're easy to reach, and we keep adjusting until you're happy."),
        ],
        steps_title="How it works", steps_sub="Three steps to the brightest house on the block.",
        steps=[
            ("Reach out to us", "Ask for a free, no-obligation quote. Tell us about your home and the style you like, and we'll put together a custom plan and estimate."),
            ("Schedule your installation", "Once you approve the quote, choose a time that works for you, and we'll have everything up in time for your holiday plans."),
            ("Enjoy the festive display", "We hang and secure every light. After the holidays, we come back to take everything down and store it for next year."),
        ],
        cta_title="Make this season unforgettable",
        cta_text="Contact us today for a free consultation, and let us create a magical Christmas display for your home.",
    ),
    "commercial-lighting": dict(
        title="Commercial Holiday Lighting in Waxahachie & Ellis County | Robles Lawn Service",
        desc="Seasonal and permanent commercial lighting for storefronts and offices in Waxahachie, Ellis County and Dallas-Fort Worth. Insured, all-inclusive service.",
        h1="Year-round commercial lights in Ellis County",
        lede="Holiday and year-round lighting for businesses in Ellis County and across Dallas-Fort Worth. Get your business noticed in the community.",
        hero="/brand_assets/zoom.jpg", hero_pos="50% 50%",
        pain_title="Need commercial lighting in Ellis County?",
        pains=[
            "Want color-changing lights for your business",
            "Need an insured Christmas light company",
            "Choosing between seasonal and permanent lighting",
            "Want an all-inclusive lighting service",
            "Want to celebrate every holiday and hometown game",
            "Want lights you can customize all year",
        ],
        feat_title="Commercial lighting across Waxahachie and Ellis County",
        feat_intro="A well-lit business draws more customers and stands out in the community. We design, install and maintain it for you.",
        features=[
            ("star", "Expertise and experience", "Years of lighting installs mean you get the right advice and a system that works from day one."),
            ("store", "A storefront people notice", "Good lighting boosts curb appeal, brings in foot traffic and gets your business noticed in town."),
            ("sliders", "Built for your business", "We design lighting around your building, your brand and the way you want to celebrate."),
        ],
        reasons_title="Why businesses choose Robles",
        reasons=[
            ("/brand_assets/services/comm-1.jpg", "Car dealership lit with permanent roofline lights at night", "Professional installation", "Every component is placed correctly and mounted securely, so your system performs well and lasts."),
            ("/brand_assets/services/comm-2.jpeg", "Restaurant storefront with colored roofline lights", "Full service", "Consultation, design, installation and ongoing maintenance, all from one team that's there when you need changes."),
            ("/brand_assets/services/comm-3.jpg", "Commercial building with multicolor permanent lights", "Smart, efficient tech", "Energy-efficient LEDs and smart controls cut energy use and make it easy to change and automate your lighting."),
        ],
        steps_title="How it works", steps_sub="You're three steps away from year-round lighting.",
        steps=QUOTE_STEPS,
        cta_title="Make a lasting impression after dark",
        cta_text="Contact us now for a free consultation, and see how custom lighting can make your property stand out and bring in business.",
    ),
}


# ---------------------------------------------------------------- About
def about_page():
    out = head("About Robles Lawn Service | Waxahachie, TX", "Founded in 2016 by Vicente Robles right out of high school, Robles Lawn Service cares for lawns, landscapes and holiday lights across Ellis County.") + menu("/about/")
    out += page_hero("Built from the ground up since 2016", "Robles Lawn Service started with Vicente Robles, right out of high school. Today we care for lawns, landscapes and lights across Ellis County.",
                     "/brand_assets/IMG_6819-1024x767.jpg", [("/", "Home"), (None, "About")], "50% 35%")
    out += f"""<main>
  <section class="block">
    <div class="wrap split">
      <div>
        <h2 class="h2 display">Our story</h2>
        <div class="body-copy">
          <p>Since 2016, Robles Lawn Service has been transforming outdoor spaces across Ellis County with lawn care, landscaping, and Christmas and permanent lighting.</p>
          <p>Vicente Robles founded the company right out of high school and built it from the ground up, driven by a love of great-looking yards and festive displays. Years of hands-on work later, we're still focused on the same things: personal service and results you'll be proud of.</p>
          <p>Whether it's keeping your lawn lush and green or designing a lighting display that stops traffic, our goal is to exceed your expectations and make your property look its best all year.</p>
        </div>
        <div class="sig"><img src="/brand_assets/ROBLES--768x768.png" alt=""><div><strong>Vicente Robles</strong><span>Founder, Robles Lawn Service</span></div></div>
      </div>
      <figure class="photo"><img src="/brand_assets/IMG_8046-1.jpg" alt="Robles Lawn Service trailer and skid steer planting a palm" style="aspect-ratio:4/5"><figcaption>On the job in Waxahachie</figcaption></figure>
    </div>
  </section>
  <section class="block" style="padding-top:0">
    <div class="wrap">
      <div class="facts" data-reveal style="margin-top:0">
        <div class="fact"><strong><span data-to="10">10</span></strong><span>Years serving<br>Ellis County</span></div>
        <div class="fact"><strong><span data-to="6">6</span></strong><span>Towns covered, from<br>Waxahachie to Maypearl</span></div>
        <div class="fact"><strong><span data-to="5">5</span></strong><span>Services, from mowing<br>to holiday lights</span></div>
        <div class="fact"><strong>Free</strong><span>Estimates on every<br>job, big or small</span></div>
      </div>
    </div>
  </section>
  <section class="block alt">
    <div class="wrap">
      <h2 class="h2 display">What makes us different</h2>
      <div class="body-copy"><p>We've served Ellis County since 2016, and many of our long-term customers have become lifelong friends. We only do quality work, and we show up when we say we will.</p></div>
      <div class="features">
        <div class="feat"><div class="ic">{ICONS['home']}</div><h3>Local, friendly service</h3><p>We're based in Waxahachie and work in Midlothian, Ovilla, Red Oak, Ennis and Maypearl.</p></div>
        <div class="feat"><div class="ic">{ICONS['star']}</div><h3>Affordable and professional</h3><p>Fair prices, clear estimates and work done right the first time.</p></div>
        <div class="feat"><div class="ic">{ICONS['shield']}</div><h3>Licensed and insured</h3><p>Residential or commercial, your property is in safe hands.</p></div>
      </div>
    </div>
  </section>
"""
    out += more_services(None).replace("More from Robles", "What we do")
    out += cta("Let's take care of your yard", "Call or send a quote request, and we'll get you a free estimate.")
    out += "</main>\n" + footer() + tail()
    write("about/index.html", out)


# ---------------------------------------------------------------- Contact
def contact_page():
    opts = "".join(f"<option>{n}</option>" for _, n, *_ in SERVICES) + "<option>Something else</option>"
    out = head("Contact Robles Lawn Service | Free Quotes in Waxahachie, TX", f"Get a free quote for lawn care, landscaping or lighting in Ellis County. Call {PHONE} or send a request online.") + menu("/contact/")
    out += page_hero("Contact us", "Get a free quote for lawn care, landscaping or lighting. Call, email or send the form below.",
                     "/brand_assets/IMG_9290.jpg", [("/", "Home"), (None, "Contact")], "50% 70%", short=True, actions=False)
    out += f"""<main>
  <section class="contact" id="quote">
    <div class="wrap contact-grid">
      <div>
        <h2 class="display">Get your free quote.</h2>
        <p class="lede">Tell us a little about your property, and we'll get back to you with a free estimate.</p>
        <div class="info">
          <div><h3>Call</h3><a href="{TEL}">{PHONE}</a></div>
          <div><h3>Email</h3><a href="mailto:{EMAIL}">{EMAIL}</a></div>
          <div><h3>Hours</h3><p>Monday to Friday<br>8:00 AM – 5:00 PM<br>Closed Saturday and Sunday</p></div>
          <div><h3>Service area</h3><p>Waxahachie, Midlothian, Ovilla, Red Oak, Ennis, Maypearl and all of Ellis County</p></div>
        </div>
      </div>
      <form class="form js-quote">
        <h3>Request a quote</h3>
        <div class="fields">
          <label>Name<input name="name" required autocomplete="name"></label>
          <label>Phone<input name="phone" type="tel" required autocomplete="tel"></label>
          <label class="full">Address or town<input name="address" autocomplete="street-address"></label>
          <label class="full">Service<select name="service">{opts}</select></label>
          <label class="full">Details<textarea name="details" placeholder="Yard size, how often, anything we should know"></textarea></label>
        </div>
        <button class="btn btn-green" type="submit">Send request<span class="ico">{ARROW_UR}</span></button>
        <small>Sending opens your email app with your request filled in.</small>
      </form>
    </div>
  </section>
"""
    out += steps("How our process works", "From first call to finished job in three steps.", [
        ("Reach out to us", "Call, email or send the form to schedule your free quote. It tells us what you have in mind."),
        ("Assessment", "We look at your property, give you a clear price and put you on the schedule."),
        ("Service and enjoy", "We do the work right and leave the place clean, so you can enjoy the result."),
    ])
    out += "</main>\n" + footer() + tail()
    write("contact/index.html", out)


# ---------------------------------------------------------------- Legal pages (verbatim text from the current site)
def legal_page(src, slug, title, h1):
    lines = open(os.path.join(ROOT, "tools/legal", src)).read().splitlines()
    body, in_list = [], False
    toc_items = []
    for line in lines:
        m = re.match(r"(\w+): (.*)", line)
        if not m:
            continue
        kind, text = m.group(1), m.group(2).strip()
        if kind == "H1" or text == "Back to table of contents":
            continue
        if kind == "LI":
            if not in_list:
                body.append("<ul>"); in_list = True
            body.append(f"<li>{esc(text)}</li>")
            continue
        if in_list:
            body.append("</ul>"); in_list = False
        if kind == "H2":
            anchor = re.sub(r"[^a-z0-9]+", "-", re.sub(r"^\d+\.\s*", "", text).lower()).strip("-")
            if text == "Contents":
                body.append("__TOC__")
                continue
            if re.match(r"^\d+\.", text):
                toc_items.append((anchor, re.sub(r"^\d+\.\s*", "", text)))
            body.append(f'<h2 id="{anchor}">{esc(text)}</h2>')
        elif kind == "H3":
            body.append(f"<h3>{esc(text)}</h3>")
        elif kind == "STRONG" and src == "privacy.txt" and not text.startswith("Effective") and not text.startswith("Robles"):
            continue  # TOC entries, rebuilt as links below
        elif text.startswith("Click below to jump"):
            continue
        else:
            body.append(f"<p>{esc(text)}</p>")
    if in_list:
        body.append("</ul>")
    toc = '<nav class="toc" aria-label="Contents"><h2 style="margin-top:0">Contents</h2><ol>' + "".join(f'<li><a href="#{a}">{t}</a></li>' for a, t in toc_items) + "</ol></nav>"
    html_body = "\n        ".join(body).replace("__TOC__", toc)
    out = head(f"{title} | Robles Lawn Service", f"{title} for robleslawnservice.com.") + menu(f"/{slug}/")
    out += page_hero(h1, "", "/brand_assets/IMG_9228.jpg", [("/", "Home"), (None, h1)], "50% 60%", short=True, actions=False)
    out += f"""<main>
  <section class="block" style="padding-top:var(--s5)">
    <div class="wrap">
      <article class="doc">
        {html_body}
      </article>
    </div>
  </section>
</main>
""" + footer() + tail()
    write(f"{slug}/index.html", out)


# ---------------------------------------------------------------- Homepage: sync shared menu + footer
def sync_home():
    p = os.path.join(ROOT, "index.html")
    s = open(p).read()
    s = re.sub(r"<!-- Menu overlay -->.*?</div>\n(?=\n<header)", menu("/").rstrip("\n").replace("<!-- Menu overlay -->", "<!-- Menu overlay -->", 1) + "\n", s, count=1, flags=re.S)
    s = re.sub(r"<footer.*?</footer>\n", footer(), s, count=1, flags=re.S)
    # service cards / links point at the new pages
    for old, new in [
        ('<a class="card" href="#quote"><div class="ph"><img src="/brand_assets/IMG_9228.jpg"', '<a class="card" href="/services/lawn-care/"><div class="ph"><img src="/brand_assets/IMG_9228.jpg"'),
        ('<a class="card" href="#quote"><div class="ph"><img src="/brand_assets/Landscaping-JOB', '<a class="card" href="/services/landscaping/"><div class="ph"><img src="/brand_assets/Landscaping-JOB'),
        ('<a class="card" href="#lighting"><div class="ph"><img src="/brand_assets/IMG_ED3629', '<a class="card" href="/services/permanent-lighting/"><div class="ph"><img src="/brand_assets/IMG_ED3629'),
        ('<a class="card" href="#lighting"><div class="ph"><img src="/brand_assets/IMG_6217', '<a class="card" href="/services/christmas-lights/"><div class="ph"><img src="/brand_assets/IMG_6217'),
        ('<a class="card" href="#lighting"><div class="ph"><img src="/brand_assets/zoom.jpg"', '<a class="card" href="/services/commercial-lighting/"><div class="ph"><img src="/brand_assets/zoom.jpg"'),
    ]:
        s = s.replace(old, new)
    open(p, "w").write(s)
    print("synced index.html menu, footer and service links")


def relativize_all():
    """Rewrite root-relative links (/x) as relative ones (../x) so the site works
    under any base path, e.g. GitHub Pages at /robles-lawn-service/."""
    for dirpath, dirs, files in os.walk(ROOT):
        dirs[:] = [d for d in dirs if d not in ("node_modules", "temporary screenshots", ".git", "tools")]
        for name in files:
            if not name.endswith(".html"):
                continue
            path = os.path.join(dirpath, name)
            depth = os.path.relpath(dirpath, ROOT).count(os.sep) + (0 if dirpath == ROOT else 1)
            prefix = "../" * depth or "./"
            s = open(path).read()
            s2 = re.sub(r'((?:href|src|data-thumb)=")/(?!/)', lambda m: m.group(1) + prefix, s)
            if s2 != s:
                open(path, "w").write(s2)


if __name__ == "__main__":
    for slug, data in PAGES.items():
        service_page(slug, data)
    about_page()
    contact_page()
    legal_page("privacy.txt", "privacy-policy", "Privacy Policy", "Privacy policy")
    legal_page("terms.txt", "terms", "Terms and Conditions", "Terms and conditions")
    sync_home()
    relativize_all()
