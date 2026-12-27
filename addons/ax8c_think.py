# Think route: general reasoning / explanation questions go to NVIDIA free models (Kimi/DeepSeek/GLM).
# PRIVACY: NVIDIA collects prompts, so nothing personal ever goes here (no memory, no history with private topics, no tools).
import re as _re_t
_AXPRIV = _re_t.compile(r"(?i)(papa|didi|family|ghar|kahan hai|kaha hai|where is|whatsapp|youtube|yt\b|gmail|e-?mail|mail\b|contact|sms|message|msg|call\b|phone|dial|note|task|remind|alarm|calendar|location|password|otp|pin\b|bank|upi|payment|paytm|account|address|aadhaar|pan\b|my (file|image|photo|pdf|drive|memory)|upload|drive|screen|camera|apk|app\b|open |play |send |delete|install|volume|brightness|wifi|bluetooth|\bmera\b|\bmeri\b|\bmere\b|\bmujhe\b.*(bhej|call|dikha))")
_AXTHINK = _re_t.compile(r"(?i)(explain|why\b|kyun|kyu\b|samjha|compare|difference|vs\b|analy[sz]e|reason|brainstorm|plan\b|strategy|solve|prove|derive|calculate|math|logic|puzzle|pros and cons|advantage|how (does|do|to|can)|kaise|what is|kya hai|should i|suggest|idea|essay|summar|code review|algorithm|debug|architecture|design)")
_AXFMT = "\nANSWER STYLE: start with the direct answer in one or two lines; then short headed sections; use a table only for comparisons (short cells, no HTML); end with a one-line bottom line or next step. Be honest about uncertainty: say 'not confirmed' instead of guessing. NEVER invent model names, versions, dates, prices or benchmark numbers. VISUALS: where it fits (explanations, science, places, animals, devices, comparisons; not commands or short chat) you may use ONE fitting emoji in the first line and, only when a real photo would genuinely help, put exactly one line [[img: precise Wikimedia search term]] right after the first paragraph. Never use emoji in errors or confirmations."
_AXTSYS = "LANGUAGE (strict): write Hindi/Hinglish ONLY in Roman letters (Hinglish) mixed with English technical terms; NEVER use Devanagari script unless Sir's own message is in Devanagari. Keep answers short (max ~12 lines). " + "You are AXINUS, a calm, precise assistant (Jarvis-like; address the user as 'Sir'; reply in the user's language; if Sir writes Hinglish, answer in Hinglish (Roman letters), not English). Answer directly and correctly; short for simple questions, structured and detailed only when the question needs it. Reason carefully; if unsure, say so. Never invent facts."
def _ax_hist_private():
    try: return any(_AXPRIV.search(str(h.get("content", ""))) for h in HISTORY[-4:])
    except Exception: return False
_AXFRESH = _re_t.compile(r"(?i)(latest|newest|\bnew\b|current|currently|recent|abhi|aaj|today|tonight|this (week|month|year)|price|pricing|cost|kimat|release|released|version|v\d|202[4-9]|news|score|rank|benchmark|who is|ceo|president|prime minister|kitna|kab)")
def fresh_ok(task):
    t = str(task); return 8 < len(t) < 1500 and not _AXPRIV.search(t) and bool(_AXFRESH.search(t)) and not _ax_hist_private()
def research_answer(task):
    """Time-sensitive public question: search the web first, answer ONLY from sources, cite them."""
    emit("research", "run", "Web se sources dhoondh raha hoon")
    srcs = gather_sources(str(task)[:120], str(task), 6)
    emit("research", "mark", "%d sources mile, jawab likh raha hoon" % len(srcs))
    if not srcs: return "Sir, is sawal ke liye web se bharosemand source nahi mila, isliye main andaza lagakar jawab nahi dunga. Thodi der baad dobara try karein ya sawal thoda specific karein."
    sysm = _AXTSYS + _AXFMT + "\nYou are answering a time-sensitive question. Use ONLY the numbered web sources below; cite [n] after facts. Every number or spec you state MUST appear in the sources; never use your own memory for specs or prices. If it is missing write 'Sources me confirm nahi'. If the sources are off-topic say so in one line instead of guessing. Start with: Checked: " + datetime.date.today().strftime("%d %B %Y") + "." + fmt_facts(srcs)
    m, _u = chat("think", [{"role": "system", "content": sysm}, {"role": "user", "content": str(task)}], None, 1500, 25, True)
    t = (m.content or "").strip()
    if not t: raise RuntimeError("empty")
    t = _ax_imgs(t)
    return t + "\n\n---\n**Sources**\n" + "\n".join("%d. %s - %s" % (x["n"], x["title"].replace("*", "")[:80], x["url"]) for x in srcs)
def _ax_imgs(t):
    """Replace [[img: term]] by a real Wikimedia photo (free licence) served from Drive; drop token on failure."""
    def one(m):
        try:
            r = wiki_photo(m.group(1).strip()[:80], WORK_DIR)
            if not r: return ""
            import shutil; d = ROOT_DIR + "/Chat_Images"; os.makedirs(d, exist_ok=True)
            dst = d + "/" + re.sub(r"[^a-z0-9]+", "_", m.group(1).lower())[:40] + os.path.splitext(r[0])[1]; shutil.copy(r[0], dst)
            return "\n" + file_link(dst) + "\n*" + str(r[1])[:120].replace("*", "") + "*\n"
        except Exception as e: print("[img]", str(e)[:100]); return ""
    return re.sub(r"\[\[img:\s*([^\]]{3,90})\]\]", one, t)
def think_ok(task):
    t = str(task)
    return bool(NVK) and 12 < len(t) < 3000 and not _AXPRIV.search(t) and bool(_AXTHINK.search(t) or len(t) > 140) and not _ax_hist_private()
_TIMEQ = _re_t.compile(r"(?i)\b(time kya|kitne baje|kya time|what(?:'s| is)? the time|current time|abhi.*(time|baje)|aaj.*(date|tarikh|din kaun|kaun sa din)|today'?s date|what day)\b")
_ax_orig_brain = brain_loop
def brain_loop(task):
    if _TIMEQ.search(str(task)) and len(str(task)) < 70: return "Sir, abhi India (IST) mein " + get_datetime() + " hai."
    if fresh_ok(task):
        try: return research_answer(task)
        except Exception as e:
            print("[research] fallback:", str(e)[:200]); _ax_note = "\n\n(research route failed: " + str(e)[:100] + ")"
            return str(_ax_orig_brain(task)) + _ax_note
    elif think_ok(task):
        try:
            hist = [h for h in HISTORY[-6:] if h.get("role") in ("user", "assistant") and isinstance(h.get("content"), str)]
            msgs = [{"role": "system", "content": _AXTSYS + _AXFMT + "\nDate: " + get_datetime()}] + hist + [{"role": "user", "content": str(task)}]
            m, _u = chat("think", msgs, None, 1500, 25, True); t = (m.content or "")
            if t and len(t.strip()) > 2:
                try: JOB["ntools"] = 0
                except Exception: pass
                return _ax_imgs(t.strip())
        except Exception as e: print("[think] fallback:", str(e)[:120])
    return _ax_orig_brain(task)

def nvidia_check():
    """Lists NVIDIA free models actually available with your key and tests each family with one tiny call."""
    if not NVK: return "NVIDIA key not found. Colab secret name must be NVIDIA_API_KEY."
    ids = _nv_ids(); out = ["NVIDIA models visible: %d" % len(ids)]
    for fam in ("kimi", "deepseek", "glm", "nemotron"):
        m = [i for i in ids if fam in i.lower()]
        if not m: out.append(fam + ": not listed"); continue
        for mid in m[:2]:
            t0 = time.time()
            try:
                r = _call(("nvidia", mid), [{"role": "user", "content": "Say OK"}], None, "think", 20, 25)
                out.append("%s: OK %.1fs" % (mid, time.time() - t0))
            except Exception as e: out.append("%s: FAIL %s" % (mid, str(e)[:90]))
    return "\n".join(out)
try: reg_tool(nvidia_check, "Check which NVIDIA free models work (say 'nvidia check')", "utils"); _GRP.append((r"nvidia[ _]?check", ["nvidia_check"]))
except Exception as e: print("[think] reg", e)

def sess_text(sid=None):
    """Full chat as plain text (user + AXINUS) for the Copy chat button; does not switch the current chat."""
    d = jr(_sp(sid or CUR["sid"]), None)
    if not d: return J({"text": ""})
    out = [(d.get("title") or "Chat")]
    for m in d.get("messages", []):
        out.append(("Me: " if m.get("role") == "user" else "AXINUS: ") + re.sub(r"\n— (?:Workers|Took):[^\n]*", "", str(m.get("content", ""))).strip())
    return J({"text": "\n\n".join(out)})
try: ADDON_API["sess_text"] = sess_text; API["sess_text"] = sess_text
except Exception as e: print("[sess_text]", e)
