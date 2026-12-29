# AXINUS ADDON 8l - Branch orchestration: config table, privacy gate, circuit breaker, Cohere budget,
# Reasoner Light/Deep, Vision rules (no Cloudflare vision), audio analysis, Coder self-recheck, accessibility screenshot = Flash-Lite only.
import ast as _ast_b, threading as _th_b, concurrent.futures as _cf_b
# ---- 1. BRANCH TABLE (branch -> ordered (provider, model-regex)); last entries are the fallbacks
BRANCHES = {
 "core":      [("groq", r"gpt-oss-120b"), ("cloudflare", r"gpt-oss-120b"), ("gemini", r"^(?!.*lite).*flash")],
 "think":     [("gemini", r"^(?!.*lite).*3\.5.*flash"), ("groq", r"gpt-oss-120b"), ("gemini", r"^(?!.*lite).*flash"), ("cloudflare", r"gpt-oss-120b")],   # Reasoner LIGHT (default, fast)
 "deepa":     [("nvidia", r"nemotron.*ultra"), ("nvidia", r"kimi"), ("groq", r"gpt-oss-120b")],                                                       # Reasoner DEEP: worker A
 "deepb":     [("nvidia", r"glm"), ("nvidia", r"kimi"), ("groq", r"gpt-oss-120b")],                                                                   # Reasoner DEEP: worker B
 "verify":    [("gemini", r"^(?!.*lite).*3\.5.*flash"), ("groq", r"gpt-oss-120b"), ("gemini", r"lite")],
 "coder":     [("groq", r"qwen"), ("nvidia", r"kimi"), ("groq", r"gpt-oss-120b")],
 "coderx":    [("nvidia", r"kimi"), ("nvidia", r"nemotron.*ultra"), ("groq", r"qwen")],                                                               # hard / recheck
 "writer":    [("groq", r"gpt-oss-120b"), ("gemini", r"^(?!.*lite).*flash"), ("cloudflare", r"gpt-oss-120b")],
 "docw":      [("gemini", r"3\.6.*flash"), ("groq", r"gpt-oss-120b"), ("gemini", r"^(?!.*lite).*flash")],
 "docr":      [("groq", r"gpt-oss-120b"), ("nvidia", r"kimi"), ("gemini", r"^(?!.*lite).*flash")],
 "reasoner":  [("gemini", r"^(?!.*lite).*flash"), ("groq", r"gpt-oss-120b"), ("cloudflare", r"gpt-oss-120b")],
 "brain":     [("groq", r"gpt-oss-120b"), ("cloudflare", r"gpt-oss-120b"), ("gemini", r"^(?!.*lite).*flash"), ("groq", r"gpt-oss-20b")],
 "fast":      [("groq", r"gpt-oss-20b"), ("gemini", r"lite")],
 "phone":     [("groq", r"gpt-oss-20b")],                                                                                                             # accessibility decisions: gpt-oss-20b ONLY
 "designer":  [("gemini", r"lite"), ("groq", r"gpt-oss-20b"), ("groq", r"qwen"), ("gemini", r"^(?!.*lite).*flash")],
}
for _k, _v in BRANCHES.items(): ROLES[_k] = _v
# ---- 2. CIRCUIT BREAKER: 2 consecutive failures of a model -> skip it 15 min
_CB = globals().get("_CB") or {}
_call_orig = globals().get("_call_orig") or _call
def _call(c, msgs, tools, role, mt, timeout):
    try:
        r = _call_orig(c, msgs, tools, role, mt, timeout); _CB[c] = 0; return r
    except Exception as e:
        _CB[c] = _CB.get(c, 0) + 1
        if _CB[c] >= 2: R0["dead"][c] = time.time() + 900; _CB[c] = 0; print("[breaker] %s 15 min band" % label(c))
        raise
# ---- 3. PRIVACY GATE: private/phone/personal text never goes to NVIDIA / Cohere / Cloudflare (nor a paid DeepSeek)
PRIVF = globals().get("PRIVF") or {"on": False}
_THIRD = ("nvidia", "cloudflare", "cohere", "deepseek")
_cands_orig = globals().get("_cands_orig") or cands
def cands(role):
    cs = _cands_orig(role)
    return [c for c in cs if c[0] not in _THIRD] if PRIVF["on"] else cs
_chat_orig = globals().get("_chat_orig") or chat
def chat(role, msgs, tools=None, mt=None, timeout=60, hedge=False):
    try: PRIVF["on"] = bool(_AXPRIV.search(" ".join(str(m.get("content", "") if isinstance(m, dict) else getattr(m, "content", "")) for m in msgs[-3:])))
    except Exception: PRIVF["on"] = False
    try: return _chat_orig(role, msgs, tools, mt, timeout, hedge)
    finally: PRIVF["on"] = False
# ---- 4. COHERE BUDGET: ~1000 calls/month; at 900 stop using it
_COHP = (globals().get("MEM_DIR") or "/content") + "/cohere_count.json"
def _coh_n():
    try:
        d = json.load(open(_COHP)); return d["n"] if d.get("m") == time.strftime("%Y-%m") else 0
    except Exception: return 0
def _coh_inc():
    try: json.dump({"m": time.strftime("%Y-%m"), "n": _coh_n() + 1}, open(_COHP, "w"))
    except Exception: pass
def cohere_left(): return max(0, 900 - _coh_n())
if "cohere_chat" in globals():
    _cc_orig = globals().get("_cc_orig") or cohere_chat
    def cohere_chat(system_p, user_p):
        if _coh_n() >= 900: return groq_chat(system_p, user_p)
        _coh_inc(); return _cc_orig(system_p, user_p)
# ---- 5. VISION: no Cloudflare vision. OCR/docs -> Cohere vision first; general -> Gemini; accessibility screenshots -> Flash-Lite ONLY
_v_gem_orig = globals().get("_v_gem_orig") or _v_gemini
def _v_gem_lite(img, mime, q):
    from google.genai import types
    ms = [m for m in GEMINI_MODELS if "lite" in m]
    if not ms: raise RuntimeError("flash-lite nahi mila")
    r = client.models.generate_content(model=ms[0], contents=[types.Part.from_bytes(data=img, mime_type=mime), q])
    t = (r.text or "").strip()
    if not t: raise RuntimeError("lite khaali")
    _meter(("gemini", ms[0])); return t, "gemini:" + ms[0]
_OCR = re.compile(r"(?i)ocr|text nikal|read (the )?text|document|invoice|bill|receipt|table|chart|graph|form\b|pdf")
def _v_cohere2(img, mime, q):
    if _coh_n() >= 900: raise RuntimeError("cohere monthly budget")
    r = _v_cohere(img, mime, q); _coh_inc(); return r
def vision(img, q, mime="image/jpeg", skip_gemini=False):
    if re.search(r"Android (phone ka )?screenshot", str(q)): return _v_gem_lite(img, mime, q)      # accessibility: Flash-Lite only
    order = [("cohere", _v_cohere2), ("gemini", _v_gemini)] if _OCR.search(str(q)) else [("gemini", _v_gemini), ("cohere", _v_cohere2)]
    errs = []
    for name, fn in order:
        if name == "gemini" and skip_gemini: continue
        try: return fn(img, mime, q)
        except Exception as e: errs.append(name + ": " + str(e)[:70])
    raise RuntimeError("Vision: saare models fail | " + " | ".join(errs))
# ---- 6. AUDIO: voice/sound file analysis (Gemini handles Hindi/Hinglish)
def analyze_audio(path: str, question: str = "Is audio me kya bola gaya hai? Short summary aur transcript do."):
    """Listen to an uploaded audio file (mp3/wav/m4a/ogg): transcript, summary, what sound it is."""
    from google.genai import types
    p = safe_path(path)
    if not p or not os.path.exists(p): return "Audio file nahi mili: " + str(path)
    if os.path.getsize(p) > 18 * 1024 * 1024: return "Audio 18 MB se badi hai; chhota clip bhejiye."
    ext = p.lower().rsplit(".", 1)[-1]; mime = {"mp3": "audio/mp3", "wav": "audio/wav", "m4a": "audio/mp4", "ogg": "audio/ogg", "aac": "audio/aac", "flac": "audio/flac"}.get(ext)
    if not mime: return "Ye audio format support nahi: ." + ext
    data = open(p, "rb").read(); last = None
    for m in sorted(GEMINI_MODELS, key=lambda x: 0 if "3.6" in x else (2 if "lite" in x else 1)):
        try:
            r = client.models.generate_content(model=m, contents=[types.Part.from_bytes(data=data, mime_type=mime), question]); t = (r.text or "").strip()
            if t: _meter(("gemini", m)); return t + "\n[Model: gemini:%s]" % m
        except Exception as e: last = e; _meter(("gemini", m), err=True, msg=e)
    return "Error: audio analyze fail: " + str(last)[:150]
# ---- 7. REASONER DEEP (explicit only): Ultra + GLM in parallel -> light verifier merges and checks
_DEEP = re.compile(r"(?i)deep research|brainstorm|gehra|gehri|detail me soch|deep think|poori research|in-?depth")
def deep_answer(task):
    emit("research", "run", "Deep mode: 2 bade models parallel soch rahe hain")
    sysm = _AXTSYS + _AXFMT + "\nDate: " + get_datetime() + "\nThink carefully; flag uncertainty; no invented numbers."
    msgs = [{"role": "system", "content": sysm}, {"role": "user", "content": str(task)}]
    def one(r):
        try: return chat(r, msgs, None, 1500, 40, False)[0].content or ""
        except Exception as e: print("[deep]", r, str(e)[:80]); return ""
    with _cf_b.ThreadPoolExecutor(2) as ex: a, b = list(ex.map(one, ["deepa", "deepb"]))
    outs = [x.strip() for x in (a, b) if x and x.strip()]
    if not outs: raise RuntimeError("deep: dono fail")
    if len(outs) == 1: return outs[0]
    emit("research", "mark", "Verifier dono jawab milakar check kar raha hai")
    vs = "You merge two expert answers to the same question. Keep what both agree on, flag real disagreements in one line, drop anything unsupported. Hinglish in Roman letters only, max ~14 lines, direct answer first."
    try: return chat("verify", [{"role": "system", "content": vs}, {"role": "user", "content": "QUESTION: %s\n\nANSWER A:\n%s\n\nANSWER B:\n%s" % (task, outs[0], outs[1])}], None, 1500, 30, False)[0].content.strip()
    except Exception: return outs[0]
_bl_orig = globals().get("_bl_orig") or brain_loop
def brain_loop(task):
    t = str(task)
    if _DEEP.search(t) and not _AXPRIV.search(t) and bool(NVK):
        try: return _ax_imgs(deep_answer(t))
        except Exception as e: print("[deep] fallback:", str(e)[:100])
    return _bl_orig(task)
# ---- 8. CODER self-recheck: python blocks must parse; if not, coderx fixes once
_PYB = re.compile(r"```(?:python|py)\n(.*?)```", re.S)
def code_recheck(text):
    try:
        bad = []
        for m in _PYB.finditer(str(text)):
            try: _ast_b.parse(m.group(1))
            except SyntaxError as e: bad.append((m.group(0), m.group(1), str(e)))
        if not bad: return text
        out = str(text)
        for whole, code, err in bad[:2]:
            fx = chat("coderx", [{"role": "system", "content": "Fix the Python syntax error. Return ONLY the corrected full code in one ```python block."}, {"role": "user", "content": "ERROR: %s\n\n%s" % (err, code)}], None, 3000, 40, False)[0].content or ""
            n = _PYB.search(fx)
            if n:
                try: _ast_b.parse(n.group(1)); out = out.replace(whole, "```python\n" + n.group(1) + "```"); print("[coder] syntax fixed")
                except SyntaxError: pass
        return out
    except Exception as e: print("[coder] recheck", str(e)[:80]); return text
_rwb_orig = globals().get("_rwb_orig") or run_with_backup
def run_with_backup(primary_fn, system_p, user_p): return code_recheck(_rwb_orig(primary_fn, system_p, user_p))
# ---- 9. fix model list text + register audio tool
try:
    reg_tool(analyze_audio, "Listen to an uploaded audio file (mp3/wav/m4a/ogg): transcript, summary, or what the sound is", "eyes")
    _GRP.append((r"audio|awaaz|aawaz|voice note|recording|gaana|song|sound|sun ke|suno|transcrib", ["analyze_audio", "safe_files"] if False else ["analyze_audio"]))
except Exception as e: print("[ax8l] reg", e)
ADDON_API["analyze_audio"] = API["analyze_audio"] = analyze_audio
print("✅ ax8l branches OK | branches:", len(BRANCHES), "| breaker 2 fails/15min | privacy gate | cohere left:", cohere_left())
