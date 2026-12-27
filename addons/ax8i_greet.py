# Voice greeting: when voice goes live, AXINUS greets Sir with time, weather (and a pending-reminder hint).
def voice_greet():
    try:
        now = datetime.datetime.now(zoneinfo.ZoneInfo("Asia/Kolkata")); h = now.hour
        g = "Good morning" if 4 <= h < 12 else "Good afternoon" if 12 <= h < 17 else "Good evening" if 17 <= h < 22 else "Hello"
        parts = ["%s Sir, abhi %s baje hain, %s." % (g, now.strftime("%I:%M %p").lstrip("0"), now.strftime("%A %d %B"))]
        try:
            w = _weather(19.19, 73.19)
            parts.append("Ambernath mein %s degree hai, %s, humidity %s%%, aaj rain chance %s%%." % (round(w["temp"]), str(w["desc"]).lower(), w["hum"], w["days"][0]["rain"]))
        except Exception: pass
        return J({"text": " ".join(parts)})
    except Exception as e:
        return J({"text": "", "error": str(e)[:80]})
ADDON_API["voice_greet"] = voice_greet; API["voice_greet"] = voice_greet
print("✅ ax8i greet OK")
