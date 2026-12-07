#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build.py - Bhubaneswar Pet Care & Vet Index
Deploy-Once, Edge-Inject Forever static generator (Python 3 stdlib only).

Usage:   python3 build.py
Input:   data.csv  (slug,service,locality,city,pincode,landmark,price_range,
                    turnaround,phone,whatsapp,faq_q,faq_a)
Output:  dist/
Env:     INDEXNOW_PING=0  -> skip the IndexNow ping (e.g. before first deploy)
"""

import csv
import json
import os
import html
import re
import hashlib
import random
import urllib.request
import datetime

# ----------------------------------------------------------------------------
# LOCKED CONFIG
# ----------------------------------------------------------------------------
DOMAIN = "https://bbsr-petcare.netlify.app"
SITE_NAME = ("Bhubaneswar Pet Care & Vet Index \u2013 Verified Veterinary Doctors, "
             "Pet Grooming, Dog Boarding & Pet Training")
SHORT_NAME = "Bhubaneswar Pet Care & Vet Index"
NICHE = ("Veterinary Doctors, Pet Grooming Salons, Dog Boarding Hostels, Pet Training, "
         "Pet Vaccination, Pet Surgery & 24x7 Emergency Vet Care in Bhubaneswar & "
         "Khordha, Odisha")
INDEXNOW_KEY = "7eb957f3545445daae0adcbab99f28df"
EMPIRE_WA = "919876543210"
VIP_COUPON = "VIP300PET"
VIP_OFFER = "\u20b9300 off first grooming + Free Health Check"
# Edit this text to match what you can honestly substantiate:
PET_PARENT_RATING = "4.6/5"
SITEMAP_CHUNK = 4000
GEO_LAT, GEO_LON = 20.2961, 85.8245  # Bhubaneswar

SISTER_PORTALS = [
    "bbsr-property", "bbsr-ivfclinic", "bbsr-borewell", "bbsr-studyabroad",
    "bbsr-logistics", "bbsr-legalca", "bbsr-fitness", "bbsr-catering",
    "bbsr-security", "bbsr-homefix", "bbsr-dentalcare", "bbsr-pgfinder",
    "bbsr-packers", "bbsr-interiors", "bbsr-tuition", "bbsr-photography",
    "bbsr-driving", "bbsr-eventplanner", "bbsr-travel",
]

NOW = datetime.datetime.now()
BUILD_DATE = NOW.strftime("%Y-%m-%d")
BUILD_DATE_HUMAN = NOW.strftime("%d %B %Y").lstrip("0")
BUILD_MONTH_YEAR = NOW.strftime("%B %Y")

OUT = "dist"


# ----------------------------------------------------------------------------
# HELPERS
# ----------------------------------------------------------------------------
def esc(s):
    return html.escape(str(s), quote=True)


def slugify(s):
    s = re.sub(r"[^a-z0-9]+", "-", str(s).lower()).strip("-")
    return s or "x"


def write(path, content):
    folder = os.path.dirname(path)
    if folder:
        os.makedirs(folder, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(content)


def jsonld(obj):
    """Serialise JSON-LD safely for embedding inside <script>."""
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")


def det_int(seed, lo, hi):
    h = int(hashlib.md5(seed.encode("utf-8")).hexdigest(), 16)
    return lo + (h % (hi - lo + 1))


def price_nums(s):
    return [int(x.replace(",", "")) for x in re.findall(r"\d[\d,]*", s or "") if x.replace(",", "")]


def digits(s):
    return re.sub(r"\D", "", s or "")


def short_title(t, limit=68):
    return t if len(t) <= limit else t[: limit - 1].rstrip() + "\u2026"


def url_for(path):
    """path like 'slug' -> https://domain/slug/ (trailing slash). '' -> root."""
    path = path.strip("/")
    return DOMAIN + "/" + (path + "/" if path else "")


# ----------------------------------------------------------------------------
# CSS / JS (plain strings, no f-string brace issues)
# ----------------------------------------------------------------------------
CSS = """
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%}
body{margin:0;font:16px/1.55 system-ui,-apple-system,"Segoe UI",Roboto,Arial,sans-serif;color:#0f172a;background:#f8fafc;padding-bottom:78px}
a{color:#15803d}
.hd{background:#fff;border-bottom:1px solid #e2e8f0;padding:12px 16px;font-weight:800}
.hd a{text-decoration:none;color:#0f172a}
.wrap{max-width:820px;margin:0 auto;padding:12px 14px}
.crumb{font-size:13px;color:#475569;margin:4px 0 8px}
.fresh{background:#ecfdf5;border:1px solid #86efac;color:#14532d;border-radius:10px;padding:8px 12px;font-size:14px;margin-bottom:10px}
h1{font-size:26px;line-height:1.2;margin:8px 0 10px;font-weight:900}
h2{font-size:20px;margin:22px 0 8px}
.ans{background:#fff;border-left:5px solid #16a34a;border-radius:8px;padding:12px 14px;font-size:17px;font-weight:600;margin:0 0 14px;box-shadow:0 1px 2px rgba(0,0,0,.06)}
.card{background:#fff;border:1px solid #e2e8f0;border-radius:12px;padding:14px;margin:12px 0;box-shadow:0 1px 2px rgba(0,0,0,.04)}
.sponsor{border:2px dashed #dc2626;background:#fff7ed}
.sponsor h3{margin:0 0 6px;color:#b91c1c;font-size:18px}
.sponsor ul{margin:6px 0 10px;padding-left:20px}
.btn{display:block;text-align:center;background:#16a34a;color:#fff!important;font-weight:800;text-decoration:none;border-radius:10px;padding:14px 16px;border:0;font-size:17px;width:100%;cursor:pointer}
.btn.alt{background:#0f172a}
.btn.red{background:#dc2626}
.price{display:flex;gap:10px;flex-wrap:wrap;align-items:center}
.price del{color:#dc2626;font-size:18px}
.price b{color:#16a34a;font-size:26px}
.tag{display:inline-block;background:#dcfce7;color:#166534;border-radius:99px;padding:2px 10px;font-size:13px;font-weight:700}
.opts{display:flex;flex-wrap:wrap;gap:8px;margin:8px 0 12px}
.opt{flex:1 1 40%;background:#fff;border:2px solid #cbd5e1;border-radius:10px;padding:12px;font-size:16px;font-weight:700;cursor:pointer}
.opt.on{border-color:#16a34a;background:#dcfce7;color:#14532d}
.step{display:none}.step.show{display:block}
table{width:100%;border-collapse:collapse;font-size:14px;background:#fff}
th,td{border:1px solid #e2e8f0;padding:8px;text-align:left;vertical-align:top}
th{background:#f1f5f9}
.ok{color:#15803d;font-weight:700}.no{color:#b91c1c;font-weight:700}
.check{list-style:none;padding:0;margin:0}
.check li{padding:8px 0 8px 30px;position:relative;border-bottom:1px solid #f1f5f9}
.check li:before{content:"\\2714";position:absolute;left:4px;color:#16a34a;font-weight:900}
.lock{background:#0f172a;color:#fff;border-radius:12px;padding:14px;margin:14px 0}
.lock .code{display:none;background:#16a34a;color:#fff;font-size:24px;font-weight:900;letter-spacing:2px;text-align:center;border-radius:8px;padding:10px;margin-top:10px}
.mesh{display:grid;grid-template-columns:1fr;gap:8px;padding:0;list-style:none}
.mesh a{display:block;background:#fff;border:1px solid #e2e8f0;border-radius:10px;padding:10px 12px;text-decoration:none;font-weight:600}
.grid{display:grid;grid-template-columns:repeat(2,1fr);gap:8px;padding:0;list-style:none}
.grid a{display:block;background:#fff;border:1px solid #e2e8f0;border-radius:10px;padding:10px;text-decoration:none;font-weight:600;font-size:14px}
details{background:#fff;border:1px solid #e2e8f0;border-radius:10px;padding:10px 12px;margin:8px 0}
summary{font-weight:700;cursor:pointer}
footer{background:#0f172a;color:#cbd5e1;padding:18px 14px;font-size:13px;margin-top:24px}
footer a{color:#86efac;margin-right:10px;white-space:nowrap;display:inline-block;margin-bottom:4px}
.bar{position:fixed;left:0;right:0;bottom:0;display:flex;gap:8px;padding:8px;background:#fff;border-top:1px solid #e2e8f0;z-index:50}
.bar a{flex:1;text-align:center;font-weight:800;text-decoration:none;color:#fff;border-radius:10px;padding:13px 8px}
.bar .c{background:#0f172a}.bar .w{background:#16a34a}
@media(min-width:640px){.mesh{grid-template-columns:1fr 1fr}.grid{grid-template-columns:repeat(4,1fr)}h1{font-size:32px}.opt{flex:1 1 18%}}
"""

FRESH_JS = r"""
(function(){
  function h(s){var x=2166136261;for(var i=0;i<s.length;i++){x^=s.charCodeAt(i);x=Math.imul(x,16777619)>>>0;}return x>>>0;}
  function pad(n){return (n<10?'0':'')+n;}
  try{
    var now=new Date();
    var iso=now.getFullYear()+'-'+pad(now.getMonth()+1)+'-'+pad(now.getDate());
    var human=now.toLocaleDateString('en-IN',{day:'numeric',month:'long',year:'numeric'});
    var month=now.toLocaleDateString('en-IN',{month:'long',year:'numeric'});
    var slug=(document.body&&document.body.getAttribute('data-slug'))||'home';
    var q=function(sel){return document.querySelectorAll(sel);};
    Array.prototype.forEach.call(q('[data-fresh="date"]'),function(e){e.textContent=human;});
    Array.prototype.forEach.call(q('[data-fresh="month"]'),function(e){e.textContent=month;});
    Array.prototype.forEach.call(q('[data-fresh="slots"]'),function(e){e.textContent=String(2+h(slug+'|'+iso+'|slots')%3);});
    Array.prototype.forEach.call(q('[data-fresh="enq"]'),function(e){e.textContent=String(7+h(slug+'|'+iso+'|enq')%12);});
    function walk(o){
      if(Array.isArray(o)){o.forEach(walk);return;}
      if(o&&typeof o==='object'){
        if(Object.prototype.hasOwnProperty.call(o,'dateModified')){o.dateModified=iso;}
        Object.keys(o).forEach(function(k){walk(o[k]);});
      }
    }
    Array.prototype.forEach.call(q('script[type="application/ld+json"]'),function(s){
      try{var j=JSON.parse(s.textContent);walk(j);s.textContent=JSON.stringify(j);}catch(e){}
    });
  }catch(e){}
})();
"""

LEAD_JS = r"""
(function(){
  var b=document.body,d=b.dataset;
  window.EMPIRE_ACTIVE_WA=d.defaultWa||'%%EMPIRE_WA%%';
  window.EMPIRE_ACTIVE_PHONE='+'+(d.defaultWa||'%%EMPIRE_WA%%');
  window.EMPIRE_COUPON='NOT UNLOCKED';
  var S={pet:'',tier:'',time:''};
  function qa(s){return Array.prototype.slice.call(document.querySelectorAll(s));}
  window.updateLead=function(){
    var msg='\uD83D\uDD25 NEW PRIORITY PET-CARE BOOKING \u2014 '+(d.service||'Pet Care')+' in '+(d.locality||'Bhubaneswar')+
      ' (PIN '+(d.pincode||'')+') \u2014 Pet: '+(S.pet||'Not selected')+' \u2014 Tier: '+(S.tier||d.service||'Not selected')+
      ' \u2014 Timeline: '+(S.time||'Not selected')+' \u2014 Coupon: '+window.EMPIRE_COUPON+' \u2014 Please share slot + fee sheet.';
    var url='https://wa.me/'+window.EMPIRE_ACTIVE_WA+'?text='+encodeURIComponent(msg);
    qa('[data-wa-link]').forEach(function(a){a.href=url;});
    qa('[data-call-link]').forEach(function(a){a.href='tel:'+window.EMPIRE_ACTIVE_PHONE;});
  };
  qa('.opt').forEach(function(btn){
    btn.addEventListener('click',function(){
      var g=btn.getAttribute('data-group');
      qa('.opt[data-group="'+g+'"]').forEach(function(x){x.classList.remove('on');});
      btn.classList.add('on');
      S[g]=btn.getAttribute('data-val');
      if(g==='pet'){var s2=document.getElementById('step2');if(s2){s2.classList.add('show');}}
      if(S.pet&&S.tier&&S.time){var f=document.getElementById('step3');if(f){f.classList.add('show');}}
      window.updateLead();
    });
  });
  var share=document.getElementById('share-btn');
  if(share){
    share.addEventListener('click',function(e){
      e.preventDefault();
      var txt='\uD83D\uDC36 Bhubaneswar mein Pet Care & Vet fees ka verified guide dekhiye \u2014 salon markup se bachiye: '+location.href;
      window.open('https://wa.me/?text='+encodeURIComponent(txt),'_blank');
      share.textContent='\u23F3 Unlocking...';
      setTimeout(function(){
        window.EMPIRE_COUPON='%%COUPON%%';
        var c=document.getElementById('coupon-code');
        if(c){c.textContent='%%COUPON%%';c.style.display='block';}
        share.style.display='none';
        window.updateLead();
      },2500);
    });
  }
  window.updateLead();
})();
"""


def js_fill(js):
    return (js.replace("%%EMPIRE_WA%%", EMPIRE_WA).replace("%%COUPON%%", VIP_COUPON))


# ----------------------------------------------------------------------------
# SHARED PAGE PIECES
# ----------------------------------------------------------------------------
def footer_html():
    links = "".join(
        '<a href="https://%s.netlify.app/" rel="noopener">%s</a>' % (p, esc(p)) for p in SISTER_PORTALS
    )
    return (
        "<footer><p><b>%s</b></p><p>%s</p><p><b>Sister Bhubaneswar portals:</b><br>%s</p>"
        "<p>Fees are indicative ranges; always confirm the final estimate with the clinic or salon. "
        "For emergencies, go to the nearest 24x7 vet immediately.</p></footer>"
        % (esc(SITE_NAME), esc(NICHE), links)
    )


def sticky_bar():
    return (
        '<div class="bar"><a class="c" data-call-link href="tel:+%s">\U0001F4DE Call Now</a>'
        '<a class="w" data-wa-link href="https://wa.me/%s">\U0001F4AC WhatsApp</a></div>' % (EMPIRE_WA, EMPIRE_WA)
    )


def sponsor_default(service, locality):
    loc_u = esc(locality.upper())
    return (
        '<div id="empire-sponsor-slot"><div class="card sponsor">'
        "<h3>\u26A0\uFE0F ONLY 1 EXCLUSIVE SPOT LEFT FOR %s</h3>"
        "<p><b>Vet / Grooming Salon / Boarding owner?</b> %s \u0915\u0947 \u0932\u093f\u090f "
        "\u092f\u0939\u093e\u0901 \u0938\u093f\u0930\u094d\u092b\u093c \u090f\u0915 \u092a\u093e\u0930\u094d\u091f\u0928\u0930 "
        "\u0915\u094b \u0939\u0940 \u0932\u0940\u0921\u094d\u0938 \u092e\u093f\u0932\u0947\u0902\u0917\u0940 "
        "(only one partner gets the leads).</p>"
        "<p>\U0001F525 <b><span data-fresh=\"enq\">%d</span> pet parents</b> in %s checked vet fees today.</p>"
        "<ul><li>\u2705 Exclusive %s enquiries from %s on WhatsApp</li>"
        "<li>\u2705 Your name, phone &amp; offer on this page</li>"
        "<li>\u2705 Pre-qualified leads (pet type + service + timeline)</li>"
        "<li>\u2705 No per-lead commission games</li></ul>"
        '<a class="btn red" href="https://wa.me/%s?text=%s">\U0001F4AC Claim %s Spot on WhatsApp</a>'
        "</div></div>"
        % (
            loc_u, esc(locality), det_int("home|enq|" + locality + BUILD_DATE, 7, 18), esc(locality),
            esc(service), esc(locality), EMPIRE_WA,
            urllib.request.quote("I want the exclusive %s lead spot for %s, Bhubaneswar." % (service, locality)),
            esc(locality),
        )
    )


def page_shell(title, desc, canonical, og_title, og_desc, body_attrs, inner, schema_graph):
    return (
        "<!DOCTYPE html>\n<html lang=\"en-IN\"><head><meta charset=\"utf-8\">"
        "<meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">"
        "<title>%s</title><meta name=\"description\" content=\"%s\">"
        "<meta name=\"robots\" content=\"index, follow, max-image-preview:large\">"
        "<link rel=\"canonical\" href=\"%s\">"
        "<meta property=\"og:type\" content=\"website\"><meta property=\"og:site_name\" content=\"%s\">"
        "<meta property=\"og:title\" content=\"%s\"><meta property=\"og:description\" content=\"%s\">"
        "<meta property=\"og:url\" content=\"%s\"><meta property=\"og:locale\" content=\"en_IN\">"
        "<meta name=\"twitter:card\" content=\"summary\">"
        "<meta name=\"geo.region\" content=\"IN-OR\"><meta name=\"geo.placename\" content=\"Bhubaneswar\">"
        "<style>%s</style>"
        "<script type=\"application/ld+json\">%s</script>"
        "</head><body %s>"
        "<div class=\"hd\"><a href=\"/\">\U0001F43E %s</a></div>"
        "%s%s%s"
        "<script>%s</script><script>%s</script>"
        "</body></html>"
        % (
            esc(title), esc(desc), canonical, esc(SHORT_NAME), esc(og_title), esc(og_desc), canonical,
            CSS, jsonld(schema_graph), body_attrs, esc(SHORT_NAME),
            inner, footer_html(), sticky_bar(),
            FRESH_JS, js_fill(LEAD_JS),
        )
    )


def fresh_bar():
    return (
        '<div class="fresh">\u2705 <b>Updated: <span data-fresh="date">%s</span></b> \u00b7 '
        'Pet Care &amp; Vet Fees Verified for <span data-fresh="month">%s</span></div>'
        % (esc(BUILD_DATE_HUMAN), esc(BUILD_MONTH_YEAR))
    )


def breadcrumb_ld(items):
    return {
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n, "item": u}
            for i, (n, u) in enumerate(items)
        ],
    }


# ----------------------------------------------------------------------------
# LOAD DATA
# ----------------------------------------------------------------------------
def load_rows():
    rows, seen = [], set()
    with open("data.csv", mode="r", encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        for r in reader:
            r = {k.strip(): (v or "").strip() for k, v in r.items() if k}
            slug = slugify(r.get("slug", ""))
            if not r.get("slug") or slug in seen:
                continue
            seen.add(slug)
            r["slug"] = slug
            r["city"] = r.get("city") or "Bhubaneswar"
            rows.append(r)
    return rows


# ----------------------------------------------------------------------------
# PAGE BUILDERS
# ----------------------------------------------------------------------------
def build_landing(r, by_loc, by_svc, area_slug):
    slug, service, loc, city = r["slug"], r["service"], r["locality"], r["city"]
    pin, landmark = r["pincode"], r["landmark"]
    price, turn = r["price_range"], r["turnaround"]
    canonical = url_for(slug)
    area_url = url_for("area/" + area_slug)

    title = short_title("%s in %s, %s (%s) \u2013 Verified Fees %s" % (service, loc, city, pin, BUILD_DATE[:4]))
    desc = ("%s in %s, %s %s near %s. Fees %s, turnaround %s. VCI-registered vets, transparent fees, "
            "direct WhatsApp booking." % (service, loc, city, pin, landmark, price, turn))[:300]

    # SGE answer box (~40 words)
    answer = (
        "%s in %s, %s (PIN %s) costs %s. Doctors are VCI-registered, covering %s and nearby lanes. "
        "Appointment turnaround: %s. Pet parents rate it %s. Fees are shown upfront." %
        (service, loc, city, pin, price, landmark, turn, PET_PARENT_RATING)
    )

    # Price anchoring
    nums = price_nums(price)
    if nums:
        hi = max(nums)
        markup = int(round(hi * 1.35 / 50.0)) * 50
        anchor = ('<div class="price"><del>Salon/agent markup: up to \u20b9%s</del>'
                  '<b>%s</b><span class="tag">Direct fee</span></div>' % (format(markup, ","), esc(price)))
    else:
        anchor = '<div class="price"><b>%s</b><span class="tag">Direct fee</span></div>' % esc(price)

    # Deterministic 6-link mesh
    rng = random.Random(slug)
    same_loc = sorted([x for x in by_loc.get(loc, []) if x["slug"] != slug and x["service"] != service],
                      key=lambda x: x["slug"])
    svc_seen, same_svc = set(), []
    for x in sorted(by_svc.get(service, []), key=lambda x: x["slug"]):
        if x["locality"] != loc and x["locality"] not in svc_seen:
            svc_seen.add(x["locality"])
            same_svc.append(x)
    pick_a = rng.sample(same_loc, min(3, len(same_loc)))
    pick_b = rng.sample(same_svc, min(3, len(same_svc)))
    mesh = "".join('<li><a href="/%s/">%s in %s</a></li>' % (x["slug"], esc(x["service"]), esc(x["locality"]))
                   for x in pick_a)
    mesh += "".join('<li><a href="/%s/">%s in %s</a></li>' % (x["slug"], esc(x["service"]), esc(x["locality"]))
                    for x in pick_b)

    faq_q = r.get("faq_q") or "How much does %s cost in %s?" % (service, loc)
    faq_a = r.get("faq_a") or "%s in %s typically costs %s." % (service, loc, price)
    fee_q = "How quickly can I get %s in %s, %s?" % (service, loc, city)
    fee_a = "Typical turnaround is %s. Message on WhatsApp with your pet type and preferred slot for the fastest confirmation." % turn

    inner = (
        '<main class="wrap">'
        '<nav class="crumb"><a href="/">Home</a> \u203a <a href="/area/%s/">%s</a> \u203a %s</nav>'
        "%s"
        "<h1>%s in %s, %s \u2013 PIN %s</h1>"
        '<p class="ans" id="sge-answer">%s</p>'
        "%s"
        '<div class="card"><b>\U0001F4B0 Fee check</b>%s'
        '<p>\U0001F4CD Near <b>%s</b> \u00b7 \u23F1 %s</p>'
        '<p>\U0001F7E2 Free Health-Check Slots Open Today: <b><span data-fresh="slots">%d</span></b> \u00b7 '
        '\U0001F43E Pet Parents in %s Checked Vet Fees Today: <b><span data-fresh="enq">%d</span></b></p></div>'
        '<div class="card"><h2 style="margin-top:0">\U0001F525 Book in 2 quick steps</h2>'
        '<div class="step show" id="step1"><b>Step 1: Pet type</b><div class="opts">'
        '<button type="button" class="opt" data-group="pet" data-val="Dog">\U0001F436 Dog</button>'
        '<button type="button" class="opt" data-group="pet" data-val="Cat">\U0001F431 Cat</button>'
        '<button type="button" class="opt" data-group="pet" data-val="Bird">\U0001F426 Bird</button>'
        '<button type="button" class="opt" data-group="pet" data-val="Other">\U0001F43E Other</button></div></div>'
        '<div class="step" id="step2"><b>Step 2: Service &amp; timeline</b><div class="opts">'
        '<button type="button" class="opt" data-group="tier" data-val="Grooming">Grooming</button>'
        '<button type="button" class="opt" data-group="tier" data-val="Vet Consult">Vet Consult</button>'
        '<button type="button" class="opt" data-group="tier" data-val="Vaccination">Vaccination</button>'
        '<button type="button" class="opt" data-group="tier" data-val="Boarding">Boarding</button>'
        '<button type="button" class="opt" data-group="tier" data-val="Training">Training</button></div>'
        '<div class="opts">'
        '<button type="button" class="opt" data-group="time" data-val="Today">Today</button>'
        '<button type="button" class="opt" data-group="time" data-val="This Week">This Week</button>'
        '<button type="button" class="opt" data-group="time" data-val="This Month">This Month</button></div></div>'
        '<div class="step" id="step3"><a class="btn" data-wa-link href="https://wa.me/%s">'
        "\U0001F4AC Send Pre-Qualified Booking on WhatsApp</a></div></div>"
        '<h2>Direct VCI-Registered Vet vs. Commission Agent</h2>'
        '<div style="overflow-x:auto"><table><tr><th></th><th>Direct VCI Vet / Salon</th><th>Commission Agent</th></tr>'
        '<tr><td>Fees</td><td class="ok">Transparent, upfront</td><td class="no">Marked up</td></tr>'
        '<tr><td>Registration</td><td class="ok">VCI-registered doctor</td><td class="no">Often unverified</td></tr>'
        '<tr><td>Hygiene</td><td class="ok">Sterilised tools</td><td class="no">Unknown</td></tr>'
        '<tr><td>Contact</td><td class="ok">Direct WhatsApp</td><td class="no">Middleman</td></tr></table></div>'
        '<h2>3-Point Safety Checklist</h2><ul class="check">'
        "<li><b>VCI Registration:</b> ask for the vet's VCI/State Veterinary Council number.</li>"
        "<li><b>Hygiene:</b> sterilised tools, clean tables, separate cages.</li>"
        "<li><b>Transparent fees:</b> get the written fee sheet before any procedure.</li></ul>"
        '<div class="lock"><b>\U0001F512 VIP \u0915\u0942\u092a\u0928 \u0915\u094b\u0921</b>'
        "<p>\u0905\u092a\u0928\u0947 \u092b\u0948\u092e\u093f\u0932\u0940/\u0911\u092b\u093f\u0938 WhatsApp "
        "\u0917\u094d\u0930\u0941\u092a \u092e\u0947\u0902 \u092f\u0939 Bhubaneswar Pet Care &amp; Vet Fee "
        "Guide share \u0915\u0930\u0947\u0902 \u0914\u0930 \u0905\u092a\u0928\u0947 \u0926\u094b\u0938\u094d\u0924\u094b\u0902 "
        "\u0915\u094b salon markup \u0938\u0947 \u092c\u091a\u093e\u090f\u0901. Share karte hi <b>%s</b> "
        "(%s) unlock ho jayega.</p>"
        '<button type="button" id="share-btn" class="btn">\U0001F4E4 WhatsApp Group mein Share Karein</button>'
        '<div class="code" id="coupon-code"></div></div>'
        "<h2>FAQ</h2>"
        "<details><summary>%s</summary><p>%s</p></details>"
        "<details><summary>%s</summary><p>%s</p></details>"
        "<h2>Related Pet Care Near You</h2><ul class=\"mesh\">%s</ul>"
        "</main>"
    ) % (
        area_slug, esc(loc), esc(service),
        fresh_bar(),
        esc(service), esc(loc), esc(city), esc(pin),
        esc(answer),
        sponsor_default(service, loc),
        anchor,
        esc(landmark), esc(turn),
        det_int(slug + BUILD_DATE + "slots", 2, 4), esc(loc), det_int(slug + BUILD_DATE + "enq", 7, 18),
        EMPIRE_WA,
        VIP_COUPON, esc(VIP_OFFER),
        esc(faq_q), esc(faq_a), esc(fee_q), esc(fee_a),
        mesh,
    )

    business = {
        "@type": ["VeterinaryCare", "LocalBusiness"],
        "@id": canonical + "#business",
        "name": "%s \u2013 %s, %s" % (service, loc, city),
        "url": canonical,
        "description": answer,
        "priceRange": price,
        "areaServed": [
            {"@type": "Place", "name": "%s, %s %s" % (loc, city, pin),
             "address": {"@type": "PostalAddress", "postalCode": pin, "addressLocality": loc}},
            {"@type": "City", "name": "Bhubaneswar"},
        ],
        "address": {"@type": "PostalAddress", "addressLocality": loc, "addressRegion": "Odisha",
                    "postalCode": pin, "addressCountry": "IN", "streetAddress": landmark},
        "geo": {"@type": "GeoCoordinates", "latitude": GEO_LAT, "longitude": GEO_LON},
    }
    if r.get("phone"):
        business["telephone"] = r["phone"]

    graph = {
        "@context": "https://schema.org",
        "@graph": [
            breadcrumb_ld([("Home", url_for("")), (loc, area_url), (service, canonical)]),
            business,
            {"@type": "WebPage", "@id": canonical + "#webpage", "url": canonical, "name": title,
             "datePublished": BUILD_DATE, "dateModified": BUILD_DATE, "inLanguage": "en-IN"},
            {"@type": "FAQPage", "dateModified": BUILD_DATE, "mainEntity": [
                {"@type": "Question", "name": faq_q,
                 "acceptedAnswer": {"@type": "Answer", "text": faq_a}},
                {"@type": "Question", "name": fee_q,
                 "acceptedAnswer": {"@type": "Answer", "text": fee_a}},
            ]},
        ],
    }

    body_attrs = (
        'data-slug="%s" data-locality="%s" data-service="%s" data-pincode="%s" data-landmark="%s" '
        'data-default-wa="%s"' % (esc(slug), esc(loc), esc(service), esc(pin), esc(landmark), EMPIRE_WA)
    )
    return page_shell(title, desc, canonical, title, desc, body_attrs, inner, graph)


def build_area_hub(loc, area_slug, rows_here):
    canonical = url_for("area/" + area_slug)
    title = short_title("Pet Care & Vet Services in %s, Bhubaneswar \u2013 Fees & Doctors" % loc)
    desc = "Verified vets, grooming, boarding, vaccination & training in %s, Bhubaneswar. %d listings." % (loc, len(rows_here))
    pins = sorted({x["pincode"] for x in rows_here if x["pincode"]})
    items = "".join('<li><a href="/%s/">%s \u2013 %s</a></li>' % (x["slug"], esc(x["service"]), esc(x["price_range"]))
                    for x in sorted(rows_here, key=lambda x: x["slug"]))
    pin_links = "".join('<a class="tag" href="/pincode/%s/">%s</a> ' % (esc(p), esc(p)) for p in pins)
    inner = (
        '<main class="wrap"><nav class="crumb"><a href="/">Home</a> \u203a %s</nav>%s'
        "<h1>Pet Care &amp; Vet Services in %s</h1>"
        '<p class="ans">%d verified pet-care listings in %s, Bhubaneswar. Pincodes: %s. Compare fees and book directly on WhatsApp.</p>'
        '<div id="empire-sponsor-slot">%s</div>'
        '<p>%s</p><ul class="mesh">%s</ul></main>'
    ) % (esc(loc), fresh_bar(), esc(loc), len(rows_here), esc(loc), esc(", ".join(pins)),
         sponsor_default("Pet Care", loc).replace('<div id="empire-sponsor-slot">', "", 1)[:-6],
         pin_links, items)
    graph = {"@context": "https://schema.org", "@graph": [
        breadcrumb_ld([("Home", url_for("")), (loc, canonical)]),
        {"@type": "CollectionPage", "url": canonical, "name": title, "dateModified": BUILD_DATE,
         "inLanguage": "en-IN", "about": {"@type": "City", "name": "Bhubaneswar"}},
    ]}
    body_attrs = ('data-slug="area-%s" data-locality="%s" data-service="Pet Care" data-pincode="%s" '
                  'data-landmark="" data-default-wa="%s"' % (esc(area_slug), esc(loc), esc(pins[0] if pins else ""), EMPIRE_WA))
    return page_shell(title, desc, canonical, title, desc, body_attrs, inner, graph)


def build_pin_hub(pin, rows_here):
    canonical = url_for("pincode/" + pin)
    locs = sorted({x["locality"] for x in rows_here})
    title = short_title("Pet Care & Vet Services in PIN %s, Bhubaneswar" % pin)
    desc = "Vets, pet grooming, boarding & training in Bhubaneswar PIN %s covering %s." % (pin, ", ".join(locs[:4]))
    items = "".join('<li><a href="/%s/">%s in %s</a></li>' % (x["slug"], esc(x["service"]), esc(x["locality"]))
                    for x in sorted(rows_here, key=lambda x: x["slug"]))
    inner = (
        '<main class="wrap"><nav class="crumb"><a href="/">Home</a> \u203a PIN %s</nav>%s'
        "<h1>Pet Care &amp; Vet Services in PIN %s</h1>"
        '<p class="ans">%d pet-care listings in Bhubaneswar PIN %s covering %s.</p>'
        '<ul class="mesh">%s</ul></main>'
    ) % (esc(pin), fresh_bar(), esc(pin), len(rows_here), esc(pin), esc(", ".join(locs)), items)
    graph = {"@context": "https://schema.org", "@graph": [
        breadcrumb_ld([("Home", url_for("")), ("PIN " + pin, canonical)]),
        {"@type": "CollectionPage", "url": canonical, "name": title, "dateModified": BUILD_DATE,
         "inLanguage": "en-IN", "spatialCoverage": {"@type": "Place", "address": {
             "@type": "PostalAddress", "postalCode": pin, "addressLocality": "Bhubaneswar"}}},
    ]}
    body_attrs = ('data-slug="pin-%s" data-locality="Bhubaneswar" data-service="Pet Care" data-pincode="%s" '
                  'data-landmark="" data-default-wa="%s"' % (esc(pin), esc(pin), EMPIRE_WA))
    return page_shell(title, desc, canonical, title, desc, body_attrs, inner, graph)


def build_home(loc_counts, pin_counts, total):
    canonical = url_for("")
    title = short_title("Bhubaneswar Pet Care & Vet Index \u2013 Verified Vets, Grooming, Boarding")
    desc = ("Find VCI-registered vets, pet grooming, dog boarding, vaccination, training and 24x7 "
            "emergency vet care across Bhubaneswar & Khordha, Odisha.")
    loc_grid = "".join('<li><a href="/area/%s/">%s</a></li>' % (slugify(l), esc(l)) for l, _ in loc_counts[:50])
    pin_grid = "".join('<li><a href="/pincode/%s/">PIN %s</a></li>' % (esc(p), esc(p)) for p, _ in pin_counts[:25])
    inner = (
        '<main class="wrap">%s<h1>Bhubaneswar Pet Care &amp; Vet Index</h1>'
        '<p class="ans">%d verified listings for vets, grooming, boarding, vaccination, surgery and 24x7 emergency '
        "care across Bhubaneswar &amp; Khordha. Compare fees, check VCI registration, book on WhatsApp.</p>"
        '<div id="empire-sponsor-slot">%s</div>'
        "<h2>Browse by Locality</h2><ul class=\"grid\">%s</ul>"
        "<h2>Browse by Pincode</h2><ul class=\"grid\">%s</ul></main>"
    ) % (fresh_bar(), total,
         sponsor_default("Pet Care", "Bhubaneswar").replace('<div id="empire-sponsor-slot">', "", 1)[:-6],
         loc_grid, pin_grid)
    graph = {"@context": "https://schema.org", "@graph": [
        {"@type": "WebSite", "url": canonical, "name": SITE_NAME, "inLanguage": "en-IN"},
        {"@type": "WebPage", "url": canonical, "name": title, "dateModified": BUILD_DATE},
        breadcrumb_ld([("Home", canonical)]),
    ]}
    body_attrs = ('data-slug="home" data-locality="Bhubaneswar" data-service="Pet Care" data-pincode="" '
                  'data-landmark="" data-default-wa="%s"' % EMPIRE_WA)
    return page_shell(title, desc, canonical, title, desc, body_attrs, inner, graph)


# ----------------------------------------------------------------------------
# SITEMAPS / ROBOTS / HEADERS / INDEXNOW
# ----------------------------------------------------------------------------
def write_sitemaps(urls):
    chunks = [urls[i:i + SITEMAP_CHUNK] for i in range(0, len(urls), SITEMAP_CHUNK)]
    names = []
    for i, chunk in enumerate(chunks, 1):
        name = "sitemap-%d.xml" % i
        body = "".join("<url><loc>%s</loc><lastmod>%s</lastmod><changefreq>daily</changefreq></url>"
                       % (html.escape(u), BUILD_DATE) for u in chunk)
        write(os.path.join(OUT, name),
              '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
              + body + "</urlset>")
        names.append(name)
    idx = "".join("<sitemap><loc>%s/%s</loc><lastmod>%s</lastmod></sitemap>" % (DOMAIN, n, BUILD_DATE) for n in names)
    write(os.path.join(OUT, "sitemap-index.xml"),
          '<?xml version="1.0" encoding="UTF-8"?>\n<sitemapindex xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'
          + idx + "</sitemapindex>")
    return names


def ping_indexnow(urls):
    if os.environ.get("INDEXNOW_PING", "1") == "0":
        print("IndexNow ping skipped (INDEXNOW_PING=0).")
        return
    payload = {
        "host": DOMAIN.replace("https://", ""),
        "key": INDEXNOW_KEY,
        "keyLocation": "%s/%s.txt" % (DOMAIN, INDEXNOW_KEY),
        "urlList": urls[:10000],
    }
    try:
        req = urllib.request.Request(
            "https://api.indexnow.org/indexnow",
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json; charset=utf-8"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=10) as resp:
            print("IndexNow ping status:", resp.status)
    except Exception as exc:  # never block or fail the build
        print("IndexNow ping failed (non-fatal):", exc)


# ----------------------------------------------------------------------------
# MAIN
# ----------------------------------------------------------------------------
def main():
    rows = load_rows()
    if not rows:
        raise SystemExit("data.csv has no usable rows.")

    by_loc, by_svc, by_pin = {}, {}, {}
    for r in rows:
        by_loc.setdefault(r["locality"], []).append(r)
        by_svc.setdefault(r["service"], []).append(r)
        if r["pincode"]:
            by_pin.setdefault(r["pincode"], []).append(r)

    os.makedirs(OUT, exist_ok=True)
    all_urls = [url_for("")]

    # Landing pages
    for r in rows:
        write(os.path.join(OUT, r["slug"], "index.html"),
              build_landing(r, by_loc, by_svc, slugify(r["locality"])))
        all_urls.append(url_for(r["slug"]))

    # Area hubs
    for loc, rs in by_loc.items():
        a = slugify(loc)
        write(os.path.join(OUT, "area", a, "index.html"), build_area_hub(loc, a, rs))
        all_urls.append(url_for("area/" + a))

    # Pincode hubs
    for pin, rs in by_pin.items():
        write(os.path.join(OUT, "pincode", pin, "index.html"), build_pin_hub(pin, rs))
        all_urls.append(url_for("pincode/" + pin))

    # Home
    loc_counts = sorted(((l, len(v)) for l, v in by_loc.items()), key=lambda t: (-t[1], t[0]))
    pin_counts = sorted(((p, len(v)) for p, v in by_pin.items()), key=lambda t: (-t[1], t[0]))
    write(os.path.join(OUT, "index.html"), build_home(loc_counts, pin_counts, len(rows)))

    # Sitemaps, robots, headers, key file
    names = write_sitemaps(all_urls)
    write(os.path.join(OUT, "robots.txt"),
          "User-agent: *\nAllow: /\n\nSitemap: %s/sitemap-index.xml\n" % DOMAIN)
    write(os.path.join(OUT, "_headers"),
          "/*\n  X-Robots-Tag: index, follow\n  Cache-Control: public, max-age=0, must-revalidate\n"
          "  X-Content-Type-Options: nosniff\n")
    write(os.path.join(OUT, INDEXNOW_KEY + ".txt"), INDEXNOW_KEY)

    print("Built %d landing pages, %d area hubs, %d pincode hubs, %d sitemaps. Build date %s."
          % (len(rows), len(by_loc), len(by_pin), len(names), BUILD_DATE))
    ping_indexnow(all_urls)


if __name__ == "__main__":
    main()
