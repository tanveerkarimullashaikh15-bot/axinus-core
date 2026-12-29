# AXINUS ADDON 8k - App UI Knowledge for the accessibility/phone agent.
# The phone agent (gpt-oss-20b only, text) cannot "see" icons; this gives it a map of each app: where things are, what a tap does, which screen opens next.
# Layouts can differ by app version: the agent must always confirm against the live SCREEN JSON and use this only as a hint.
APP_PKG = {"youtube": ["com.google.android.youtube"], "whatsapp": ["com.whatsapp", "com.whatsapp.w4b"], "instagram": ["com.instagram.android"], "chrome": ["com.android.chrome"],
           "gmail": ["com.google.android.gm"], "maps": ["com.google.android.apps.maps"], "settings": ["com.android.settings", "com.vivo.settings"], "playstore": ["com.android.vending"],
           "dialer": ["com.google.android.dialer", "com.android.dialer", "com.android.contacts", "com.vivo.contacts"], "camera": ["com.android.camera", "com.vivo.camera", "com.google.android.GoogleCamera"],
           "photos": ["com.google.android.apps.photos", "com.android.gallery3d", "com.vivo.gallery"]}
APP_WORDS = {"youtube": r"youtube|yt\b|shorts|video dekh|channel", "whatsapp": r"whats ?app|wa\b|chat bhej|message bhej", "instagram": r"insta|reels?", "chrome": r"chrome|browser|google search|website",
             "gmail": r"gmail|email|mail", "maps": r"maps?|route|direction|navigate|location", "settings": r"settings?|wifi|bluetooth|brightness|battery|permission", "playstore": r"play ?store|install app|app download",
             "dialer": r"call|dial|contact|phone app|number", "camera": r"camera|photo kheech|selfie|video record", "photos": r"gallery|photos?|album"}
APP_UI = {
"youtube": """YOUTUBE (com.google.android.youtube)
BOTTOM BAR (left to right, always visible on main pages): 1 Home = feed of recommended videos | 2 Shorts = vertical short-video feed (swipe up = next short) | 3 Create (+ icon, centre) = opens a sheet: Create a Short / Upload a video / Go live / Create a post | 4 Subscriptions = videos from subscribed channels | 5 You = your page.
TOP BAR on Home: YouTube logo (left) | Cast icon | Notifications bell | Search magnifier (right). Tap Search -> a text box opens with suggestions; type, press enter/search key -> Results list (tap a result opens the Watch page). Filter chips under the bar (All, Videos, Shorts...) scroll sideways.
WATCH PAGE: player on top (tap once shows controls: play/pause, seek bar, CC, settings gear = quality/speed, fullscreen); under it title, channel name + Subscribe button, then Like | Dislike | Share | Remix | Download | Save; then Comments box and Up next list. Minimise = swipe down player (mini player at bottom).
SHORTS PAGE: right-side column top to bottom: Like, Dislike, Comments, Share, Remix, channel avatar (follows channel). Tap video = pause. Back = previous page.
YOU TAB: round profile picture + name + channel at top (tap = Your channel). Top-right icons: Cast, Notifications, Search, Settings gear. Rows: History, Playlists, Your videos, Downloads, Watch later, Liked videos. Tapping the profile picture/name area opens account menu: Switch account, Google Account, Your data in YouTube, Settings, Help.
UPLOAD A VIDEO: Create (+) -> Upload a video -> Photos/Files picker (pick video) -> Next -> Title/Description/Visibility -> Next/Upload. SEARCH TIP: for 'search X on YouTube' prefer the phone_do youtube_search tool (fastest).""",
"whatsapp": """WHATSAPP (com.whatsapp)
TOP BAR: title WhatsApp | Camera icon | Search magnifier | 3-dot menu (New group, New broadcast, Linked devices, Starred messages, Settings).
BOTTOM TABS left to right: Chats | Updates (Status) | Communities | Calls. A green floating button (bottom right) = New chat (contact list) on Chats tab; on Calls = new call.
CHAT SCREEN: top bar: back arrow, contact avatar + name (tap = contact info), Video call icon, Voice call icon, 3-dot. Bottom: Emoji icon, message text box, Attach paperclip (Document, Camera, Gallery, Audio, Location, Contact), Camera, Mic (hold to record) which becomes Send arrow once text is typed. SEND ONLY AFTER USER APPROVAL (Haan).
SETTINGS: 3-dot -> Settings -> Account / Privacy / Chats / Notifications / Storage. Profile photo row at the top of Settings.""",
"instagram": """INSTAGRAM (com.instagram.android)
BOTTOM BAR (typical): Home | Reels | Messages (paper-plane / DM) | Search (magnifier) | Profile (small avatar). Layout varies by version: read the content-desc text of each bottom item.
TOP-LEFT on Home: + (create post/story/reel/live) | TOP-RIGHT: heart (Notifications) and Messages icon in some versions. Stories = circles row at the top of Home; tap = opens story full screen, tap right = next, swipe down = close.
POST: right-side/below icons Like (heart), Comment, Share (paper plane), Save (bookmark). REELS: right column Like, Comment, Share, 3-dot; swipe up = next reel.
PROFILE: top: username, + , menu (3 lines = Settings and activity, Your activity, Saved). Below: Edit profile, Share profile; grid tabs: Posts, Reels, Tagged.""",
"chrome": """CHROME (com.android.chrome)
TOP BAR: address/search box (tap, type URL or query, Enter) | tab-count square icon (opens all tabs grid; '+' there = new tab) | 3-dot menu (New tab, New Incognito tab, History, Downloads, Bookmarks, Settings, Share, Find in page, Desktop site).
Page links open in the same tab; Back = previous page. Pull down = refresh. Google results: tap the blue title to open the page.""",
"gmail": """GMAIL (com.google.android.gm)
TOP: search bar 'Search in mail' with hamburger (menu: Inbox, Sent, Drafts, Spam, Trash, Settings) on the left and profile avatar (account switch) on the right. BOTTOM: Mail | Meet tabs (older versions). Floating 'Compose' button bottom-right opens a new mail: To, Subject, body, Send arrow (top right) and attach clip. Tap an email = opens thread: Reply, Reply all, Forward at the bottom. SEND ONLY AFTER USER APPROVAL.""",
"maps": """GOOGLE MAPS (com.google.android.apps.maps)
TOP: search box 'Search here' (type place, tap result) and profile avatar (account, settings, Timeline). Below: chips (Restaurants, Petrol, etc.). BOTTOM tabs: Explore | Go | Saved | Contribute | Updates. Place card buttons: Directions | Start | Save | Share. After Directions: mode icons (car, transit, walk, bike), 'Start' = navigation. Layers icon (top-right) = map type (satellite). Blue arrow button = my location.""",
"settings": """ANDROID SETTINGS (com.android.settings / vivo)
TOP: Search settings box. Main list rows: Wi-Fi/Network, Bluetooth, Connections, Display and brightness, Sound, Notifications, Battery, Apps, Storage, Location, Privacy/Security, Accessibility, About phone. Tap row = opens that page; toggles are switches on the right of a row; Back arrow top-left. Fastest way: use the search box and type the setting name.""",
"playstore": """PLAY STORE (com.android.vending)
TOP: search bar + profile avatar (right) = manage apps, payments, settings. BOTTOM tabs: Games | Apps | Search | Books (varies). App page: Install (green) / Open / Update button under the app name; then Uninstall. 'Manage apps and device' from avatar menu shows updates.""",
"dialer": """PHONE / DIALER
Tabs: Favorites | Recents | Contacts | Keypad (keypad button = floating dial pad icon bottom-right in some versions). Keypad: type number, green call button at the bottom centre. Contacts: search at top, tap contact = details with Call/Message/Video buttons. Incoming call: green Answer / red Decline (swipe in some versions). CALL ONLY WITH USER CONFIRMATION.""",
"camera": """CAMERA
Bottom centre: big round Shutter. Left of shutter: last-photo thumbnail (opens gallery). Right: Flip camera (two arrows). Top: Flash, Settings/Timer, Aspect ratio icons. Mode strip above the shutter (Photo, Video, Portrait, Night...): swipe left/right or tap the mode name. Video mode: red record button; tap again to stop.""",
"photos": """GALLERY / GOOGLE PHOTOS
Bottom: Photos | Collections (or Albums) | Search (some versions). Tap a photo = full view: Share, Edit, Lens, Delete (trash) icons at the bottom, 3-dot or (i) for details. Long-press a photo = select mode (checkmarks), then Share/Delete on top or bottom. DELETE ONLY AFTER USER APPROVAL.""",
}
GENERIC = """GENERIC UI RULES: icons without text are usually in the content-desc; if not, use tap with x,y. Reading order = left to right, top to bottom. Floating round button (bottom right) = main 'create/new' action. Hamburger (3 lines, top-left) = side menu; 3 dots (top-right) = more options; back arrow (top-left) = previous screen. Bottom bar = main sections of the app; top bar = search/notifications/account. A bottom sheet appears after tapping Create/+; dismiss with Back. Before each tap think: what will open next? After the tap, check the new SCREEN: if it is not what was expected, do not repeat blindly, go Back and re-read the screen."""
def _app_of(goal, pkg=""):
    pkg = str(pkg or ""); g = str(goal or "").lower()
    for k, ps in APP_PKG.items():
        if any(p in pkg for p in ps): return k
    for k, w in APP_WORDS.items():
        if re.search(w, g): return k
    return None
def ui_guide_for(goal, screen=""):
    pk = ""
    m = re.search(r'"pkg"\s*:\s*"([^"]+)"', str(screen)[:400])
    if m: pk = m.group(1)
    k = _app_of(goal, pk)
    return ("APP UI MAP (hint only, verify on SCREEN):\n" + APP_UI[k] + "\n" if k else "") + GENERIC
def app_ui_guide(app: str):
    """What each button/tab does in an app (YouTube, WhatsApp, Instagram, Chrome, Gmail, Maps, Settings, Play Store, Dialer, Camera, Gallery) and which screen opens next."""
    k = _app_of(app) or str(app).lower().strip()
    return APP_UI.get(k) or ("Is app ka UI map abhi nahi hai. Available: " + ", ".join(APP_UI) + "\n" + GENERIC)
# ---- hook into the phone agent: add the UI map to its system prompt; phone brain = gpt-oss-20b ONLY (accessibility rule)
ROLES["phone"] = [("groq", r"gpt-oss-20b")]
def _ph_llm(user):
    g = re.search(r"GOAL:\s*(.*)", user); sc = user.split("SCREEN:", 1)[-1]
    t, used = llm("phone", PH_SYS + "\n" + ui_guide_for(g.group(1) if g else "", sc), user, mt=300, hedge=False, timeout=30)
    if "{" not in t: raise ValueError("no json")
    PH["last"] = used
    return t
try:
    reg_tool(app_ui_guide, "Show where buttons/tabs are in an app and what each tap opens next (YouTube, WhatsApp, Instagram...)", "phone")
    _GRP.append((r"kahan hai|kaise khulta|ui guide|button kya|tab kya|kya karta hai ye", ["app_ui_guide"]))
except Exception as e: print("[uiknow] reg", e)
ADDON_API["app_ui_guide"] = API["app_ui_guide"] = app_ui_guide
print("✅ ax8k ui knowledge OK | apps:", len(APP_UI), "| phone brain: gpt-oss-20b only")
