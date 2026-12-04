# Target 2 chat test: paste in a Colab cell AFTER boot. Prints PASS/FAIL per prompt.
import time
T = [("hi", lambda r: len(r) > 2), ("2+2 kitna hota hai?", lambda r: "4" in r),
 ("Explain in 3 lines what an API is", lambda r: len(r) > 40),
 ("Mujhe ek chhoti si motivational line do Hinglish me", lambda r: len(r) > 10),
 ("isko aur chhota karo", lambda r: len(r) > 5),   # follow-up: needs context
 ("", lambda r: "likha nahi" in r), ("a" * 20000, lambda r: len(r) > 3)]
for p, chk in T:
    t = time.time()
    try: r = str(ask(p)); ok = bool(chk(r))
    except Exception as e: r = "EXC " + str(e)[:150]; ok = False
    print("PASS" if ok else "FAIL", "| %.1fs |" % (time.time() - t), repr(p[:30]), "->", r[:160].replace("\n", " "))
