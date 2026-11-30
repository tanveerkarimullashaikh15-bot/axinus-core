# Messages for Sir: callers' messages (from missed-call auto-reply SMS etc.) saved here, shown on the Messages page, told to Sir proactively.
import json as _ij, uuid as _iu, os as _io
_IBX = ROOT_DIR + "/Inbox"; _IBF = _IBX + "/messages.json"
def _ib_load():
    try: return _ij.load(open(_IBF))
    except Exception: return []
def _ib_save(L):
    _io.makedirs(_IBX, exist_ok=True); _ij.dump(L[-500:], open(_IBF, "w"), ensure_ascii=False)
def inbox_add(caller="", text="", src="sms", name=""):
    """Called by the phone app when a caller replies / leaves a message."""
    text = str(text).strip()[:1500]
    if not text: return J({"ok": False})
    L = _ib_load(); L.append({"id": _iu.uuid4().hex[:8], "ts": now_ist().strftime("%d %b %H:%M"), "caller": str(caller)[:40], "name": str(name)[:60], "text": text, "src": str(src)[:12], "read": False})
    _ib_save(L); return J({"ok": True})
def inbox_list():
    return J({"items": list(reversed(_ib_load())), "unread": sum(1 for m in _ib_load() if not m.get("read"))})
def inbox_mark(mid="", read=True):
    L = _ib_load()
    for m in L:
        if m["id"] == mid: m["read"] = bool(read)
    _ib_save(L); return J({"ok": True})
def inbox_del(mid=""):
    _ib_save([m for m in _ib_load() if m["id"] != mid]); return J({"ok": True})
def messages_for_sir():
    """Read the unread messages callers left for Sir (marks them read)."""
    L = _ib_load(); un = [m for m in L if not m.get("read")]
    if not un: return "Koi naya message nahi hai, Sir."
    for m in un: m["read"] = True
    _ib_save(L)
    return "\n".join("%s (%s, %s): %s" % (m.get("name") or m["caller"], m["ts"], m["src"], m["text"]) for m in un)
def _ib_hook(task):
    try:
        n = sum(1 for m in _ib_load() if not m.get("read"))
        return ("\nUNREAD MESSAGES FOR SIR: %d. Mention this once at the start of your reply and offer to read them (tool messages_for_sir)." % n) if n else ""
    except Exception: return ""
try: SYS_HOOKS.append(_ib_hook)
except NameError: pass
try: reg_tool(messages_for_sir, "Read messages that callers left for Sir while he was busy (say 'messages padho' / 'kisi ne kuch bheja?')", "utils"); _GRP.append((r"message|msg|sandesh|bheja|call.*aaya|missed|inbox", ["messages_for_sir"]))
except Exception as e: print("[inbox] reg", e)
for _k_, _v_ in dict(inbox_add=inbox_add, inbox_list=inbox_list, inbox_mark=inbox_mark, inbox_del=inbox_del).items():
    ADDON_API[_k_] = _v_; API[_k_] = _v_
print("✅ ax8e inbox OK")
