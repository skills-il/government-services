#!/usr/bin/env python3
"""Compare a used-car ad against Ministry of Transport open data on data.gov.il.

Three commands, Python standard library only:

  fetch   PLATE [--out profile.json]          query the datasets, write one vehicle profile
  compare --profile profile.json --ad ad.txt  offline: diff the ad's claims against a profile
  check   PLATE --ad ad.txt                   fetch + compare in one go

The profile JSON can also be written by hand from what the user pasted from the
gov.il lookup pages (see references/paste-route.md), so `compare` works on an
agent that has no network.

This script reports registry facts next to the seller's claims. It gives no
price, no value and no opinion on the car's condition.
"""
import argparse
import datetime as dt
import json
import re
import ssl
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

API = "https://data.gov.il/api/3/action/datastore_search"

# resource id -> (key, plate field[, "text"]). Queried one at a time, in this order.
# The 2010-2016 and 2000-2009 final-cancellation files store the plate as TEXT,
# zero-padded to 8 digits ("03602428"); an integer filter silently matches nothing there.
RESOURCES = [
    ("053cea08-09bc-40ec-8f7a-156f0677aff3", "registry", "mispar_rechev"),
    ("56063a99-8a3e-4ff4-912e-5966c0279bad", "history", "mispar_rechev"),
    ("bb2355dc-9ec7-4f06-9c3f-3344672171da", "ownership", "mispar_rechev"),
    ("36bf1404-0be4-49d2-82dc-2f1ead4a8b93", "recalls", "MISPAR_RECHEV"),
    ("851ecab1-0622-4dbe-a6c7-f950cf82abf9", "scrapped", "mispar_rechev"),
    ("4e6b9724-4c1e-43f0-909a-154d4cc4e046", "scrapped", "mispar_rechev", "text"),
    ("ec8cbc34-72e1-4b69-9c48-22821ba0bd6c", "scrapped", "mispar_rechev", "text"),
    ("03adc637-b6fe-402b-9937-7c3d3afc9140", "personal_import", "mispar_rechev"),
    ("f6efe89a-fb3d-43a4-bb61-9bf12a9b9099", "inactive", "mispar_rechev"),
    ("6f6acd03-f351-4a8f-8ecf-df792f4f573a", "inactive", "mispar_rechev"),
    ("bf9df4e2-d90d-4c0a-a400-19e15af8e95f", "two_wheeler", "mispar_rechev"),
]
DELAY_SECONDS = 1.5  # between calls: one plate, one call at a time, never a sweep


# ---------------------------------------------------------------- network

def _ssl_context():
    ctx = ssl.create_default_context()
    try:  # some Python installs ship without a CA bundle; fall back to the system one
        if not ctx.get_ca_certs():
            for path in ("/etc/ssl/cert.pem", "/etc/ssl/certs/ca-certificates.crt"):
                try:
                    ctx.load_verify_locations(path)
                    break
                except OSError:
                    continue
    except Exception:
        pass
    return ctx


def _get(resource_id, field, plate, kind="numeric"):
    value = plate if kind == "numeric" else sorted({str(plate), str(plate).zfill(8)})
    q = urllib.parse.urlencode({
        "resource_id": resource_id,
        "filters": json.dumps({field: value}),
        "limit": 100,
    })
    req = urllib.request.Request(f"{API}?{q}", headers={"User-Agent": "used-car-ad-checker/1.0"})
    with urllib.request.urlopen(req, timeout=40, context=_ssl_context()) as r:
        body = json.loads(r.read().decode("utf-8"))
    if not body.get("success"):
        raise RuntimeError(f"API returned success=false for {resource_id}")
    return body["result"]["records"]


def normalize_plate(raw):
    digits = re.sub(r"\D", "", str(raw))
    if not 5 <= len(digits) <= 8:
        raise SystemExit(f"'{raw}' does not look like an Israeli plate (5-8 digits)")
    return int(digits)


def fetch(plate):
    raw, errors = {}, []
    for i, (rid, key, field, *kind) in enumerate(RESOURCES):
        if i:
            time.sleep(DELAY_SECONDS)
        try:
            raw.setdefault(key, []).extend(_get(rid, field, plate, *(kind or ["numeric"])))
        except (urllib.error.URLError, OSError, RuntimeError, ValueError) as e:
            errors.append(f"{key} ({rid}): {e}")
            raw.setdefault(key, [])
    prof = build_profile(plate, raw)
    prof["fetch_errors"] = errors
    prof["fetched_at"] = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    return prof


# ---------------------------------------------------------------- profile

def build_profile(plate, raw):
    p = {"plate": plate, "found_in": sorted(k for k, v in raw.items() if v)}
    base = (raw.get("registry") or raw.get("personal_import") or raw.get("two_wheeler")
            or raw.get("inactive") or raw.get("scrapped") or [{}])[0]
    p["vehicle"] = {
        "make": base.get("tozeret_nm"),
        "model": base.get("kinuy_mishari") or base.get("degem_nm"),
        "trim": base.get("ramat_gimur"),
        "year": base.get("shnat_yitzur"),
        "on_road": str(base.get("moed_aliya_lakvish") or "") or None,
        "last_test": base.get("mivchan_acharon_dt"),
        "licence_valid_until": base.get("tokef_dt"),
        "ownership_now": base.get("baalut"),
        "vin": base.get("misgeret") or base.get("shilda") or base.get("mispar_shilda"),
        "colour": base.get("tzeva_rechev"),
        "fuel": base.get("sug_delek_nm"),
        "tyre_front": base.get("zmig_kidmi") or base.get("mida_zmig_kidmi"),
        "tyre_rear": base.get("zmig_ahori") or base.get("mida_zmig_ahori"),
        "engine_model": base.get("degem_manoa"),
        "engine_cc": base.get("nefach_manoa"),
        "import_type": base.get("sug_yevu"),
    }
    h = (raw.get("history") or [{}])[0]
    p["history"] = {
        "km_at_last_test": h.get("kilometer_test_aharon") or None,  # 0 means no reading, not 0 km
        "engine_number": h.get("mispar_manoa"),
        "structure_changed": h.get("shinui_mivne_ind"),
        "lpg_added": h.get("gapam_ind"),
        "colour_changed": h.get("shnui_zeva_ind"),
        "tyre_size_changed": h.get("shinui_zmig_ind"),
        "first_registration": h.get("rishum_rishon_dt"),
        "origin": h.get("mkoriut_nm") or None,
    } if raw.get("history") else None
    own = sorted(raw.get("ownership") or [], key=lambda r: (r.get("baalut_dt") or 0, r.get("_id") or 0))
    p["ownership_timeline"] = [{"period": r.get("baalut_dt"), "type": r.get("baalut")} for r in own]
    p["recalls"] = [{
        "id": r.get("RECALL_ID"), "kind": r.get("SUG_RECALL"), "system": r.get("SUG_TAKALA"),
        "description": r.get("TEUR_TAKALA"), "opened": r.get("TAARICH_PTICHA"),
    } for r in raw.get("recalls") or []]
    sc = raw.get("scrapped") or []
    p["status"] = {
        "scrapped_final_cancellation": bool(sc),
        "cancellation_date": sc[0].get("bitul_dt") if sc else None,
        "inactive": bool(raw.get("inactive")),
        "personal_import": bool(raw.get("personal_import")),
        "two_wheeler": bool(raw.get("two_wheeler")),
    }
    return p


# ---------------------------------------------------------------- ad parsing

HAND_WORDS = {"ראשונה": 1, "שנייה": 2, "שניה": 2, "שלישית": 3, "רביעית": 4, "חמישית": 5,
              "ראשונים": 1, "שניים": 2, "שלושה": 3, "ארבעה": 4}
COLOURS = {  # ad word -> registry root
    "לבן": "לבן", "לבנה": "לבן", "שנהב": "לבן", "שחור": "שחור", "שחורה": "שחור",
    "אפור": "אפור", "אפורה": "אפור", "כסף": "כסף", "כסוף": "כסף", "כסופה": "כסף",
    "כחול": "כחול", "כחולה": "כחול", "אדום": "אדום", "אדומה": "אדום", "ירוק": "ירוק",
    "ירוקה": "ירוק", "צהוב": "צהוב", "חום": "חום", "בז": "בז", "זהב": "זהב",
    "כתום": "כתום", "סגול": "סגול", "בורדו": "בורדו",
    "white": "לבן", "black": "שחור", "grey": "אפור", "gray": "אפור", "silver": "כסף",
    "blue": "כחול", "red": "אדום", "green": "ירוק",
}
# A colour word right after one of these describes the interior or a part, not the body.
NOT_BODY = r"(?:עסקת|עסקה|כמו|הזדמנות|ידי|ריפוד|פנים|גג|חישוקי|חישוקים|ג'נטים|ג\u05f3נטים|מושבי|מושבים|עור|תקרה|מראות|interior|roof|rims|wheels|leather)\s*(?:עור\s*)?$"
# Fuel words, strongest first. "חשמלי" alone is NOT a fuel claim: ads say "בלם יד חשמלי", "מושב חשמלי".
FUELS = [
    (r"פלאג[\s-]?אין|plug[\s-]?in", "plug-in"),
    (r"היברידי|היברידית|הייבריד|hybrid", "hybrid"),
    (r"דיזל|סולר|diesel", "diesel"),
    (r"גפ[\"'\u05f4]?מ|(?:על|מונע\s*ב|הוסב\s*ל)\s*גז(?![\u0590-\u05ff])|גז\s*(?:\+|ו)\s*בנזין|בנזין\s*(?:\+|ו)\s*גז|\blpg\b", "lpg"),
    (r"בנזין|petrol|gasoline", "petrol"),
    (r"רכב\s+חשמלי|חשמלי(?:ת)?\s+(?:לגמרי|מלא(?:ה)?)|100\s?[%]\s*חשמלי|(?:מכונית|רכב)\s+חשמלית|\bEV\b|electric\s+car|fully\s+electric|(?:דלק|הנעה)\s*[:\-]?\s*חשמל", "electric"),
]
GERSH = "[\"'\u05f3\u05f4]?"
KM_UNIT = rf"(?:ק{GERSH}מ(?!{GERSH}ש)(?![\u0590-\u05ff])|קילומטר\w*|km\b)"
KM_NOT_ODO_AFTER = r"^\s*(?:ל-?\s*ליטר|לליטר|לשעה|/\s*ל|per\s+l|לטעינה|בטעינה|ב?ל?שנה|כל\s*שנה|שנתי|per\s+year|a\s+year)"
# a km figure inside a warranty, range, consumption, speed or average clause is not the odometer
KM_NOT_ODO_BEFORE = r"(?:טווח|צריכה|מהירות|ממוצע|אחריות|range|warranty|average)[^,.;|\n]{0,30}$"
YEAR_NOT_CAR = r"(?<![\u0590-\u05ff])[בהלוש]?(?:טסט|עד|תוקף|רישיון|טיפול|נקנה|נרכש|אחריות|מאז|הוחלף|החלפת|הותקן)(?![\u0590-\u05ff])|\btest\b|\bservice\b|\bbought\b"


def _km_value(num, thousand):
    n = num.replace(",", "")
    if "." in n:  # "125.5 אלף" or "125.000"
        whole, frac = n.split(".", 1)
        if thousand:
            return int(round(float(f"{whole}.{frac}") * 1000))
        n = whole + frac if len(frac) == 3 else whole
    v = int(n)
    return v * 1000 if thousand else v


def parse_ad(text):
    t = text.replace("\u200f", "").replace("\u200e", "")
    t = re.sub(r"(?<![\u0590-\u05ff])ב?יד2|yad2", " ", t, flags=re.I)  # the site name, not a hand
    claims = {}
    # year: an explicit label first, else a bare year not next to a test/service/purchase word
    m = re.search(r"(?:שנת|שנה|מודל|model|year)\s*[:\-]?\s*((?:19[89]|20[0-3])\d)(?!\d)", t, re.I)
    if not m:
        for c in re.finditer(r"(?<![\d/.\-])((?:19[89]|20[0-3])\d)(?![\d/.\-])", t):
            before = re.split(r"[,|\n;.]", t[max(0, c.start() - 20):c.start()])[-1]
            if not re.search(YEAR_NOT_CAR, before, re.I):
                m = c
                break
    if m:
        claims["year"] = int(m.group(1))
        claims["year_labelled_model"] = bool(re.match(r"מודל|model", m.group(0), re.I))
    # km: every "number + km unit", minus consumption, speed and range; the largest one is the odometer
    cands = []
    for c in re.finditer(rf"(\d{{1,3}}(?:,\d{{3}})+|\d+(?:\.\d+)?)\s*(אלף|k)?\s*{KM_UNIT}", t, re.I):
        if re.search(KM_NOT_ODO_AFTER, t[c.end():c.end() + 12], re.I):
            continue
        if re.search(KM_NOT_ODO_BEFORE, t[max(0, c.start() - 40):c.start()], re.I):
            continue
        cands.append(_km_value(c.group(1), bool(c.group(2))))
    for c in re.finditer(rf"(?:קילומטראז{GERSH}|קילומטרז{GERSH}|נסועה|odometer|mileage)\s*[:\-]?\s*(\d{{1,3}}(?:,\d{{3}})+|\d+(?:\.\d+)?)\s*(אלף|k)?", t, re.I):
        cands.append(_km_value(c.group(1), bool(c.group(2))))
    cands = [v for v in cands if v >= 500]
    if cands:
        claims["km"] = max(cands)
    # hand
    m = re.search(r"(?<![\u0590-\u05ff])יד\s*[-:]?\s*(\d)(?!\d)", t) or \
        re.search(r"(?<![\u0590-\u05ff])יד\s*(" + "|".join(HAND_WORDS) + ")", t) or \
        re.search(r"בעלים\s*(" + "|".join(HAND_WORDS) + ")", t)
    if m:
        g = m.group(1)
        claims["hand"] = int(g) if g.isdigit() else HAND_WORDS[g]
    # colour: a "צבע" label wins; else the first body-colour word in reading order
    m = re.search(r"(?:צבע|colou?r)\s*[:\-]?\s*([\u0590-\u05ffA-Za-z]+)", t, re.I)
    words = []
    if m and m.group(1).lower() in COLOURS:
        words = [(m.start(1), m.group(1))]
    else:
        for word in COLOURS:
            for c in re.finditer(rf"(?<![\u0590-\u05ffA-Za-z]){re.escape(word)}(?![\u0590-\u05ffA-Za-z])", t, re.I):
                if not re.search(NOT_BODY, t[max(0, c.start() - 18):c.start()], re.I):
                    words.append((c.start(), c.group(0)))
    if words:
        w = min(words)[1]
        claims["colour"], claims["colour_word"] = COLOURS[w.lower()], w
    # fuel
    for pat, val in FUELS:
        if re.search(pat, t, re.I):
            claims["fuel"] = val
            break
    # accident-free
    if re.search(r"(?:ללא|בלי|אין|לא עבר(?:ה)?|לא היו?)\s*(?:שום\s*)?תאונ|accident[\s-]?free|no accidents", t, re.I):
        claims["accident_free"] = True
    # ex-fleet admission ("מליסינג", "יד 2 מליסינג") and a private-SELLER or private-history claim.
    # "רכב פרטי" is the vehicle class, not a claim about who owned it.
    neg_fleet = re.search(r"לא\s*(?:מ|היה\s*)?(?:ליסינג|השכרה)", t)
    if re.search(r"מליסינג|ליסינג\s+לשעבר|מהשכרה|מחברת\s+השכרה|ex[\s-]?(?:lease|rental)", t, re.I) and not neg_fleet:
        claims["ex_fleet_admitted"] = True
    t_priv = re.sub(r"רכב\s+פרטי", " ", t)
    t_priv = re.sub(r"(?:חני(?:י)?ה|חנייה|חניון|בית|מוסך|ביטוח)\s+פרטי(?:ת)?", " ", t_priv)
    if re.search(r"(?<![\u0590-\u05ff])(?:מ|יד\s*\S+\s*)?פרטי(?![\u0590-\u05ff])|(?<![\u0590-\u05ff])(?:מ|יד\s*\S+\s*)פרטית(?![\u0590-\u05ff])|private\s+(?:seller|owner)|from\s+private", t_priv, re.I) or neg_fleet:
        claims["private"] = True
    # test validity: "טסט עד 3/2027", "טסט עד 15/03/2027", "טסט ל-8 חודשים", "טסט לשנה"
    m = re.search(r"טסט[^\d\n]{0,12}(?:(\d{1,2})\s*[./\-]\s*)?(\d{1,2})\s*[./\-]\s*(\d{2,4})(?!\d)", t)
    if m:
        mo, yr = int(m.group(2)), int(m.group(3))
        yr = yr + 2000 if yr < 100 else yr
        if 1 <= mo <= 12:
            claims["test_until"] = f"{yr:04d}-{mo:02d}"
    else:
        m = re.search(r"טסט\s*ל\s*-?\s*(\d{1,2})\s*חודש", t)
        if m:
            claims["test_months_left"] = int(m.group(1))
        elif re.search(r"טסט\s*ל\s*-?\s*שנה", t):
            claims["test_months_left"] = 12
    return claims


# ---------------------------------------------------------------- compare

FLEET_ORIGINS = ("החכר", "השכרה", "לנהיגה")  # lease, rental, driving school


def origin_gloss(origin):
    o = origin or ""
    for key, gloss in (("החכר", "lease"), ("השכרה", "rental"), ("לנהיגה", "driving school"),
                       ("יבוא אישי", "personal import")):
        if key in o:
            return gloss
    return "as published"


def _ym(s):
    """'2021-7' / '2021-07-03' / 202107 -> (2021, 7) or None."""
    if s is None:
        return None
    s = str(s)
    m = re.match(r"(\d{4})-?(\d{1,2})", s)
    if m and 1 <= int(m.group(2)) <= 12:
        return int(m.group(1)), int(m.group(2))
    m = re.match(r"(\d{4})$", s)
    return (int(m.group(1)), 1) if m else None


def _date(s):
    try:
        return dt.date.fromisoformat(str(s)[:10])
    except ValueError:
        ym = _ym(s)
        return dt.date(ym[0], ym[1], 1) if ym else None


def ownership_rows(own):
    """Collapse exact duplicates (same period and type): the file repeats some rows."""
    out, seen = [], set()
    for r in own:
        k = (r.get("period"), r.get("type"))
        if k not in seen:
            seen.add(k)
            out.append(r)
    return out


def compare(profile, claims, today=None):
    today = today or dt.date.today()
    v, h = profile.get("vehicle") or {}, profile.get("history")
    own_raw = profile.get("ownership_timeline") or []
    own = ownership_rows(own_raw)
    rows = []  # (topic, ad, record, meaning, level)
    lag = "(the registry updates daily by 09:00, so a test from the last day or two may be missing)"

    def add(topic, ad, rec, meaning, level):
        rows.append({"topic": topic, "ad": ad, "record": rec, "meaning": meaning, "level": level})

    if "year" in claims:
        ry, onroad = v.get("year"), _ym(v.get("on_road"))
        if ry is None:
            add("year", claims["year"], None, "no year in the records", "NOT_IN_DATA")
        elif ry == claims["year"]:
            add("year", claims["year"], ry, "matches the manufacture year", "MATCH")
        elif onroad and onroad[0] == claims["year"]:
            add("year", claims["year"], f"{ry} (on road {v.get('on_road')})",
                "the ad uses the on-road year, not the manufacture year; ask which one the price assumes", "CHECK")
        elif claims.get("year_labelled_model") and claims["year"] == ry + 1:
            add("year", claims["year"], ry,
                "the ad gives a model year one above the registered manufacture year; ask the seller which it is", "CHECK")
        else:
            add("year", claims["year"], ry, "the manufacture year in the registry differs from the ad", "MISMATCH")

    if "km" in claims:
        rk = h.get("km_at_last_test") if h else None
        if not rk:
            add("km", claims["km"], None, "no odometer reading at a test in open data for this plate", "NOT_IN_DATA")
        elif claims["km"] < rk:
            add("km", claims["km"], f"{rk} at last test ({v.get('last_test')})",
                "the ad shows FEWER km than were recorded at the last annual test; ask for an explanation "
                "(a typo in the ad, a recording error at the test, a replaced instrument cluster, or a rolled-back odometer)",
                "MISMATCH")
        else:
            add("km", claims["km"], f"{rk} at last test ({v.get('last_test')})",
                "not lower than the reading at the last test (consistent, not proof)", "MATCH")

    if "hand" in claims:
        if not own:
            add("hand", claims["hand"], None,
                "no ownership timeline in open data (it covers active private vehicles from 2017); unverifiable here",
                "NOT_IN_DATA")
        else:
            non_dealer = [r for r in own if r["type"] != "סוחר"]
            first, onroad = _ym(own[0]["period"]), _ym(v.get("on_road"))
            complete = bool(first and onroad and abs((first[0] * 12 + first[1]) - (onroad[0] * 12 + onroad[1])) <= 3)
            rec = f"{len(own)} ownership records ({len(non_dealer)} not dealer), first {own[0]['period']}"
            if len(own_raw) != len(own):
                rec += f"; {len(own_raw) - len(own)} exact duplicate row(s) not counted"
            if not complete:
                rec += "; the timeline starts after the car went on the road, so earlier owners may be missing"
            if len(non_dealer) > claims["hand"]:
                add("hand", claims["hand"], rec,
                    "open data lists more non-dealer ownership records than the ad's hand; ask the seller to explain "
                    "(this is a records count, not an official hand)", "MISMATCH")
            else:
                add("hand", claims["hand"], rec,
                    "not contradicted by the open-data timeline; this is not an official hand count", "CHECK")

    if "colour" in claims:
        rc = v.get("colour")
        changed = bool(h and h.get("colour_changed") == 1)
        if not rc:
            add("colour", claims["colour_word"], None, "no colour in the records", "NOT_IN_DATA")
        elif claims["colour"] in rc:
            add("colour", claims["colour_word"], rc,
                "matches" + ("; note the history file flags a colour change" if changed else ""),
                "CHECK" if changed else "MATCH")
        else:
            add("colour", claims["colour_word"], rc,
                "the registered colour differs" + (" and the history file flags a colour change" if changed else ""),
                "MISMATCH")

    if "fuel" in claims:
        rf = (v.get("fuel") or "").replace('"', "")
        combined = "/" in rf
        if not rf:
            add("fuel", claims["fuel"], None, "no fuel type in the records", "NOT_IN_DATA")
        elif claims["fuel"] in ("hybrid", "plug-in"):
            if combined:
                add("fuel", claims["fuel"], v.get("fuel"),
                    "the registry lists a combined fuel type; it does not say whether it is a plug-in", "MATCH")
            else:
                add("fuel", claims["fuel"], v.get("fuel"),
                    "the ad says hybrid but the registry lists a single fuel type; ask, and check the model and trim", "CHECK")
        elif claims["fuel"] == "electric":
            if rf == "חשמל":
                add("fuel", "electric", v.get("fuel"), "matches", "MATCH")
            else:
                add("fuel", "electric", v.get("fuel"),
                    "the ad says fully electric but the registry lists " + ("a combined fuel type" if combined else "another fuel"),
                    "MISMATCH")
        else:
            want = {"petrol": "בנזין", "diesel": "דיזל", "lpg": "גפמ"}[claims["fuel"]]
            if want in rf and not combined:
                add("fuel", claims["fuel"], v.get("fuel"), "matches", "MATCH")
            elif want in rf:
                add("fuel", claims["fuel"], v.get("fuel"),
                    "the registry lists a combined fuel type, so the car is not only " + claims["fuel"] + "; ask", "CHECK")
            else:
                add("fuel", claims["fuel"], v.get("fuel"), "the registered fuel type differs from the ad", "MISMATCH")
    if h and h.get("lpg_added") == 1:
        add("lpg", claims.get("fuel", "-"), "LPG added (history flag)",
            "an LPG installation was registered; ask for its installation and inspection papers", "CHECK")

    if claims.get("accident_free"):
        add("accident_free", "no accidents", "not recorded in open data",
            "open data holds no accident or insurance-claim history; only the inspection garage and the seller's "
            "records can speak to it", "NOT_IN_DATA")

    if claims.get("private") or claims.get("ex_fleet_admitted"):
        origin = (h or {}).get("origin")
        fleet_rows = [r for r in own if r["type"] in ("החכר", "חברה")]
        fleet_origin = origin if origin and any(k in origin for k in FLEET_ORIGINS) else None
        evidence = []
        if fleet_rows:
            evidence.append("ownership records: " + ", ".join(f"{r['period']} {r['type']}" for r in fleet_rows))
        if fleet_origin:
            evidence.append(f"origin field: {origin} ({origin_gloss(origin)})")
        now = v.get("ownership_now")
        if claims.get("ex_fleet_admitted"):
            add("ex_fleet", "ex-lease/rental (seller says so)", "; ".join(evidence) or "no fleet record found",
                "the seller disclosed fleet history; compare with the records", "CHECK" if not evidence else "MATCH")
        elif evidence:
            add("private", "private", "; ".join(evidence),
                "the ad says private but the records show company or lease ownership or a fleet origin", "MISMATCH")
        elif now == "סוחר":
            add("private", "private", "current ownership: סוחר (dealer)",
                "the registry lists a dealer as the current owner; ask whether you are buying from a dealer", "MISMATCH")
        elif now and now != "פרטי":
            add("private", "private", f"current ownership: {now}",
                "the registry lists the current owner as a non-private type; ask who owns the car today", "MISMATCH")
        elif not h and not own:
            add("private", "private", f"current ownership: {now}" if now else None,
                "no history or ownership timeline in open data for this car (it covers active private vehicles from 2017); "
                "past fleet use cannot be checked here", "NOT_IN_DATA")
        else:
            add("private", "private", f"current ownership: {now}" if now else "no fleet records found",
                "no company, lease or fleet-origin record found in open data", "MATCH" if now == "פרטי" else "CHECK")

    if "test_until" in claims or "test_months_left" in claims:
        tv = v.get("licence_valid_until")
        if not tv:
            add("test", claims.get("test_until") or f"{claims['test_months_left']} months", None,
                "no licence validity date in the records", "NOT_IN_DATA")
        else:
            vy, vm = _ym(tv)
            if "test_until" in claims:
                cy, cm = _ym(claims["test_until"])
                ok = (cy, cm) <= (vy, vm)
                add("test", claims["test_until"], tv,
                    "licence validity in the registry covers the ad's date" if ok else
                    "the registry's licence validity ends BEFORE the date in the ad; ask for the current licence " + lag,
                    "MATCH" if ok else "MISMATCH")
            else:
                months = (vy - today.year) * 12 + (vm - today.month)
                ok = months >= claims["test_months_left"] - 1
                add("test", f"{claims['test_months_left']} months", f"{tv} (about {months} months from today)",
                    "consistent" if ok else "fewer months left than the ad says (the ad may be old) " + lag,
                    "MATCH" if ok else "MISMATCH")

    tv = _date(v.get("licence_valid_until")) if v.get("licence_valid_until") else None
    if tv and tv < today:
        add("licence", "-", v["licence_valid_until"],
            "the vehicle licence in the registry has expired; do not test-drive it until it is renewed " + lag, "MISMATCH")
    return rows

# ---------------------------------------------------------------- report

LEVEL_HE = {"MATCH": "תואם", "MISMATCH": "סתירה", "CHECK": "לבדוק", "NOT_IN_DATA": "אין במאגר"}
TOPIC_HE = {"year": "שנה", "km": "קילומטראז'", "hand": "יד", "colour": "צבע", "fuel": "סוג דלק",
            "lpg": "גפ\"מ", "accident_free": "ללא תאונות", "private": "פרטי", "ex_fleet": "ליסינג/השכרה",
            "test": "טסט", "licence": "רישיון רכב"}


def status_lines(p):
    st, out = p.get("status") or {}, []
    v, h = p.get("vehicle") or {}, p.get("history") or {}
    if not p.get("found_in"):
        out.append("NOT FOUND in any of the datasets checked. This is NOT a clean result: the plate may be "
                   "mistyped, or the vehicle may sit in a dataset this skill does not check (for example a taxi, "
                   "a heavy vehicle, or a commercial vehicle over 3,500 kg).")
    profile_sets = {"registry", "personal_import", "two_wheeler", "inactive", "scrapped"}
    if p.get("found_in") and not profile_sets & set(p["found_in"]):
        out.append("NO VEHICLE RECORD: the plate appears only in " + ", ".join(p["found_in"]) +
                   ", not in the registry or any other vehicle dataset checked, so make, year, test and ownership "
                   "cannot be compared. Re-check the plate against the vehicle licence.")
    if st.get("scrapped_final_cancellation"):
        out.append(f"SCRAPPED: listed as off the road in final cancellation status (date {st.get('cancellation_date')}).")
    if st.get("inactive"):
        out.append("INACTIVE: listed among vehicles with no valid licence for 13 months back (not stolen, no final cancellation).")
    if st.get("personal_import"):
        out.append("PERSONAL IMPORT: listed in the personal-import dataset (import type: "
                   f"{v.get('import_type')}).")
    if h.get("origin"):
        out.append(f"ORIGIN: the history file's origin field reads '{h['origin']}' ({origin_gloss(h['origin'])}). "
                   "Shown whatever the ad says.")
    if v.get("ownership_now") == "סוחר":
        out.append("DEALER: the registry lists a dealer (סוחר) as the current owner.")
    elif v.get("ownership_now") and v.get("ownership_now") != "פרטי":
        out.append(f"CURRENT OWNER TYPE: the registry lists '{v['ownership_now']}', not a private owner.")
    if p.get("recalls"):
        out.append(f"OPEN RECALLS: {len(p['recalls'])}. The dataset lists vehicles that have not done a recall more than "
                   "half a year after the importer's letter; per the Ministry, until it is done the car can be blocked "
                   "from the annual test, licence renewal and ownership transfer. The repair is free at the importer's "
                   "authorised garage.")
    else:
        out.append("RECALLS: no unperformed recall OLDER THAN SIX MONTHS is listed for this plate. A newer recall is not in "
                   "this dataset: check the make and model in the Ministry's recall search, or ask the importer with the chassis number.")
    if p.get("fetch_errors"):
        out.append("SOME DATASETS COULD NOT BE READ: " + "; ".join(p["fetch_errors"]) +
                   ". Absence from those datasets is unknown, not clean.")
    return out


def questions(p, rows):
    q = []
    lv = {r["topic"]: r for r in rows}
    st, h = p.get("status") or {}, p.get("history") or {}
    profile_sets = {"registry", "personal_import", "two_wheeler", "inactive", "scrapped"}
    if not profile_sets & set(p.get("found_in") or []):
        q.append("The plate was not found in the vehicle datasets. Please send a photo of the vehicle licence (rishayon rechev) "
                 "so I can re-check the plate number.")
    if st.get("scrapped_final_cancellation"):
        q.append("The registry lists this plate as off the road in final cancellation. Is this the same car, "
                 "and how is it registered today?")
    if st.get("inactive"):
        q.append("The registry lists the car as inactive (no valid licence for over a year). Why, and when will it be relicensed?")
    if st.get("personal_import"):
        q.append("The car is a personal import. Who imported it, and do you have the import and approval documents?")
    if lv.get("km", {}).get("level") == "MISMATCH":
        q.append("Why is the odometer lower than the reading at the last test? Can you show the test records?")
    if lv.get("hand", {}).get("level") in ("MISMATCH", "CHECK"):
        q.append("Who were the previous owners, and was the car ever owned by a company, a lease firm or a dealer?")
    if lv.get("private", {}).get("level") == "MISMATCH" or (h.get("origin") and any(k in h["origin"] for k in FLEET_ORIGINS)):
        q.append("The records show company, lease, rental or driving-school use. When did the car leave that use, "
                 "and what was its service history there?")
    if lv.get("colour", {}).get("level") in ("MISMATCH", "CHECK") or h.get("colour_changed") == 1:
        q.append("The records flag a colour change. Was the car repainted? Why, and where?")
    if h.get("lpg_added") == 1:
        q.append("Do you have the LPG installation and inspection documents?")
    if h.get("tyre_size_changed") == 1:
        q.append("The tyre size was changed from the original. Was it approved and registered?")
    if p.get("recalls"):
        q.append("Will you complete the open recall at the importer before the sale?")
    q.append("Are you selling privately, or as a dealer? (If you are a dealer, I will need a written contract and the "
             "signed disclosure form before signing.)")
    q.append("Was the car ever declared a total loss (אובדן להלכה) or did it suffer safety damage (נזק בטיחותי)? "
             "Any other accident or insurance claim? Was any panel replaced?")
    q.append("Is there any lien or pledge on the car? (not in open data; check it before paying)")
    q.append("Can you show the original vehicle licence in your name, the service invoices and the last test report?")
    q.append("Can I take the car to an inspection garage of my choice before deciding?")
    return q


def buyer_steps(p, today=None):
    s = [
        "Check the plate in the Israel Police service that shows whether a vehicle was reported stolen (by plate; it reflects only reports to the police).",
        "In person, check that the owner named on the vehicle licence is the person selling, and that the plate and "
        "chassis number on the licence match the car. A seller who is not the registered owner is treated as a "
        "dealer under the Used Vehicle Sales Law unless they prove otherwise (a first-degree relative selling is the exception).",
        "Do not pay a deposit before seeing the car, the licence and the seller's ID together.",
    ]
    v = p.get("vehicle") or {}
    lic = _date(v.get("licence_valid_until")) if v.get("licence_valid_until") else None
    if lic and lic < (today or dt.date.today()):
        s.append("Do not test-drive: driving a vehicle without a valid licence is an offence.")
    return s


def garage_checklist(p):
    v, h = p.get("vehicle") or {}, p.get("history") or {}
    c = []
    if v.get("vin"):
        c.append(f"Chassis number on the car matches the registry: {v['vin']}")
    if h.get("engine_number"):
        c.append(f"Engine number matches the registry: {h['engine_number']}")
    if v.get("tyre_front"):
        c.append(f"Tyre size against the registry: front {v.get('tyre_front')}, rear {v.get('tyre_rear')}")
    if h.get("km_at_last_test"):
        c.append(f"Odometer now against {h['km_at_last_test']} km at the last test ({v.get('last_test')})")
    if h.get("colour_changed") == 1:
        c.append("Paint: the history flags a colour change; ask for a paint-thickness check")
    if h.get("lpg_added") == 1:
        c.append("LPG system: installation and condition")
    if "חשמל" in (v.get("fuel") or ""):
        c.append("High-voltage battery and hybrid/electric system: state of health and fault scan")
    for r in p.get("recalls") or []:
        c.append(f"Open recall {r['id']} ({r['system']}): {r['description']}")
    c.append("Computer diagnostic (stored fault codes)")
    c.append("Chassis and structure: signs of a major repair (relevant to total loss or safety damage)")
    c.append("Ask the garage for its standard pre-purchase inspection and a written report")
    return c


def render(p, rows, lang="he", today=None):
    v = p.get("vehicle") or {}
    L = []
    L.append(f"# Ad vs registry: plate {p.get('plate')}")
    L.append("")
    L.append("Registry facts against the seller's claims. Not a vehicle appraisal: no price, no value and no "
             "opinion on the car's condition.")
    L.append("")
    L.append(f"Datasets with a record: {', '.join(p.get('found_in') or []) or 'none'}  |  fetched: {p.get('fetched_at', 'pasted by user')}")
    L.append("")
    L.append("## Status")
    for s in status_lines(p):
        L.append(f"- {s}")
    L.append("")
    L.append("## Vehicle profile (registry)")
    for k in ("make", "model", "trim", "year", "on_road", "last_test", "licence_valid_until", "ownership_now",
              "colour", "fuel", "vin"):
        if v.get(k) not in (None, ""):
            L.append(f"- {k}: {v[k]}")
    L.append("")
    L.append("## Ad claim vs record")
    L.append("")
    L.append("| Topic | Ad says | Record says | What it means for a buyer | Result |")
    L.append("|---|---|---|---|---|")
    for r in rows:
        topic = TOPIC_HE.get(r["topic"], r["topic"]) if lang == "he" else r["topic"]
        level = LEVEL_HE[r["level"]] if lang == "he" else r["level"]
        L.append(f"| {topic} | {r['ad']} | {r['record'] if r['record'] is not None else '-'} | {r['meaning']} | {level} |")
    if not rows:
        L.append("| - | no claims recognised in the ad text | - | read the ad by eye | - |")
    L.append("")
    if p.get("ownership_timeline"):
        L.append("## Ownership timeline (open data, active private vehicles from 2017)")
        for r in p["ownership_timeline"]:
            L.append(f"- {r['period']}: {r['type']}")
        L.append("")
    L.append("## Questions to ask the seller")
    for q in questions(p, rows):
        L.append(f"- {q}")
    L.append("")
    L.append("## Before you pay")
    for s in buyer_steps(p, today):
        L.append(f"- {s}")
    L.append("")
    L.append("## Bring to the inspection garage")
    for c in garage_checklist(p):
        L.append(f"- [ ] {c}")
    L.append("")
    L.append("## Not in open data")
    L.append("- Accident and insurance-claim history, total-loss or safety-damage status, liens and pledges, "
             "stolen status, recalls opened in the last six months, service history, and the car's value.")
    return "\n".join(L)


# ---------------------------------------------------------------- cli

def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    f = sub.add_parser("fetch")
    f.add_argument("plate")
    f.add_argument("--out")
    c = sub.add_parser("compare")
    c.add_argument("--profile", required=True)
    c.add_argument("--ad", required=True, help="path to a text file with the ad")
    c.add_argument("--lang", default="he", choices=["he", "en"])
    c.add_argument("--today", help="YYYY-MM-DD, for reproducible output")
    c.add_argument("--json", action="store_true", help="print the rows as JSON instead of markdown")
    k = sub.add_parser("check")
    k.add_argument("plate")
    k.add_argument("--ad", required=True)
    k.add_argument("--lang", default="he", choices=["he", "en"])
    k.add_argument("--save-profile")
    a = ap.parse_args(argv)

    if a.cmd == "fetch":
        prof = fetch(normalize_plate(a.plate))
        out = json.dumps(prof, ensure_ascii=False, indent=2)
        if a.out:
            open(a.out, "w", encoding="utf-8").write(out)
        print(out)
        return 0
    if a.cmd == "compare":
        prof = json.load(open(a.profile, encoding="utf-8"))
        ad = open(a.ad, encoding="utf-8").read()
        today = dt.date.fromisoformat(a.today) if a.today else None
    else:
        prof = fetch(normalize_plate(a.plate))
        if a.save_profile:
            open(a.save_profile, "w", encoding="utf-8").write(json.dumps(prof, ensure_ascii=False, indent=2))
        ad = open(a.ad, encoding="utf-8").read()
        today = None
    claims = parse_ad(ad)
    rows = compare(prof, claims, today)
    if getattr(a, "json", False):
        print(json.dumps({"claims": claims, "rows": rows}, ensure_ascii=False, indent=2))
    else:
        print(render(prof, rows, a.lang, today))
    return 0


if __name__ == "__main__":
    sys.exit(main())
