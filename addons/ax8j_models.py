# list_models: numbered list of every LLM AXINUS can actually use right now (live from providers), with the roles each serves.
def list_models():
    """Numbered list of all live LLM models AXINUS uses, which roles they serve, and which are currently skipped (slow/limit)."""
    rows = {}
    for r in ROLES:
        try:
            for c in cands(r): rows.setdefault(c, []).append(r)
        except Exception: pass
    dead = [c for c, t in R0["dead"].items() if t > time.time()]
    out = ["LIVE TEXT MODELS: %d" % len(rows)]
    for i, (c, rs) in enumerate(sorted(rows.items()), 1): out.append("%d. %s  [%s]" % (i, label(c), ", ".join(rs)))
    if dead: out.append("SKIPPED NOW (slow/limit): " + ", ".join(label(c) for c in dead))
    out += ["OTHER: cohere:" + str(COHERE_M) + " (email/notes/quiz) | vision: cohere:command-a-vision-07-2025, cf:llama-3.2-11b-vision, cf:llava-1.5-7b | voice: " + "gemini-3.8-live" + " | search: Tavily + DuckDuckGo"]
    return "\n".join(out)
try:
    reg_tool(list_models, "List every LLM model AXINUS uses (say 'models list')", "utils"); _GRP.append((r"models? list|kitne model|model list|saare model", ["list_models"]))
except Exception as e: print("[models] reg", e)
ADDON_API["list_models"] = API["list_models"] = list_models
print("✅ ax8j models OK")
