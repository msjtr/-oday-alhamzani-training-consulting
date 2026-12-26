#!/usr/bin/env python3
"""يولّد صفحات الموقع الكاملة (HTML) من قالب واحد مشترك.

الاستخدام:  python3 scripts/build.py
الناتج:      index.html, about.html, services.html, media.html,
             files.html, evaluations.html, contact.html, login.html, admin.html, manifest.webmanifest
"""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parent.parent
VERSION = "1.2.0"  # رقم الإصدار: يُرفع مع كل نسخة جديدة

SITE = "https://msjtr.github.io/-oday-alhamzani-training-consulting/"

NAV = [
    ("index.html", "الرئيسية", "home", "index"),
    ("about.html", "من نحن", "target", "about"),
    ("services.html", "الخدمات والبرامج", "book", "services"),
    ("media.html", "الصور والفيديو", "play", "media"),
    ("files.html", "مكتبة الملفات", "file", "files"),
    ("evaluations.html", "تقييم العملاء", "star", "evaluations"),
    ("contact.html", "مركز التواصل", "chat", "contact"),
]

BOTTOM = [
    ("index.html", "الرئيسية", "home", "index"),
    ("services.html", "البرامج", "book", "services"),
    ("evaluations.html", "التقييم", "star", "evaluations"),
    ("contact.html", "تواصل", "chat", "contact"),
]


def icon(name, cls="icon"):
    return f'<img class="{cls}" src="assets/icons/{name}.png" alt="" width="240" height="240" loading="lazy">'


def head(title, desc, robots=""):
    return f"""<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{title} | عدي الهمزاني للتدريب والتطوير</title>
<meta name="description" content="{desc}">
{robots}<meta name="theme-color" content="#0b2d55">
<meta property="og:title" content="{title} | عدي بن سعيد الهمزاني — مدرب ومستشار">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="{SITE}assets/logo/logo-480.png">
<meta property="og:locale" content="ar_SA">
<link rel="icon" href="assets/logo/favicon-32.png" sizes="32x32" type="image/png">
<link rel="apple-touch-icon" href="assets/logo/apple-touch-icon.png">
<link rel="manifest" href="manifest.webmanifest">
<link rel="preload" href="assets/fonts/ibm-plex-sans-arabic-arabic-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<script>document.documentElement.classList.add("js");</script>
<link rel="stylesheet" href="assets/css/style.css?v={VERSION}">
<link rel="stylesheet" href="assets/css/motion.css?v={VERSION}">
<link rel="stylesheet" href="assets/css/sections.css?v={VERSION}">
<link rel="stylesheet" href="assets/css/v2.css?v={VERSION}">
</head>
"""


CURRENT = ' aria-current="page"'


def shell(active, page_title, body):
    nav_items = "\n".join(
        '        <li style="--i:{}"><a href="{}"{}>{}<span>{}</span></a></li>'.format(
            i, href, CURRENT if key == active else "", icon(ic, "icon-sm"), label)
        for i, (href, label, ic, key) in enumerate(NAV)
    )
    bottom_items = "\n".join(
        '  <a href="{}"{}><img src="assets/icons/{}.png" alt="" width="24" height="24">{}</a>'.format(
            href, CURRENT if key == active else "", ic, label)
        for href, label, ic, key in BOTTOM
    )
    return f"""<body>
<div class="splash" id="splash" aria-hidden="true">
  <div class="splash-panel l"></div>
  <div class="splash-panel r"></div>
  <div class="splash-inner">
    <img class="splash-logo" src="assets/logo/logo.webp" alt="" width="953" height="452">
    <span class="splash-line"></span>
    <span class="splash-hi">أهلاً بك</span>
  </div>
</div>
<a class="skip-link" href="#main">تخطي إلى المحتوى</a>

<header class="topbar">
  <a href="index.html" aria-label="الرئيسية"><img src="assets/logo/logo-240.png" alt="عدي الهمزاني للتدريب والتطوير" width="240" height="114"></a>
  <div class="top-actions">
    <a class="portal-btn" href="login.html"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="4.5" y="10.5" width="15" height="10" rx="2.5"/><path d="M8 10.5V7.5a4 4 0 0 1 8 0v3"/></svg><span>بوابة الدخول</span></a>
    <button class="menu-btn" type="button" aria-controls="drawer" aria-expanded="false" aria-label="فتح القائمة"><span class="bars" aria-hidden="true"></span>القائمة</button>
  </div>
</header>
<div class="scrim" aria-hidden="true"></div>

<aside class="sidebar" id="drawer" aria-label="القائمة الرئيسية">
  <div class="drawer-head"><button class="drawer-close" type="button">إغلاق ✕</button></div>
  <a class="brand" href="index.html"><img src="assets/logo/logo-240.png" alt="عدي الهمزاني للتدريب والتطوير" width="240" height="114"></a>
  <a class="portal-btn portal-side" href="login.html"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="4.5" y="10.5" width="15" height="10" rx="2.5"/><path d="M8 10.5V7.5a4 4 0 0 1 8 0v3"/></svg><span>بوابة الدخول</span></a>
  <nav aria-label="التنقل الرئيسي">
    <ul class="nav-list">
{nav_items}
    </ul>
  </nav>
  <p class="side-version">الإصدار {VERSION}</p>
</aside>

<main id="main" class="main">
  <div class="container">
{body}
  </div>
  <footer class="site-footer">
    <div class="footer-brand">
      <strong>عدي الهمزاني للتدريب والتطوير</strong>
      <span>© 2026 جميع الحقوق محفوظة</span>
    </div>
    <nav class="footer-social" aria-label="حسابات عدي الهمزاني">
      <a class="soc-chip" href="https://x.com/adyhmzany" target="_blank" rel="noopener"><span class="soc-ico">X</span>منصة X</a>
      <a class="soc-chip" href="https://t.me/Adysaid4" target="_blank" rel="noopener"><span class="soc-ico">TG</span>تيليجرام</a>
      <a class="soc-chip" href="https://www.youtube.com/channel/UCNLAtv4GLw_fgfK8kRBd4ZQ" target="_blank" rel="noopener"><span class="soc-ico">▶</span>يوتيوب</a>
    </nav>
    <div class="footer-dev">
      <span>تصميم وتطوير وتشغيل: منصة تيرا للخدمات المتكاملة</span>
    </div>
    <p class="footer-version">الإصدار {VERSION}</p>
  </footer>
</main>

<nav class="bottomnav" aria-label="التنقل السريع">
{bottom_items}
</nav>

<script src="assets/js/config.js?v={VERSION}"></script>
<script src="assets/js/api.js?v={VERSION}"></script>
<script src="assets/js/main.js?v={VERSION}"></script>
<script src="assets/js/motion.js?v={VERSION}"></script>
<script src="assets/js/carousel.js?v={VERSION}"></script>
</body>
</html>
"""


def page(filename, active, title, desc, body, robots=""):
    html = head(title, desc, robots) + shell(active, title, body)
    (ROOT / filename).write_text(html, encoding="utf-8")


def page_head(eyebrow, h1, lead):
    return f"""    <header class="pg-hero">
      <div class="pg-hero-text">
        <span class="eyebrow">{eyebrow}</span>
        <h1>{h1}</h1>
        <p>{lead}</p>
      </div>
      <span class="pg-hero-mark" aria-hidden="true"><img src="assets/logo/emblem-192.png" alt="" width="192" height="192"></span>
    </header>"""


def stars_field(label, name, hint_id):
    return f"""        <div class="field">
          <span class="label" id="{hint_id}">{label}</span>
          <div class="stars" role="radiogroup" aria-labelledby="{hint_id}" data-required>
            <button class="star-btn" type="button" data-value="1" aria-label="1 من 5" aria-pressed="false">★</button>
            <button class="star-btn" type="button" data-value="2" aria-label="2 من 5" aria-pressed="false">★</button>
            <button class="star-btn" type="button" data-value="3" aria-label="3 من 5" aria-pressed="false">★</button>
            <button class="star-btn" type="button" data-value="4" aria-label="4 من 5" aria-pressed="false">★</button>
            <button class="star-btn" type="button" data-value="5" aria-label="5 من 5" aria-pressed="false">★</button>
            <input type="hidden" name="{name}" value="">
          </div>
          <span class="star-label">اختر التقييم</span>
          <p class="field-error" hidden>يرجى اختيار التقييم.</p>
        </div>"""


# ---------------------------------------------------------------- Home
YOUTUBE = [
    ("EGMaTxNJb2Q", "جانب من مداخلة الأستاذ عدي الهمزاني للحديث عن جهود المتطوعين بمنطقة حائل"),
    ("A-2FyJjQt3Y", "مشاركة أبناء الوطن لإنجاح الحملة الوطنية للحرب على المخدرات"),
    ("_fJ4Kri_Edg", "جانب من مداخلة الأستاذ عدي الهمزاني في مبادرة تلاق"),
]
NEWS = [
    ("social-investment-post", "دورة «الاستثمار الاجتماعي» مع وزارة الموارد البشرية وغرفة حائل", "منشور على X", "https://x.com/adyhmzany/status/1999235317304283319"),
    ("jood-award-news", "تكريم جمعية جود حائل بحضور أمير المنطقة", "خبر", "https://x.com/Aenalhagegah"),
    ("jood-award-post", "تكريم جمعية جود حائل في اليوم العالمي للتطوع 2025", "منشور", "https://x.com/Aenalhagegah"),
]
NEWS_HOME = "\n".join(
    f"""      <article class="news-card">
        <a class="news-img" href="{url}" target="_blank" rel="noopener" aria-label="{title}"><img src="assets/img/events/{name}.jpg" alt="{title}" loading="lazy"></a>
        <div class="news-body">
          <span class="news-tag">{tag}</span>
          <h3>{title}</h3>
          <a class="news-go" href="{url}" target="_blank" rel="noopener">{"اقرأ المنشور على X ←" if "/status/" in url else "حساب صحيفة عين الحقيقة على X ←"}</a>
        </div>
      </article>"""
    for name, title, tag, url in NEWS
)
YT_HTML = "\n".join(
    f"""      <figure class="yt-card">
        <div class="yt-frame"><iframe src="https://www.youtube.com/embed/{vid}" title="{title}" loading="lazy" allow="accelerometer; clipboard-write; encrypted-media; gyroscope; picture-in-picture" allowfullscreen></iframe></div>
        <figcaption>{title}</figcaption>
      </figure>"""
    for vid, title in YOUTUBE
)

VIDEO_CARD = """      <figure class="yt-card">
        <div class="yt-frame"><video controls preload="none" playsinline poster="assets/video/seasonal-tourism-interview.jpg"><source src="assets/video/seasonal-tourism-interview.mp4" type="video/mp4"></video></div>
        <figcaption>لقاء عدي الهمزاني مع قناة الإخبارية في ملتقى السياحة الموسمية بحائل</figcaption>
      </figure>
"""
YT_HTML = VIDEO_CARD + YT_HTML

# ملصقات لقاءات ودورات سابقة (بلا أسعار ولا حسابات بنكية)
POSTERS = [
    ("ai-basics", "أساسيات الذكاء الاصطناعي", "جمعية حائل للتنمية البشرية"),
    ("what-books-dont-say", "ما لا تقوله الكتب", "جمعية اعتبار · بيت الثقافة"),
    ("pmp-center", "إدارة المشاريع الاحترافية PMP", "مركز التنمية الاجتماعية بحائل"),
    ("safety-nashat", "ورشة الصحة والسلامة المهنية", "جمعية نشاط"),
    ("social-investment", "الاستثمار الاجتماعي", "غرفة حائل ووزارة الموارد البشرية"),
    ("social-investment-invite", "دعوة ورشة الاستثمار الاجتماعي", "فرع وزارة الموارد البشرية بحائل"),
    ("partnerships", "بناء الشراكات والتحالفات الاستراتيجية", "الجامعة العربية المفتوحة"),
    ("tqm", "إدارة الجودة الشاملة TQM", "الجامعة العربية المفتوحة"),
    ("digital-marketing", "التسويق الرقمي", "الجامعة العربية المفتوحة وهدف"),
    ("sales-marketing", "المهارات الأساسية للمبيعات والتسويق", "الجامعة العربية المفتوحة"),
    ("financial-awareness", "رحلة بنكي للوعي المالي", "بنك الرياض والمركز الوطني للمسؤولية والدراسات"),
    ("volunteering-library", "التطوع الوطني وصناعة المبادرات", "بيت الثقافة · مكتبة حائل العامة"),
    ("volunteering-college", "التطوع الوطني وصناعة المبادرات", "كلية الشريعة والقانون بجامعة حائل"),
    ("volunteering-jeel", "التطوع الوطني وصناعة المبادرات", "فريق جيل وأمل"),
    ("environment", "بيئتنا مستقبلنا", "جمعية جود وجمعية حائل للتنمية البشرية"),
    ("pmp-millennium", "إدارة المشاريع الاحترافية PMP", "فندق ملينيوم"),
    ("king-abdulaziz", "سيرة الملك عبدالعزيز", "لقاء وثائقي"),
    ("nafi-invite", "دعوة حفل اليوم العالمي للتطوع", "مركز نافع · مؤسسة الأميرة العنود"),
    ("deaf-invite", "دعوة قيلة الصم وضعاف السمع", "جمعية الصم وضعاف السمع بحائل"),
]
POSTERS_HTML = "\n".join(
    f"""      <figure class="poster">
        <button class="thumb" type="button" data-lightbox="assets/img/posters/{n}.jpg" data-caption="{t} — {o}" data-alt="ملصق {t}، {o}" aria-label="تكبير ملصق: {t}"><img src="assets/img/posters/{n}.jpg" alt="ملصق {t}، {o}" loading="lazy"></button>
        <figcaption><strong>{t}</strong><small>{o}</small></figcaption>
      </figure>"""
    for n, t, o in POSTERS
)

HOME = f"""    <section class="hero hero-home" aria-labelledby="hero-title">
      <div class="hero-text">
        <span class="eyebrow">مدرب معتمد ومستشار</span>
        <h1 id="hero-title">عدي بن سعيد <span class="hv-accent">الهمزاني</span></h1>
        <p class="hv-lead">خبير في المجال الإداري والقانوني والاجتماعي، يقدّم البرامج التدريبية المتخصصة والحقائب المصممة حسب احتياج كل جهة.</p>
        <div class="cta-row">
          <a class="btn btn-gold" href="about.html">تعرّف على مسيرته</a>
          <a class="btn btn-outline-light" href="services.html">استعرض البرامج</a>
        </div>
        <ul class="hv-tags" aria-label="مجالات التخصص">
          <li>الإدارة</li><li>القانون</li><li>التنمية الاجتماعية</li><li>التطوع المؤسسي</li>
        </ul>
      </div>
      <div class="hero-portrait">
        <span class="float-icon fi-1"><img src="assets/icons/book.png" alt=""></span>
        <span class="float-icon fi-2"><img src="assets/icons/trophy.png" alt=""></span>
        <span class="float-icon fi-3"><img src="assets/icons/star.png" alt=""></span>
        <span class="float-icon fi-4"><img src="assets/icons/calendar.png" alt=""></span>
        <div class="portrait-ring"><img src="assets/img/trainer-portrait.webp" alt="عدي بن سعيد الهمزاني" width="720" height="720"></div>
      </div>
    </section>

    <section class="kpi-band" aria-label="أرقام من المسيرة">
      <div class="kpi"><strong data-count="84" data-prefix="+">+84</strong><span>برنامج تدريبي مختص</span></div>
      <div class="kpi"><strong data-count="35">35</strong><span>جهة في التميز التطوعي</span></div>
      <div class="kpi"><strong data-count="10987.5" data-decimals="1">10987.5</strong><span>ساعة تطوعية</span></div>
      <div class="kpi"><strong data-count="2023" data-plain="1">2023</strong><span>جائزة التميز البيني</span></div>
    </section>

    <div class="hv-head">
      <div>
        <span class="hv-kicker">المستجدات</span>
        <h2 class="section-title">آخر المشاركات والمناسبات</h2>
      </div>
      <a class="hv-more" href="media.html">كل المنشورات ←</a>
    </div>
    <section class="news car" id="news" data-carousel aria-label="آخر المستجدات">
{NEWS_HOME}
    </section>

    <div class="hv-head">
      <div>
        <span class="hv-kicker">فيديوهات</span>
        <h2 class="section-title">لقاءات ومداخلات</h2>
      </div>
      <a class="hv-more" href="media.html">كل الفيديوهات ←</a>
    </div>
    <section class="yt-embeds yt-home car" data-carousel aria-label="الفيديوهات">
{YT_HTML}
    </section>

    <div class="hv-head">
      <div>
        <span class="hv-kicker">من الميدان</span>
        <h2 class="section-title">صور من الورش والفعاليات</h2>
      </div>
      <a class="hv-more" href="media.html">المعرض الكامل ←</a>
    </div>
    <section class="photo-strip" aria-label="صور من الميدان">
      <div class="photo-track" data-carousel>
        <figure class="ps-item">
          <img src="assets/img/events/presenting.jpg" alt="المدرب أثناء التقديم" loading="lazy">
          <figcaption>المدرب أثناء التقديم</figcaption>
        </figure>
        <figure class="ps-item">
          <img src="assets/img/events/partnerships-workshop.jpg" alt="ورشة بناء الشراكات والتحالفات" loading="lazy">
          <figcaption>ورشة بناء الشراكات والتحالفات</figcaption>
        </figure>
        <figure class="ps-item">
          <img src="assets/img/events/pmp-group.jpg" alt="دورة إدارة المشاريع الاحترافية PMP" loading="lazy">
          <figcaption>دورة إدارة المشاريع الاحترافية PMP</figcaption>
        </figure>
        <figure class="ps-item">
          <img src="assets/img/events/university-lecture.jpg" alt="محاضرة في جامعة حائل" loading="lazy">
          <figcaption>محاضرة في جامعة حائل</figcaption>
        </figure>
        <figure class="ps-item">
          <img src="assets/img/events/partnerships-group.jpg" alt="بعد دورة بناء الشراكات والتحالفات" loading="lazy">
          <figcaption>بعد دورة بناء الشراكات والتحالفات</figcaption>
        </figure>
        <figure class="ps-item">
          <img src="assets/img/events/hail-chamber-stage.jpg" alt="ملتقى المشاريع الموسمية — غرفة حائل" loading="lazy">
          <figcaption>ملتقى المشاريع الموسمية — غرفة حائل</figcaption>
        </figure>
        <figure class="ps-item">
          <img src="assets/img/events/workshop-room.jpg" alt="قاعة ورشة مع المدرب" loading="lazy">
          <figcaption>قاعة ورشة مع المدرب</figcaption>
        </figure>
        <figure class="ps-item">
          <img src="assets/img/events/university-lecture-2.jpg" alt="محاضرة في جامعة حائل — القاعة" loading="lazy">
          <figcaption>محاضرة في جامعة حائل — القاعة</figcaption>
        </figure>
        <figure class="ps-item">
          <img src="assets/img/events/hr-workshop-kit.jpg" alt="حقيبة ورشة الموارد البشرية" loading="lazy">
          <figcaption>حقيبة ورشة الموارد البشرية</figcaption>
        </figure>
      </div>
      <p class="ps-hint">اسحب لرؤية المزيد ←</p>
    </section>

    <div class="hv-head">
      <div>
        <span class="hv-kicker">البرامج</span>
        <h2 class="section-title">ماذا نقدّم؟</h2>
      </div>
      <a class="hv-more" href="services.html">كل البرامج ←</a>
    </div>
    <section class="svc-grid" aria-label="الخدمات">
      <a class="svc" href="services.html#plant">
        {icon("book", "svc-ico")}
        <h3>تنمية الغطاء النباتي والاستدامة</h3>
        <small>15 ساعة • حضوري / ميداني</small>
      </a>
      <a class="svc" href="services.html#leadership">
        {icon("trophy", "svc-ico")}
        <h3>القيادة التنفيذية وبناء الفرق</h3>
        <small>10 ساعات • قيادات وإدارات</small>
      </a>
      <a class="svc" href="services.html#kits">
        {icon("file", "svc-ico")}
        <h3>إعداد وتصميم الحقائب التدريبية</h3>
        <small>خدمة مخصصة للجهات والشركات</small>
      </a>
    </section>

    <div class="hv-head">
      <div>
        <span class="hv-kicker">شاركنا رأيك</span>
        <h2 class="section-title">استبيانات التقييم</h2>
      </div>
      <a class="hv-more" href="evaluations.html">فتح الاستبيانات ←</a>
    </div>
    <section class="hv-quote" aria-label="قناة التسجيل" style="margin-top:0">
      <div>
        <p class="hv-quote-text">«الأثر الحقيقي هو المقياس الوحيد لنجاح أي تدريب.»</p>
        <span class="hv-quote-by">عدي الهمزاني</span>
      </div>
      <a class="btn btn-navy" href="https://t.me/Adysaid4/Adysaid4" target="_blank" rel="noopener">سجّل في الدورات</a>
    </section>

    <section class="testi" data-testimonials hidden aria-label="آراء العملاء">
      <h2 class="section-title">آراء العملاء</h2>
      <div class="testi-grid"></div>
    </section>

    <h2 class="section-title">منهجيتي في العمل</h2>
    <ol class="hv-steps" aria-label="مراحل العمل">
      <li class="hv-step"><span class="hv-step-n">١</span><div><h3>تشخيص الاحتياج</h3><p>نبدأ بفهم الواقع ومعرفة الفجوة قبل تصميم أي برنامج.</p></div></li>
      <li class="hv-step"><span class="hv-step-n">٢</span><div><h3>تصميم الحقيبة</h3><p>حقيبة تدريبية مصممة حسب احتياج كل جهة وفئة مستهدفة.</p></div></li>
      <li class="hv-step"><span class="hv-step-n">٣</span><div><h3>التنفيذ التفاعلي</h3><p>تعلّم بالتطبيق والحوار والتجارب العملية، بعيداً عن المحاضرات الجامدة.</p></div></li>
      <li class="hv-step"><span class="hv-step-n">٤</span><div><h3>قياس الأثر</h3><p>نقيس ما تغيّر بعد التدريب، ونتابع النتائج مع الجهة المستفيدة.</p></div></li>
    </ol>

    <section class="hv-quote" aria-label="تواصل">
      <div>
        <p class="hv-quote-text">«تواصل معنا لتصميم برنامج يناسب جهتك.»</p>
        <span class="hv-quote-by">واتساب: 0503174572</span>
      </div>
      <a class="btn btn-navy" href="contact.html">تواصل معنا</a>
    </section>
"""
page("index.html", "index", "الرئيسية", "عدي بن سعيد الهمزاني — مدرب ومستشار للتدريب والتطوير. برامج تدريبية متخصصة وحقائب احترافية للقيادات والفرق.", HOME)


# ---------------------------------------------------------------- About
ABOUT = f"""{page_head("من نحن", "عدي بن سعيد الهمزاني", "مدرب معتمد ومستشار، خبير في المجال الإداري والقانوني والاجتماعي.")}

    <section class="card about-intro">
      <p class="lead-big">خلف كل برنامج تدريبي فكرة بسيطة: الإنسان حين يُمكَّن بالمعرفة والمهارة يصنع الأثر. يقدّم عدي بن سعيد الهمزاني تجربة تدريبية تجمع بين الخبرة الأكاديمية والميدانية، وشغف حقيقي بتطوير القيادات والكوادر، عبر برامج مصممة بعناية لتكون قابلة للتطبيق من اليوم الأول.</p>
    </section>

    <section class="grid grid-2" style="margin-top:16px">
      <article class="card card-accent-gold">
        <div class="card-head">{icon("target")}<h3>الرؤية</h3></div>
        <p>أن نكون الخيار التدريبي والاستشاري الأول في بناء القدرات وصناعة الأثر المؤسسي المستدام.</p>
      </article>
      <article class="card card-accent-navy">
        <div class="card-head">{icon("book")}<h3>الرسالة</h3></div>
        <p>تمكين الأفراد والمنظمات عبر حقائب تدريبية احترافية، وأساليب تفاعلية حديثة، وشراكة فاعلة مع الجهات لتحقيق نتائج ملموسة.</p>
      </article>
    </section>

    <h2 class="section-title" id="goals">أهدافه</h2>
    <section class="goals">
      <article class="goal">{icon("target")}<span class="goal-n">٠١</span><h3>تمكين القيادات</h3><p>تزويد القيادات والكوادر بمهارات إدارية وقيادية تُطبَّق في العمل اليومي.</p></article>
      <article class="goal">{icon("home")}<span class="goal-n">٠٢</span><h3>ثقافة التطوع</h3><p>نشر ثقافة التطوع والمسؤولية المجتمعية داخل المؤسسات والمجتمع.</p></article>
      <article class="goal">{icon("star")}<span class="goal-n">٠٣</span><h3>أثر قابل للقياس</h3><p>تقديم استشارات تنموية تقيس الأثر وتبني نتائج مستدامة.</p></article>
      <article class="goal">{icon("book")}<span class="goal-n">٠٤</span><h3>محتوى يواكب الواقع</h3><p>تطوير حقائب تدريبية عربية تواكب احتياج سوق العمل المحلي.</p></article>
    </section>

    <h2 class="section-title" id="method">منهجيتي في التدريب</h2>
    <section class="method">
      <article class="method-step"><span class="method-n">١</span><h3>تشخيص الاحتياج</h3><p>نبدأ بفهم الواقع ومعرفة الفجوة قبل تصميم أي برنامج.</p></article>
      <article class="method-step"><span class="method-n">٢</span><h3>تصميم الحقيبة</h3><p>حقيبة تدريبية مصممة حسب احتياج كل جهة وفئة مستهدفة.</p></article>
      <article class="method-step"><span class="method-n">٣</span><h3>التنفيذ التفاعلي</h3><p>تعلّم بالتطبيق والحوار والتجارب العملية، بعيداً عن المحاضرات الجامدة.</p></article>
      <article class="method-step"><span class="method-n">٤</span><h3>قياس الأثر</h3><p>نقيس ما تغيّر بعد التدريب، ونتابع النتائج مع الجهة المستفيدة.</p></article>
    </section>
    <blockquote class="pull-quote"><p>الأثر الحقيقي هو المقياس الوحيد لنجاح أي تدريب.</p></blockquote>

    <h2 class="section-title" id="duties">الأدوار والمهام</h2>
    <section class="duties">
      <article class="duty"><span class="duty-n">1</span><div><h3>إدارة الأعمال الإدارية والأكاديمية</h3><p>إدارة كلية الشريعة والقانون بجامعة حائل.</p></div></article>
      <article class="duty"><span class="duty-n">2</span><div><h3>التدريب والتطوير المؤسسي</h3><p>المشاركة كمدرب في البورد الدولي لعمادة الجودة والتطوير بجامعة حائل.</p></div></article>
      <article class="duty"><span class="duty-n">3</span><div><h3>التطوير الإداري</h3><p>رئاسة وحدة التطوير الإداري، وتطوير الإجراءات والأدوات الإدارية.</p></div></article>
      <article class="duty"><span class="duty-n">4</span><div><h3>الاستشارة الاجتماعية</h3><p>تيسير جلسات الاستشارة الاجتماعية وتوجيه المستفيدين.</p></div></article>
      <article class="duty"><span class="duty-n">5</span><div><h3>التنمية وتقييم الأثر</h3><p>خبرة في تصميم برامج التنمية وتقييم أثرها على المستفيدين.</p></div></article>
      <article class="duty"><span class="duty-n">6</span><div><h3>التطوع المؤسسي</h3><p>تأسيس وحدات التطوع في المنظمات، بالتعاون مع جامعة الملك فهد للبترول والمعادن.</p></div></article>
    </section>
    <section class="skills-panel" aria-labelledby="skills-h">
      <h3 class="sub-title" id="skills-h">المهارات</h3>
      <ul class="skill-grid">
        <li class="skill">إدارة الوقت</li><li class="skill">العمل مع الفريق</li><li class="skill">مهارات التواصل</li><li class="skill">حل المشكلات</li><li class="skill">استخدام الحاسب الآلي</li><li class="skill">برامج الأوفيس</li><li class="skill">إعداد التقارير</li>
      </ul>
    </section>

    <h2 class="section-title" id="timeline">خط سير المسيرة</h2>

    <h3 class="sub-title">المؤهلات الأكاديمية</h3>
    <ol class="timeline">
      <li class="tl-item"><span class="tl-year">1417هـ</span><div><h4>بكالوريوس دعوة وإعلام (تربوي)</h4><p>جامعة الإمام محمد بن سعود الإسلامية</p></div></li>
      <li class="tl-item"><span class="tl-year">1432هـ</span><div><h4>ماجستير إدارة أعمال</h4><p>جامعة الملك عبدالعزيز</p></div></li>
      <li class="tl-item"><span class="tl-year">1440هـ</span><div><h4>دبلوم عالٍ في المحاماة</h4><p>جامعة حائل، ممتاز مع مرتبة الشرف الثانية</p></div></li>
      <li class="tl-item"><span class="tl-year">1445هـ</span><div><h4>ماجستير قانون</h4><p>جامعة حائل، كلية الشريعة والقانون، ممتاز مع مرتبة الشرف الأولى</p></div></li>
      <li class="tl-item"><span class="tl-year">1445–1446هـ</span><div><h4>خريج الزمالة السعودية للاستشارات الاجتماعية</h4><p>جامعة الملك سعود</p></div></li>
      <li class="tl-item"><span class="tl-year">1446هـ</span><div><h4>دكتوراه إدارة أعمال (باحث)</h4><p>القاهرة</p></div></li>
    </ol>

    <h3 class="sub-title">الخبرات المهنية</h3>
    <ol class="timeline">
      <li class="tl-item"><span class="tl-year">خبرة</span><div><h4>مدير إدارة كلية الشريعة والقانون</h4><p>جامعة حائل</p></div></li>
      <li class="tl-item"><span class="tl-year">خبرة</span><div><h4>المدرب المشارك في البورد الدولي لعمادة الجودة والتطوير</h4><p>جامعة حائل</p></div></li>
      <li class="tl-item"><span class="tl-year">خبرة</span><div><h4>رئيس وحدة التطوير الإداري</h4><p>الهيئة</p></div></li>
      <li class="tl-item"><span class="tl-year">خبرة</span><div><h4>ميسّر الاستشارة الاجتماعية</h4><p>المركز الوطني غير الربحي</p></div></li>
      <li class="tl-item"><span class="tl-year">خبرة</span><div><h4>خبير التنمية وتقييم الأثر</h4><p>المركز الوطني، من الجامعة الكندية</p></div></li>
      <li class="tl-item"><span class="tl-year">خبرة</span><div><h4>مستشار إدامة لتأسيس وحدات التطوع في المنظمات</h4><p>جامعة الملك فهد للبترول والمعادن</p></div></li>
      <li class="tl-item"><span class="tl-year">خبرة</span><div><h4>مستشار تدريبي لدى المراكز التدريبية</h4><p>حائل</p></div></li>
      <li class="tl-item"><span class="tl-year">6 سنوات</span><div><h4>عضو مجلس بلدي حائل</h4><p>الفائز الأول بالانتخابات</p></div></li>
      <li class="tl-item"><span class="tl-year">25 سنة</span><div><h4>إمام وخطيب جامع السيف بصباية</h4><p>سابقاً</p></div></li>
      <li class="tl-item"><span class="tl-year">4 سنوات</span><div><h4>التدريس</h4><p>مجال التدريس</p></div></li>
    </ol>

    <h3 class="sub-title">الاعتمادات التدريبية</h3>
    <div class="grid grid-2 cred-grid">
      <div class="cred"><span class="cred-dot"></span><div><h4>مدرب معتمد لتنمية السياحة</h4><p>الهيئة العليا للسياحة، المشروع الوطني</p></div></div>
      <div class="cred"><span class="cred-dot"></span><div><h4>مدرب مدربين معتمد</h4><p>مركز صناعة السياحة</p></div></div>
      <div class="cred"><span class="cred-dot"></span><div><h4>مدرب مدربين معتمد</h4><p>المؤسسة العامة للتعليم الفني والتدريب المهني</p></div></div>
      <div class="cred"><span class="cred-dot"></span><div><h4>مدرب معتمد للمسؤولية المجتمعية للمؤسسات</h4><p>الرخصة الدولية للمسؤولية الاجتماعية</p></div></div>
      <div class="cred"><span class="cred-dot"></span><div><h4>أخصائي موارد بشرية</h4><p>معهد الإدارة العامة بالرياض، ممتاز</p></div></div>
    </div>

    <h2 class="section-title" id="achievements">الإنجازات</h2>
    <h2 class="section-title" id="events">مشاركات ومناسبات</h2>
    <ol class="timeline">
      <li class="tl-item"><span class="tl-year">نوفمبر 2026</span><div><h4>لقاء «ما لا تقوله الكتب» ضمن برنامج كنز الحكمة</h4><p>جمعية اعتبار · <a href="https://x.com/adyhmzany/status/2121186065109135727" target="_blank" rel="noopener">رابط المنشور</a></p></div></li>
      <li class="tl-item"><span class="tl-year">أكتوبر 2026</span><div><h4>تكريم 60 مدرباً أتموا دورة تدريب المدربين TOT بقيادة عدي</h4><p>جمعية حائل للتنمية البشرية · <a href="https://x.com/humanhail1/status/2105939030609166756" target="_blank" rel="noopener">رابط المنشور</a></p></div></li>
      <li class="tl-item"><span class="tl-year">أبريل 2026</span><div><h4>ورشة الصحة والسلامة المهنية</h4><p>جمعية نشاط · <a href="https://x.com/nashatt23/status/2049068578511405215" target="_blank" rel="noopener">رابط المنشور</a></p></div></li>
      <li class="tl-item"><span class="tl-year">ديسمبر 2025</span><div><h4>دورة الاستثمار الاجتماعي</h4><p>مع فرع وزارة الموارد البشرية وغرفة حائل · <a href="https://x.com/adyhmzany/status/1999235317304283319" target="_blank" rel="noopener">رابط المنشور</a></p></div></li>
      <li class="tl-item"><span class="tl-year">سبتمبر 2025</span><div><h4>ورشة «التطوع الوطني وصناعة المبادرات»</h4><p>هيئة المكتبات · بيت الثقافة بحائل · <a href="https://sldp.moc.gov.sa/ar-SA/EventListing/EventDetail?id=238446&amp;libraryId=%7BF89CD406-D755-42BF-A62E-9687E0C7041A%7D" target="_blank" rel="noopener">تفاصيل الفعالية</a></p></div></li>
      <li class="tl-item"><span class="tl-year">مايو 2024</span><div><h4>ماجستير القانون بامتياز مع مرتبة الشرف الأولى</h4><p>جامعة حائل · <a href="https://x.com/adyhmzany/status/1793571120987459786" target="_blank" rel="noopener">رابط المنشور</a></p></div></li>
    </ol>

    <section class="achv-band">
      <div class="achv-grid">
        <article class="achv-item"><span class="achv-num" data-count="84" data-prefix="+">+84</span><h3>برنامج تدريبي</h3><p>برامج تدريبية متخصصة في مجالات متعددة.</p></article>
        <article class="achv-item"><span class="achv-num" data-count="2022" data-plain="1">2022</span><h3>جائزة التميز التطوعي</h3><p>لدى 35 جهة، بإجمالي 10,987.5 ساعة تطوعية.</p></article>
        <article class="achv-item"><span class="achv-num" data-count="2023" data-plain="1">2023</span><h3>جائزة الأمير عبدالعزيز بن سعد للتميز البيني</h3><p>الفوز بالجائزة.</p></article>
        <article class="achv-item"><span class="achv-num">✦</span><h3>وسام الزمالة السعودية للاستشارات الاجتماعية</h3><p>إتمام الزمالة من جامعة الملك سعود.</p></article>
      </div>
    </section>
"""
page("about.html", "about", "من نحن", "بيت خبرة تدريبي واستشاري يقوده المدرب عدي بن سعيد الهمزاني، متخصص في البرامج التدريبية النوعية وتصميم الحقائب الاحترافية.", ABOUT)


# ---------------------------------------------------------------- Services
COURSES = ["أخصائي صحة وسلامة مهنية", "إدارة الفعاليات", "إدارة المشاريع الاحترافية PMP", "بناء الشراكات والتحالفات الاستراتيجية", "استراتيجية طلب التبرعات وفق الإجراءات النظامية", "كتابة المراسلات الإدارية", "الاستثمار الاجتماعي", "كيف تجتاز المقابلات الشخصية بتميز", "التطوع الوطني وصناعة المبادرات", "فن التعامل مع السائح", "قيادة الفرق التطوعية", "القائد المبادر", "أساسيات الوعي المالي", "إدارة الأزمات والمخاطر", "مهارات وقائية للوطن", "مهارات التعامل مع الضغوطات", "فن التأثير والإقناع", "كيف تبدأ مشروعك", "مهارات الترافع في المحاكم", "الإبداع في حل المشكلات", "إدارة الجودة الشاملة TQM", "مسرعات الأعمال والذكاء الاصطناعي", "حوكمة القطاع غير الربحي", "المهارات الأمنية لرجال الأمن", "التحليل المالي واتخاذ القرار", "إدارة سلاسل الإمداد والتوريد", "مهارات التواصل الفعال", "التسويق الرقمي", "المساعد الإداري المحترف", "خدمة العملاء الاحترافية", "إدارة الموارد البشرية", "الأمن السيبراني", "إدارة الأزمات والكوارث", "إدارة المخاطر في المشاريع الناشئة", "إتقان التسوق الإلكتروني", "دراسة الجدوى للمشاريع الناشئة", "تصميم المبادرات والمشاريع", "صناعة القائد الملهم", "الإلقاء البارع وفن التأثير", "الاحترافية في إدارة الأعمال", "قياس الأثر المهني", "الوعي المالي والاستثمار ومكافحة الاحتيال المالي", "كيف تختار تخصصك الجامعي", "الأمن الفكري", "الجوانب القانونية لرائد الأعمال", "الملكية الفكرية", "أساسيات الحماية والأمن السيبراني", "هندسة الكلام", "الذكاء الاجتماعي", "مهارات أخصائي الحماية الاجتماعية", "أسس الابتكار", "تطبيق معايير الجودة", "المبيعات والتسويق وخدمة العملاء", "بناء رحلة العميل", "كن خبيرًا", "بناء الولاء", "السلامة والصحة المهنية", "تدريب المدربين"]

SERVICES_TABS = [("all", "جميع الخدمات"), ("training", "البرامج التدريبية"), ("kits", "تصميم الحقائب"), ("consulting", "الاستشارات المؤسسية")]
tabs_html = "\n".join(
    f'        <button class="tab" type="button" role="tab" data-filter="{k}" aria-selected="{"true" if k == "all" else "false"}">{v}</button>'
    for k, v in SERVICES_TABS
)

SERVICE_ITEMS = [
    ("plant", "training", "book", "تنمية الغطاء النباتي والاستدامة", "15 ساعة • حضوري / ميداني"),
    ("leadership", "training", "trophy", "القيادة التنفيذية وبناء الفرق", "10 ساعات • قيادات وإدارات"),
    ("kits", "kits", "file", "إعداد وتصميم الحقائب التدريبية", "خدمة مخصصة للجهات والشركات"),
]
items_html = "\n".join(
    f"""          <button class="list-item" type="button" data-service-item="{sid}" data-cat="{cat}" aria-pressed="false">
            {icon(ic, "icon-sm")}
            <span class="li-body"><span class="li-title">{title}</span><small>{meta}</small></span>
          </button>"""
    for sid, cat, ic, title, meta in SERVICE_ITEMS
)

SERVICE_DETAILS = {
    "plant": ("تنمية الغطاء النباتي: برنامج تطبيقي", "15 ساعة • حضوري / ميداني • برنامج تدريبي",
              "يؤهل الكوادر لإدارة مشاريع التشجير والمحافظة على البيئة وفق المعايير الوطنية.",
              ["أساسيات الغطاء النباتي والتنوع البيئي", "إدارة الموارد المائية والتربة المستدامة", "تطبيقات ميدانية ودراسة حالات واقعية"]),
    "leadership": ("القيادة التنفيذية وبناء الفرق", "10 ساعات • قيادات وإدارات • برنامج تدريبي",
                   "تأهيل القيادات لإدارة الفرق واتخاذ القرار وتحقيق مستهدفات العمل.",
                   ["إدارة الفرق وتحفيز الأداء", "اتخاذ القرار وحل المشكلات", "ترجمة الأهداف إلى مستهدفات قابلة للقياس"]),
    "kits": ("إعداد وتصميم الحقائب التدريبية", "خدمة مخصصة للجهات والشركات",
             "إعداد حقائب تدريبية متكاملة ومخصصة حسب احتياج كل جهة.",
             ["تحليل الاحتياج التدريبي وأهداف الجهة", "تصميم المحاور والمواد والتقييم", "تسليم الحقيبة مع دليل المدرب والمتدرب"]),
}


def service_detail(sid):
    title, meta, desc, bullets = SERVICE_DETAILS[sid]
    lis = "".join(f"<li>{b}</li>" for b in bullets)
    cta = (f'<a class="btn btn-gold" href="contact.html?service={sid}">اطلب تنفيذ البرنامج</a>'
           if sid != "kits" else
           f'<a class="btn btn-gold" href="contact.html?service={sid}">طلب الخدمة</a>')
    return f"""        <article class="card service-detail" data-service-detail="{sid}" id="{sid}" hidden>
          <h2>{title}</h2>
          <p class="meta">{meta}</p>
          <p>{desc}</p>
          <ul class="bullets">{lis}</ul>
          <div class="card-foot">
            {cta}
          </div>
        </article>"""


courses_lis = "\n".join(f"      <li>{c}</li>" for c in COURSES)

SERVICES = f"""{page_head("الخدمات والبرامج", "الخدمات والبرامج", "برامج تدريبية متخصصة وحقائب احترافية، تُنفَّذ حضورياً وميدانياً وفق احتياج كل جهة.")}

    <div class="tabs" role="tablist" aria-label="تصفية الخدمات" data-scope="services">
{tabs_html}
    </div>

    <section class="split">
      <div>
{items_html}
        <p class="empty" data-empty="services" hidden>لا توجد خدمات في هذا التصنيف حالياً. تواصل معنا لمعرفة الخدمات المتاحة.</p>
      </div>
      <div class="sticky-panel">
{service_detail("plant")}
{service_detail("leadership")}
{service_detail("kits")}
      </div>
    </section>

    <h2 class="section-title" id="courses">دورات عدي التدريبية</h2>
    <p class="muted" style="margin:0 0 12px">للتسجيل في أي دورة أو طلب تنفيذها لجهتك تواصل معنا.</p>
    <ul class="course-list" data-courses>
{courses_lis}
    </ul>
    <div class="cta-row" style="margin-top:16px"><a class="btn btn-navy" href="https://t.me/Adysaid4/Adysaid4" target="_blank" rel="noopener">التسجيل في الدورات</a></div>
"""
page("services.html", "services", "الخدمات والبرامج", "برامج تنمية الغطاء النباتي والقيادة التنفيذية، وإعداد وتصميم الحقائب التدريبية للجهات والشركات.", SERVICES)


# ---------------------------------------------------------------- Media
EVENT_PHOTOS = [
    ("workshop-room", "قاعة ورشة مع المدرب عدي الهمزاني"),
    ("partnerships-workshop", "ورشة بناء الشراكات والتحالفات"),
    ("pmp-group", "صورة جماعية — دورة إدارة المشاريع الاحترافية PMP"),
    ("university-lecture", "محاضرة في جامعة حائل"),
    ("university-lecture-2", "محاضرة في جامعة حائل — القاعة"),
    ("university-lecture-3", "محاضرة في جامعة حائل — المدرجات"),
    ("partnerships-group", "صورة جماعية بعد دورة بناء الشراكات والتحالفات"),
    ("presenting", "المدرب أثناء التقديم"),
    ("hail-chamber-stage", "ملتقى المشاريع الموسمية السياحية — غرفة حائل"),
    ("hail-chamber-screen", "شاشة غرفة حائل — ورشة الاستثمار الاجتماعي"),
    ("social-investment-banner", "لوحة ترحيب ورشة الاستثمار الاجتماعي"),
    ("hr-workshop-kit", "حقيبة ورشة الموارد البشرية"),
    ("jood-award-ceremony", "تكريم جمعية جود حائل في اليوم العالمي للتطوع 2025"),
    ("eid-greeting", "تهنئة عيد الأضحى المبارك 1447"),
    ("telegram-qr", "رمز QR لقناة التيليجرام"),
    ("portrait-ghutra", "المدرب عدي الهمزاني — بالغترة"),
    ("portrait-shmagh", "المدرب عدي الهمزاني — بالشماغ"),
    ("social-investment-post", "منشور: دورة الاستثمار الاجتماعي مع وزارة الموارد البشرية وغرفة حائل"),
    ("jood-award-post", "منشور: تكريم جمعية جود حائل في اليوم العالمي للتطوع 2025"),
    ("jood-award-news", "خبر: تكريم جمعية جود حائل بحضور أمير المنطقة"),
]
PHOTO_POSTS = [
    ("social-investment-post", "منشور X: دورة «الاستثمار الاجتماعي» مع وزارة الموارد البشرية وغرفة حائل", "https://x.com/adyhmzany/status/1999235317304283319"),
    ("jood-award-post", "منشور: تكريم جمعية جود حائل في اليوم العالمي للتطوع 2025", "https://x.com/Aenalhagegah"),
    ("jood-award-news", "خبر: تكريم جمعية جود حائل بحضور أمير المنطقة", "https://x.com/Aenalhagegah"),
]
gallery_html = "\n".join(
    f"""      <figure class="ev-fig">
        <button class="thumb" type="button" data-lightbox="assets/img/events/{name}.jpg" data-caption="{cap}" data-alt="{cap}" aria-label="تكبير: {cap}">
          <img src="assets/img/events/{name}.jpg" alt="{cap}" loading="lazy">
        </button>
        <figcaption>{cap}</figcaption>
      </figure>"""
    for name, cap in EVENT_PHOTOS
)
posts_html = "\n".join(
    f"""      <a class="card post-card" href="{url}" target="_blank" rel="noopener">
        <img src="assets/img/events/{name}.jpg" alt="{cap}" loading="lazy">
        <div><strong>{cap}</strong><span>فتح المنشور ←</span></div>
      </a>"""
    for name, cap, url in PHOTO_POSTS
)

MEDIA = f"""{page_head("الوسائط", "الصور والفيديو", "صور من الورش والفعاليات، ومنشوراتي وفيديوهاتي على يوتيوب وX وتيليجرام.")}

    <h2 class="section-title">فيديوهات</h2>
    <section class="yt-embeds car" data-carousel aria-label="الفيديوهات">
{YT_HTML}
    </section>

    <h2 class="section-title" id="news">منشورات وأخبار</h2>
    <section class="news news-page car" data-carousel aria-label="المنشورات والأخبار">
{NEWS_HOME}
    </section>

    <h2 class="section-title">معرض الصور</h2>
    <section class="gallery ev-gallery car" data-carousel data-db-images aria-label="معرض الصور">
{gallery_html}
    </section>

    <h2 class="section-title" id="posters">لقاءات ودورات</h2>
    <p class="muted poster-note">ملصقات لقاءات ودورات سابقة للتوثيق، ومواعيد التسجيل فيها منتهية.</p>
    <section class="posters" aria-label="ملصقات اللقاءات والدورات">
{POSTERS_HTML}
    </section>
    <div class="cta-row poster-more"><button class="btn btn-ghost" type="button" data-more-posters>عرض كل الملصقات</button></div>
"""
page("media.html", "media", "الصور والفيديو", "صور ومنشورات وفيديوهات من ورش العمل والفعاليات التي شارك فيها المدرب عدي الهمزاني.", MEDIA)


# ---------------------------------------------------------------- Login portal
NOINDEX = '<meta name="robots" content="noindex">\n'
LOGIN = f"""{page_head("بوابة الدخول", "مرحباً بك في البوابة", "دخول إدارة الموقع لمتابعة الردود والرسائل والدورات.")}

    <section class="auth-split">
      <aside class="auth-side">
        <span class="auth-ico"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="4.5" y="10.5" width="15" height="10" rx="2.5"/><path d="M8 10.5V7.5a4 4 0 0 1 8 0v3"/></svg></span>
        <h2 class="auth-side-title">إدارة الموقع</h2>
        <ul class="auth-points">
          <li>ردود الاستبانتين</li>
          <li>اعتماد آراء العملاء للنشر</li>
          <li>رسائل التواصل</li>
          <li>الدورات والصور والملفات</li>
        </ul>
      </aside>
      <div class="card auth-card">
        <div class="auth-panel" data-panel="login">
          <h2 class="auth-title">تسجيل الدخول</h2>
          <form class="auth-form" id="login-form" novalidate>
            <div class="field"><label for="l-email">البريد الإلكتروني</label><input id="l-email" name="email" type="email" autocomplete="username" dir="ltr" required></div>
            <div class="field"><label for="l-pass">كلمة المرور</label><input id="l-pass" name="password" type="password" autocomplete="current-password" dir="ltr" required></div>
            <button class="btn btn-gold" type="submit">دخول</button>
          </form>
          <div class="auth-links"><button type="button" class="link-btn" data-go="reset">نسيت كلمة المرور؟</button></div>
        </div>
        <div class="auth-panel" data-panel="reset" hidden>
          <h2 class="auth-title">استعادة كلمة المرور</h2>
          <form class="auth-form" id="reset-form" novalidate>
            <div class="field"><label for="r-email">البريد الإلكتروني المسجل</label><input id="r-email" name="email" type="email" autocomplete="username" dir="ltr" required></div>
            <button class="btn btn-gold" type="submit">إرسال رابط الاستعادة</button>
          </form>
          <div class="auth-links"><button type="button" class="link-btn" data-go="login">العودة لتسجيل الدخول</button></div>
        </div>
        <div class="auth-panel" data-panel="newpass" hidden>
          <h2 class="auth-title">كلمة مرور جديدة</h2>
          <form class="auth-form" id="newpass-form" novalidate>
            <div class="field"><label for="n-pass">كلمة المرور الجديدة (8 خانات على الأقل)</label><input id="n-pass" name="password" type="password" autocomplete="new-password" minlength="8" dir="ltr" required></div>
            <button class="btn btn-gold" type="submit">حفظ</button>
          </form>
        </div>
        <p class="form-msg auth-msg" id="auth-msg" role="status" hidden></p>
      </div>
      <p class="auth-note">للمتدربين: التسجيل في الدورات من <a href="contact.html">مركز التواصل</a>.</p>
    </section>
"""
page("login.html", "login", "بوابة الدخول", "بوابة دخول إدارة موقع عدي الهمزاني للتدريب والتطوير.", LOGIN, NOINDEX)

# ---------------------------------------------------------------- Admin
ADMIN = f"""    <section class="adm" id="admin" hidden>
      <header class="adm-head">
        <div><span class="eyebrow">إدارة الموقع</span><h1>الردود والمحتوى</h1></div>
        <button class="btn btn-ghost btn-sm" type="button" id="adm-out">تسجيل الخروج</button>
      </header>
      <div class="adm-stats" id="adm-stats"></div>
      <div class="tabs adm-tabs" role="tablist" id="adm-tabs"></div>
      <div id="adm-body"></div>
    </section>
    <p class="empty" id="adm-wait">جارٍ التحقق من الدخول…</p>
"""
page("admin.html", "admin", "إدارة الموقع", "إدارة موقع عدي الهمزاني.", ADMIN, NOINDEX)
_admin = ROOT / "admin.html"
_admin.write_text(_admin.read_text(encoding="utf-8").replace("</body>", f'<script src="assets/js/admin.js?v={VERSION}"></script>\n</body>'), encoding="utf-8")
_login = ROOT / "login.html"
_login.write_text(_login.read_text(encoding="utf-8").replace("</body>", f'<script src="assets/js/login.js?v={VERSION}"></script>\n</body>'), encoding="utf-8")


# ---------------------------------------------------------------- Files
MEDIA_NOTE = ""
FILES = f"""{page_head("مكتبة الملفات", "مكتبة الملفات", "السيرة الذاتية وأدلة الحقائب وخطابات الشكر بصيغة PDF.")}

    <section class="files-db" data-db-files hidden aria-label="الملفات"></section>
    <section class="card" data-files-empty style="text-align:center;padding:32px">
      <h2 style="font-size:22px">الملفات قيد الإعداد</h2>
      <p class="muted">للحصول على السيرة الذاتية أو أدلة الحقائب الآن تواصل معنا.</p>
      <div class="cta-row" style="justify-content:center"><a class="btn btn-navy" href="contact.html">طلب الملفات</a></div>
    </section>
"""
page("files.html", "files", "مكتبة الملفات", "مكتبة الملفات الخاصة بالمدرب عدي الهمزاني، ستُضاف قريباً.", FILES)


# ---------------------------------------------------------------- Evaluations (surveys)


def sel(name, label, options, required=False, placeholder="اختر"):
    req = " required" if required else ""
    opts = "".join(f'<option value="{o}">{o}</option>' for o in options)
    hint = "" if required else ' <span class="hint">(اختياري)</span>'
    return f"""        <div class="field">
          <label for="{name}">{label}{hint}</label>
          <select id="{name}" name="{name}"{req}>
            <option value="" disabled selected>{placeholder}</option>
            {opts}
          </select>
        </div>"""


def txt(name, label, long=False, required=False, maxlen=500):
    hint = "" if required else ' <span class="hint">(اختياري)</span>'
    if long:
        return f"""        <div class="field">
          <label for="{name}">{label}{hint}</label>
          <textarea id="{name}" name="{name}" maxlength="{maxlen}"></textarea>
        </div>"""
    req = " required" if required else ""
    return f"""        <div class="field">
          <label for="{name}">{label}{hint}</label>
          <input id="{name}" name="{name}" type="text" maxlength="120"{req}>
        </div>"""


LEVEL5 = ["ممتازة", "جيد جدًا", "جيد", "متوسط", "ضعيف"]
COURSE_SURVEY = f"""      <form class="card form survey" data-form="course_survey" novalidate>
        <h2 style="font-size:22px">استبانة تقييم الدورة والمدرب</h2>
        <p class="muted" style="margin:0 0 8px">الحقول المعلَّمة بنجمة إجبارية. قسم القاعة اختياري لمن تدرّب عن بُعد.</p>
{txt("client_name", "الاسم")}
{sel("course", "اسم الدورة *", COURSES, required=True, placeholder="اختر الدورة")}
        <h3 class="sub-title">تقييم المحتوى</h3>
{sel("goals", "هل كانت أهداف الدورة واضحة ومحددة؟ *", ["نعم، واضحة جدًا", "إلى حد ما", "لا، غير واضح"], required=True)}
{sel("benefit", "مدى استفادتك من المعلومات والمهارات *", ["استفدت كثيرًا", "استفدت بشكل جيد", "استفدت قليلًا", "لم أستفد"], required=True)}
{sel("content_quality", "كيف تقيّم جودة محتوى الدورة؟ *", ["ممتاز", "جيد جدًا", "جيد", "متوسط", "ضعيف"], required=True)}
        <h3 class="sub-title">تقييم القاعة التدريبية</h3>
{sel("hall", "ما مدى كفاية التجهيزات في القاعة التدريبية؟", ["ممتازة", "جيد", "مقبولة", "ضعيف"])}
{txt("hall_notes", "ملاحظات أو اقتراحات عن القاعة", long=True)}
        <h3 class="sub-title">تقييم المدرب</h3>
{sel("coverage", "ما مدى تغطية المدرب للدورة؟ *", LEVEL5, required=True)}
{sel("delivery", "ما مدى فعالية المدرب في إيصال المعلومة؟ *", LEVEL5, required=True)}
{sel("responsiveness", "ما درجة تجاوب المدرب مع الأسئلة والتفاعل مع المتدربين؟ *", LEVEL5, required=True)}
{sel("tools", "ما مدى استخدام المدرب للأدوات التدريبية والعرض التقديمي؟ *", LEVEL5, required=True)}
{sel("punctuality", "ما مدى التزام المدرب بالوقت وتنظيم وقت التدريب؟ *", LEVEL5, required=True)}
        <h3 class="sub-title">التقييم العام</h3>
{sel("recommend", "هل تنصح غيرك بالتدريب معنا؟ *", ["نعم", "لا"], required=True)}
{sel("repeat", "هل ترغب بتكرار هذه التجربة مرة أخرى؟ *", ["نعم", "لا"], required=True)}
{txt("opinion", "رأيك بشكل عام حول التدريب", long=True)}
{txt("recommendations", "توصيات لتحسين الأداء التدريبي", long=True)}
{txt("future_courses", "اقتراحات لدورات مستقبلية أو مواضيع ترغب بالتدرب عليها", long=True)}
        <div class="hp" aria-hidden="true"><label>اترك هذه الخانة فارغة<input name="website" type="text" tabindex="-1" autocomplete="off"></label></div>
        <div class="form-msg" hidden></div>
        <div><button class="btn btn-gold" type="submit" data-label="إرسال الاستبانة">إرسال الاستبانة</button></div>
      </form>"""

SITE_SURVEY = f"""      <form class="card form survey" data-form="site_survey" novalidate>
        <h2 style="font-size:22px">استبانة الموقع ومشاركة العملاء</h2>
        <p class="muted" style="margin:0 0 8px">لكل زائر أو عميل. لا تُنشر أي مشاركة إلا بموافقتك وبعد مراجعتها.</p>
{txt("visitor_name", "الاسم")}
{sel("role", "ما صفتك؟ *", ["متدرب سابق", "مهتم بالتدريب", "ممثل جهة", "زائر"], required=True)}
{sel("heard_from", "كيف عرفت عنا؟", ["منصة X", "تيليجرام", "واتساب", "يوتيوب", "توصية من شخص", "جهة أو جمعية", "أخرى"])}
{sel("site_ease", "ما مدى سهولة استخدام الموقع؟ *", LEVEL5, required=True)}
{sel("found", "هل وجدت ما تبحث عنه؟ *", ["نعم", "إلى حد ما", "لا"], required=True)}
{sel("course_info", "ما مدى وضوح معلومات الدورات وطريقة التسجيل؟ *", LEVEL5, required=True)}
{sel("reply_speed", "كيف تقيّم سرعة الرد والتواصل معك؟ *", LEVEL5 + ["لم أتواصل"], required=True)}
{sel("format", "ما طريقة التدريب المفضلة لديك؟", ["حضوري", "عن بعد", "كلاهما"])}
{sel("overall", "تقييمك العام لتجربتك معنا (من 1 إلى 5) *", ["1", "2", "3", "4", "5"], required=True)}
{txt("improve", "ما الذي تقترح تحسينه؟", long=True)}
{txt("testimony", "شاركنا رأيك أو تجربتك", long=True)}
        <div data-consent hidden>
{sel("consent", "هل توافق على نشر مشاركتك في الموقع؟ *", ["نعم، باسمي", "نعم، بدون اسمي", "لا"], required=True)}
        </div>
        <div class="hp" aria-hidden="true"><label>اترك هذه الخانة فارغة<input name="website" type="text" tabindex="-1" autocomplete="off"></label></div>
        <div class="form-msg" hidden></div>
        <div><button class="btn btn-navy" type="submit" data-label="إرسال الاستبانة">إرسال الاستبانة</button></div>
      </form>"""

EVAL = f"""{page_head("الاستبيانات", "شاركنا رأيك", "استبانتان: الأولى لتقييم الدورة والمدرب، والثانية لتقييم الموقع والخدمة. ملاحظاتك تساعدنا على التطوير.")}

    <div class="survey-grid">
{COURSE_SURVEY}
{SITE_SURVEY}
    </div>
    <section class="testi" data-testimonials hidden aria-label="آراء العملاء">
      <h2 class="section-title">آراء العملاء</h2>
      <div class="testi-grid"></div>
    </section>
"""
page("evaluations.html", "evaluations", "الاستبيانات", "استبانة تقييم الدورة والمدرب، واستبانة الموقع ومشاركة العملاء.", EVAL)


# ---------------------------------------------------------------- Contact
# أيقونات SVG واضحة لقنوات التواصل (مستقلة عن صور الأيقونات)
SVG_CHAT = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linejoin="round" aria-hidden="true"><path d="M4 5.5h16a1 1 0 0 1 1 1v9a1 1 0 0 1-1 1H9.5L5 20.5V16.5H4a1 1 0 0 1-1-1v-9a1 1 0 0 1 1-1z"/></svg>'
SVG_PHONE = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linejoin="round" aria-hidden="true"><path d="M5 4h3.2l1.6 4.2-2 1.4a11 11 0 0 0 6.6 6.6l1.4-2L20 15.8V19a1.5 1.5 0 0 1-1.5 1.5A15.5 15.5 0 0 1 3.5 5.5 1.5 1.5 0 0 1 5 4z"/></svg>'
SVG_MAIL = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="2.5"/><path d="M3.8 6.8l8.2 6 8.2-6"/></svg>'


CONTACT = f"""    <section class="ct-hero" aria-labelledby="ct-title">
      <div class="ct-hero-text">
        <span class="eyebrow">مركز التواصل</span>
        <h1 id="ct-title">نسعد <span class="ct-accent">بتواصلك</span></h1>
        <p>اختر الأسهل لك: رسالة فورية على واتساب، أو اتصال مباشر، أو نموذج طلب تفصيلي يصل إلى فريق المدرب.</p>
      </div>
      <a class="ct-hero-wa" href="https://wa.me/966503174572" target="_blank" rel="noopener">
        <span class="ct-hero-wa-ico" aria-hidden="true">{SVG_CHAT}</span>
        <span class="ct-hero-wa-body"><strong>راسلنا على واتساب</strong><small>للاستفسار والحجز</small></span>
        <span class="ct-hero-wa-go" aria-hidden="true">←</span>
      </a>
    </section>

    <section class="ct-channels" aria-label="قنوات التواصل">
      <a class="ct-ch" href="https://wa.me/966503174572" target="_blank" rel="noopener">
        <span class="ct-ch-ico ico-wa" aria-hidden="true">{SVG_CHAT}</span>
        <span class="ct-ch-body"><small>واتساب</small><strong>رسالة فورية</strong><span dir="ltr">0503174572</span></span>
        <span class="ct-ch-go" aria-hidden="true">←</span>
      </a>
      <a class="ct-ch" href="tel:+966503174572">
        <span class="ct-ch-ico ico-call" aria-hidden="true">{SVG_PHONE}</span>
        <span class="ct-ch-body"><small>اتصال مباشر</small><strong>اتصل الآن</strong><span dir="ltr">0503174572</span></span>
        <span class="ct-ch-go" aria-hidden="true">←</span>
      </a>
    </section>

    <section class="ct-grid">
      <form class="ct-form" data-form="contact" novalidate>
        <header class="ct-form-head">
          <h2>أرسل طلبك</h2>
          <p>املأ النموذج وسيتواصل معك فريق المدرب في أقرب وقت.</p>
        </header>
        <div class="ct-row">
          <div class="field">
            <label for="name">الاسم الكامل أو اسم الجهة</label>
            <input id="name" name="name" type="text" required maxlength="120" autocomplete="name" placeholder="مثال: عبدالله الشمري — شركة ...">
          </div>
          <div class="field">
            <label for="phone">الجوال أو البريد الإلكتروني</label>
            <input id="phone" name="phone" type="text" required maxlength="120" autocomplete="tel" dir="ltr" placeholder="05XXXXXXXX">
          </div>
        </div>
        <div class="field">
          <label for="service">الخدمة أو البرنامج المطلوب</label>
          <select id="service" name="service">
            <option value="">اختر الخدمة (اختياري)</option>
            <option value="plant">تنمية الغطاء النباتي</option>
            <option value="leadership">القيادة التنفيذية وبناء الفرق</option>
            <option value="kits">إعداد وتصميم الحقائب التدريبية</option>
            <option value="other">استشارة أو استفسار آخر</option>
          </select>
        </div>
        <div class="field">
          <label for="message">تفاصيل الطلب</label>
          <textarea id="message" name="message" required maxlength="2000" placeholder="اكتب باختصار ما تحتاجه، وعدد المتدربين إن أمكن..."></textarea>
        </div>
        <div class="hp" aria-hidden="true"><label>اترك هذه الخانة فارغة<input name="website" type="text" tabindex="-1" autocomplete="off"></label></div>
        <div class="form-msg" hidden></div>
        <div class="ct-actions">
          <button class="btn btn-navy ct-submit" type="submit" data-label="إرسال الطلب">إرسال الطلب</button>
        </div>
      </form>

      <aside class="ct-side">
        <div class="ct-follow">
          <span class="ct-kicker">تابعنا</span>
          <a href="https://x.com/adyhmzany" target="_blank" rel="noopener"><strong>منصة X</strong><span dir="ltr">@adyhmzany</span></a>
          <a href="https://t.me/Adysaid4" target="_blank" rel="noopener"><strong>تيليجرام</strong><span dir="ltr">@Adysaid4</span></a>
          <span class="ct-follow-note">قناة يوتيوب: «عدي سعيد الهمزاني»</span>
        </div>
        <div class="ct-next">
          <h3>ماذا يحدث بعد الإرسال؟</h3>
          <ol>
            <li><span>1</span><div><b>تصلنا رسالتك فوراً</b><small>تُحفظ الطلبات ويطّلع عليها فريق المدرب.</small></div></li>
            <li><span>2</span><div><b>يراجع المدرب طلبك</b><small>لفهم احتياجك بدقة قبل الرد.</small></div></li>
            <li><span>3</span><div><b>يتواصل معك الفريق</b><small>في أقرب وقت عبر الجوال أو البريد.</small></div></li>
          </ol>
        </div>
      </aside>
    </section>
"""
page("contact.html", "contact", "مركز التواصل", "تواصل مع المدرب عدي الهمزاني عبر واتساب أو الهاتف أو البريد، أو أرسل طلب خدمة أو استشارة.", CONTACT)


# ---------------------------------------------------------------- PWA manifest
manifest = {
    "name": "عدي الهمزاني للتدريب والتطوير",
    "short_name": "عدي الهمزاني",
    "description": "برامج تدريبية متخصصة وحقائب احترافية للقيادات والفرق",
    "lang": "ar",
    "dir": "rtl",
    "start_url": "./index.html",
    "scope": "./",
    "display": "standalone",
    "background_color": "#ffffff",
    "theme_color": "#0b2d55",
    "icons": [
        {"src": "assets/logo/emblem-192.png", "sizes": "192x192", "type": "image/png", "purpose": "any"},
        {"src": "assets/logo/emblem-512.png", "sizes": "512x512", "type": "image/png", "purpose": "any"},
    ],
}
(ROOT / "manifest.webmanifest").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

print("built: index, about, services, media, files, evaluations, contact, manifest")
