# Whole-chat memory: the full current chat (not just the last 10 turns) is available to the brain and to new voice sessions.
# Recent turns go in verbatim within a char budget; everything older is folded into a cached rolling summary.
_CTX_BUDGET = 5500
_SUMC = {}
def _ctx_turns():
    try:
        sid = CUR.get("sid")
        d = jr(_sp(sid), None) if sid else None
        L = [dict(m, content=re.sub(r"\n— (?:Workers|Took):[^\n]*", "", str(m.get("content", "")))) for m in (d or {}).get("messages", []) if m.get("role") in ("user", "assistant") and str(m.get("content", "")).strip()]
        if L: return sid, L
    except Exception: pass
    return None, [{"role": h["role"], "content": str(h.get("content", ""))} for h in HISTORY if h.get("role") in ("user", "assistant")]
def _ctx_summarize(sid, old):
    c = _SUMC.get(sid) or {"n": 0, "text": ""}
    if c["n"] >= len(old): return c["text"]
    new = old[c["n"]:]
    lines = "\n".join("%s: %s" % ("Sir" if m["role"] == "user" else "AXINUS", str(m["content"])[:500].replace("\n", " ")) for m in new)[:9000]
    try:
        msg, _u = chat("fast", [{"role": "system", "content": "Update a running summary of a chat between Sir and AXINUS. Keep every fact, decision, number, name, file, plan and open question that matters later. Plain text, max 1400 characters, same language mix as the chat."},
            {"role": "user", "content": "PREVIOUS SUMMARY:\n" + (c["text"] or "(none)") + "\n\nNEW EARLIER TURNS:\n" + lines + "\n\nWrite the updated summary."}], None, timeout=25)
        t = (msg.content or "").strip()[:1800]
        if t: _SUMC[sid] = {"n": len(old), "text": t}; return t
    except Exception as e:
        print("[memory] summary fail:", str(e)[:80])
    t = (c["text"] + "\n" if c["text"] else "") + "\n".join("- " + str(m["content"])[:110].replace("\n", " ") for m in new[-12:])
    return t[-1800:]
def ctx_messages(budget=None):
    """Messages (before the new user task) that carry the WHOLE current chat: older = summary, recent = verbatim."""
    budget = budget or _CTX_BUDGET
    sid, L = _ctx_turns()
    if not L: return []
    used = 0; k = len(L)
    while k > 0:
        n = min(len(str(L[k - 1]["content"])), 2500)
        if used + n > budget and k < len(L): break
        used += n; k -= 1
        if used >= budget: break
    keep = L[k:]; old = L[:k]
    out = []
    if old and sid:
        s = _ctx_summarize(sid, old)
        if s: out += [{"role": "user", "content": "(Earlier in this same chat - summary, treat as real memory of our conversation)\n" + s}, {"role": "assistant", "content": "Understood, Sir. I remember all of it."}]
    out += [{"role": m["role"], "content": str(m["content"])[:2500]} for m in keep]
    return out
CTX_MSGS = lambda: ctx_messages()
def voice_ctx():
    """Whole-chat memory text for a new Gemini Live session."""
    try:
        M = ctx_messages(3200)
        t = "\n".join(("Sir: " if m["role"] == "user" else "AXINUS: ") + str(m["content"])[:420].replace("\n", " ") for m in M)
        return J({"text": t[-4800:]})
    except Exception as e:
        return J({"text": "", "error": str(e)[:80]})
ADDON_API["voice_ctx"] = voice_ctx; API["voice_ctx"] = voice_ctx
print("✅ ax8h memory OK")
