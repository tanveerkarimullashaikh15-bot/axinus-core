# AXINUS ADDON 8p - accessibility TIERS: Tier0 no model (toggles via Quick Settings, "pehla/doosra short/video" from the tree) -> Tier1 gpt-oss-20b on a COMPACT tree -> Tier2 vision (Flash-Lite by default, secret AX_VISION_MODEL = lite | flash | 3.6).
# Plus vision_ab: A/B timing of every Gemini vision model on the live screen.
_TS = globals().get("_TS") or {}
_ps_o = globals().get("_ps_o") or phone_step           # ax8o: stop, caps, gestures, settings guard, verify, blueprint, vision/text
def _items(screen):
    try: return json.loads(str(screen)).get("items", [])
    except Exception:
        out = []
        for m in re.finditer(r"\{[^{}]*\}", str(screen)):
            try: out.append(json.loads(m.group(0)))
            except Exception: pass
        return [o for o in out if "i" in o]
def _compact(screen):
    its = _items(screen); pk = _pkg(screen) if "_pkg" in globals() else ""
    if not its: return str(screen)
    L = ['"pkg":"%s"' % pk, "ITEMS index|text|x,y|flags C=clickable E=editable S=scrollable K=checked, then WxH, rc=row,col, st=state, r=id"]
    for it in its:
        f = ("C" if it.get("c") else "") + ("E" if it.get("e") else "") + ("S" if it.get("s") else "") + ("K" if it.get("k") else "")
        x = "%s|%s|%s,%s|%s" % (it.get("i"), it.get("t", ""), it.get("x", ""), it.get("y", ""), f)
        if it.get("w"): x += " %sx%s" % (it.get("w"), it.get("h"))
        for k in ("rc", "st", "r"):
            if it.get(k): x += " %s=%s" % (k, it.get(k))
        L.append(x)
    return "\n".join(L)
_TN = "\nTIER NOTE: ITEMS is the real accessibility tree. In done msg state the final result/state in Hinglish (e.g. 'Wi-Fi pehle se on tha'). If the wanted item is NOT in ITEMS and not reachable by scroll/back, answer fail with msg starting 'nahi mila:' so a vision model can look."
def _ph_llm(user):
    g = re.search(r"GOAL:\s*(.*)", user); head, _, sc = user.partition("SCREEN:\n")
    t, used = llm("phone", PH_SYS + "\n" + ui_guide_for(g.group(1) if g else "", sc) + _TN, head + "SCREEN:\n" + _compact(sc), mt=300, hedge=False, timeout=30)
    if "{" not in t: raise ValueError("no json")
    PH["last"] = used; return t
# ---------- Tier 0a: Quick Settings toggles
_TOG = {"wifi": (r"wi-?fi|wlan|वाई", "Wi-Fi"), "bluetooth": (r"bluetooth|ब्लूटूथ", "Bluetooth"), "data": (r"mobile data|cellular|\bdata\b", "Mobile data"), "torch": (r"torch|flash\s?light", "Torch"),
        "airplane": (r"airplane|aeroplane|flight mode", "Airplane mode"), "hotspot": (r"hotspot", "Hotspot"), "location": (r"location|\bgps\b", "Location"), "dnd": (r"do not disturb|\bdnd\b", "DND"), "rotate": (r"auto.?rotat", "Auto-rotate")}
_NOTOG = re.compile(r"(?i)connect|password|forget|saved|speed|share|name|available|list|kaun|which")
def _tog_goal(g):
    g = str(g).lower()
    if len(g.split()) > 14 or _NOTOG.search(g): return None
    for k, (rx, nm) in _TOG.items():
        if re.search(rx, g):
            on = re.search(r"\bon\b|chalu|start|enable|shuru|activate", g); off = re.search(r"\boff\b|band|bandh|disable|stop|deactivate", g)
            return k, nm, (True if on and not off else False if off and not on else None)
    return None
def _toggle(g, screen, T):
    tg = _tog_goal(g)
    if not tg or T.get("stage") == 9: return None
    k, nm, want = tg; st = T.get("stage", 0)
    if st == 0: T["stage"] = 1; T["tries"] = 0; return {"a": "qs"}
    if st == 3: m = T.pop("msg", "Ho gaya."); T["stage"] = 0; return {"a": "done", "msg": m}
    tile = None
    for it in _items(screen):
        if re.search(_TOG[k][0], str(it.get("t", "")).lower()) and (it.get("c") or it.get("k") or it.get("st")): tile = it; break
    def state(it):
        s = (str(it.get("st", "")) + " " + str(it.get("t", ""))).lower()
        if it.get("k") or re.search(r"\bon\b|\benabled\b", s): return True
        if re.search(r"\boff\b|\bdisabled\b", s): return False
        return None
    if st == 1:
        if not tile:
            T["tries"] = T.get("tries", 0) + 1
            if T["tries"] >= 3: T["stage"] = 9; return {"a": "back"}
            return {"a": "wait"}
        cur = state(tile); w = want if want is not None else (None if cur is None else not cur)
        if cur is not None and w is not None and cur == w:
            T["msg"] = "%s pehle se %s hai." % (nm, "on" if cur else "off"); T["stage"] = 3; return {"a": "back"}
        T["want"] = w; T["stage"] = 2; return {"a": "click", "i": tile.get("i")}
    if st == 2:
        cur = state(tile) if tile else None
        T["msg"] = "%s %s kar diya." % (nm, "on" if T.get("want") else "off") if (cur is None or cur == T.get("want")) else "%s ab bhi %s hai, shayad permission chahiye." % (nm, "on" if cur else "off")
        T["stage"] = 3; return {"a": "back"}
    return None
# ---------- Tier 0b: "pehla/doosra short|video" straight from the tree (no model), ads never
_ORD = [(r"pehl[ae]|first|1st", 1), (r"doosr[ae]|dusr[ae]|second|2nd", 2), (r"teesr[ae]|third|3rd", 3), (r"chauth[ae]|fourth|4th", 4), (r"paanchv|fifth|5th", 5)]
_AD = re.compile(r"(?i)sponsored|\bads?\b|advertis|learn more|install|shop now|visit (site|advertiser)|get offer")
def _ordinal(g, screen, hist):
    if "sel:" in str(hist) or "youtube" not in _pkg(screen): return None
    g = str(g).lower(); n = next((v for rx, v in _ORD if re.search(r"\b(" + rx + r")\b", g)), None)
    typ = "short" if re.search(r"\b(shorts?)\b", g) else "video" if re.search(r"\b(videos?|vedio|result)\b", g) else None
    if not n or not typ: return None
    c = []
    for it in _items(screen):
        t = str(it.get("t", "")); 
        if not it.get("c") or _AD.search(t): continue
        portrait = it.get("w") and it.get("h") and it["h"] > it["w"] * 1.25 and 120 < it.get("y", 0) < 940
        isshort = bool(re.search(r"(?i)\bshorts?\b|play short", t)) or bool(portrait and it.get("w", 999) < 450)
        isvid = bool(re.search(r"(?i)\d+\s*(minute|second|hour)s?|play video|\bviews?\b|watching", t)) and not isshort
        if (typ == "short" and isshort) or (typ == "video" and isvid): c.append(it)
    c.sort(key=lambda i: (round(i.get("y", 0) / 120), i.get("x", 0)))
    return {"a": "click", "i": c[n - 1].get("i"), "why": "sel:" + typ} if len(c) >= n else None
_NEEDV = re.compile(r"(?i)\bicon\b|logo|photo|image|picture|colou?r|rang|screen\s*wal|dikh\s*(raha|rahi|rha)|ye\s*wala|is\s*wal[ae]")
_NOESC = re.compile(r"(?i)ruk gaya|ruk\b|settings khul|screen badli nahi|itne steps|stop")
def phone_step(goal, screen, hist, shot=None):
    if PHONE["stop"]: return J({"a": "fail", "msg": "Ruk gaya, Sir."})
    g = str(goal); key = g[:120]; now = time.time(); T = _TS.get(key)
    if not T or now - T.get("t", 0) > 90: T = {"t": now}
    T["t"] = now; _TS[key] = T
    if len(_TS) > 40: _TS.clear(); _TS[key] = T
    r = _toggle(g, screen, T)
    if r: return J(r)
    r = _ordinal(g, screen, hist)
    if r: return J(r)
    vis = T.get("esc") or _NEEDV.search(g)
    if not vis or shot is None or str(shot) == "NOSHOT":
        out = _unJ(_ps_o(goal, screen, hist, None))                      # Tier 1: gpt-oss-20b, compact tree
        if shot is None or str(shot) == "NOSHOT": return J(out)
        if out.get("a") == "fail" and not _NOESC.search(str(out.get("msg", ""))):
            T["esc"] = 1
            if str(shot): return _ps_o(goal, screen, hist, shot)         # Tier 2 right away, we already hold a screenshot
            return J({"a": "need_shot"})
        return J(out)
    if not str(shot): return J({"a": "need_shot"})
    return _ps_o(goal, screen, hist, shot)                               # Tier 2: vision
ADDON_API["phone_step"] = phone_step
try: API["phone_step"] = phone_step
except Exception: pass
# ---------- vision A/B on the live screen
def vision_ab(question: str = "Is screen par pehla short kaun sa hai? Uska centre x,y (0-1000) aur kyun, ek line me."):
    """Benchmark: send the live phone screenshot to every Gemini vision model and compare time + answer."""
    from google.genai import types
    b, res = _shot()
    if not b: return "Error: " + str(res)
    rows = []
    for m in list(dict.fromkeys(GEMINI_MODELS)):
        t0 = time.time()
        try:
            r = _gen(m, [types.Part.from_bytes(data=b, mime_type="image/jpeg"), question + " Jawab chhota, Hinglish me."], "low"); a = (r.text or "").strip().replace("\\n", " ")[:160]
        except Exception as e: a = "ERR " + str(e)[:80]
        rows.append("%s | %.1fs | %s" % (m, time.time() - t0, a))
    return "VISION A/B (same screenshot):\\n" + "\\n".join(rows)
try: reg_tool(vision_ab, "Developer benchmark: compare Gemini vision models (time + answer) on the current phone screen", "eyes")
except Exception as e: print("[ax8p] reg", e)
ADDON_API["vision_ab"] = API["vision_ab"] = vision_ab
print("✅ ax8p tiers OK (toggles QS, ordinal tree select, compact tree -> gpt-oss-20b, vision on escalation; AX_VISION_MODEL=%s)" % (str((sec("AX_VISION_MODEL") if "sec" in globals() else "") or "lite")))
try: APP_UI["youtube"] += "\nHOME FEED TYPES: (1) ADS = labelled Sponsored/Ad with Learn more/Install/Visit: NEVER tap. (2) Shorts shelf = a row/grid under a 'Shorts' heading of TALL (portrait) thumbnails. (3) Videos = WIDE (landscape) thumbnails with a duration like 12:34 and view counts. 'short' means ONLY Shorts shelf items; 'video' means ONLY wide thumbnails. Order = left-to-right, then top-to-bottom."
except Exception: pass
