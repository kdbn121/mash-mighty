#!/usr/bin/env python3
"""AI micro video creator. An idea, lyrics or an .srt in, one long finished film out. MASHWOOD CREATIONS, MIT.

The agent reads the words and writes the story. This engine does the rest: exact times, checks, prompts for
Google Flow, the free credits day by day, sorting the downloaded clips, and joining them into one film.

  micro.py doctor                                       what is missing on this computer
  micro.py new     -p P --lyrics song.srt --song song.mp3 [--people "Bangladeshi"] [--look drama] [--tall] [--lively]
  micro.py new     -p P --idea "a boatman finds a letter" --length 64 [--drama] [--song music.mp3]
  micro.py check   -p P                                 is every line understood, is the story whole
  micro.py budget  -p P [--days 3] [--model veo-lite]   how many free days it takes, or fit it into N days
  micro.py desk    -p P                                 desk.html: every prompt with a copy button, day by day
  micro.py collect -p P --from DOWNLOADS [--what clips|pictures] [--only 3,4]
  micro.py swap    -p P 3 5                             two clips landed in each other's place
  micro.py frame   -p P 3 --at 4.5 7                    keep frames of shot 3: the next shot goes on from there
  micro.py redo    -p P 7 --why changed                 make a clip again, with a better prompt
  micro.py sheet   -p P                                 all shots on one picture, to look at
  micro.py join    -p P [--draft] [--brand "NAME"] [--logo L.png] [--words mark|plain|none]    the one long film
"""
import argparse, copy, datetime, difflib, json, math, os, re, shutil, subprocess, sys, unicodedata

VERSION = "1.1.0"
HERE = os.path.dirname(os.path.abspath(__file__)); KIT = os.path.join(HERE, "..", "kit"); FONTS = os.path.abspath(os.path.join(HERE, "..", "fonts"))
FPS, MELT, SLOW = 24, .6, 1.25          # frames a second, dissolve, how far a clip may be slowed and still look natural
SIZES = {"far": "Extreme wide shot, the place fills the picture, people are small", "wide": "Wide shot, whole bodies and the place", "medium": "Medium shot from the waist up", "close": "Close-up of the face, eyes in the upper third", "detail": "Extreme close detail of hands or an object", "over": "Over-the-shoulder shot, one person soft in front, the other in focus"}
MOVES = {"still": "The camera stands still", "in": "The camera moves in very slowly", "side": "The camera glides very slowly sideways", "up": "The camera rises very slowly", "follow": "The camera follows at an even, slow pace"}
WILD = r"\b(shak(e|es|y|ing)|whip|strobe|flash(es|ing)?|crash zoom|fast zoom|glitch|neon|spin(s|ning)?)\b"
VIDEO, PICTURE = (".mp4", ".mov", ".webm", ".m4v"), (".png", ".jpg", ".jpeg", ".webp")
STORY = ("theme", "logline", "want", "obstacle", "turn", "ending", "thread")


def say(*a): print(*a, flush=True)
def load(p): return json.load(open(p, encoding="utf8"))
def save(x, p):
    json.dump(x, open(p + ".tmp", "w", encoding="utf8"), ensure_ascii=False, indent=1); os.replace(p + ".tmp", p)
def norm(s): return " ".join(re.sub(r"[^\w\u0900-\u0dff]+", " ", unicodedata.normalize("NFC", s).lower()).split())
def bangla(s): return bool(re.search(r"[\u0980-\u09ff]", s or ""))
def woman(c): return c.get("sex", "").lower().startswith(("w", "f", "g"))
def plan_of(P):
    if not os.path.exists(P + "/film.json"): raise SystemExit(f"There is no film in {P}. Start with: micro.py new -p {P} ...")
    return load(P + "/film.json")


def probe(f):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type,width,height", "-of", "json", f], capture_output=True, text=True)
    if r.returncode: raise SystemExit(f"This file cannot be read: {f}\n{r.stderr.strip()[:300]}")
    j = json.loads(r.stdout); v = next((s for s in j.get("streams", []) if s["codec_type"] == "video"), {})
    return dict(seconds=float(j.get("format", {}).get("duration", 0) or 0), w=v.get("width"), h=v.get("height"), sound=any(s["codec_type"] == "audio" for s in j.get("streams", [])))


# ---------------------------------------------------------------- reading the words
def clock(s): return sum(float(x) * 60 ** i for i, x in enumerate(reversed(s.replace(",", ".").split(":"))))


def timed(t):
    """[(start, end, text)] from .srt, .vtt or .lrc. Empty when the text has no times."""
    out = []
    if "-->" in t:
        for b in re.split(r"\n\s*\n", t):
            m = re.search(r"([\d:.,]+)\s*-->\s*([\d:.,]+)[^\n]*\n(.+)", b, re.S)
            if m and (x := re.sub(r"<[^>]+>", "", " ".join(m[3].split()))): out.append((clock(m[1]), clock(m[2]), x))
        return sorted(out)
    for l in t.split("\n"):
        s = re.findall(r"\[(\d+:\d+(?:[.:]\d+)?)\]", l); x = " ".join(re.sub(r"[\[<][\d:.]+[\]>]", "", l).split())
        if x: out += [(clock(a), x) for a in s]
    out.sort(); return [(a, min(a + 6, out[i + 1][0]) if i + 1 < len(out) else a + 5, x) for i, (a, x) in enumerate(out)]


def word_times(t):
    """{line start: words} from an .lrc with a time before every word: [00:12.00]<00:12.00>one <00:12.40>two"""
    out = {}
    for l in t.split("\n"):
        m = re.match(r"\s*\[(\d+:\d+(?:[.:]\d+)?)\]", l); w = re.findall(r"<(\d+:\d+(?:\.\d+)?)>\s*([^<\n]*)", l)
        if m and len(w) > 1: out[round(clock(m[1]), 2)] = [(clock(a), x.strip()) for a, x in w]
    return out


def rough(t, seconds):
    """Lyrics without times: spread over the song by length. Section tags are not sung. An empty line is a breath."""
    rows = [l.strip() for l in t.strip().split("\n")]; rows = [r for r in rows if not re.fullmatch(r"[\[(].*[\])]", r)]
    a, b = seconds * .07, seconds * .95; w = [max(6, len(r)) if r else 8 for r in rows]; k = (b - a) / max(1, sum(w)); out = []; at = a
    for r, n in zip(rows, w):
        if r: out.append((round(at, 2), round(at + n * k * .93, 2), r))
        at += n * k
    return out


def refrains(texts):
    ids, seen = [], []
    for t in map(norm, texts):
        k = next((i for i, s in enumerate(seen) if difflib.SequenceMatcher(None, s, t).ratio() > .84), None)
        if k is None: seen.append(t); k = len(seen) - 1
        ids.append(k)
    return [k if ids.count(k) > 1 else None for k in ids]


def longest(m): return m["seconds"][-1] * SLOW - MELT


def slots(lines, duration, most):
    """Shots without a hole from the first to the last second. A cut comes just before a line starts, and one clip fills as
    much of the film as it can: every clip costs credits."""
    at = sorted({round(max(0, a - .12), 3) for a, _, _ in lines}); cuts = [0.0]
    while duration - cuts[-1] > most + 1e-6:
        near = [c for c in at if cuts[-1] + most * .45 <= c <= cuts[-1] + most]; left = duration - cuts[-1]
        if near: cuts.append(near[-1]); continue
        ahead = min([c for c in at if c > cuts[-1] + most] + [duration]); n = math.ceil((ahead - cuts[-1]) / most - 1e-6); cuts.append(cuts[-1] + min((ahead - cuts[-1]) / n, left))
    if len(cuts) > 1 and duration - cuts[-1] < 1.8: cuts[-1] = (cuts[-2] + duration) / 2
    cuts.append(duration); return [(round(a, 3), round(b, 3)) for a, b in zip(cuts, cuts[1:])]


def loudness(song, spans):
    import numpy as np
    x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", song, "-ac", "1", "-ar", "8000", "-f", "s16le", "-"], capture_output=True, check=True).stdout, "<i2").astype("f4")
    r = [float(np.sqrt((x[int(a * 8000):int(b * 8000)] ** 2).mean() + 1)) if int(a * 8000) < len(x) - 1 else 1. for a, b in spans]; lo, hi = min(r), max(r)
    return [round((v - lo) / max(1e-6, hi - lo), 2) for v in r]


# ---------------------------------------------------------------- the plan
def new(a, P):
    if os.path.exists(P + "/film.json"):
        if not a.again: raise SystemExit(f"{P}/film.json is already there. Add --again to start over (the old one is kept as film-old.json).")
        os.replace(P + "/film.json", P + "/film-old.json")
    if bool(a.lyrics) == bool(a.idea): raise SystemExit('Give one of them: --lyrics song.srt, or --idea "what the film is about"')
    if a.drama and a.lyrics: raise SystemExit("--drama is a spoken story, it goes with --idea")
    flow = load(KIT + "/flow.json"); model = a.model or flow["default"]; m = flow["models"][model]; note = ""
    for d in ("cast", "places", "props", "stills", "clips", "carry", "out"): os.makedirs(f"{P}/{d}", exist_ok=True)
    song = None
    if a.song: song = "song" + os.path.splitext(a.song)[1].lower(); (os.path.abspath(a.song) != os.path.abspath(f"{P}/{song}")) and shutil.copy(a.song, f"{P}/{song}")
    sec = probe(f"{P}/{song}")["seconds"] if song else None; lines = []
    W = {}
    if a.lyrics:
        t = open(a.lyrics, encoding="utf-8-sig").read().replace("\r", ""); lines = timed(t); W = word_times(t)
        if not lines:
            if not sec: raise SystemExit("These lyrics have no times. Give the song too (--song), or make an .srt first.")
            lines = rough(t, sec); note = "ROUGH"
        if not lines: raise SystemExit("No words found in " + a.lyrics)
        if sec and lines[-1][1] > sec + .5: raise SystemExit(f"The lyrics end at {lines[-1][1]:.1f} s, the song at {sec:.1f} s. They do not belong together.")
    if a.drama: n = max(1, round(a.length / m["seconds"][-1])); step = m["seconds"][-1]; dur = n * step; sl = [(i * step, (i + 1) * step) for i in range(n)]
    else: dur = sec or (lines[-1][1] + 4 if lines else a.length); sl = slots(lines, dur, min(longest(m), 6) if a.lively else longest(m))
    e = loudness(f"{P}/{song}", sl) if song and not a.drama else [.5] * len(sl); rf = refrains([l[2] for l in lines])
    L = [dict(n=i + 1, start=round(x, 3), end=round(y, 3), text=t, refrain=rf[i], means="", feels="") for i, (x, y, t) in enumerate(lines)]
    for l in L:
        if (w := W.get(round(l["start"], 2))):
            w = w + [(l["end"], "")]; ws = [dict(text=x, start=round(p, 3), end=round(max(p + .05, w[i + 1][0]), 3)) for i, (p, x) in enumerate(w[:-1]) if x]
            if " ".join(q["text"] for q in ws) == l["text"]: l["words"] = ws; l["end"] = ws[-1]["end"] if not w[-2][1] else l["end"]
    S = [dict(n=i + 1, start=x, end=y, lines=[l["n"] for l in L if min(y, l["end"]) - max(x, l["start"]) > .35 or x - .2 <= l["start"] < y - .2], energy=e[i], size="", move="", place="", time="", cast=[], action="", motion="", why="", make="clip", **({"say": [], "after": None, "state": ""} if a.drama else {})) for i, (x, y) in enumerate(sl)]
    J = dict(engine=VERSION, title=a.title or "", kind="song" if lines else "drama" if a.drama else "idea", idea=a.idea or "", language=a.language or ("Bangla" if any(bangla(l[2]) for l in lines) else ""), song=song, times=note or "exact", duration=round(dur, 3), tall=a.tall, model=model, people=a.people or "", people_look=load(KIT + "/house.json")["people"], style=load(KIT + "/looks.json")[a.look], story={k: "" for k in STORY}, cast=[], places=[], props=[], lines=L, shots=S)
    if a.same_as:                                                       # the next episode: same people, places, things, look
        O = plan_of(a.same_as.rstrip("/\\")); J.update({k: O[k] for k in ("cast", "places", "props", "style", "people", "people_look", "tall", "language") if k in O}); [shutil.copy2(f"{a.same_as}/{d}/{f}", f"{P}/{d}/{f}") for d in ("cast", "places", "props") if os.path.isdir(f"{a.same_as}/{d}") for f in os.listdir(f"{a.same_as}/{d}")]
    save(J, P + "/film.json"); say(f"{len(L)} lines, {len(S)} shots, {dur:.1f} s -> {P}/film.json")
    if note: say("ROUGH times: these lyrics had none, so they were spread by length. Correct them against the song before the last join, or give an .srt.")
    say("Next: read references/director.md, understand every line, fill film.json, then: check")


def lines_of(s): return s.get("say") or [x for b in s.get("beats", []) for x in b.get("say", [])]
def wear(s, i): return (s.get("wear") or {}).get(i)


def check(J):
    out = []; fix = lambda w, h: out.append(("FIX ", w, h)); look = lambda w, h: out.append(("LOOK", w, h)); most = longest(load(KIT + "/flow.json")["models"][J["model"]])
    S, C, Q = J["shots"], {c["id"]: c for c in J["cast"]}, {p["id"]: p for p in J["places"]}
    for k in STORY:
        if not J["story"].get(k, "").strip(): fix(f"story.{k} is empty", "understand all the words first, then write it")
    if not C: fix("no cast", "at least one person: id, name, sex, age, look, clothes")
    for i in list(C) + list(Q):
        if not re.fullmatch(r"[a-z0-9_-]+", i): fix(f"id '{i}'", "small letters, digits, - and _ only: it becomes a file name")
    for c in C.values():
        if len((c.get("look", "") + " " + c.get("clothes", "")).split()) < 14: fix(f"cast {c['id']} is thin", "face shape, eyes, hair; clothes with colour and cloth. The same words go into every prompt")
        if J["people"] and not any(x in c.get("look", "").lower() for x in J["people"].lower().split()): fix(f"cast {c['id']} does not say {J['people']}", "write it in look, the user asked for it")
        if not c.get("sex"): fix(f"cast {c['id']} has no sex", "woman or man")
        if not str(c.get("age", "")).isdigit(): fix(f"cast {c['id']} has no age", "a number")
    for p in Q.values():
        if len(p.get("look", "").split()) < 8: fix(f"place {p['id']} is thin", "what stands where, where the light comes from, season")
    R = {p["id"]: p for p in J.get("props", [])}
    for p in R.values():
        if not re.fullmatch(r"[a-z0-9_-]+", p["id"]) or len(p.get("look", "").split()) < 5: fix(f"prop {p['id']} is thin", "id in small letters; look: size, colour, material, marks")
    for l in J["lines"]:
        if len(l["means"].split()) < 3: fix(f"line {l['n']} is not understood yet: {l['text']}", "means: what is really said here, idioms explained")
        if not l["feels"]: fix(f"line {l['n']} has no feeling", "one or two words")
        if not any(l["n"] in s["lines"] for s in S): fix(f"line {l['n']} has no shot", "add its number to the shot that plays there")
    if J["times"] == "ROUGH": look("the times of the words are only a guess", "make an .srt from the song, or correct start and end by ear")
    if S and (abs(S[0]["start"]) > .01 or abs(S[-1]["end"] - J["duration"]) > .05): fix("the shots do not cover the whole film", "first start 0, last end = duration")
    if [s["n"] for s in S] != list(range(1, len(S) + 1)): fix("shot numbers", "1, 2, 3 ... without a gap")
    prev, seen, run = None, [], 1
    for s in S:
        n = f"shot {s['n']} ({s['start']:.1f} s)"; d = s["end"] - s["start"]
        if prev and abs(prev["end"] - s["start"]) > .02: fix(f"hole or overlap before {n}", "start = end of the shot before")
        if s["make"] == "clip" and d > most + .05 and J["kind"] != "drama": fix(f"{n} is {d:.1f} s", f"one clip fills {most:.1f} s at most: split it")
        if d < 1.2: look(f"{n} is only {d:.1f} s", "join it with a neighbour, it costs a whole clip")
        if s["size"] not in SIZES: fix(f"{n} size '{s['size']}'", " ".join(SIZES))
        if s["move"] not in MOVES: fix(f"{n} move '{s['move']}'", " ".join(MOVES))
        if s["place"] not in Q: fix(f"{n} place '{s['place']}'", "use an id from places")
        for c in s["cast"]:
            if c not in C: fix(f"{n} cast '{c}'", "use ids from cast")
        if len(s["cast"]) > 2: fix(f"{n} has {len(s['cast'])} named people", "two at most, faces mix up above that")
        if len(s["action"].split()) < 8: fix(f"{n} action is empty or thin", "one visible thing that happens, with face and hands")
        if len(s["motion"].split()) < 4: fix(f"{n} motion is empty or thin", "one small act, plus wind, water, cloth or light")
        if not s["why"].strip(): fix(f"{n} has no why", "how it shows the line, or moves the story")
        if m := re.search(WILD, s["action"] + " " + s["motion"], re.I): fix(f"{n}: '{m[0]}'", "house style is calm: no shake, whip, flash or neon")
        if re.search(r"sindoor|vermil+ion|সিঁদুর", s["action"] + s["motion"], re.I): fix(f"{n} has sindoor", "never in this house, take it out")
        r = re.fullmatch(r"reuse:(\d+)", s["make"])
        if s["make"] not in ("clip", "still") and not r: fix(f"{n} make '{s['make']}'", "clip, still, or reuse:NUMBER")
        if r and not any(x["n"] == int(r[1]) and x["make"] == "clip" for x in S): fix(f"{n} reuses shot {r[1]}", "that shot is not a clip")
        for i in s.get("props", []):
            if i not in R: fix(f"{n} prop '{i}'", "use ids from props")
        for i, o in (s.get("wear") or {}).items():
            if i not in s["cast"] or o not in C.get(i, {}).get("outfits", {}): fix(f"{n} wear {i}: {o}", "write it under outfits of that person")
        if (k := s.get("after")):
            if not any(x["n"] == k and x["n"] < s["n"] for x in S): fix(f"{n} after {k}", "the number of an earlier shot")
            elif len(s.get("state", "").split()) < 5: fix(f"{n} goes on from shot {k} but has no state", "state: who stands or kneels where, what they hold, where they look")
        B = s.get("beats", [])
        if B and (len(B) > 3 or any(len(b.get("action", "").split()) < 5 or b.get("size") not in SIZES for b in B)): fix(f"{n} beats", "2 or 3 inside one clip, each with size and action")
        words = sum(len(x["text"].split()) for x in lines_of(s))
        if words > d * 2.1: fix(f"{n} has {words} spoken words", f"{int(d * 2.1)} at most, the rest is cut off")
        for x in lines_of(s):
            if x["who"] not in s["cast"]: fix(f"{n}: {x['who']} speaks but is not in the shot", "add the id to cast")
        k = norm(s["action"]); near = next((x for x in seen if difflib.SequenceMatcher(None, x[1], k).ratio() > .82), None)
        if k and near and not r: look(f"{n} nearly repeats shot {near[0]}", "change something, or save credits with reuse:" + str(near[0]))
        seen.append((s["n"], k)); run = run + 1 if prev and prev["size"] == s["size"] else 1
        if run == 3 and s["size"]: look(f"three '{s['size']}' shots in a row at {n}", "change one")
        prev = s
    if J["kind"] == "drama" and S and not any(lines_of(s) for s in S): look("nobody speaks in this drama", 'say: [{"who": "id", "text": "..."}]')
    if len(S) > 3 and any(s["cast"] for s in S) and not any(s["size"] == "close" for s in S): look("no close-up in the whole film", "feeling lives in faces")
    if len(S) > 3 and not any(s["size"] in ("far", "wide") for s in S[:3]): look("the first shots never show where we are", "one wide shot early")
    return out


def report(r):
    for k, w, h in r: say(f"{k}  {w}\n        {h}")
    n = sum(x[0] == "FIX " for x in r); say(f"{n} to fix, {len(r) - n} to look at" if r else "Everything is fine."); return n


# ---------------------------------------------------------------- free credits
def price(m): return m.get("per_clip") or m["per_second"] * m["seconds"][-1]


def fit(J, room):
    """Keep the shots that matter most as clips. The others show a clip of the same refrain again, or a picture with a slow camera."""
    S = J["shots"]; ref = {l["n"]: l["refrain"] for l in J["lines"]}; ids = lambda s: {ref[n] for n in s["lines"] if ref.get(n) is not None}; seen = set(); score = {}
    for s in S:
        again = ids(s) and ids(s) <= seen; seen |= ids(s)
        score[s["n"]] = s["energy"] + (.6 if s["n"] in (1, len(S)) else 0) + (.35 if s["cast"] else 0) + (.2 if s["size"] in ("close", "far", "wide") else 0) - (.8 if again else 0) + (5 if lines_of(s) else 0)
    keep = set(sorted(score, key=lambda n: (-score[n], n))[:room]); last = None
    for s in S:
        if s["n"] in keep: s["make"] = "clip"; last = s["n"]; continue
        same = [x["n"] for x in S if x["n"] in keep and ids(x) & ids(s) and x["n"] != last and x["n"] != s["n"] + 1]
        s["make"] = f"reuse:{same[0]}" if same else "still"; last = same[0] if same else None


def budget(a, J, P):
    flow = load(KIT + "/flow.json")
    if a.model: J["model"] = a.model
    m = flow["models"][J["model"]]; cost = price(m); a_day = flow["free_credits_a_day"] // cost; S = J["shots"]
    if a.all: [s.update(make="clip") for s in S]
    if a.days: fit(J, max(1, a.days * a_day))
    save(J, P + "/film.json"); c = [s for s in S if s["make"] == "clip"]; r = sum(s["make"].startswith("reuse") for s in S); st = sum(s["make"] == "still" for s in S); days = math.ceil(len(c) / a_day)
    say(f"{m['name']}: {cost} credits a clip, {a_day} clips a day with {flow['free_credits_a_day']} free credits")
    say(f"{len(S)} shots, {J['duration']:.0f} s: {len(c)} new clips, {r} shown again, {st} pictures with a slow camera")
    say(f"{len(c) * cost} credits = {days} free day{'s' * (days != 1)}, when no clip has to be made twice. Prices checked {flow['checked']}: look at the price in Flow before you generate.")
    if a.days and J["kind"] == "drama" and len(c) < len(S): say("LOOK  some spoken shots may now be silent pictures: read film.json again")
    for k, x in flow["models"].items(): n = flow["free_credits_a_day"] // price(x); say(f"  {k:<11} {price(x):>3} credits, {n} clips and {n * x['seconds'][-1]:>2} s a day, {math.ceil(len(c) / n)} days   {x['note']}")


# ---------------------------------------------------------------- prompts for Flow
FIXES = {
 "changed": "Keep the face, hair, clothes and colours of the reference pictures exactly, from the first frame to the last. Only one small movement.",
 "still": "The person clearly does the action, from start to end. Hair, cloth, water or light react to it.",
 "warped": "Slower and simpler: one person moves, one thing at a time, simple background, steady camera.",
 "messy": "Fewer things in the picture: one clear subject, plain background, simple hands, no text.",
 "flat": "More depth: something soft in front, the person in the middle, the place far behind, light from one side.",
 "extra": "Only the named people are in the picture, each of them once. No one else enters.",
 "missing": "Everything named in the action is visible from the first frame and stays visible.",
 "voice": "Only the named person speaks, only the words in quotation marks, slowly and clearly. The others listen with closed lips.",
 "music": "Complete silence behind the voice except soft room sound. No music at all."}


def person(c, J, outfit=None):
    h = load(KIT + "/house.json"); skin = J["people_look"] if woman(c) else J["people_look"].replace("beautiful", "handsome")
    return f"{c['name']}, a {c['age']}-year-old {c['sex']}: {skin}, {c['look']}, wearing {c['outfits'][outfit] if outfit else c['clothes']}" + (f", {h['hair']}" if woman(c) else "")


def sheet_prompt(J, c, outfit=None):
    """Three views on grey. The two far views have soft faces, so the video model takes the face from the close one."""
    h = load(KIT + "/house.json"); name = c["name"]
    keep = "Use the attached picture of the same person: exactly the same face, hair and body, only the clothes change. " if outfit else ""
    return f"{keep}Character sheet of one invented person on a plain mid-grey studio background, wide 16:9 picture, three views side by side. Left: whole body, three-quarter view from the front, the face softly blurred. Middle: whole body, three-quarter view from the back, the face not visible or softly blurred. Right: large sharp close-up of the face from the front, calm, both eyes visible, with the name {name} in small clear letters under it. Same person, same clothes in all three views, empty hands. {person(c, J, outfit)}. {h['light']}. {J['style']}. No other text."


def prompt(J, kind, x):
    h = load(KIT + "/house.json"); st = f"{J['style']}. {h['grade']}"; shape = "Tall 9:16 picture" if J["tall"] else "Wide 16:9 picture"
    if kind == "cast": return sheet_prompt(J, x)
    if kind == "place": return f"{shape} of an empty place without people, the whole room or view is visible: {x['look']}. {st}. No text."
    if kind == "prop": return f"One single object on a plain mid-grey studio background, seen clearly from the front: {x['look']}. {J['style']}. No text, no hands."
    C = {c["id"]: c for c in J["cast"]}; p = next(q for q in J["places"] if q["id"] == x["place"]); who = [C[i] for i in x["cast"]]; beats = x.get("beats") if kind == "clip" else None; how = lambda z: f"{C[z['who']]['name']} says{' in ' + J['language'] if J['language'] else ''}" + (f", {v}" if (v := z.get("how") or C[z["who"]].get("voice")) else "") + f': "{z["text"]}"'
    if beats: r = f"{shape}, {len(beats)} camera shots in this order, clean cuts between them. " + " ".join(f"Shot {i + 1}: {SIZES[b['size']].lower()}. {b['action'].rstrip('.')}. " + " ".join(how(z) for z in b.get("say", [])) for i, b in enumerate(beats)) + f" Place in all shots: {p['look'].rstrip('.')}, {x['time'] or 'same light'}. "
    else: r = f"{shape}, one single shot without a cut. {SIZES[x['size']]}. {x['action'].rstrip('.')}. Place: {p['look'].rstrip('.')}, {x['time'] or 'same light'}. "
    if x.get("after"): r += f"This goes on from the moment before. The attached frame of shot {x['after']} shows where everything is: {x.get('state', '').rstrip('.')}. Begin exactly like that, same room, same places, same light. "
    if who: r += "Keep exactly the face, hair and clothes of the reference pictures. Each person appears only once, nobody else enters. " + ". ".join(person(c, J, wear(x, c["id"])) for c in who) + f". {h['light']}. "
    if x.get("props"): r += "Things that must look like their pictures: " + ", ".join(q["name"] for q in J["props"] if q["id"] in x["props"]) + ". "
    room = "Faces and hands in the upper half, the lower third calm and darker. " if J["kind"] == "song" else ""
    if kind == "still": return r + f"{st}. {room}No text."
    r += (f"Movement: {x['motion'].rstrip('.')}. " if not beats else "") + f"{MOVES[x['move']]}. {h['calm']}. {st}. {room}"
    if lines_of(x): r += (" ".join(how(z) for z in x["say"]) + " " if x.get("say") else "") + "Clear natural voices, lips match the words. Only soft room sound, no music. "
    else: r += "Nobody speaks, lips stay closed. Only soft natural sound, no music. "
    return r + "".join(FIXES[f] + " " for f in x.get("fix", [])) + "No subtitles, no text, no logo."


def days_of(J):
    flow = load(KIT + "/flow.json"); n = flow["free_credits_a_day"] // price(flow["models"][J["model"]]); c = [s for s in J["shots"] if s["make"] == "clip"]; return [c[i:i + n] for i in range(0, len(c), n)]


def attach(s): return [f"cast/{i}" + (f".{wear(s, i)}" if wear(s, i) else "") for i in s["cast"]] + [f"places/{s['place']}"] + [f"props/{i}" for i in s.get("props", [])]


def carried(P, s):
    """Frames of the shot before, so that people stand where they stood. None when nothing is carried, [] when the clip is still missing."""
    k = s.get("after")
    if not k: return None
    d = P + "/carry"; os.makedirs(d, exist_ok=True); mine = sorted(f for f in os.listdir(d) if f.startswith(f"{k:03d}-"))
    if not mine and (c := find(P, "clips", f"{k:03d}")) and c.endswith(VIDEO):
        import cv2
        im = frame(c, max(0, probe(c)["seconds"] - .25))
        if im is not None: cv2.imencode(".jpg", im, [1, 95])[1].tofile(f"{d}/{k:03d}-last.jpg"); mine = [f"{k:03d}-last.jpg"]
    return [f"carry/{f}" for f in mine]


def keep_frame(J, P, n, at):
    import cv2
    c = find(P, "clips", f"{n:03d}")
    if not c: raise SystemExit(f"Shot {n} has no clip yet")
    os.makedirs(P + "/carry", exist_ok=True); sec = probe(c)["seconds"]
    for t in at:
        im = frame(c, min(max(0, t), sec - .1)); f = f"{P}/carry/{n:03d}-{t:04.1f}s.jpg"; cv2.imencode(".jpg", im, [1, 95])[1].tofile(f); say(f)
    x = f"{P}/carry/{n:03d}-last.jpg"; os.path.exists(x) and os.remove(x); say(f"Shots with after: {n} now show these frames on the desk. Run desk again.")


def redo(J, P, n, why):
    s = next((s for s in J["shots"] if s["n"] == n), None)
    if not s: raise SystemExit(f"There is no shot {n}")
    if why and why not in s.setdefault("fix", []): s["fix"].append(why)
    f = find(P, "clips", f"{n:03d}")
    if f: os.makedirs(P + "/old", exist_ok=True); os.replace(f, f"{P}/old/{n:03d}-{int(os.path.getmtime(f))}{os.path.splitext(f)[1]}")
    for x in os.listdir(P + "/carry") if os.path.isdir(P + "/carry") else []: x.startswith(f"{n:03d}-") and os.remove(f"{P}/carry/{x}")
    save(J, P + "/film.json"); say(f"Shot {n} is made again" + (f", its prompt now says: {FIXES[why]}" if why else "") + ". The old clip is in old/."); desk(J, P)


def desk(J, P):
    bad = check(J)
    if any(x[0] == "FIX " for x in bad): report(bad); raise SystemExit("Fix the FIX lines first.")
    flow = load(KIT + "/flow.json"); m = flow["models"][J["model"]]; have = lambda d, i: next((f"{d}/{i}{e}" for e in PICTURE + VIDEO if os.path.exists(f"{P}/{d}/{i}{e}")), None)
    pics = [dict(name=c["name"], file=f"cast/{c['id']}", text=prompt(J, "cast", c), done=have("cast", c["id"])) for c in J["cast"]] + [dict(name=f"{c['name']}, {o}", file=f"cast/{c['id']}.{o}", text=sheet_prompt(J, c, o), attach=[f"cast/{c['id']}"], done=have("cast", f"{c['id']}.{o}")) for c in J["cast"] for o in c.get("outfits", {})] + [dict(name=p.get("name", p["id"]), file=f"props/{p['id']}", text=prompt(J, "prop", p), done=have("props", p["id"])) for p in J.get("props", [])] + [dict(name=p.get("name", p["id"]), file=f"places/{p['id']}", text=prompt(J, "place", p), done=have("places", p["id"])) for p in J["places"]]
    item = lambda s, d, k: dict(name=f"Shot {s['n']}", file=f"{d}/{s['n']:03d}", text=prompt(J, k, s), attach=attach(s), carry=carried(P, s), why=s["why"], at=s["start"], done=have(d, f"{s['n']:03d}"))
    D = dict(title=J["title"] or "My film", version=VERSION, tall=J["tall"], model=m["name"], seconds=m["seconds"][-1], cost=price(m), free=flow["free_credits_a_day"], busy=flow["busy_hours_utc"], address=flow["address"], pictures=pics, stills=[item(s, "stills", "still") for s in J["shots"] if s["make"] == "still"], days=[[item(s, "clips", "clip") for s in d] for d in days_of(J)])
    page = open(KIT + "/desk.html", encoding="utf8").read().replace("/*DATA*/null", json.dumps(D, ensure_ascii=False).replace("</", "<\\/")); open(P + "/desk.html", "w", encoding="utf8").write(page)
    T = [f"# Prompts: {D['title']}", "", f"{m['name']}, {m['seconds'][-1]} seconds, {'9:16' if J['tall'] else '16:9'}, 1 result each.", ""]
    for head, group in [("Pictures first", pics), ("Pictures for the quiet shots", D["stills"])] + [(f"Day {i + 1}", d) for i, d in enumerate(D["days"])]:
        if group: T += [f"## {head}", ""] + [f"### {x['name']} -> {x['file']}\n" + (f"Attach: {', '.join(x['attach'])}\n" if x.get("attach") else "") + f"\n```\n{x['text']}\n```\n" for x in group]
    open(P + "/prompts.md", "w", encoding="utf8").write("\n".join(T)); save(dict(made=datetime.datetime.now().timestamp()), P + "/desk-time.json")
    say(f"{P}/desk.html: {len(pics)} pictures, {len(D['stills'])} quiet shots, {sum(map(len, D['days']))} clips over {len(D['days'])} days. The same as text: prompts.md")


# ---------------------------------------------------------------- downloads and looking
def wanted(J, what):
    if what == "clips": return [("clips", f"{s['n']:03d}") for d in days_of(J) for s in d]
    return [("cast", c["id"]) for c in J["cast"]] + [("cast", f"{c['id']}.{o}") for c in J["cast"] for o in c.get("outfits", {})] + [("props", p["id"]) for p in J.get("props", [])] + [("places", p["id"]) for p in J["places"]] + [("stills", f"{s['n']:03d}") for s in J["shots"] if s["make"] == "still"]


def find(P, d, i): return next((f"{P}/{d}/{i}{e}" for e in VIDEO + PICTURE if os.path.exists(f"{P}/{d}/{i}{e}")), None)


def collect(a, J, P):
    kind = VIDEO if a.what == "clips" else PICTURE; src = os.path.expanduser(a.source); W = wanted(J, a.what); led = P + "/collected.json"; old = load(led) if os.path.exists(led) else {}
    since = 0 if a.all else (load(P + "/desk-time.json")["made"] if os.path.exists(P + "/desk-time.json") else 0)
    if not os.path.isdir(src): raise SystemExit(f"No such folder: {src}")
    key = lambda f: f"{os.path.basename(f)}|{os.path.getsize(f)}"
    F = [os.path.join(src, f) for f in os.listdir(src) if f.lower().endswith(kind)]; F = sorted((f for f in F if os.path.getmtime(f) >= since and key(f) not in old), key=lambda f: (os.path.getmtime(f), f))
    if a.only: W = [w for w in W if w[1] in {x.zfill(3) if x.isdigit() else x for x in a.only.split(",")}]; free = list(W)
    else: free = [w for w in W if not find(P, *w)]
    pairs = []; rest = []
    for f in F:                                                        # a file that already carries its name goes there
        b = os.path.splitext(os.path.basename(f))[0].lower(); w = next((w for w in free if b == w[1] or re.match(rf"(shot[ _-]*)?0*{re.escape(w[1].lstrip('0') or '0')}(?!\d)", b) and w[1].isdigit() and len(b) < 14), None)
        if w: pairs.append((f, w)); free.remove(w)
        else: rest.append(f)
    pairs += list(zip(rest, free)); left = rest[len(free):]
    if not pairs: raise SystemExit("Nothing new to collect." + (" Every place is filled. To make one again: --only NUMBER" if not free else f" No new {a.what} in {src}. Older files: add --all."))
    for f, (d, i) in pairs:
        if (x := find(P, d, i)): os.makedirs(P + "/old", exist_ok=True); os.replace(x, f"{P}/old/{i}-{int(os.path.getmtime(x))}{os.path.splitext(x)[1]}")
        shutil.copy2(f, f"{P}/{d}/{i}{os.path.splitext(f)[1].lower()}"); old[key(f)] = f"{d}/{i}"; say(f"  {os.path.basename(f)[:60]}  ->  {d}/{i}")
    save(old, led); miss = [f"{d}/{i}" for d, i in wanted(J, a.what) if not find(P, d, i)]
    say(f"{len(pairs)} collected in the order they were downloaded, {len(miss)} still to make" + (": " + ", ".join(miss[:12]) if miss else "")); left and say(f"{len(left)} more files had no free place")
    if a.what == "clips": sheet(J, P)
    say("The originals stay where they were. Look at the sheet: is every clip in the right place? Wrong ones: swap -p P 3 5")


def swap(J, P, x, y):
    for a, b, t in ((x, "swap", 0), (y, x, 1), ("swap", y, 2)):
        a, b = (v if v == "swap" else f"{int(v):03d}" for v in (a, b)); f = find(P, "clips", a)
        if f: os.replace(f, f"{P}/clips/{b}{os.path.splitext(f)[1]}")
    say(f"Clips {x} and {y} changed places"); sheet(J, P)


def frame(f, at=None):
    import cv2, numpy as np
    if f.lower().endswith(PICTURE): return cv2.imdecode(np.fromfile(f, np.uint8), cv2.IMREAD_COLOR)
    t = probe(f)["seconds"] * .5 if at is None else at; b = subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", f, "-frames:v", "1", "-f", "image2pipe", "-c:v", "png", "-"], capture_output=True).stdout
    return cv2.imdecode(np.frombuffer(b, np.uint8), cv2.IMREAD_COLOR) if b else None


def cover_fit(im, w, h):
    import cv2
    k = max(w / im.shape[1], h / im.shape[0]); im = cv2.resize(im, (math.ceil(im.shape[1] * k), math.ceil(im.shape[0] * k)), interpolation=cv2.INTER_AREA if k < 1 else cv2.INTER_LANCZOS4); y, x = (im.shape[0] - h) // 2, (im.shape[1] - w) // 2; return im[y:y + h, x:x + w].copy()


def source(J, P, s):
    """(kind, file) that plays in this shot. A shot without its clip falls back to a picture."""
    r = re.fullmatch(r"reuse:(\d+)", s["make"]); n = int(r[1]) if r else s["n"]; c = next((f"{P}/clips/{n:03d}{e}" for e in VIDEO if os.path.exists(f"{P}/clips/{n:03d}{e}")), None)
    if c and s["make"] != "still": return "clip", c
    t = find(P, "stills", f"{s['n']:03d}"); return ("still", t) if t else (None, None)


def sheet(J, P):
    import cv2, numpy as np
    from PIL import Image, ImageDraw, ImageFont
    w, h = (180, 320) if J["tall"] else (400, 225); col = 8 if J["tall"] else 4; S = J["shots"]; rows = math.ceil(len(S) / col); im = Image.new("RGB", (col * (w + 12) + 12, rows * (h + 58) + 12), (12, 18, 28)); d = ImageDraw.Draw(im); f = ImageFont.truetype(FONTS + "/BalooDa2.ttf", 17)
    for i, s in enumerate(S):
        x, y = 12 + i % col * (w + 12), 12 + i // col * (h + 58); k, p = source(J, P, s); g = frame(p) if p else None
        if g is not None: im.paste(Image.fromarray(cv2.cvtColor(cover_fit(g, w, h), cv2.COLOR_BGR2RGB)), (x, y))
        else: d.rectangle((x, y, x + w, y + h), fill=(24, 40, 58)); d.text((x + 12, y + 10), "not made yet", font=f, fill=(120, 150, 180))
        t = s["action"]; d.text((x, y + h + 2), f"{s['n']}  {s['start']:.0f} s  {s['make']}", font=f, fill=(90, 220, 200)); d.text((x, y + h + 24), t[:w // 9] + ("..." if len(t) > w // 9 else ""), font=f, fill=(225, 235, 245))
    im.save(P + "/sheet.jpg", quality=90); say(f"Look at {P}/sheet.jpg")


# ---------------------------------------------------------------- the words on the picture
def srt_time(t): m = int(round(max(0, t) * 1000)); return f"{m // 3600000:02d}:{m // 60000 % 60:02d}:{m // 1000 % 60:02d},{m % 1000:03d}"
def srt_text(rows): return "\n".join(f"{i + 1}\n{srt_time(a)} --> {srt_time(b)}\n{t}\n" for i, (a, b, t) in enumerate(rows))


def spoken(J, spans):
    """[(start, end, text)] of a drama, shared out inside each clip."""
    out = []
    for s, (a, b) in zip(J["shots"], spans):
        x_ = lines_of(s); tot = sum(len(x["text"]) for x in x_) or 1; at = a + .4
        for x in x_: e = at + (b - a - .7) * len(x["text"]) / tot; out.append((at, e, x["text"])); at = e
    return out


def corner(W, H, brand, logo):
    """Channel logo and name, top left, one column of one width, 60% see-through."""
    import numpy as np
    from PIL import Image, ImageDraw, ImageFont
    from words import width as text_width
    if not brand and not logo: return None
    u = min(W, H) / 1080; w = int(150 * u); im = Image.new("RGBA", (W, H)); d = ImageDraw.Draw(im); x, y = int(48 * u), int((48 if W > H else 190) * u)
    if logo: g = Image.open(logo).convert("RGBA"); g.thumbnail((w, w)); im.alpha_composite(g, (x + (w - g.width) // 2, y)); y += g.height + int(8 * u)
    for t in (brand or "").split()[:3]:
        s = int(40 * w / max(1, text_width(t, 40))); s = min(s, int(60 * u)); f = ImageFont.truetype(FONTS + "/BalooDa2.ttf", s); f.set_variation_by_axes([800]); b = d.textbbox((x + w / 2, y), t, font=f, anchor="mt"); d.text((x + w / 2, y), t, font=f, anchor="mt", fill="white", stroke_width=1, stroke_fill=(10, 14, 20)); y = b[3] + int(8 * u)
    a = np.asarray(im).astype("f4"); box = im.getbbox(); a = a[box[1]:box[3], box[0]:box[2]]; return box[0], box[1], a[..., 2::-1].copy(), a[..., 3:] / 255 * .4


# ---------------------------------------------------------------- one long film
def clip_frames(f, seconds, W, H, start, slow, rich=True):
    import numpy as np
    vf = (f"setpts={slow:.5f}*PTS," if slow > 1.002 else "") + (f"minterpolate=fps={FPS}:mi_mode=blend" if slow > 1.002 else f"fps={FPS}") + f",scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},setsar=1,tpad=stop_mode=clone:stop_duration={seconds:.2f}" + (",vibrance=intensity=0.1" if rich else "")
    n = round(seconds * FPS); p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{start:.3f}", "-i", f, "-an", "-vf", vf, "-frames:v", str(n), "-pix_fmt", "bgr24", "-f", "rawvideo", "-"], stdout=subprocess.PIPE); z = W * H * 3
    try:
        for _ in range(n):
            b = p.stdout.read(z)
            if len(b) < z: raise SystemExit(f"{f} could not be read to the end. Download it again.")
            yield np.frombuffer(b, np.uint8).reshape(H, W, 3)
    finally: p.kill(); p.stdout.close(); p.wait()


def still_frames(im, seconds, W, H):
    """One slow push-in with sub-pixel steps, so nothing trembles."""
    import cv2, numpy as np
    big = cover_fit(im, int(W * 1.12), int(H * 1.12)); n = round(seconds * FPS); bh, bw = big.shape[:2]
    for i in range(n):
        t = i / max(1, n - 1); z = 1 + .07 * t; w, h = bw / z, bh / z; k = W / w; x, y = (bw - w) / 2, (bh - h) * .42; yield cv2.warpAffine(big, np.float32([[k, 0, -x * k], [0, H / h, -y * H / h]]), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)


def voices(S, src, spans, out):
    """The sound of the clips one after the other, with tiny fades so that no cut clicks."""
    import numpy as np, wave
    R = 48000; T = np.zeros((round(spans[-1][1] * R) + R, 2), "f4"); f = np.linspace(0, 1, 960)[:, None]
    for s, (k, p), (a, b) in zip(S, src, spans):
        if s.get("hit"): x = impact(); i = round(max(0, a - .03) * R); x = x[:len(T) - i]; T[i:i + len(x)] += x * .8
        if k != "clip" or not probe(p)["sound"]: continue
        x = np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{s.get('begin', 0):.3f}", "-i", p, "-vn", "-ac", "2", "-ar", str(R), "-t", f"{b - a:.3f}", "-f", "f32le", "-"], capture_output=True, check=True).stdout, "<f4").reshape(-1, 2).copy()
        if len(x) > 2000: x[:960] *= f; x[-960:] *= f[::-1]; i = round(a * R); T[i:i + len(x)] += x[:len(T) - i]
    with wave.open(out, "wb") as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(R); w.writeframes((np.clip(T[:round(spans[-1][1] * R)], -1, 1) * 32767).astype("<i2").tobytes())


def teaser(a, J, S, src, info, spans, said):
    """The strongest moments, three seconds each, before the film begins."""
    if J["kind"] == "song": raise SystemExit("--teaser is for a drama or a film. A song starts with its own first second.")
    T = 3.; first, at = [], 0.
    for n in [int(x) for x in a.teaser.split(",")]:
        i = next((i for i, s in enumerate(S) if s["n"] == n), None)
        if i is None: raise SystemExit(f"There is no shot {n} for the teaser")
        d = min(T, spans[i][1] - spans[i][0]); first.append((dict(S[i], begin=max(0, (spans[i][1] - spans[i][0] - d) / 2), hit=True), src[i], info[i], (at, at + d))); at += d
    mv = lambda x: [(p + at, q + at) for p, q in x]; J = dict(J, duration=J["duration"] + at); S = [dict(s, hit=True) if i == 0 else s for i, s in enumerate(S)]
    return J, [f[0] for f in first] + S, [f[1] for f in first] + src, [f[2] for f in first] + info, [f[3] for f in first] + mv(spans), [(p + at, q + at, t) for p, q, t in said]


def impact(R=48000):
    """A deep soft hit, made here. It covers the small jump in room sound between two clips."""
    import numpy as np
    t = np.arange(int(R * 1.4)) / R; f = 38 + 50 * np.exp(-t * 9); x = np.sin(2 * np.pi * np.cumsum(f) / R) * np.exp(-t * 3.2); n = np.random.default_rng(3).normal(size=len(t)); n = np.convolve(n, np.ones(90) / 90, "same") * np.exp(-t * 14) * 2.5; return ((x + n) * .5 * np.clip(t * 200, 0, 1))[:, None].astype("f4")


def join(a, J, P):
    import cv2, numpy as np
    from words import Words
    if not J["shots"]: raise SystemExit("No shots.")
    W, H = (1080, 1920) if J["tall"] else (1920, 1080); drama = J["kind"] == "drama"; S = J["shots"]; melt = 0 if drama else MELT
    if a.draft: W, H = W // 2, H // 2
    src = [source(J, P, s) for s in S]; miss = [s["n"] for s, (k, _) in zip(S, src) if not k]
    if miss and not a.draft: raise SystemExit(f"Not made yet: shot {', '.join(map(str, miss))}. Make them, or use --draft to see the film with empty places.")
    if a.logo and not os.path.exists(a.logo): raise SystemExit(f"No such picture: {a.logo}")
    info = [probe(p) if k == "clip" else None for k, p in src]
    if drama:                                                          # speech keeps its own speed: the clips decide the length
        t = 0; spans = []
        for s, i in zip(S, info): d = max(1, round(((i["seconds"] - .08) if i else s["end"] - s["start"]) * FPS)) / FPS; spans.append((t, t + d)); t += d
        J = dict(J, duration=t)
    else: spans = [(s["start"], s["end"]) for s in S]
    if a.words == "mark" and J["kind"] != "song": raise SystemExit("The marker over the sung word is only for songs. A drama, film or short gets --words plain.")
    mode = a.words or ("mark" if J["kind"] == "song" else "plain" if a.subs else "none"); said = spoken(J, spans) if drama else []
    if a.teaser: J, S, src, info, spans, said = teaser(a, J, S, src, info, spans, said)
    total = round(J["duration"] * FPS); os.makedirs(P + "/out", exist_ok=True); name = "draft" if a.draft else "film"; out = f"{P}/out/{name}.mp4"; quiet = f"{P}/out/{name}-silent.mp4"
    text = Words(W, H, [] if mode == "none" else J["lines"], mode, J["title"], a.brand, a.credit, J["duration"], said if mode == "plain" else [], J["language"]); srt = srt_text([(l["start"], l["end"], l["text"]) for l in J["lines"]] or said)
    mark = corner(W, H, a.brand, a.logo); y = np.linspace(0, 1, H); lo = .50 if J["tall"] else .55; k = np.clip((y - lo) / .24, 0, 1); fall = (.56 * k * k * (3 - 2 * k))[:, None, None]; shades = {}
    curve = np.clip(np.interp(np.arange(256) / 255, [0, .12, .28, .5, .75, 1], [.006, .1, .285, .52, .79, .99]) * 255 + .5, 0, 255).astype(np.uint8)
    enc = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-", "-vf", "format=yuv420p", "-c:v", "libx264", "-preset", "veryfast" if a.draft else "medium", "-crf", "24" if a.draft else "18", "-movflags", "+faststart", quiet], stdin=subprocess.PIPE)
    def play(i):
        """Frames of shot i, with a tail that melts into the next one."""
        d = spans[i][1] - spans[i][0] + (melt if i + 1 < len(S) else 0) + 2 / FPS; k, p = src[i]
        if k == "clip":
            have = info[i]["seconds"]; slow = 1 if drama else min(SLOW, max(1, d / max(.1, have - .05))); spare = max(0, have - d / slow - .05); return clip_frames(p, d, W, H, S[i]["begin"] if "begin" in S[i] else 0 if drama else min(spare * .5, .5), slow, not a.no_grade)
        if k == "still": return still_frames(frame(p), d, W, H)
        im = np.zeros((H, W, 3), np.uint8); im[:] = (58, 40, 24); cv2.putText(im, f"Shot {S[i]['n']}", (W // 12, H // 5), cv2.FONT_HERSHEY_SIMPLEX, H / 500, (200, 170, 120), 2, cv2.LINE_AA); return still_frames(im, d, W, H)
    edge = [round(x[0] * FPS) for x in spans] + [total]; old = None; tail = round(melt * FPS); done = 0
    try:
        for i in range(len(S)):
            now = play(i)
            for j in range(edge[i + 1] - edge[i]):
                g = next(now)
                if old is not None and j < tail:
                    u = (j + 1) / (tail + 1); u = u * u * (3 - 2 * u); o = next(old, None)
                    if o is not None: g = cv2.addWeighted(o, 1 - u, g, u, 0)
                g = g.copy() if a.no_grade else cv2.LUT(g, curve); t = done / FPS; v = round(text.dark(t) * 50)
                if v: shades.setdefault(v, (256 * (1 - fall * v / 50)).astype(np.uint16)); g = (g.astype(np.uint16) * shades[v] >> 8).astype(np.uint8)
                left = min(done, total - 1 - done) / (FPS * .8)
                if mark: x, y, c, al = mark; h, w = c.shape[:2]; r = g[y:y + h, x:x + w]; r[:] = (r * (1 - al) + c * al).astype(np.uint8)
                text.draw(g, t)
                if left < 1: g = (g * left).astype(np.uint8)
                enc.stdin.write(g.tobytes()); done += 1
            if old is not None: old.close()
            old = now
            if i % 5 == 4 or i + 1 == len(S): say(f"  shot {i + 1} of {len(S)}")
    except BrokenPipeError: pass
    enc.stdin.close()
    if enc.wait(): raise SystemExit("ffmpeg stopped, see the lines above.")
    song = f"{P}/{J['song']}" if J["song"] else None; dur = total / FPS; loud = f"loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000,afade=t=out:st={max(0, dur - 1.2):.2f}:d=1.2"; cmd = ["ffmpeg", "-v", "error", "-y", "-i", quiet]; wav = P + "/out/voices.wav"
    if song and not drama and not a.clip_sound: cmd += ["-i", song, "-filter_complex", f"[1:a]{loud}[s]"]
    elif drama or not song or a.clip_sound:
        voices(S, src, spans, wav); cmd += ["-i", wav]
        if song: v = .22 if drama else 1; cmd += ["-stream_loop", "-1" if drama else "0", "-i", song, "-filter_complex", (f"[1:a]asplit[a][k];[2:a]aresample=48000,volume={v}[m];[m][k]sidechaincompress=threshold=0.03:ratio=6:attack=20:release=400[d];[a][d]amix=inputs=2:normalize=0,{loud}[s]" if drama else f"[1:a]volume=0.25[a];[2:a]aresample=48000[m];[a][m]amix=inputs=2:normalize=0,{loud}[s]")]
        else: cmd += ["-filter_complex", f"[1:a]{loud}[s]"]
    subprocess.run(cmd + ["-map", "0:v", "-map", "[s]", "-c:v", "copy", "-c:a", "aac", "-b:a", "256k", "-t", f"{dur:.3f}", "-movflags", "+faststart", out], check=True)
    os.remove(quiet); os.path.exists(wav) and os.remove(wav)
    if srt.strip(): open(f"{P}/out/{name}.srt", "w", encoding="utf8").write(srt)
    r = probe(out); say(f"{out}: {r['w']}x{r['h']}, {r['seconds']:.1f} s, {sum(k == 'clip' for k, _ in src)} moving shots, {sum(k == 'still' for k, _ in src)} pictures" + (f", {len(miss)} empty places" if miss else ""))
    if abs(r["seconds"] - dur) > .15: say(f"LOOK  it should be {dur:.1f} s long")
    small = [s["n"] for s, i in zip(S, info) if i and min(i["w"], i["h"]) < 700]
    if small and not a.draft: say(f"LOOK  shots {', '.join(map(str, small))} are smaller than 720p and look soft")


def doctor():
    ok = True
    for n, h in (("ffmpeg", "Windows: winget install Gyan.FFmpeg   Mac: brew install ffmpeg   Linux: sudo apt install ffmpeg"), ("ffprobe", "comes with ffmpeg")):
        f = shutil.which(n); ok &= bool(f); say(f"{'ok     ' if f else 'MISSING'} {n}" + ("" if f else f"   {h}"))
    if shutil.which("ffmpeg"):
        x = subprocess.run(["ffmpeg", "-hide_banner", "-filters"], capture_output=True, text=True).stdout
        for n in (" minterpolate ", " loudnorm "): ok &= n in x; say(f"{'ok     ' if n in x else 'MISSING'} ffmpeg filter{n}")
    for n, p in (("numpy", "numpy"), ("cv2", "opencv-python-headless"), ("PIL", "pillow")):
        try: __import__(n); say(f"ok      {p}")
        except ImportError: ok = False; say(f"MISSING {p}   pip install {p}")
    try:
        from PIL import features; q = features.check("raqm"); ok &= q; say("ok      Bangla and Hindi letters join" if q else "MISSING joined letters   pip install --upgrade pillow")
    except ImportError: pass
    say("READY" if ok else "Install what is MISSING, then run doctor again."); return ok


def main(argv=None):
    try: sys.stdout.reconfigure(encoding="utf-8", errors="replace"); sys.stderr.reconfigure(encoding="utf-8", errors="replace")
    except AttributeError: pass
    models = list(load(KIT + "/flow.json")["models"]); looks = [k for k in load(KIT + "/looks.json") if k[0] != "_"]
    p = argparse.ArgumentParser(prog="micro.py", formatter_class=argparse.RawDescriptionHelpFormatter, description=__doc__); p.add_argument("--version", action="version", version=VERSION); sub = p.add_subparsers(dest="do", required=True); C = {}
    for n in "doctor new check budget desk collect swap frame redo sheet join".split():
        C[n] = sub.add_parser(n)
        if n != "doctor": C[n].add_argument("-p", "--project", default="my-film")
    g = C["new"].add_argument; g("--lyrics", help=".srt .vtt .lrc with times, or .txt with --song"); g("--song"); g("--idea"); g("--length", type=float, default=64); g("--drama", action="store_true", help="people speak, the clips keep their own sound"); g("--title"); g("--people"); g("--language"); g("--look", choices=looks, default="drama"); g("--tall", action="store_true"); g("--model", choices=models); g("--lively", action="store_true", help="a cut every 4 to 6 seconds: looks richer, needs more clips"); g("--same-as", help="project of the episode before: same people, places, things and look"); g("--again", action="store_true")
    g = C["budget"].add_argument; g("--days", type=int); g("--model", choices=models); g("--all", action="store_true", help="every shot is a new clip again")
    g = C["collect"].add_argument; g("--from", dest="source", default="~/Downloads"); g("--what", choices=["clips", "pictures"], default="clips"); g("--only"); g("--all", action="store_true", help="also files older than the desk")
    C["swap"].add_argument("a", type=int); C["swap"].add_argument("b", type=int)
    C["frame"].add_argument("n", type=int); C["frame"].add_argument("--at", type=float, nargs="+", required=True, help="seconds in the clip"); C["redo"].add_argument("n", type=int); C["redo"].add_argument("--why", choices=list(FIXES))
    g = C["join"].add_argument; g("--words", choices=["mark", "plain", "none"], help="mark: karaoke marker, songs only (default for songs). plain: quiet subtitles"); g("--credit", default="", help="words and tune, shown under the title"); g("--teaser", help="shot numbers, for example 5,8: three seconds of each before the film"); g("--draft", action="store_true"); g("--brand", default=""); g("--logo"); g("--no-grade", action="store_true"); g("--subs", action="store_true", help="show the spoken words of a drama"); g("--clip-sound", action="store_true", help="mix the soft sounds of the clips under the song")
    a = p.parse_args(argv)
    if a.do == "doctor": raise SystemExit(0 if doctor() else 1)
    P = a.project.rstrip("/\\")
    if a.do == "new": return new(a, P)
    J = plan_of(P)
    if a.do == "check": raise SystemExit(1 if report(check(J)) else 0)
    {"budget": lambda: budget(a, J, P), "desk": lambda: desk(J, P), "collect": lambda: collect(a, J, P), "swap": lambda: swap(J, P, a.a, a.b), "sheet": lambda: sheet(J, P), "frame": lambda: keep_frame(J, P, a.n, a.at), "redo": lambda: redo(J, P, a.n, a.why), "join": lambda: join(a, J, P)}[a.do]()


if __name__ == "__main__": main()
