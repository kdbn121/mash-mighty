# Server, accounts, data, payment

## Connect the kit
```json
"connect": {"forms": "php", "login": "https://api.example.com"}
```
**Forms.** `"php"` writes `form.php` for normal hosting with PHP: it mails to `contact.email`, knows only the forms in the plan, blocks robots, header tricks and floods. Or an `https://` address that gets JSON with a field `form`. Send yourself a test mail after uploading: some hosts hold mail until the sender address exists.

**Accounts.** The kit sends JSON with `email`, `password` and, at sign up, `name`:

| Address | Your answer |
|---|---|
| `POST /login` | 200 and `{"token": "..."}`. Wrong: 401. For the web set an HttpOnly cookie instead |
| `POST /signup` | 200 and a token |
| `POST /forgot` | Always 200, also for an unknown address, so nobody can find out who has an account |

Do not write password storage yourself when you can take a service: Supabase, Firebase, Clerk, Auth0, or your framework's own. If you must: Argon2id or bcrypt, slow down after 5 wrong tries, reset links work once and for 30 minutes.

**Apple:** if the app offers Google or Facebook sign in, it usually has to offer an equal choice that protects privacy, such as Sign in with Apple.

## Which server
| Situation | Take |
|---|---|
| Contact form, menu, prices | No server. `site` and `form.php` |
| Accounts and lists, small team | Supabase (Postgres, rules per row) or Firebase |
| Normal web hosting, PHP and MySQL | Laravel, or small PHP files with prepared statements |
| Own logic, React team | Node with Hono, Fastify or Next.js, and Postgres |
| Data science inside | FastAPI and Postgres |

## Rules that keep data safe
1. **The server decides, never the app.** Price, role, "is paid", "is mine": check again on the server for every request.
2. Every request for a record asks: may *this* person see *this* record? Changing the number in the address must not work.
3. Values go into SQL through placeholders. Text from people is shown as text, never as HTML.
4. Secret keys live in server settings. In an app or web page only public keys, with row rules switched on.
5. Files: check type and size, give them a new name, store them outside the web folder.
6. Limit tries per minute for login, sign up, forms and everything that costs money.
7. Log errors without passwords, tokens or card data. Back up every day, and try to restore once.

Two people, one test: sign in as A, try to open, change and delete something of B. Do it for every kind of record.

## Payment
Never touch card numbers. Stripe, Paddle, PayPal or the local way: their page or their part in your page. Order is paid only when **their message to your server** (webhook, signature checked) says so, not when the app comes back. Money in whole pence or cents.

Digital things used inside the app (courses, extra features): Apple and Google want their own in-app purchase, with exceptions that differ by country and change often. Things and services in the real world (food, rides, hair cuts): your own payment. Check the current rule before you build.

## Push
Ask after the first useful moment, not at the start. Send what the person waits for. Expo: `expo-notifications`. Flutter: Firebase Messaging. Web app: works on iPhone only after it was added to the Home Screen.

## Without a network
Decide per screen: show the last data with its age, save changes and send later, or say honestly that it needs a network. When two devices changed the same thing, the newest wins only if losing the other is harmless.

## AI inside the app
The key stays on your server, with a limit per person and per day. Text from the model is text, never code or HTML that runs. Say that it is AI, and give a way to report a bad answer.
