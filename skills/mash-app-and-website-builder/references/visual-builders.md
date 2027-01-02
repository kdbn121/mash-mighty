# When people without code must change it

Ask first: **who changes what, how often?** Texts and prices twice a year need no editor: they change the plan or send you a mail. A weekly menu needs a small form or a spreadsheet, not a page builder.

| Need | Kind of tool | Examples to look at |
|---|---|---|
| Change texts, posts, products | Headless CMS | Directus, Strapi, Payload, WordPress |
| Build pages from your own React parts | Page editor inside your app | Puck, Plasmic |
| Page editor in any web app, or newsletters | Editor framework | GrapesJS |
| Internal tables, forms, charts on a database | Low-code tool | Appsmith, ToolJet, Budibase |
| Describe an app and get code on your own computer | Local AI builder | Dyad |

Check on the day: licence, last release, and if it runs on your server. Some tools are open in part only. AGPL means: if you change it and offer it as a service, you must publish your changes.

## Use your own design in a page editor
Give the editor your finished parts, not loose colours: `Hero`, `Cards`, `Faq`, `Plans` from the kit, each with a few fields (`title`, `text`, `image`, `button`) and sensible limits. People can then build many pages and no ugly one. Load `tokens.css`, save the page as JSON, draw it with your own parts, keep old versions.

## Internal tool, done safely
- Own database user with only the rights it needs. Read only, when reading is enough.
- Behind the company sign in, never open on the internet with a first password.
- Every change writes who and when. Deleting only marks.
- Start with the three questions staff ask each day, not with every table.

## A website builder as a product
Every customer's data carries the customer number in every table and every query. Own address per customer, certificates by themselves, one sick page must not stop the others. This is a big product: say so before you start.
