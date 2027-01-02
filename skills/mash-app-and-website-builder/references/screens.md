# Screens

## Draw the way first
Write one line: **who, wants what, done in how many taps.** "Anna orders bread for tomorrow, 5 taps." Then list only the screens on that way. Everything else waits for version 2.

Every screen answers three questions in two seconds: where am I, what can I do, what happens next. One main button per screen.

## Recipes (`B new P --type ...`)

| Type | The heart | Easy to forget |
|---|---|---|
| shop | product, basket, pay | Delivery cost before payment, returns, out of stock |
| restaurant, delivery | menu, basket, time | Allergens, closed hours, minimum order, order status |
| booking | service, day, time, confirm | Move or cancel, reminder, time zone, no free time |
| travel, property | search, filter, compare, ask | Full price with fees, map beside list, saved items |
| learning | course, lesson, progress | Go on where I stopped, without a network, certificate |
| fitness | today, do it, history | Works during sport: big buttons, screen stays on, no account needed to try |
| finance | balance, payments, details | Hide amounts, lock screen, exact cents, export |
| social, chat | feed, post, talk | Report, block, delete. Stores demand it for posts by users |
| news | stories, read, save | Text size, without a network, who wrote it |
| events | programme, ticket | Ticket opens without a network, in the sun |
| tasks | list, add, done | Add in one tap, undo, sharing |
| charity | project, give, thanks | Receipt, where the money goes, monthly gift can be stopped |
| business, portfolio | proof, offer, contact | Real photos, answer time, prices or how they are made |

## App frame
- **Tabs:** 2 to 5 places people go back to. Word and icon. No tab for one-time actions.
- **Push** goes deeper. **Modal** is a small job with its own end (Close or Done). A question is a dialog.
- **One-way doors:** after sign in, first steps, payment or sign out, Back must not return there. In the kit: `enter()` instead of `go()`.
- Ask to sign in only when it is needed, in the middle of the job, and then finish that job.
- Back always works, also the edge swipe and the Android button. Block it only for unsaved work.

## Each screen, all states
| State | Shows |
|---|---|
| Loading | Under 0.3 s nothing, then the shape of what comes. No full-screen spinner for a small part |
| Empty | Why it is empty and the one button that fills it |
| Error | What happened in plain words, try again, and the input is still there |
| No network | What still works, and how old the data is |
| Ready | One row, 200 rows, very long names, no picture |
| Done | What happens now and when. Never only "Success" |

## First opening
Show the result before asking for anything. At most three steps, each can be skipped. Ask for a permission at the moment it helps, and say why first: "Tell you when the bread is ready?" A no is fine: the app goes on.

## Forms
Label above the field. Ask only what you use today. Right keyboard and autofill (the kit does this). Say "optional", not a red star. Check when the field is left, not on every letter. Keep everything after an error. Password: show button, paste allowed, 10 or more letters, no odd rules.

## Website pages
home, the offer, prices or how prices are made, about, contact, privacy. A landing page has **one** offer and **one** button, repeated. Order for the home page: promise and proof in the first view, then what, how, who, questions, contact. Leave out a part when there is nothing true to say.

## The plan
`B blocks` shows every field. Small example:

```json
"times": {"title": "When will you come?", "blocks": [
  {"block": "slots", "days": ["Sat 9", "Sun 10"], "times": ["7:00", "8:00"], "button": "Order now", "to": "order"}]}
```
`to` is the key of another screen in the same part, `back`, or an address with `https://`, `mailto:` or `tel:`. A screen with a single `hero` fills the phone. `tab` is the short name under the icon. `kind: "modal"` opens from below.
