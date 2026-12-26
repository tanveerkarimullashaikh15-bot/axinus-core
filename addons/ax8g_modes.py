# Conversation modes: normal (direct) vs brainstorm (thinking partner). Applies to text brain now, voice on next connect.
import json as _mj, os as _mo
_MF = ROOT_DIR + "/conv_mode.json"
BRAIN_BLOCK = "BRAINSTORM MODE IS ON: act as an engineering thinking partner. Ignore the one-line rule; talk in 3 to 6 short sentences. Add your own idea or a better alternative, name one real risk or limit, separate fact from assumption, and disagree politely with a reason if Sir is wrong. Ask exactly one follow-up question only if the answer would change your advice; skip it if nothing is missing. End by suggesting one practical next step."
NORMAL_BLOCK = "NORMAL MODE: answer directly and briefly. Ask a follow-up only when essential information is missing; never ask a question just to continue the talk."
def _m_get():
    try: return _mj.load(open(_MF)).get("mode", "normal")
    except Exception: return "normal"
def conv_mode(mode=""):
    """Get or set conversation mode: 'normal' or 'brainstorm'."""
    mode = str(mode).strip().lower()
    if mode in ("normal", "brainstorm"):
        try: _mo.makedirs(_mo.path.dirname(_MF), exist_ok=True); _mj.dump({"mode": mode}, open(_MF, "w"))
        except Exception as e: return J({"mode": _m_get(), "error": str(e)[:80]})
    return J({"mode": _m_get()})
def set_conversation_mode(mode: str):
    """Switch AXINUS to 'brainstorm' (discussion, ideas, follow-ups) or 'normal' (short direct answers)."""
    m = "brainstorm" if "brain" in str(mode).lower() else "normal"
    conv_mode(m)
    return "Done: %s mode ON. Chat me abhi se, voice me agle CONNECT se lagu hoga." % m
try: SYS_HOOKS.append(lambda task: "\n" + (BRAIN_BLOCK if _m_get() == "brainstorm" else NORMAL_BLOCK))
except NameError: pass
try:
    reg_tool(set_conversation_mode, "Switch conversation mode: brainstorm (discussion partner) or normal (short direct). Use when Sir says 'brainstorm mode on/off', 'normal mode'", "utils")
    _GRP.append((r"brainstorm|normal mode|discussion mode|mode (on|off|badal)", ["set_conversation_mode"]))
except Exception as e: print("[modes] reg", e)
def voice_ctx():
    """Recent chat/voice turns, injected into a new Gemini Live session so it remembers what we were discussing."""
    try:
        L = ["%s: %s" % ("Sir" if h.get("role") == "user" else "AXINUS", str(h.get("content", ""))[:320].replace("\n", " ")) for h in HISTORY[-10:]]
        return J({"text": "\n".join(L)[-2800:]})
    except Exception as e:
        return J({"text": "", "error": str(e)[:80]})
for _k_, _v_ in dict(conv_mode=conv_mode, voice_ctx=voice_ctx).items():
    ADDON_API[_k_] = _v_; API[_k_] = _v_
print("✅ ax8g modes OK")
