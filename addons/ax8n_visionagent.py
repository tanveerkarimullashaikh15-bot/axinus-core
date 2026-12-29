# AXINUS ADDON 8n - Atlas-style accessibility: BLUEPRINT first (no model) -> screenshot + Flash-Lite sees AND decides (one call, with "expect") -> verify next step.
# Fallback if Flash-Lite fails / old app / no screenshot: previous text path (gpt-oss-20b).
BP = {  # app pkg fragment -> [(goal regex, tree texts to look for, fallback (x,y) 0-1000, name)]
 "youtube": [(r"profile|you tab|mera account|my account|your channel|watch later|history|downloads", ["You"], (900, 965), "you"),
             (r"\bshorts?\b.*(kholo|open|jao|tab)|(kholo|open|jao).*\bshorts?\b", ["Shorts"], (300, 965), "shorts"),
             (r"subscriptions?", ["Subscriptions"], (700, 965), "subs"),
             (r"upload|create|\bplus\b|\+|video bana", ["Create"], (500, 965), "create")],
 "whatsapp": [(r"calls? tab|call history", ["Calls"], (880, 940), "calls"), (r"status|updates tab", ["Updates"], (370, 940), "updates"), (r"communit", ["Communities"], (620, 940), "comm")],
}
_VR = """
VISION MODE: you also get the real SCREENSHOT of the phone. Look at it first. Icons without text (e.g. profile picture, + button, 3 dots) are visible in the screenshot: give tap x,y (0-1000, centre of the icon) when the tree has no matching item.
Add key "expect" to your JSON: what screen/element should be visible after your action (max 12 words).
Check RECENT: if the last action's expect does NOT match the current screenshot, say in key "why" what went wrong and choose a DIFFERENT action (never repeat the same failing action). If unsure what a screen is, scroll or go back; never guess. Only say done when the screenshot shows the goal achieved."""
_vsig = globals().get("_vsig") or {}
_ps8m = globals().get("_ps8m") or phone_step
def _bp(goal, screen, hist):
    try:
        if "bp:" in str(hist): return None
        sj = json.loads(str(screen)); pkg = str(sj.get("pkg", "")).lower(); g = str(goal).lower()
        for k, rules in BP.items():
            if k not in pkg: continue
            for rx, texts, xy, nm in rules:
                if not re.search(rx, g): continue
                for it in sj.get("items", []):
                    t = str(it.get("t", "")).strip().lower()
                    if t and any(t == x.lower() for x in texts) and it.get("c") and float(it.get("y", 1000)) > 700: return {"a": "click", "i": it.get("i"), "why": "bp:" + nm}
                return {"a": "tap", "x": xy[0], "y": xy[1], "why": "bp:" + nm}
    except Exception: pass
    return None
def _vis_decide(goal, screen, hist, shot):
    from google.genai import types
    ms = [m for m in GEMINI_MODELS if "lite" in m]
    if not ms: raise RuntimeError("flash-lite nahi")
    txt = PH_SYS + "\n" + ui_guide_for(goal, screen) + _VR + "\n\nGOAL: " + str(goal)[:300] + "\nRECENT:\n" + str(hist)[-1100:] + "\nSCREEN:\n" + str(screen)[:7000]
    r = client.models.generate_content(model=ms[0], contents=[types.Part.from_bytes(data=base64.b64decode(shot), mime_type="image/jpeg"), txt])
    raw = (r.text or ""); _meter(("gemini", ms[0]))
    m = re.search(r"\{.*\}", raw, re.S); a = json.loads(m.group(0)) if m else None
    if not isinstance(a, dict) or a.get("a") not in ("open", "click", "tap", "type", "scroll", "back", "home", "wait", "done", "fail"): raise ValueError("bad action: " + raw[:80])
    return a, ms[0]
_SIMPLE = [("scroll", r"^\W*(please\s+)?(scroll|neeche|niche|upar|ooper)\b[^.]{0,30}$"), ("back", r"^\W*(back|peeche|wapas)\b[^.]{0,20}$"), ("home", r"^\W*(home|ghar)\b[^.]{0,20}$")]
_KEEP = re.compile(r"(?i)keep|lagatar|continuous|jab tak|until|roz|baar baar|repeat|\bto the (end|bottom|top)\b|last tak|end tak")
def _single_done(goal, hist):
    """one-gesture goals (scroll / back / home): do it ONCE (or N times if the goal says N), then done. No endless scrolling."""
    g = str(goal).strip().lower()
    if _KEEP.search(g): return None
    for act, rx in _SIMPLE:
        if re.search(rx, g):
            n = re.search(r"\b(\d{1,2})\b", g); need = min(int(n.group(1)), 10) if n else 1
            hh = re.sub(r"\s", "", str(hist))
            if hh.count('"a":"%s"' % act) + hh.count("'a':'%s'" % act) >= need: return {"a": "done", "msg": "Ho gaya."}
    return None
def phone_step(goal, screen, hist, shot=None):
    if PHONE["stop"]: return J({"a": "fail", "msg": "Sir, phone control rok diya."})
    d = _single_done(goal, hist)
    if d: return J(d)
    a = _bp(goal, screen, hist)
    if a: return J(a)
    if shot is None or str(shot) == "NOSHOT": return _ps8m(goal, screen, hist)      # old app / screenshot unavailable
    if not str(shot): return J({"a": "need_shot"})
    try:
        g = str(goal)[:120]; sg = hashlib.md5(str(screen)[:9500].encode()).hexdigest()
        if _vsig.get(g) == sg and str(hist).strip(): hist = str(hist) + "\n[STUCK: screen did not change after the last action. Do NOT repeat it.]"
        _vsig[g] = sg
        if len(_vsig) > 30: _vsig.clear()
    except Exception: pass
    with Stage("phone", "Phone step (dekh ke)", "gemini lite") as st:
        try:
            a, mid = _vis_decide(goal, screen, hist, shot); PH["last"] = "gemini:" + mid; return J(a)
        except Exception as e:
            print("[visionagent] fallback to text path:", str(e)[:100]); st.fail = True
    return _ps8m(goal, screen, hist)
ADDON_API["phone_step"] = phone_step
try: API["phone_step"] = phone_step
except Exception: pass
print("✅ ax8n vision agent OK (blueprint -> screenshot+Flash-Lite -> verify; fallback gpt-oss-20b)")
