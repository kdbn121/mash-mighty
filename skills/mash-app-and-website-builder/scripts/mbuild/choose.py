"""Which way to build it. Rules first, points second, always with the reason."""
WAYS = {
    "site": ("Website of real pages", "builder.py make site", "Cheapest to host, fastest to load, found by search engines"),
    "webapp": ("Installable web app", "builder.py make webapp", "One build for every device, no store, update in a minute"),
    "expo": ("Expo with React Native", "builder.py make expo", "Real iPhone and Android app from one TypeScript code, store builds in the cloud, no Mac needed"),
    "flutter": ("Flutter", "builder.py make flutter", "Real app from one Dart code, the same pixels everywhere, strong for drawn and animated screens"),
    "compose": ("Kotlin with Jetpack Compose", "builder.py theme, then Android Studio > New Project > Empty Activity", "Newest Android features first: widgets, Wear, Auto, foldables"),
    "swiftui": ("SwiftUI", "builder.py theme, then Xcode > New Project > App", "Newest iPhone features first: widgets, Live Activities, Watch"),
    "builder": ("Visual builder for your team", "read references/visual-builders.md", "People without code change pages themselves"),
    "lowcode": ("Low-code internal tool", "read references/visual-builders.md", "Tables and forms on your own database in a day"),
}
NEEDS = {
    "found": "must be found by search engines", "stores": "must be in the App Store or Google Play", "iphone": "iPhone only", "android": "Android only",
    "push": "push messages", "offline": "works without a network", "device": "Bluetooth, NFC, sensors or background location", "widgets": "home screen widgets, watch or car",
    "drawn": "many drawn or animated screens", "react": "the team knows React or JavaScript", "dart": "the team knows Dart", "kotlin": "the team knows Kotlin", "swift": "the team knows Swift",
    "fast": "must be live this week", "cheap": "almost no budget", "editors": "people without code must change pages", "internal": "only staff will use it", "noma": "no Mac",
}
POINTS = {
    "found": {"site": 6, "webapp": -2, "expo": -3, "flutter": -4}, "stores": {"expo": 5, "flutter": 5, "site": -9, "webapp": -5, "builder": -9, "lowcode": -9, "compose": 1, "swiftui": 1},
    "iphone": {"swiftui": 5, "expo": 3, "flutter": 2, "compose": -99}, "android": {"compose": 5, "expo": 3, "flutter": 3, "swiftui": -99}, "push": {"expo": 2, "flutter": 2, "webapp": -1, "site": -3},
    "offline": {"expo": 2, "flutter": 2, "webapp": 1, "site": -2, "lowcode": -3}, "device": {"expo": 2, "flutter": 3, "compose": 3, "swiftui": 3, "webapp": -5, "site": -6, "lowcode": -6},
    "widgets": {"compose": 4, "swiftui": 4, "expo": 1, "flutter": 0, "webapp": -5, "site": -5}, "drawn": {"flutter": 4, "expo": 1, "lowcode": -3}, "react": {"expo": 4, "webapp": 1, "builder": 1}, "dart": {"flutter": 6},
    "kotlin": {"compose": 3, "flutter": 1}, "swift": {"swiftui": 3}, "fast": {"site": 2, "webapp": 3, "lowcode": 2, "compose": -2, "swiftui": -2}, "cheap": {"site": 2, "webapp": 3, "compose": -2, "swiftui": -2},
    "editors": {"builder": 7, "site": -1}, "internal": {"lowcode": 6, "webapp": 3, "site": -2}, "noma": {"swiftui": -99, "expo": 2},
}
RISK = {
    "site": "No logins or live data without a server behind it", "webapp": "iPhone users must add it to the Home Screen by hand, and push works only after that",
    "expo": "Every SDK update changes something. Read the docs of the installed version, not old examples", "flutter": "Weak for search engines on the web, and the team must learn Dart",
    "compose": "No iPhone app. Double work if you need one later", "swiftui": "No Android app, and you need a Mac", "builder": "Check the licence before you sell it as a service",
    "lowcode": "Lock the data behind roles: these tools see your whole database",
}


def choose(needs):
    bad = set(needs) - set(NEEDS)
    if bad:
        raise ValueError("unknown: %s. Known: %s" % (", ".join(sorted(bad)), ", ".join(NEEDS)))
    score = {w: 0 for w in WAYS}
    why = {w: [] for w in WAYS}
    for n in dict.fromkeys(needs):
        for w, p in POINTS[n].items():
            score[w] += p
            why[w].append((p, n))
    if not needs:
        score.update(site=2, webapp=1)
    if "stores" in needs and not {"iphone", "android"} & set(needs):
        score["compose"] = score["swiftui"] = -99  # both stores means both phones
    order = sorted(WAYS, key=lambda w: -score[w])
    out = []
    for w in order[:2]:
        plus = [NEEDS[n] for p, n in sorted(why[w], reverse=True) if p > 0][:3]
        out.append({"way": w, "name": WAYS[w][0], "why": WAYS[w][2], "fits": plus, "risk": RISK[w], "start": WAYS[w][1]})
    both = "found" in needs and bool({"stores", "push", "device"} & set(needs))
    return out, both


def text(needs):
    (a, b), both = choose(needs)
    t = ["Pick: %s" % a["name"], "Why: %s%s" % (a["why"], ". Fits: " + ", ".join(a["fits"]) if a["fits"] else ""), "Watch out: " + a["risk"], "Start: " + a["start"], "Second choice: %s. %s" % (b["name"], b["why"])]
    if both:
        t.append("You need both: the website to be found (make site) and the app for the rest. One plan.json builds both with the same look.")
    return "\n".join(t)
