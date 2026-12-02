## Model answer

**B: public API, ML calls, 500 concurrent clients.** Choose **FastAPI**. The user is another program (the mobile app), there is no admin, no forms and no templates, and the work is mostly *waiting* for the ML service. `async` endpoints with an async HTTP client let one process hold hundreds of waiting requests, and Pydantic validation and the automatic OpenAPI docs come with the framework. Cost: we build authentication, migrations and any data screens ourselves, and we must never call blocking code inside an `async def`. Trigger: if measurements show the ML service or the database, not the framework, is the limit, the choice does not matter and we keep it; if the team already runs Django and needs its admin for the same data, Django REST Framework with more workers is also fine.

**D: content site with accounts, comments and moderators.** Choose **Django**. The users are people in browsers and staff, and the data model is the heart: articles, comments, users, groups with permissions. Django gives templates and forms (with escaping and CSRF), authentication, permissions for the moderator role, the admin as the editor and moderation screen, and an ORM with migrations. It is server-rendered, which also suits search engines. Cost: it is heavier than a micro-framework and async is not its strength, and we follow Django's conventions. Trigger: if the front end becomes a single-page app, the site turns into an API job and DRF (or FastAPI) takes over the data part.

**G: live notifications for an existing Django shop.** **Keep Django** and add the real-time part: Channels, or a small separate FastAPI service that pushes the notifications. Rewriting 30,000 lines of tested code for one feature costs far more than it gives, and the shop's admin, ORM and permissions keep working. Cost: two moving parts to run and secure, and the two must agree on data (same database, or calls over HTTP). Trigger: if the live part grows to be most of the product, or measurements show Django workers cannot hold the open connections, move more traffic to the async service.

**Checklist: your answer should mention**
- [ ] B: FastAPI: the user is a program, the work is mostly waiting, so async fits; validation and docs built in
- [ ] B: the cost (you build auth, admin and migrations; never block the event loop)
- [ ] D: Django: people and staff are the users; data model, permissions, admin, forms, CSRF, auth built in
- [ ] D: the cost (heavier, conventions, async not its strength) and a trigger (a single-page front end)
- [ ] G: keep Django, do not rewrite tested code for one feature; add Channels or a small side service
- [ ] ★ every job has a choice, a cost **and** a trigger to revisit
- [ ] ★ reasons tied to the job; no weak ones ("it is faster" with no measurement, "everyone uses it")

**Rate yourself:** 3 = every point · 2 = every ★ point and most of the rest · 1 = a ★ point missing
