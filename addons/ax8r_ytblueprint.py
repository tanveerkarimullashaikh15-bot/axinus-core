# AXINUS ADDON 8r - YouTube BLUEPRINT written by Tanveer from his own phone (Dec-2026 YouTube UI), wired into the agent:
# guide text for the models, geometry-based "pehla/doosra short|video" (Shorts shelf = 2x2, ads = square/Sponsored, videos = wide), auto "Skip ad", pause/play, vision for play-by-title.
APP_UI["youtube"] = """YOUTUBE (com.google.android.youtube) - blueprint from the owner's phone, trust it over guesses.
BOTTOM BAR (left to right): Home | Shorts | + (Create) | Subs (=Subscriptions, short label) | You = profile PHOTO at bottom-RIGHT (no text label: pick it by position, bottom-rightmost). Never tap top-right for profile.
HOME = first page on launch (do NOT tap Home when already there). TOP RIGHT: Bell (notifications) then Search magnifier at the far right, side by side. Feed top to bottom: AD first (square, 'Sponsored'/'Ad' + Install/Learn more/Visit) -> SHORTS SHELF -> normal videos.
SHAPES: Shorts thumbnails are TALL portrait rectangles; videos are WIDE landscape rectangles; ads are mostly SQUARE and usually come at the TOP of Home and of search results (an ad appears with almost every search). NEVER tap an ad.
SHORTS SHELF on Home = 2 rows x 2 columns, 4 shorts, order left-to-right then next row: 1st=top-left, 2nd=top-right, 3rd=bottom-left, 4th=bottom-right. Videos order = top to bottom.
SEARCH: tap Search icon -> page with a text box + past search TEXT history (long-press a history text gives delete: ONLY if the user explicitly asks). Type, press search/enter -> results (ad may be on top; skip it). To PLAY a video the user names: search the title, then pick the result whose TITLE matches what the user said by LOOKING at the screen, tap it, verify the player opened with that title.
WATCH PAGE: if an ad plays first, a 'Skip ad' button appears at the video's bottom-right after ~5-10 s: tap it (or wait). PAUSE/PLAY: tap the video once, an icon appears in the CENTRE of the video: tap that icon. Under the video: title, channel + Subscribe, Like, Share, Save etc. Like/Subscribe: read the screen, tap the right button, verify its state changed.
SHORTS PAGE (Shorts tab): top bar speaker (mute), Gemini icon, Search, 3-dot (description/info, captions, clear screen, quality, feedback). Right column mid-lower: Like, Comment, Save, Share, Remix (vertical). Bottom-left: creator photo + channel name + Subscribe. Tap the Short itself = pause/play. Swipe up = next Short. Do not tap the 3-dot, song name, description or channel unless asked.
PLUS (+): upload page (Upload from gallery top-left, Videos dropdown top-right, bottom: Video, Shorts, Live, Post). Channel work: ONLY if the user asks, and ask Haan/Na before uploading/posting.
YOU PAGE: top-left Accounts (switch account); top-right Bell, Search, Settings (settings only when asked); profile photo+name+channel are plain text; 'View channel' button; 'History' row: its arrow (not an icon) opens full history with a search bar; Library = Recents, Downloads, Playlists, Saved (rarely used).
DELETE / settings / upload / post: only when the user clearly confirms."""
BP["youtube"] = [(r"profile|you tab|mera account|my account|your channel|watch later|history|downloads", ["You"], (900, 965), "you"),
                 (r"\bshorts?\b.*(kholo|open|jao|tab)|(kholo|open|jao).*\bshorts?\b", ["Shorts"], (300, 965), "shorts"),
                 (r"subscriptions?|\bsubs\b", ["Subscriptions", "Subs"], (700, 965), "subs"),
                 (r"upload|create|\bplus\b|\+|video bana", ["Create"], (500, 965), "create")]
_ASP = 2.2   # phone height/width (Vivo Y35 1080x2408 ~ 2.23); the tree gives w,h in 0-1000 of each axis
def _asp(screen):
    try:
        j = json.loads(str(screen)); W = j.get("W") or j.get("sw"); H = j.get("H") or j.get("sh")
        if W and H: return float(H) / float(W)
    except Exception: pass
    return _ASP
def _shape(it, asp):
    w, h = it.get("w"), it.get("h")
    if not w or not h: return None
    r = (float(h) / float(w)) * asp
    return "tall" if r >= 1.3 else "wide" if r <= 0.8 else "square"
def _ordinal(g, screen, hist):
    if "sel:" in str(hist) or "youtube" not in _pkg(screen): return None
    g = str(g).lower(); n = next((v for rx, v in _ORD if re.search(r"\b(" + rx + r")\b", g)), None)
    typ = "short" if re.search(r"\b(shorts?)\b", g) else "video" if re.search(r"\b(videos?|vedio|result)\b", g) else None
    if not n or not typ: return None
    asp = _asp(screen); c = []; seen = set()
    for it in _items(screen):
        t = str(it.get("t", ""))
        if not it.get("c") or _AD.search(t) or not (120 < it.get("y", 0) < 930): continue
        if float(it.get("h", 0) or 0) > 700: continue                      # whole-page containers
        key = (round(it.get("x", 0) / 40), round(it.get("y", 0) / 40))
        if key in seen: continue
        sh = _shape(it, asp); txt_short = bool(re.search(r"(?i)\bshorts?\b|play short", t)); txt_vid = bool(re.search(r"(?i)\d+\s*(minute|second|hour)s?|\bviews?\b|watching|play video", t))
        if typ == "short": ok = txt_short or sh == "tall"
        else: ok = (sh == "wide" or (sh is None and txt_vid)) and not txt_short
        if sh == "square" and not txt_short: ok = False                      # squares = ads
        if ok: seen.add(key); c.append(it)
    c.sort(key=lambda i: i.get("y", 0)); rows = []
    for it in c:                                                              # rows by y, then left to right
        if rows and abs(it.get("y", 0) - rows[-1][0].get("y", 0)) < 80: rows[-1].append(it)
        else: rows.append([it])
    c = [x for r in rows for x in sorted(r, key=lambda i: i.get("x", 0))]
    print("[ytbp] ordinal", typ, n, "cands", len(c))
    return {"a": "click", "i": c[n - 1].get("i"), "why": "sel:" + typ} if len(c) >= n else None
# ---------- vision for play-by-title / skip ad / pause (owner wants the screenshot to verify)
try: _NEEDV = re.compile(_NEEDV.pattern + r"|(play|chala|chalao|lagao|chalu|dekh)\b.*\b(video|title|episode)|skip ad|\bpause\b", re.I)
except Exception as e: print("[ax8r] needv", e)
# ---------- deterministic YouTube helpers in front of the model
_ps_r = globals().get("_ps_r") or phone_step
_YT = {}
_ADPLAY = re.compile(r"(?i)\bad\b|sponsored|visit advertiser|ad \d of \d|\bads?\b·")
_PAUSEG = re.compile(r"(?i)^\W*(please\s+)?(video\s+|short\s+|isse\s+|ise\s+)?(pause|resume|play\s*/?\s*pause|roko|rok do|pause kar\w*|resume kar\w*|play kar do|chala do)\b")
def phone_step(goal, screen, hist, shot=None):
    g = str(goal)
    try:
        if "youtube" in _pkg(screen) and not PHONE["stop"]:
            key = g[:100]; now = time.time(); T = _YT.get(key)
            if not T or now - T["t"] > 90: T = {"t": now, "skip": 0, "wait": 0, "ps": 0}
            T["t"] = now; _YT[key] = T
            if len(_YT) > 30: _YT.clear(); _YT[key] = T
            its = _items(screen)
            sk = next((i for i in its if i.get("c") and re.search(r"(?i)^\s*skip( ads?)?\s*$|^skip ad", str(i.get("t", "")))), None)
            if sk and T["skip"] < 3 and not re.search(r"(?i)\bskip\b.*\bnot\b", g): T["skip"] += 1; return J({"a": "click", "i": sk.get("i"), "why": "ytbp:skipad"})
            if re.search(r"(?i)\b(play|chala|chalao|lagao|chalu|video|short)\b", g) and not _PAUSEG.search(g) and T["wait"] < 4 and not sk and any(_ADPLAY.search(str(i.get("t", ""))) for i in its) and _playing(screen):
                T["wait"] += 1; return J({"a": "wait", "why": "ytbp:ad chal raha hai, skip ka wait"})
            if _PAUSEG.search(g) and not re.search(r"(?i)\b(search|dhund|open)\b", g):
                txt = " ".join(str(i.get("t", "")).lower() for i in its); shorts = "remix" in txt and "like this video" in txt
                if T["ps"] == 0:
                    T["ps"] = 1
                    if shorts: T["ps"] = 9; return J({"a": "tap", "x": 500, "y": 450, "why": "ytbp:short tap=pause/play"})
                    btn = next((i for i in its if i.get("c") and re.search(r"(?i)^(pause|play)( video)?$|^(pause|play) (video|button)", str(i.get("t", "")).strip())), None)
                    if btn: T["ps"] = 2; return J({"a": "click", "i": btn.get("i"), "why": "ytbp:pause btn"})
                    return J({"a": "tap", "x": 500, "y": 170, "why": "ytbp:tap video -> centre icon"})
                if T["ps"] == 1:
                    btn = next((i for i in its if i.get("c") and re.search(r"(?i)^(pause|play)( video)?$|^(pause|play) (video|button)", str(i.get("t", "")).strip())), None)
                    T["ps"] = 2
                    if btn: return J({"a": "click", "i": btn.get("i"), "why": "ytbp:pause btn"})
                    return J({"a": "tap", "x": 500, "y": 170, "why": "ytbp:centre icon (blind)"})
                if T["ps"] in (2, 9): T["ps"] = 0; return J({"a": "done", "msg": "Pause/play ho gaya."})
    except Exception as e: print("[ax8r] yt step", str(e)[:100])
    return _ps_r(goal, screen, hist, shot)
ADDON_API["phone_step"] = phone_step
try: API["phone_step"] = phone_step
except Exception: pass
print("✅ ax8r YouTube blueprint OK (2x2 shorts shelf, ads=square, skip ad, pause/play, vision for titles)")
