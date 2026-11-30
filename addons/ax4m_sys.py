# Phone system tools (need the new APK): quick settings, volume, torch, toggles, clipboard, notifications (read + reply), screen read-aloud.
# PRIVACY: notification/screen text is summarised only with the private chain (role "fast"), never with NVIDIA.
_SYS_OK = {"notifications": "notification shade", "quick_settings": "quick settings", "screenshot": "screenshot", "lock": "lock screen", "power": "power menu", "recents": "recent apps"}
def phone_system(action: str):
    """Android system action. action: notifications | quick_settings | screenshot | lock | power | recents"""
    a = str(action).lower().strip().replace(" ", "_")
    if a not in _SYS_OK: return "Error: allowed: " + ", ".join(_SYS_OK)
    return _submit("system " + a, {"k": "sys", "q": a})
def phone_volume(level: str):
    """Media volume. level: up | down | mute | max | a percent like 40"""
    return _submit("volume " + str(level), {"k": "volume", "q": str(level).lower().strip()})
def phone_torch(state: str = "on"):
    """Flashlight on or off."""
    return _submit("torch " + str(state), {"k": "torch", "q": "off" if str(state).lower().strip() in ("off", "band", "bujha") else "on"})
def phone_toggle(name: str):
    """Tap a Quick Settings tile by its label, e.g. Wi-Fi, Bluetooth, Mobile data, Flight mode, Do not disturb, Auto-rotate."""
    return _submit("toggle " + str(name), {"k": "toggle", "q": str(name)[:30]})
def clipboard_read():
    """Read the phone clipboard text."""
    r = _submit("clipboard read", {"k": "clip_get"}); d = PHONE.get("lastdata", "")
    return d if d else r
def clipboard_write(text: str):
    """Copy text to the phone clipboard (then phone_do type / paste where needed)."""
    return _submit("clipboard write", {"k": "clip_set", "text": str(text)[:4000]})
def read_notifications(app: str = "", question: str = ""):
    """Read/summarise recent phone notifications (WhatsApp, SMS, mail...). Optional app filter and question."""
    r = _submit("notifications", {"k": "notifs", "q": str(app)[:30]}); d = PHONE.get("lastdata", "")
    if not d: return r
    try:
        t, _ = llm("fast", "You summarise phone notifications for Sir in short Hinglish. Group by app/person, newest first, say how old (age_min). Mention which have reply=1 only if asked. Never reveal OTP/passwords. Do not invent anything.", "Question: " + (question or "kya naya aaya?") + "\nNOTIFICATIONS JSON: " + d[:7000], mt=500)
        return t
    except Exception: return d[:1500]
def reply_notification(app: str, text: str):
    """Prepare a reply to the latest WhatsApp/SMS notification of an app WITHOUT opening it. Needs Sir's 'haan' before sending."""
    res = _submit("reply to notification", {"k": "notif_reply", "q": str(app)[:30], "text": str(text)[:500]})
    if res.startswith("Done") and "boliye" in res: PEND["kind"] = "send"; PEND["t"] = time.time()
    return res
def read_screen_aloud(question: str = "Is screen par kya hai? Short me batao."):
    """Explain what is on the phone screen right now (reads the screen text; works in any app, not on secure screens)."""
    r = _submit("read screen", {"k": "read_screen"}); d = PHONE.get("lastdata", "")
    if not d: return r
    t, _ = llm("fast", "You explain an Android screen from its accessibility item list (t=text). Short Hinglish. Never read out passwords/OTP/card numbers.", "Question: " + str(question) + "\nSCREEN: " + d[:8000], mt=500)
    return t
for _fn_ in (phone_system, phone_volume, phone_torch, phone_toggle, clipboard_read, clipboard_write, read_notifications, reply_notification, read_screen_aloud):
    try: reg_tool(_fn_, (_fn_.__doc__ or "").strip().split("\n")[0], "phone")
    except Exception as e: print("[sys] reg", _fn_.__name__, e)
try:
    _GRP.append((r"notification|notif|kisi ne.*(bheja|message)|kya aaya|naya aaya|reply|jawab de", ["read_notifications", "reply_notification"]))
    _GRP.append((r"volume|awaaz|awaz|torch|flash ?light|wifi|wi-fi|bluetooth|hotspot|flight|rotate|dnd|do not disturb|quick settings|screenshot|lock screen|power menu|recents|recent apps|clipboard|copy", ["phone_system", "phone_volume", "phone_torch", "phone_toggle", "clipboard_read", "clipboard_write"]))
    _GRP.append((r"screen (par|pe|me|mein)|ye kya hai|samjha|padh ke bata|read (this|the) screen", ["read_screen_aloud"]))
except NameError: pass
print("✅ ax4m sys tools OK")
