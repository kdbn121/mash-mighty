"""First plans for common kinds of apps and websites. Every [text] must be replaced with the truth."""
from copy import deepcopy


def it(*rows, **more):
    return [{k: v for k, v in zip(("title", "text", "meta", "icon", "to"), r) if v} | more for r in rows]


def b(block, **f):
    return {"block": block, **f}


def item3(what, to, n=4, **more):
    return [{"title": "[%s %d]" % (what, i + 1), "text": "[One true line]", "to": to, **more} for i in range(n)]


# type: words for the thing, the page that shows one, tab names, look
TYPES = {
    "shop": dict(say="sell products", look="calm", thing="product", list="Shop", icon="bag", act="Add to basket", price=True, flow="cart"),
    "restaurant": dict(say="menu, orders, tables", look="paper", thing="dish", list="Menu", icon="food", act="Add to order", price=True, flow="cart"),
    "delivery": dict(say="order food or parcels and follow them", look="vivid", thing="place", list="Places", icon="truck", act="Order here", price=False, flow="cart"),
    "booking": dict(say="salon, clinic, trades: book a time", look="calm", thing="service", list="Services", icon="calendar", act="Choose a time", price=True, flow="slots"),
    "travel": dict(say="hotels, tours, taxis", look="glass", thing="trip", list="Trips", icon="plane", act="Choose dates", price=True, flow="slots"),
    "property": dict(say="homes to rent or buy", look="paper", thing="home", list="Homes", icon="building", act="Book a viewing", price=True, flow="slots"),
    "learning": dict(say="courses and lessons", look="vivid", thing="course", list="Courses", icon="school", act="Start", price=False, flow="steps"),
    "fitness": dict(say="workouts, habits, health goals", look="bold", thing="workout", list="Workouts", icon="gym", act="Start", price=False, flow="stats"),
    "finance": dict(say="money, bills, budgets", look="crisp", thing="payment", list="Payments", icon="wallet", act="See details", price=True, flow="stats"),
    "social": dict(say="posts, people, chats", look="vivid", thing="post", list="Feed", icon="users", act="Reply", price=False, flow="chat"),
    "news": dict(say="articles and podcasts", look="paper", thing="story", list="Stories", icon="news", act="Read", price=False, flow="text"),
    "events": dict(say="tickets and programmes", look="bold", thing="event", list="Events", icon="calendar", act="Get tickets", price=True, flow="cart"),
    "tasks": dict(say="to-do lists, teams, notes", look="crisp", thing="task", list="Tasks", icon="check", act="Mark as done", price=False, flow="stats"),
    "charity": dict(say="causes, volunteers, donations", look="calm", thing="project", list="Projects", icon="heart", act="Help this project", price=False, flow="form"),
    "business": dict(say="a company or a service business", look="calm", thing="service", list="Services", icon="work", act="Ask for a price", price=False, flow="form"),
    "portfolio": dict(say="one person's work", look="bold", thing="project", list="Work", icon="grid", act="Write to me", price=False, flow="form"),
}


def form(name="contact", button="Send"):
    return b("form", name=name, fields=[{"name": "name", "label": "Your name", "required": True}, {"name": "email", "label": "Email", "type": "email", "required": True},
                                        {"name": "message", "label": "What do you need?", "type": "long", "required": True}],
             button=button, done="Thank you. We have your message.")


def new(kind, name, parts=("site", "app"), lang="en", brand=None, look=None):
    t = TYPES[kind]
    thing, listing = t["thing"], t["list"]
    money = {"price": "[Price]"} if t["price"] else {}
    plan = {"name": name, "type": kind, "slogan": "[What people get, in one short line]", "version": "1.00", "lang": lang,
            "look": {"style": look or t["look"], "brand": brand or "#0b6e4f"}, "contact": {"email": "[email]"}, "connect": {"forms": "", "login": ""},
            "assumed": ["Look %r and the screens come from the %s recipe" % (look or t["look"], kind)]}
    act = {"cart": "basket", "slots": "times", "chat": "talk"}.get(t["flow"], "one")
    flow = {"cart": b("cart", currency="£", items=[{"title": "[%s 1]" % thing.capitalize(), "price": 0, "qty": 1}], button="Go to payment", to="done"),
            "slots": b("slots", title="Choose a time", days=["[Day 1]", "[Day 2]", "[Day 3]"], times=["09:00", "10:30", "14:00", "16:30"], button="Book", to="done"),
            "chat": b("chat", items=[{"text": "[First message]", "time": "09:12"}, {"text": "[Your answer]", "me": True, "time": "09:14"}], placeholder="Write a message")}
    if "app" in parts:
        detail = [b("image", image="[picture].jpg", alt="[What the picture shows]"), b("text", title="[%s 1]" % thing.capitalize(), text="[Everything somebody needs to decide]")]
        if t["flow"] == "steps":
            detail.append(b("steps", title="What you will do", items=[{"title": "[Lesson %d]" % i, "text": "[One line]"} for i in (1, 2, 3)]))
        if t["flow"] == "form":
            detail.append(form())
        else:
            detail.append(b("button", label=t["act"], to=act if act != "one" else "done"))
        home = [b("text", title="[Hello line]", text="[What to do first]")]
        if t["flow"] == "stats":
            home += [b("stats", items=[{"value": "[0]", "label": "[this week]"}, {"value": "[0]", "label": "[in total]"}]),
                     b("chart", title="[This week]", items=[{"label": d, "value": 0} for d in ("M", "T", "W", "T", "F", "S", "S")])]
        home.append(b("cards", title="[For you]", shape="row", items=item3(thing.capitalize(), "one", 4, **money)))
        sc = {"welcome": {"title": name, "blocks": [b("hero", title="[What people get]", text="[One line that makes it clear]", button="Create an account", to="signup", button2="I have an account", to2="login")]},
              "login": {"title": "Sign in", "blocks": [b("login", mode="login", title="Welcome back", to="home")]},
              "signup": {"title": "Create an account", "blocks": [b("login", mode="signup", title="Create your account", to="home")]},
              "forgot": {"title": "New password", "blocks": [b("login", mode="forgot", title="Forgot your password?", text="We send a link to your email.")]},
              "home": {"title": "Home", "icon": "home", "blocks": home},
              "browse": {"title": listing, "icon": t["icon"], "blocks": [b("cards" if t["price"] else "list", search="Search", empty="Nothing found. Try another word.", items=item3(thing.capitalize(), "one", 6, **money))]},
              "one": {"title": "[%s 1]" % thing.capitalize(), "blocks": detail},
              "updates": {"title": "Updates", "icon": "bell", "blocks": [b("state", kind="empty", title="Nothing new", text="[When something shows up here]")]},
              "me": {"title": "Profile", "icon": "user", "blocks": [b("profile", name="[Name]", text="[Email]"),
                     b("settings", items=[{"label": "Notifications", "kind": "switch", "icon": "bell", "value": True}, {"label": "Help", "kind": "link", "icon": "help", "to": "help"},
                                          {"label": "Sign out", "kind": "link", "icon": "logout", "to": "welcome"}, {"label": "Delete my account", "kind": "danger", "icon": "delete", "to": "delete-account"}])]},
              "help": {"title": "Help", "blocks": [b("faq", items=[{"q": "[Real question]", "a": "[Short answer]"}] * 3), form("help")]},
              "delete-account": {"title": "Delete my account", "kind": "modal", "blocks": [b("text", title="This cannot be undone", text="[What is deleted, and what must be kept by law]"),
                                 b("form", name="delete-account", fields=[{"name": "sure", "label": "I understand that my data is deleted", "type": "check", "required": True}], button="Delete my account", done="Your account will be deleted.")]},
              "done": {"title": "Done", "kind": "modal", "blocks": [b("state", kind="done", title="[It worked]", text="[What happens next, and when]", button="Back to start", to="home")]}}
        if t["flow"] in flow:
            sc[act] = {"title": {"basket": "Basket", "times": "Choose a time", "talk": "Messages"}[act], "icon": {"basket": "cart", "times": "calendar", "talk": "chat"}[act], "blocks": [flow[t["flow"]]]}
        mid = [act] if t["flow"] in ("cart", "chat") else ["updates"]
        plan["app"] = {"start": "welcome", "tabs": ["home", "browse", *mid, "me"], "screens": sc}
        if t["flow"] == "slots":
            plan["app"]["screens"].pop("updates") if "updates" not in mid else None
        plan["app_id"] = "com.example." + ("".join(c for c in name.lower() if c.isascii() and c.isalnum()).lstrip("0123456789") or "app")
    if "site" in parts:
        menu = ["home", "list", "about", "contact"]
        plan["site"] = {"url": "", "menu": menu, "button": {"label": t["act"] if t["flow"] in ("form", "slots") else "Contact", "to": "contact"}, "pages": {
            "home": {"title": name, "description": "[One sentence for search results, up to 155 letters]", "blocks": [
                b("hero", title="[The result people want]", text="[For whom, and how]", button="See " + listing.lower(), to="list", image="[picture].jpg", alt="[What the picture shows]"),
                b("cards", title="[Most asked for]", items=item3(thing.capitalize(), "list", 3, **money)),
                b("steps", title="How it works", items=[{"title": "[Step %d]" % i, "text": "[One line]"} for i in (1, 2, 3)]),
                b("faq", title="Questions", items=[{"q": "[Real question]", "a": "[Short answer]"}] * 3)]},
            "list": {"title": listing, "description": "[One sentence]", "blocks": [b("cards", title=listing, search="Search", empty="Nothing found. Try another word.", items=item3(thing.capitalize(), "contact", 6, **money))]},
            "about": {"title": "About", "description": "[One sentence]", "blocks": [b("text", title="[Who is behind it]", text="[The true story, in a few lines]")]},
            "contact": {"title": "Contact", "description": "[One sentence]", "blocks": [form(), b("place", title="Find us", address="[Address]", hours=["[Mon to Fri 9 to 5]"], email="[email]")]},
            "privacy": {"title": "Privacy", "description": "How %s uses personal data." % name, "blocks": [
                b("text", title="Who we are", text="[Company, address, email for privacy questions]"), b("text", title="What we keep", text="[Each kind of data, why, and for how long]"),
                b("text", title="Who else sees it", text="[Hosting, payment, analytics, by name]"), b("text", title="Your rights", text="[How to see, correct or delete your data. In the UK: the right to complain to the ICO]")]}}}
    return deepcopy(plan)
