# AXINUS ADDON 8r - USER-WRITTEN APP BLUEPRINTS (Tanveer's real daily-use knowledge) for the accessibility agent.
# Flow: tree/text tier first; when it fails the agent gets the blueprint (this guide is injected into EVERY phone prompt: text tier, vision tier, escalation).
# Only the section for the screen the phone is on NOW + the matching task recipes are injected (small models stay un-confused).
# To add an app: add BPX["whatsapp"] = {"general": "...", "screens": [(name, [cue regex...], min_hits, text), ...], "tasks": [(goal regex, text), ...]} (cue "__EDIT__" = a text box is on screen).
BPX = globals().get("BPX") or {}
BPX["youtube"] = {
 "general": ("YOUTUBE BLUEPRINT (current app version, written by the user; trust it, but confirm on SCREEN):\n"
  "BOTTOM BAR left->right: Home | Shorts | + (create/upload) | You = the user's own PROFILE PHOTO (no text label) at the bottom-RIGHTMOST spot (pick by position: lowest row, largest x). There is NO Subscriptions tab now ('Subs' is on the Home page; use only if asked).\n"
  "TOP BAR on Home/You: Bell (notifications) then Search icon at the far right (bell is LEFT of search).\n"
  "SHAPES: Short = PORTRAIT (taller than wide). Video = LANDSCAPE (wider than tall, has duration like 12:34). AD = mostly SQUARE, labelled Sponsored/Ad with Install/Learn more/Visit: ads usually sit at the TOP of Home and of every search result list. NEVER tap an ad.\n"
  "HOME FEED top->bottom: ad, then a Shorts shelf of 4 shorts in 2 rows x 2 columns (order: row1 left=1st, row1 right=2nd, row2 left=3rd, row2 right=4th), then wide suggested videos.\n"
  "RULES: 'short' = only portrait items, 'video' = only wide items. Never open Upload/+, Settings, delete history, post or send unless the user asked. A tap or double tap on a Short only toggles pause: never tap its description/3-dot/sound unless asked."),
 "screens": [
  ("player", [r"minimize", r"visit advertiser", r"skip ad", r"(enter|exit) full ?screen"], 1,
   "NOW: VIDEO PLAYER. Tap the video once: a pause/play icon shows at the CENTRE of the video; tap that icon to pause/resume. Below: Like, Dislike, Share, Subscribe, Comments. If an AD plays first, wait: a 'Skip ad' button appears 5-10 s later at the bottom-RIGHT inside the video; tap it. Done only when the real video plays."),
  ("shorts", [r"remix", r"like this video", r"comments?", r"\bshare\b", r"subscribe"], 3,
   "NOW: SHORTS PLAYER. Top bar: speaker (mute), Gemini icon (ignore), Search, 3-dot (description, captions, clear screen, quality, feedback). RIGHT column, mid to lower, top->down: Like, Comment, Save, Share, Remix. Bottom-left: creator photo, channel name, Subscribe. Swipe UP = next Short. Like/Subscribe: tap once; if already Liked/Subscribed say so and do not tap again."),
  ("search", ["__EDIT__"], 1,
   "NOW: SEARCH PAGE. Tap the text box, type the user's words, then submit (Enter/search key). The list below is only old search TEXT (not videos); long-press on it = delete: never unless the user asked. Ad at the top of results: skip it."),
  ("you", [r"view channel", r"accounts?", r"history", r"library"], 2,
   "NOW: YOU (profile) PAGE. Top-left Accounts (switch account). Top-right: bell, search, settings (open settings ONLY if asked). Under the name: View channel. History has a small DOWN ARROW (not an icon): tap it for the full History page (it has a search bar for past videos/shorts). Library: Recents, Downloads, Playlists, Saved (rarely needed)."),
  ("upload", [r"upload from gallery", r"\blive\b", r"\bpost\b"], 2,
   "NOW: UPLOAD/CREATE PAGE (manual channel work). Go back unless the user asked to upload."),
 ],
 "default": "NOW: HOME FEED. To search tap the Search icon (top-right, right of the bell). Shorts tab: bottom bar, right of Home. Profile: bottom-rightmost photo.",
 "tasks": [
  (r"play|chala|lagao|dekh|video|search|dhund|title|naam",
   "TASK PLAY A VIDEO BY TITLE: 1) tap Search icon (top-right) 2) type the user's words, submit 3) read the SCREENSHOT: tap the WIDE result whose title matches the user's words (skip the ad on top, skip Shorts) 4) verify with a screenshot that the player is open and playing 5) if an ad plays, wait, tap 'Skip ad' bottom-right of the video, verify again. done only when the right video plays."),
  (r"like|subscribe|\bsub\b|follow",
   "TASK LIKE/SUBSCRIBE: find the Like / Subscribe button by its label on SCREEN or in the screenshot, tap once, then verify it shows Liked/Subscribed. Already selected = report it, do not tap."),
  (r"pause|resume|ruk|roko|stop video",
   "TASK PAUSE/RESUME: tap the video once, then tap the centre pause/play icon that appears."),
  (r"profile|you tab|history|library|my channel|mera channel",
   "TASK PROFILE: tap the bottom-RIGHTMOST bottom-bar item (the user's photo). Never the top-right."),
 ]}
def _bpx_screen(app, screen):
    B = BPX[app]; its = _items(screen); txt = " ".join(str(i.get("t", "")).lower() for i in its)
    for name, cues, mn, text in B["screens"]:
        n = 0
        for c in cues:
            if c == "__EDIT__": n += 1 if any(i.get("e") for i in its) else 0
            elif re.search(c, txt): n += 1
        if n >= mn: return name, text
    return "home", B["default"]
def _bpx_guide(app, goal, screen):
    B = BPX[app]; name, st = _bpx_screen(app, screen); g = str(goal).lower()
    tk = "\n".join(t for rx, t in B["tasks"] if re.search(rx, g))
    return B["general"] + "\n" + st + ("\n" + tk if tk else "") + "\n"
_ug_o = globals().get("_ug_o") or ui_guide_for
def ui_guide_for(goal, screen=""):
    try:
        m = re.search(r'"pkg"\s*:\s*"([^"]+)"', str(screen)[:400]); pk = m.group(1) if m else ""
        app = next((a for a, ps in APP_PKG.items() if any(p in pk for p in ps)), None) or _app_of(goal, pk)
        if app in BPX: return _bpx_guide(app, goal, screen) + GENERIC
    except Exception as e: print("[ax8r] guide", str(e)[:100])
    return _ug_o(goal, screen)
try: APP_UI["youtube"] = BPX["youtube"]["general"] + "\n" + "\n".join(s[3] for s in BPX["youtube"]["screens"]) + "\n" + "\n".join(t for _, t in BPX["youtube"]["tasks"])
except Exception as e: print("[ax8r] APP_UI", e)
# ---------- real tab positions (4 tabs: Home 125, Shorts 375, + 625, You 875 of 1000), no Subscriptions tab
try: BP["youtube"] = [(r"profile|you tab|mera account|my account|your channel|watch later|history|downloads", ["You"], (875, 965), "you"),
                      (r"\bshorts?\b.*(kholo|open|jao|tab)|(kholo|open|jao).*\bshorts?\b", ["Shorts"], (375, 965), "shorts"),
                      (r"upload|create|\bplus\b|\+|video bana", ["Create"], (625, 965), "create")]
except Exception as e: print("[ax8r] BP", e)
# ---------- screenshots wanted for play / like / subscribe / pause (start -> verify), as the user asked
try: _NEEDV = re.compile(_NEEDV.pattern + r"|\b(play(?!\s*store)|chala\w*|lagao|like|subscribe|pause|resume|skip)\b")
except Exception as e: print("[ax8r] NEEDV", e)
# ---------- deterministic: Skip-ad button, wait while an ad plays, leave the upload page
_ps_r = globals().get("_ps_r") or phone_step
_ADW = {"n": 0, "t": 0}
_SKIPB = re.compile(r"(?i)^\s*skip\b.{0,10}$"); _ADON = re.compile(r"(?i)visit advertiser|ad \d+ of \d+|skip ad")
def phone_step(goal, screen, hist, shot=None):
    g = str(goal)
    try:
        if "youtube" in _pkg(screen) and not PHONE["stop"]:
            its = _items(screen)
            if re.search(r"(?i)play|chala|lagao|dekh|video|skip", g):
                for it in its:
                    if it.get("c") and _SKIPB.search(str(it.get("t", ""))): _ADW["n"] = 0; return J({"a": "click", "i": it.get("i"), "why": "skip ad"})
                txt = " ".join(str(i.get("t", "")) for i in its)
                if time.time() - _ADW["t"] > 90: _ADW["n"] = 0
                if _ADON.search(txt) and _ADW["n"] < 6: _ADW["n"] += 1; _ADW["t"] = time.time(); return J({"a": "wait"})
            if _bpx_screen("youtube", screen)[0] == "upload" and not re.search(r"(?i)upload|create|post|live|\bplus\b|\+|video bana", g): return J({"a": "back"})
    except Exception as e: print("[ax8r] step", str(e)[:100])
    return _ps_r(goal, screen, hist, shot)
ADDON_API["phone_step"] = phone_step
try: API["phone_step"] = phone_step
except Exception: pass
print("✅ ax8r blueprints OK (apps: %s)" % ", ".join(BPX))
