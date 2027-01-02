# AXINUS ADDON 8q - fixes from the 2026-12-31 phone test:
# (1) vision_ab reachable by the brain, (2) stop after a Short/video started playing (no stray taps), (3) "search X in WhatsApp/Instagram..." stays INSIDE the app (not Google),
# (4) Bluetooth CONNECT-device guide, (5) deterministic fast path (no brain/quota/history replay) for toggles, "pehla/doosra short|video", in-app search,
# (6) brain rule: act only on the latest message, never replay/summarise old tool calls.
try: _CORE_T.add("vision_ab")
except Exception as e: print("[ax8q] core tools", e)
_INAPP = {"whatsapp": r"whats ?app|\bwa\b", "instagram": r"insta(gram)?", "gmail": r"gmail", "telegram": r"telegram", "playstore": r"play ?store", "maps": r"\bmaps?\b", "contacts": r"contacts?", "facebook": r"facebook", "snapchat": r"snapchat"}
_INNAME = {"whatsapp": "WhatsApp", "instagram": "Instagram", "gmail": "Gmail", "telegram": "Telegram", "playstore": "Play Store", "maps": "Google Maps", "contacts": "Contacts", "facebook": "Facebook", "snapchat": "Snapchat"}
def _inapp_of(task):
    t = str(task).lower()
    if re.search(r"\b(google|chrome|browser)\b", t) and not re.search(r"(?i)\b(in|on|me|mein|par|pe)\s+(whats ?app|insta)", t): return None
    for k, rx in _INAPP.items():
        if re.search(rx, t): return k
    return None
def _inapp_goal(app, q):
    return ("Stay INSIDE the %s app (never Google/Chrome). Search for '%s': if no text box is visible, FIRST tap the Search icon / magnifier / search bar at the top, THEN type the text and look at the results. Do not send, call or press anything else. Done when results are showing." % (_INNAME[app], q))
_pd_q = globals().get("_pd_q") or phone_do
def phone_do(action: str, target: str = "", text: str = ""):
    a = str(action).lower().strip(); app = _inapp_of(_AG.get("task", "")) if "_AG" in globals() else None
    if a in ("web_search", "youtube_search") and app and not (a == "youtube_search" and re.search(r"(?i)youtube|\byt\b", _AG.get("task", ""))):
        return _submit(_inapp_goal(app, target))
    return _pd_q(action, target, text)
phone_do.__doc__ = _pd_q.__doc__
try: reg_tool(phone_do, DESC.get("phone_do", "phone actions"), TG.get("phone_do", "phone"))
except Exception as e: print("[ax8q] re-register phone_do", e)
# ---------- guides
try:
    APP_UI["whatsapp"] += "\nWHATSAPP SEARCH: the search is a magnifier icon (desc 'Search') or a 'Ask Meta AI or Search' bar at the top. There is NO text box until you CLICK it; click it first, then type."
    APP_UI["settings"] += "\nBLUETOOTH CONNECT (device name given, maybe only the start of the name): go to Settings > Bluetooth (turn it on if off). In 'Paired devices' or 'Available devices' tap the device whose name STARTS WITH the given name (ignore case). If not listed: tap Scan/Refresh/'Pair new device', wait, check again, scroll. After tapping wait and read the screen; done ONLY when it says Connected (or a pairing prompt appeared: say so). If the watch is not visible say: watch pairing mode me nahi hai."
except Exception as e: print("[ax8q] guides", e)
# ---------- stop once the clip is playing
_ps_q = globals().get("_ps_q") or phone_step
_PLAYG = re.compile(r"(?i)\b(play|chala|chalao|lagao|chalu|dekhna|dekho|start)\b"); _PLAYX = re.compile(r"(?i)\b(like|comment|share|subscribe|description|save|download|follow|search|dhund|dislike)\b")
_CUES = ["like this video", "dislike this video", "comment", "share", "remix", "minimize", "fullscreen", "full screen", "subscribe"]
def _playing(screen):
    if "youtube" not in _pkg(screen): return False
    txt = " ".join(str(i.get("t", "")).lower() for i in _items(screen))
    return sum(1 for c in _CUES if c in txt) >= 2
def phone_step(goal, screen, hist, shot=None):
    g = str(goal)
    try:
        if _PLAYG.search(g) and not _PLAYX.search(g) and re.search(r"(?i)short|video|vedio", g) and re.search(r'"a"\s*:\s*"(click|tap)"|sel:', str(hist)) and _playing(screen):
            return J({"a": "done", "msg": "Chal raha hai, Sir."})
    except Exception as e: print("[ax8q] playing check", str(e)[:80])
    return _ps_q(goal, screen, hist, shot)
ADDON_API["phone_step"] = phone_step
try: API["phone_step"] = phone_step
except Exception: pass
# ---------- deterministic fast path (skips the brain: no quota, no old-history replay, faster)
_ask_q = globals().get("_ask_q") or ask
_PLAYV = re.compile(r"(?i)\b(play|chala|chalao|lagao|chalu|open|kholo|dikha)\b"); _SRCHW = re.compile(r"(?i)search|dhund|find|\bka\b|\bki\b|\bof\b|about|episode|gaana|song")
def _fast_phone(task):
    t = _fclean(task); low = t.lower()
    if len(t.split()) > 12: return None
    tg = _tog_goal(low)
    if tg and tg[2] is not None and len(low.split()) <= 7: return "Turn " + ("on" if tg[2] else "off") + " " + tg[1]
    if _PLAYV.search(low) and re.search(r"\b(shorts?|videos?)\b", low) and not _SRCHW.search(low):
        if any(re.search(r"\b(" + rx + r")\b", low) for rx, _ in _ORD) or re.search(r"\b(that|this|ye|yeh|wo|woh|is|iss)\b.*\bshorts?\b", low):
            return "SCREEN-ONLY goal (do NOT search, work on what is visible now): " + t
    m = re.match(r"(?:search(?: for)?|dhundo)\s+['\"]?(.+?)['\"]?\s+(?:in|on|inside)\s+(.+)$", low) or re.match(r"(.+?)\s+(?:me|mein|par|pe)\s+(.+?)\s+(?:search karo|search kar|dhundo|search)$", low)
    if m:
        a1, a2 = m.group(1), m.group(2)
        if re.match(r"search|dhund", low): q, ap = a1, _inapp_of(a2)
        else: q, ap = a2, _inapp_of(a1)
        if ap: return _inapp_goal(ap, q)
    return None
def ask(task):
    try:
        g = _fast_phone(task)
        if g:
            _AG["task"] = str(task)[:600]; JOB["links"] = []; print("[fast8q]", g[:90])
            _preempt()
            res = _submit(g)
            res = str(res).replace("Done: ", "", 1).replace("Not completed: ", "Nahi hua, Sir: ", 1)
            try: remember_turn(task, res)
            except Exception: pass
            return res
    except Exception as e: print("[ax8q] fast path err", str(e)[:100])
    return _ask_q(task)
# ---------- brain rule
def _latest_rule(task):
    return "\nLATEST-MESSAGE RULE: act ONLY on the user's newest message. Never redo, repeat, or summarise earlier requests/tool calls, and never print tables of past actions, unless the user explicitly asks for that. For a short PHONE command ONLY (open, scroll, tap, back, home, type, volume), call phone_do once and reply in one short line; for every other tool show its result fully. If they point at something ON SCREEN ('pehla/doosra short', 'ye wala') never ask for confirmation: just do it."
try:
    if not any(getattr(h, "__name__", "") == "_latest_rule" for h in SYS_HOOKS): SYS_HOOKS.append(_latest_rule)
except Exception as e: print("[ax8q] hook", e)
print("✅ ax8q fixes OK (vision_ab tool, stop-when-playing, in-app search, BT connect guide, fast path, latest-message rule)")
