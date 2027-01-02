# AXINUS ADDON 8v - TRUTH layer (from Paper-1 analysis): the brain may not show links/paths the tools never returned, may not say "done" without a tool call,
# must show list-type tool results, stale news is filtered, and HTML/code files can be saved for real (save_file, with a browser link).
import datetime as _dtv
_TOUT = []
_call_v = globals().get("_call_v") or CALL
_SHOW = {"list_models", "list_lessons", "list_tasks", "list_notes", "recall_lessons", "read_note", "news_recall", "make_quiz"}
def CALL(n, a):
    r = _call_v(n, a); s = str(r)
    if n == "news_recall" and s.startswith("Is topic par saved news me kuch nahi"):
        r = s + "\n(SYSTEM: saved news me ye topic nahi hai. User ko yahi batao. Koi khabar/table mat gadho. Chaho to tavily_live_search se live dhundo aur source dikhao.)"
    _TOUT.append((n, str(r)[:30000]))
    return r
# ---------- stale-result filter for live news/price searches
_MON = {m: i + 1 for i, m in enumerate("jan feb mar apr may jun jul aug sep oct nov dec".split())}
_FRESHQ = re.compile(r"(?i)news|khabar|latest|today|aaj|abhi|score|price|rate|live|breaking|update|headline")
def _dates(txt):
    out = []
    for y, m, d in re.findall(r"(20\d\d)-(\d\d)-(\d\d)", txt): out.append((int(y), int(m), int(d)))
    for d, m, y in re.findall(r"(?i)\b(\d{1,2})\s+(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?,?\s+(20\d\d)", txt): out.append((int(y), _MON[m.lower()], int(d)))
    for m, d, y in re.findall(r"(?i)\b(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?\s+(\d{1,2}),?\s+(20\d\d)", txt): out.append((int(y), _MON[m.lower()], int(d)))
    for m, y in re.findall(r"(?i)\b(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)[a-z]*\.?\s+(20\d\d)", txt): out.append((int(y), _MON[m.lower()], 15))
    res = []
    for y, m, d in out:
        try: res.append(_dtv.date(y, m, min(d, 28)))
        except Exception: pass
    return res
def _stale(line, today=None):
    today = today or _dtv.date.today(); ds = _dates(line)
    return bool(ds) and all((today - x).days > 45 for x in ds)
_tls_v = globals().get("_tls_v") or tavily_live_search
def tavily_live_search(query: str):
    r = _tls_v(query)
    try:
        if not _FRESHQ.search(str(query)) or not isinstance(r, str): return r
        lines = r.split("\n"); keep = [l for l in lines if not (l.startswith("- ") and _stale(l))]; dropped = len(lines) - len(keep)
        if dropped and not any(l.startswith("- ") for l in keep): return "\n".join(keep) + "\nTaaza (pichhle ~45 din ke) result nahi mile; purane result hata diye. User ko batao ki taaza source nahi mila."
        return "\n".join(keep) + ("\n(%d purane result hata diye)" % dropped if dropped else "")
    except Exception: return r
tavily_live_search.__doc__ = _tls_v.__doc__
try: reg_tool(tavily_live_search, DESC.get("tavily_live_search", "Live web search"), TG.get("tavily_live_search", "research"))
except Exception as e: print("[ax8v] reg tavily", e)
# ---------- guard on the final answer
_MDL = re.compile(r"(!?\[[^\]]*\])\(([^)\s]+)\)"); _URLR = re.compile(r"https?://[^\s)\]>\"'<]+"); _PATHR = re.compile(r"(?<![\w/])/content/[^\s)\]>\"'`<]+")
_FLINK = re.compile(r"https?://[^\s)\]>\"'<]+/f\?p=[^\s)\]>\"'<]+")
_ACT = re.compile(r"(?i)banao|bana do|bana na|save|bhej|send|kar do|create|make|generate|email|whatsapp|\bpdf\b|drive"); _CLAIM = re.compile(r"(?i)ban gaya|bana diya|save (ho gaya|kar diya)|\bsaved\b|bhej diya|\bsent\b|\bready\b|ho gaya|\bdone\b|created|generated")
def _guard(task, final):
    if not final: return final
    if str(final).startswith("Sir, model se jawab nahi mila"):
        try:
            dead = [label(c) for c, t in R0["dead"].items() if t > time.time()]
            return final + ("\n(Abhi skip wale models: " + ", ".join(dead[:8]) + ")" if dead else "\n(Koi model abhi jawab nahi de raha: quota ya net. Colab log me [llm] lines dekho.)")
        except Exception: return final
    blob = ("\n".join(s for _, s in _TOUT) + "\n" + str(task) + "\n" + str((globals().get("LASTUP") or {}).get("path", ""))).lower()
    def ok(u): u = u.rstrip(".,;:").lower(); return u in blob or u.split("&s=")[0] in blob
    bad = [0]
    def md(m):
        t = m.group(2)
        if ok(t): return m.group(0)
        bad[0] += 1; return "" if m.group(1).startswith("!") else m.group(1)[1:-1]
    f = _MDL.sub(md, str(final))
    def url(m):
        if ok(m.group(0)): return m.group(0)
        bad[0] += 1; return "[link hata diya]"
    f = _URLR.sub(url, f)
    def path(m):
        if ok(m.group(0)): return m.group(0)
        bad[0] += 1; return "[path hata diya]"
    f = _PATHR.sub(path, f)
    if bad[0]:
        real = []
        for _, s in _TOUT:
            for u in _FLINK.findall(s):
                if u not in f and u not in real: real.append(u)
        f += "\n\n(⚠️ kuch link/path tool ne diye hi nahi the, hata diye.)" + (("\nAsli links (tool se):\n" + "\n".join("- " + u for u in real[:5])) if real else "")
    if not _TOUT and _CLAIM.search(f) and _ACT.search(str(task)) and re.search(r"(?i)pdf|file|drive|link|e-?mail|whatsapp|image|tasveer|message|quiz|mcq|html", f + " " + str(task)) and len(f) < 400:
        return "Maine is baar koi tool chalaya hi nahi, isliye ye kaam hua nahi, Sir. Dobara bolo (file chahiye to pehle upload karo)."
    for n, s in _TOUT:
        if n == "news_recall" and s.startswith("Is topic par saved news me kuch nahi") and not re.search(r"(?i)nahi mila|nahi hai|no saved|koi khabar", f[:250]):
            return "Saved news me is topic par kuch nahi mila (pichhle din). Bolo to live search se dhoondhu?"
    for n, s in _TOUT:
        if n == "state_info":
            m = re.search(r"population ([\d,]+)", s)
            if m and m.group(1) not in f and len(s) < 3000: f += "\n\n(Tool ka asli data)\n" + s
    for n, s in reversed(_TOUT):
        if n in _SHOW and 20 < len(s) < 3500:
            toks = set(w for w in re.findall(r"[a-z0-9]{4,}", s.lower()) if not w.isdigit()); fl = f.lower()
            if toks and sum(1 for w in toks if w in fl) / len(toks) < 0.5: f += "\n\n" + s   # skip when the answer already covers the result (no duplicate list)
            break
    return f
_bl_v = globals().get("_bl_v") or brain_loop
def brain_loop(task):
    _TOUT.clear()
    final = _bl_v(task)
    try: return _guard(task, final)
    except Exception as e: print("[ax8v] guard", str(e)[:100]); return final
if "make_quiz" in globals() or "_mq_v" in globals():
    _mq_v = globals().get("_mq_v") or make_quiz
    def make_quiz(source: str, topic: str, n: int = 5):
        return _mq_v(source, str(topic) + " (RULES: exactly ONE option is correct and the other three clearly wrong; facts must be textbook-correct; no 'all/both of the above'; end with a line 'Answers: 1-B, 2-A, ...')", n)
    make_quiz.__doc__ = _mq_v.__doc__
    try: reg_tool(make_quiz, DESC.get("make_quiz", "Create MCQ quiz from a topic or PDF"), TG.get("make_quiz", "writer"))
    except Exception as e: print("[ax8v] reg quiz", e)
# ---------- real file saving (HTML/code/text) + rules
def save_file(name: str, content: str, folder: str = "Saved"):
    """Write a real text file (html, css, js, py, txt, json, md, csv) into Drive (AXINUS_SYSTEM/<folder>/<name>) and return a link. An .html link opens as a working web page in the browser. Use when the user wants an HTML/code/text FILE (not a PDF)."""
    nm = re.sub(r"[\\/:*?\"<>|]+", "_", str(name).strip()).strip(". ") or "file.txt"
    if "." not in nm: nm += ".txt"
    c = str(content or "")
    if not c.strip(): return "Error: content khali hai, pehle code/text do."
    m = re.match(r"^\s*```[a-zA-Z0-9]*\n(.*?)\n?```\s*$", c, re.S)
    if m: c = m.group(1)
    fd = re.sub(r"[^\w\- /]", "", str(folder)).strip("/ ") or "Saved"
    d = os.path.realpath(os.path.join(ROOT_DIR, fd)); root = os.path.realpath(ROOT_DIR)
    if d != root and not d.startswith(root + os.sep): return "Error: folder galat"
    os.makedirs(d, exist_ok=True); fp = os.path.join(d, nm)
    with open(fp, "w", encoding="utf-8") as fh: fh.write(c)
    if not os.path.exists(fp) or os.path.getsize(fp) < 1: return "Error: file save verify fail"
    return "Saved: Drive/AXINUS_SYSTEM/%s/%s (%d bytes)\nLink (browser me khulega%s): %s" % (fd, nm, os.path.getsize(fp), ", website jaisa" if nm.lower().endswith((".html", ".htm")) else "", file_link(fp))
reg_tool(save_file, "Save a REAL text file (html/css/js/py/txt/json/md/csv) to Drive and give a link; .html opens like a website. Use for 'html file banao/save karo', NOT for PDFs.", "utils")
_GRP.append((r"html|\.css|\.js\b|\.py\b|file (banao|save)|save (as|kar)|website jaisa|code file|drive me .*(file|code)", ["save_file", "save_to_drive", "workspace_write", "qwen_vibe_coder"]))
DELEG += "\n- FILES: user wants an HTML/code/text FILE -> save_file(name, content). PDF -> make_pdf/save_to_drive. Never turn an HTML request into a PDF.\n"
def _truth_rule(task):
    return ("\nGROUNDING RULE: facts only from tool results/sources of THIS turn; if they do not contain the answer say 'source me nahi mila / mujhe pakka nahi pata'. Never invent links, file names, paths, numbers, dates, scores or quotes; links and paths only copied from tool results. "
            "If the user says 'file/photo/video/PDF' but none is attached (no LAST UPLOADED FILE below) ask them to upload it, do not guess. Never say done/ready/saved/sent unless a tool result confirms it. "
            "Tools exist even if you forgot them (pdf_split, pdf_to_images, save_file...): never claim a tool is missing. Show list-type tool results (models, tasks, notes, quiz) in full in your answer. Numbers a tool returns (population, weather, prices, scores) must be copied exactly, never replaced from memory.")
try:
    if not any(getattr(h, "__name__", "") == "_truth_rule" for h in SYS_HOOKS): SYS_HOOKS.append(_truth_rule)
except Exception as e: print("[ax8v] hook", e)
print("✅ ax8v truth layer OK (link/path guard, no-tool claim check, stale-news filter, save_file)")
