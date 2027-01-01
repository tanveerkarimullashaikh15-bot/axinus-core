# AXINUS ADDON 8r(yt) - geometry-based "pehla/doosra short|video" (Shorts shelf = 2x2, ads = square/Sponsored, videos = wide), pause/play. (Guide text, tab positions, skip-ad live in ax8r_blueprints.py.)
_ASP = 2.2   # phone height/width (Vivo Y35 1080x2408 ~ 2.23); the tree gives w,h in 0-1000 of each axis
def _asp(screen):
    try:
        j = json.loads(str(screen)); W = j.get("W") or j.get("sw"); H = j.get("H") or j.get("sh")
        if W and H: return float(H) / float(W)
    except Exception: pass
    return _ASP
def _shape(it, asp):
    w, h = it.get("w"), it.get("h")
    if not w or not h: return None
    r = (float(h) / float(w)) * asp
    return "tall" if r >= 1.3 else "wide" if r <= 0.8 else "square"
def _ordinal(g, screen, hist):
    if "sel:" in str(hist) or "youtube" not in _pkg(screen): return None
    g = str(g).lower(); n = next((v for rx, v in _ORD if re.search(r"\b(" + rx + r")\b", g)), None)
    typ = "short" if re.search(r"\b(shorts?)\b", g) else "video" if re.search(r"\b(videos?|vedio|result)\b", g) else None
    if not n or not typ: return None
    asp = _asp(screen); c = []; seen = set()
    for it in _items(screen):
        t = str(it.get("t", ""))
        if not it.get("c") or _AD.search(t) or not (120 < it.get("y", 0) < 930): continue
        if float(it.get("h", 0) or 0) > 700: continue                      # whole-page containers
        key = (round(it.get("x", 0) / 40), round(it.get("y", 0) / 40))
        if key in seen: continue
        sh = _shape(it, asp); txt_short = bool(re.search(r"(?i)\bshorts?\b|play short", t)); txt_vid = bool(re.search(r"(?i)\d+\s*(minute|second|hour)s?|\bviews?\b|watching|play video", t))
        if typ == "short": ok = txt_short or sh == "tall"
        else: ok = (sh == "wide" or (sh is None and txt_vid)) and not txt_short
        if sh == "square" and not txt_short: ok = False                      # squares = ads
        if ok: seen.add(key); c.append(it)
    c.sort(key=lambda i: i.get("y", 0)); rows = []
    for it in c:                                                              # rows by y, then left to right
        if rows and abs(it.get("y", 0) - rows[-1][0].get("y", 0)) < 80: rows[-1].append(it)
        else: rows.append([it])
    c = [x for r in rows for x in sorted(r, key=lambda i: i.get("x", 0))]
    print("[ytbp] ordinal", typ, n, "cands", len(c))
    return {"a": "click", "i": c[n - 1].get("i"), "why": "sel:" + typ} if len(c) >= n else None
# ---------- vision for play-by-title / skip ad / pause (owner wants the screenshot to verify)
try: _NEEDV = re.compile(_NEEDV.pattern + r"|(play|chala|chalao|lagao|chalu|dekh)\b.*\b(video|title|episode)|skip ad|\bpause\b", re.I)
except Exception as e: print("[ax8r] needv", e)
# ---------- deterministic YouTube helpers in front of the model
_ps_yt = globals().get("_ps_yt") or phone_step
_YT = {}
_PAUSEG = re.compile(r"(?i)^\W*(please\s+)?(video\s+|short\s+|isse\s+|ise\s+)?(pause|resume|play\s*/?\s*pause|roko|rok do|pause kar\w*|resume kar\w*|play kar do|chala do)\b")
def phone_step(goal, screen, hist, shot=None):
    g = str(goal)
    try:
        if "youtube" in _pkg(screen) and not PHONE["stop"]:
            key = g[:100]; now = time.time(); T = _YT.get(key)
            if not T or now - T["t"] > 90: T = {"t": now, "ps": 0}
            T["t"] = now; _YT[key] = T
            if len(_YT) > 30: _YT.clear(); _YT[key] = T
            its = _items(screen)
            if _PAUSEG.search(g) and not re.search(r"(?i)\b(search|dhund|open)\b", g):
                txt = " ".join(str(i.get("t", "")).lower() for i in its); shorts = "remix" in txt and "like this video" in txt
                if T["ps"] == 0:
                    T["ps"] = 1
                    if shorts: T["ps"] = 9; return J({"a": "tap", "x": 500, "y": 450, "why": "ytbp:short tap=pause/play"})
                    btn = next((i for i in its if i.get("c") and re.search(r"(?i)^(pause|play)( video)?$|^(pause|play) (video|button)", str(i.get("t", "")).strip())), None)
                    if btn: T["ps"] = 2; return J({"a": "click", "i": btn.get("i"), "why": "ytbp:pause btn"})
                    return J({"a": "tap", "x": 500, "y": 170, "why": "ytbp:tap video -> centre icon"})
                if T["ps"] == 1:
                    btn = next((i for i in its if i.get("c") and re.search(r"(?i)^(pause|play)( video)?$|^(pause|play) (video|button)", str(i.get("t", "")).strip())), None)
                    T["ps"] = 2
                    if btn: return J({"a": "click", "i": btn.get("i"), "why": "ytbp:pause btn"})
                    return J({"a": "tap", "x": 500, "y": 170, "why": "ytbp:centre icon (blind)"})
                if T["ps"] in (2, 9): T["ps"] = 0; return J({"a": "done", "msg": "Pause/play ho gaya."})
    except Exception as e: print("[ax8r] yt step", str(e)[:100])
    return _ps_yt(goal, screen, hist, shot)
ADDON_API["phone_step"] = phone_step
try: API["phone_step"] = phone_step
except Exception: pass
print("✅ ax8r YouTube blueprint OK (2x2 shorts shelf, ads=square, skip ad, pause/play, vision for titles)")
