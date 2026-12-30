# AXINUS ADDON 8o - Atlas-style accessibility agent v2:
# hard STOP, intent router (gesture / screen-only / normal), step limits, settings guard, Set-of-Mark numbers on the screenshot, verify (screen must change), screen-only goals never use search shortcuts.
import io as _io_o, hashlib as _hl_o
_AG = globals().get("_AG") or {"steps": {}, "task": ""}
_ps_vis = globals().get("_ps_vis") or phone_step          # ax8n: blueprint + need_shot protocol (kept as base)
# ---------- remember the user's original sentence (phone_do needs it to know "screen wala" goals)
_ask_o = globals().get("_ask_o") or ask
def ask(task):
    try: _AG["task"] = str(task)[:600]
    except Exception: pass
    return _ask_o(task)
_SCREENREF = re.compile(r"(?i)\b(screen|dikh\s*(raha|rahi|rha)|abhi\s+(jo|screen)|current|ye\s*wala|yeh\s*wala|is\s*wal[ae]|pehl[ae]|first|1st|doosr[ae]|second|2nd|teesr[ae]|third|3rd|upar\s*wal[ae]|neeche\s*wal[ae]|iss?\s*page)\b")
_pd_orig = globals().get("_pd_orig") or phone_do
def phone_do(action: str, target: str = "", text: str = ""):
    a = str(action).lower().strip()
    if a in ("youtube_search", "web_search") and _SCREENREF.search(_AG.get("task", "")):
        # the user pointed at what is ON SCREEN: do not search, let the screen-reading agent act
        return _submit("SCREEN-ONLY goal (do NOT search, work on what is visible now): " + _AG["task"])
    return _pd_orig(action, target, text)
phone_do.__doc__ = _pd_orig.__doc__
try: reg_tool(phone_do, DESC.get("phone_do", "phone actions"), TG.get("phone_do", "phone"))
except Exception as e: print("[ax8o] re-register phone_do", e)
def _unJ(x):
    d = getattr(x, 'data', None)
    return d if isinstance(d, dict) else json.loads(x)
# ---------- router
_NOGEST = re.compile(r"(?i)dhoond|dhund|find|search|until|jab\s*tak|milne\s*tak|\bthen\b|phir|uske\s*baad|play|chala|open|khol")
_KEEPG = re.compile(r"(?i)lagatar|keep|continuous|baar\s*baar|repeat|end\s*tak|last\s*tak|bottom|neeche\s*tak")
def _kind(goal):
    g = str(goal).strip().lower(); w = len(g.split())
    if w <= 14 and not _NOGEST.search(g):
        if re.search(r"\b(scroll|neeche|niche|upar|ooper|swipe)\b", g): return "scroll"
        if re.search(r"^\W*(please\s+)?(go\s+)?(back|peeche|wapas)\b", g) or re.search(r"\bgo back\b", g): return "back"
        if re.search(r"^\W*(please\s+)?(go\s+)?(home|ghar)\b", g): return "home"
    if re.search(r"SCREEN-ONLY", str(goal)) or _SCREENREF.search(g): return "screen"
    return "normal"
def _count(goal):
    g = str(goal).lower(); n = re.search(r"\b(\d{1,2})\b", g)
    if n: return min(int(n.group(1)), 10)
    for w, v in (("twice", 2), ("do baar", 2), ("2 baar", 2), ("thrice", 3), ("teen baar", 3)):
        if w in g: return v
    return 10 if _KEEPG.search(g) else 1
_SETW = re.compile(r"(?i)setting|wifi|wi-fi|bluetooth|brightness|battery|permission|accessibility|volume|sound|display|storage|notification|location|data|hotspot")
def _pkg(screen):
    try: return str(json.loads(str(screen)).get("pkg", "")).lower()
    except Exception: return ""
def _sig(screen):
    try:
        j = json.loads(str(screen)); return _hl_o.md5((str(j.get("pkg")) + "|".join(str(i.get("t", "")) for i in j.get("items", []))).encode()).hexdigest()[:12]
    except Exception: return ""
# ---------- Set-of-Mark: numbers = item index in SCREEN, plus 0-1000 rulers for things the tree does not list
def _overlay(shot, screen):
    from PIL import Image, ImageDraw, ImageFont
    im = Image.open(_io_o.BytesIO(base64.b64decode(shot))).convert("RGB"); W, H = im.size; d = ImageDraw.Draw(im)
    try: f = ImageFont.load_default(size=15)
    except Exception: f = None
    placed = []
    for it in (json.loads(str(screen)).get("items", []))[:120]:
        if not (it.get("c") or it.get("e")) or "x" not in it: continue
        cx, cy = int(it["x"] * W / 1000), int(it["y"] * H / 1000)
        if any(abs(cx - a) < 24 and abs(cy - b) < 24 for a, b in placed): continue
        placed.append((cx, cy)); r = 12
        d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=(220, 30, 30), outline=(255, 255, 255))
        s = str(it.get("i")); d.text((cx - 4 * len(s), cy - 8), s, fill=(255, 255, 255), font=f)
    for v in range(0, 1001, 100):
        x, y = int(v * W / 1000), int(v * H / 1000)
        d.line([(x, 0), (x, 10)], fill=(255, 235, 0)); d.text((min(x + 2, W - 30), 10), str(v), fill=(255, 235, 0), font=f)
        d.line([(0, y), (10, y)], fill=(255, 235, 0)); d.text((12, min(y, H - 18)), str(v), fill=(255, 235, 0), font=f)
    b = _io_o.BytesIO(); im.save(b, "JPEG", quality=72); return b.getvalue()
_SOM = """
SET-OF-MARK: red numbered circles on the screenshot = the item index N of a clickable item in SCREEN. To press one, answer {"a":"click","i":N} with that exact number. Yellow rulers on the top/left edge show 0-1000 coordinates: for something without a circle (a video thumbnail, an icon) answer {"a":"tap","x":X,"y":Y} read from the rulers, at the CENTRE of that thing.
ORDER RULE: items in a grid/list count left-to-right, then top-to-bottom: the top-left one is the 1st. "pehla / first" = the first item of the main content, not a tab or a menu.
If the goal says 'this/screen wala/jo dikh raha hai', NEVER search: act on what is visible. If the item is not visible, scroll once, else fail with the reason."""
def _vis_model():
    k = str((sec("AX_VISION_MODEL") if "sec" in globals() else os.environ.get("AX_VISION_MODEL", "")) or "lite").lower()
    G = list(GEMINI_MODELS)
    if k.startswith("3.6"): r = [m for m in G if "3.6" in m]
    elif k == "flash": r = [m for m in G if "3.5" in m and "lite" not in m]
    else: r = [m for m in G if "lite" in m]
    return r or [m for m in G if "lite" in m]
def _gen(model, parts, level="low"):
    from google.genai import types
    try:
        return client.models.generate_content(model=model, contents=parts, config=types.GenerateContentConfig(thinking_config=types.ThinkingConfig(thinking_level=level)))
    except Exception as e:
        if re.search(r"(?i)thinking|level|unknown|invalid", str(e)): return client.models.generate_content(model=model, contents=parts)
        raise
def _vis2(goal, screen, hist, shot, level):
    from google.genai import types
    ms = _vis_model()
    if not ms: raise RuntimeError("vision model nahi mila")
    img = _overlay(shot, screen)
    txt = PH_SYS + "\n" + ui_guide_for(goal, screen) + _VR + _SOM + "\n\nGOAL: " + str(goal)[:300] + "\nRECENT:\n" + str(hist)[-1100:] + "\nSCREEN:\n" + str(screen)[:7000]
    r = _gen(ms[0], [types.Part.from_bytes(data=img, mime_type="image/jpeg"), txt], level); _meter(("gemini", ms[0]))
    m = re.search(r"\{.*\}", (r.text or ""), re.S); a = json.loads(m.group(0)) if m else None
    if not isinstance(a, dict) or a.get("a") not in ("open", "click", "tap", "type", "scroll", "back", "home", "wait", "done", "fail"): raise ValueError("bad action: " + str(r.text)[:80])
    return a, ms[0]
# ---------- the step function the Android app calls
def phone_step(goal, screen, hist, shot=None):
    if PHONE["stop"]: return J({"a": "fail", "msg": "Ruk gaya, Sir."})
    g = str(goal); key = g[:120]; now = time.time()
    st = _AG["steps"].get(key)
    if not st or now - st["t"] > 90: st = {"n": 0, "acts": 0, "sig": "", "last": "", "same": 0, "t": now}
    _AG["steps"][key] = st; st["n"] += 1; st["t"] = now
    if len(_AG["steps"]) > 40: _AG["steps"].clear(); _AG["steps"][key] = st
    kind = _kind(g); need = _count(g) if kind == "scroll" else 1
    cap = {"scroll": need + 1, "back": 2, "home": 2}.get(kind, 12)
    if st["n"] > cap: return J({"a": "done", "msg": "Ho gaya." if kind in ("scroll", "back", "home") else "Itne steps me nahi hua, ruk gaya. Screen par dekhke dobara bolo."})
    # gestures: no model, exactly N actions
    if kind in ("scroll", "back", "home"):
        if st["acts"] >= need: return J({"a": "done", "msg": "Ho gaya."})
        st["acts"] += 1
        if kind == "scroll": return J({"a": "scroll", "d": "up" if re.search(r"(?i)\b(up|upar|ooper)\b", g) else "down"})
        return J({"a": kind})
    # settings guard: never wander into Settings unless the goal is about settings
    if "settings" in _pkg(screen) and not _SETW.search(g): return J({"a": "back"}) if st["n"] < 3 else J({"a": "fail", "msg": "Settings khul gayi thi, command me nahi tha, ruk gaya."})
    # verify: same screen after a click/tap/type = the action did not work
    sg = _sig(screen)
    if st["last"] in ("click", "tap", "type") and sg and sg == st["sig"]:
        st["same"] += 1
        if st["same"] >= 2: return J({"a": "fail", "msg": "Screen badli nahi, kuch dabaya par asar nahi hua. Ruk gaya."})
        hist = str(hist) + "\n[VERIFY FAILED: screen did not change after the last action. Choose a DIFFERENT item or tap x,y; do not repeat it.]"
    else: st["same"] = 0
    st["sig"] = sg
    out = None
    if kind != "screen": out = _bp(goal, screen, hist)       # blueprint shortcuts only for non screen-pointing goals
    if out is None:
        if shot is None or str(shot) == "NOSHOT": out = _unJ(_ps8m(goal, screen, hist))
        elif not str(shot): return J({"a": "need_shot"})
        else:
            lvl = "medium" if (kind == "screen" or st["same"] or st["n"] > 3) else "low"
            with Stage("phone", "Phone step (dekh ke)", "gemini lite") as sg_:
                try: out, mid = _vis2(goal, screen, hist, shot, lvl); PH["last"] = "gemini:" + mid
                except Exception as e:
                    print("[agent] vision fail -> text path:", str(e)[:100]); sg_.fail = True; out = _unJ(_ps8m(goal, screen, hist))
    if PHONE["stop"]: return J({"a": "fail", "msg": "Ruk gaya, Sir."})
    if out.get("a") == "open" and "setting" in str(out.get("app", "")).lower() and not _SETW.search(g): out = {"a": "fail", "msg": "Settings kholne ko nahi kaha tha."}
    st["last"] = str(out.get("a", ""))
    return J(out)
_stop_o = globals().get("_stop_o") or phone_stop
def phone_stop():
    _AG["steps"].clear(); return _stop_o()
ADDON_API["phone_step"] = phone_step; ADDON_API["phone_stop"] = phone_stop
try: API["phone_step"] = phone_step; API["phone_stop"] = phone_stop
except Exception: pass
try: reg_tool(phone_stop, DESC.get("phone_stop", "Stop phone control now"), TG.get("phone_stop", "phone"))
except Exception: pass
print("✅ ax8o agent v2 OK (stop, router, limits, set-of-mark, verify)")
