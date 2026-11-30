# HBnB API + Web: design

Date: 2026-11-30. Status: draft for Ricky's approval.

## Intent

Ricky's priority is a portfolio that helps him land a $100K+ developer job. HBnB is a Holberton school project (an Airbnb-style rental app). Today it is one working Flask API, deployed on Render with in-memory data and Swagger as its only UI. He wants it to read as a full-stack project he owns:

- **`hbnb-api`**: the API, backed by a real relational database (Postgres) instead of memory.
- **`hbnb-web`**: a React frontend built from the designs Grok generated for him (landing with place cards, place detail with reviews and an add-review form, login, register, mobile layout).

Both live in new repos under his GitHub account, not tied to the instructor's fork. The old `holbertonschool-hbnb-db` (a fork of `jhonaRiver/hbnb_evolution`, mostly instructor starter code) and `holbertonschool-hbnb-client` (near-empty) get archived.

Success: a recruiter opens one link, browses places, registers, logs in, and leaves a review that is still there tomorrow. A second link (Swagger) shows the API. Both repos read as clean, intentional code that Ricky can explain.

## Goals

- Data persists in Postgres across deploys and restarts.
- Users register and log in; writes are tied to the logged-in user, not to an id typed into a form.
- The frontend matches the Grok designs on desktop and mobile and uses only the live API.
- Both deploys are free.

## Non-goals

- No booking, payments, search, maps, image upload, or real photos. Place images stay as the gradient blocks from the designs.
- No admin UI. Places, cities, and amenities can be created through Swagger by logged-in users; the web app only reads them.
- No email verification or password reset.
- No component library, CSS framework, or state-management library in the frontend (ponytail: the platform and React are enough).

## Anti-goals (would make it a failure even if it works)

- A recruiter opens the link and sees an empty or broken page because the free tier is asleep, with no explanation.
- Secrets (database URL, JWT secret) committed to a repo.
- Code that looks generated or over-built: layers, wrappers, or options nobody needs.

## Constraints

- Free hosting only. Railway is out (it was charging $80 to $100 a month). Cloudflare Containers is out (needs Workers Paid, which this account doesn't have).
- Render free web services sleep after 15 idle minutes and take up to about a minute to wake.
- Ricky's stack and the existing code: Python/Flask/Flask-RESTX for the API, React/TypeScript for the web.
- Skills to apply while building: `ponytail` (smallest complete change) and `clean-code`.

## Approaches considered

1. **Everything in one repo** (API + Postgres + frontend served by Flask, one Render deploy). Least work and one link. Not picked: Ricky wants two repos of his own.
2. **Two new repos: API on Render, web on Vercel.** Picked by Ricky. Shows a clear frontend/backend split and uses the Vercel account already connected to his GitHub, so merges deploy automatically. Costs two deploys and CORS setup.
3. **Frontend as plain HTML/CSS/JS** (the Holberton course format). Smaller, but it reads as a school exercise. Not picked: Ricky chose React + TypeScript + Vite.

Postgres host: **Neon free tier** (my call). Supabase free projects pause after 7 idle days, so a recruiter could find the app down; Render's free Postgres expires after 30 days. Neon scales to zero and wakes on connect.

## Design: `hbnb-api`

Starts from the current `holbertonschool-hbnb` code on `main` (see open question 1 for history).

- **Persistence:** Flask-SQLAlchemy models replace the in-memory store. A new SQLAlchemy-backed manager implements the existing `IPersistenceManager` operations (`save`, `get`, `update`, `delete`, `get_all`, `find`), so the API namespaces barely change. Postgres in production via `DATABASE_URL`; SQLite in tests.
- **Schema:** tables `users`, `countries`, `cities`, `amenities`, `places`, `reviews`, and a `place_amenities` join table. Foreign keys everywhere a model references another. Unique constraints: user email; city name within a country (case-insensitive is checked in app code); amenity name. Deleting a place cascades to its reviews; deleting a user cascades to their places and reviews; deleting a city with places is refused (409). These rules already exist in app code; the database now enforces them too.
- **Schema creation:** `db.create_all()` on startup plus loading countries and demo seed data only when the tables are empty. `shortcut: no migrations tool; add Alembic before changing an existing column`.
- **Auth:** `flask-jwt-extended`. `POST /auth/login` (email + password) returns an access token. Registering stays `POST /users/`. Logged-in rules:
  - Reviews: the author is the token's user; `user_id` leaves the request body. Only the author can edit or delete a review. Hosts still can't review their own place.
  - Places: the host is the token's user; only the host can edit or delete.
  - Users: you can only edit or delete yourself.
  - Cities and amenities: any logged-in user can create or edit.
  - All reads stay public.
- **Responses the web needs:** place responses add `host` (first and last name), `city` (name), and `country` (code and name); review responses add the author's first and last name. This saves the web app from extra lookups per card.
- **Swagger:** stays at `/`, with an **Authorize** button for the Bearer token so recruiters can try protected endpoints.
- **CORS:** `flask-cors`, allowing only the origins in `ALLOWED_ORIGINS` (the Vercel URL and local dev).
- **Config (Render env vars):** `DATABASE_URL`, `JWT_SECRET_KEY` (the app refuses to start without it outside tests), `ALLOWED_ORIGINS`. Nothing secret in the repo; `.env.example` lists the names.
- **Kept from today:** request validation and its 400/404/409 messages, the per-type row cap (now protecting Neon's 0.5 GB), debug off, single gunicorn worker with threads.
- **Seed data** matches the designs in `docs/designs/`:
  - Canal Loft: San Juan, Puerto Rico; $120; 2 rooms; 3 guests; Kitchen and Wifi; host Grace Hopper; "A bright loft near the old canal. Two rooms, a small kitchen, and a desk."
  - Hill Studio: Ponce, Puerto Rico; $85; 1 room; 2 guests; Wifi; host Grace Hopper; "One-room studio on a steep street. Good light in the morning."
  - Reviews on Canal Loft: Ada Lovelace, 5, "Quiet and easy to find."; Nia Reyes, 4, "The light in the kitchen was excellent." (Sol Vega's review in the mockup is the one being typed into the form, so it isn't seeded.)
  - Seed users get random passwords.
  - Cards and detail pages show no average rating or review count, so the API needs no aggregate fields. *(builder's call, from the designs)*
- **Privacy:** public user responses drop `email`. `GET /auth/me` (logged in) returns your own profile with email. The web app uses it to show who's logged in. *(my call: with real registrations, a public list of every visitor's email through Swagger is a leak)*
- **Protecting the shared demo:** seed rows are marked `is_seed` and can't be edited or deleted (403), so the recruiter always sees the designed listings. The per-type cap stays, but now the message says the demo is at capacity rather than promising a reset. `shortcut: a full table stays full; add an "oldest non-seed rows" cleanup if it ever fills`. *(my call: smallest change that keeps the demo intact without a scheduled job)*
- **Tests:** the existing 39 HTTP tests move to SQLite with foreign keys on, plus tests for login, token-required writes, and ownership. One manual smoke test against Neon after the first deploy.

## Design: `hbnb-web`

- **Stack:** Vite + React + TypeScript, `react-router` for four routes, plain CSS with design tokens as CSS variables, native `fetch`.
- **Routes:**
  - `/`: hero ("Warm light for a few nights.", **See places**, **Create an account**, "From $N a night" using the cheapest place), then the place grid (gradient image, name, city and country, price per night, description).
  - `/places/:id`: gradient banner, name, city, price, host, rooms and guests, description, amenity tags, reviews (author and rating, comment), and an **Add a review** form when logged in. When logged out, a link to log in instead of the form.
  - `/login` and `/register`: the forms from the designs ("Log in to leave a review. Your note is tied to you, not to a name typed into the form.").
  - Unknown routes: a short not-found message with a link home.
- **Nav:** HBnB wordmark, Places, then Log in and Register, or Log out when logged in.
- **Auth state:** the token lives in `localStorage` and is sent as a Bearer header. A small React context exposes the current user and login and logout. The app never renders HTML from API data, so React's escaping covers stored text.
- **API client:** one typed module, with the base URL from `VITE_API_URL`. Errors surface the API's `message` text in the form.
- **Waking server:** if a request takes longer than about 3 seconds, the page shows "Waking up the server. This can take up to a minute on the free tier." instead of a blank screen (the faded loading frame in the designs).
- **Look:** taken from the Grok designs saved in `docs/designs/` (`landing.png`, `place-detail.png`, `login.png`, `mobile-landing.png`, and `landing-loading.png`), which get copied into `hbnb-web`: warm cream background, dark brown text, terracotta accent, bold serif display headings, sans-serif body, soft blurred color glows, rounded cards, pill buttons. This intentionally overrides the generic design system in Ricky's CLAUDE.md (which avoids off-white backgrounds and pill CTAs), because these are his own designs for this project.
- **Responsive:** single column under about 720px, as in the mobile design.
- **Tests:** Vitest and Testing Library for the API client's error handling, the review form showing only when logged in, and login storing the token.
- **Deploy:** Vercel (free Hobby plan), connected to the GitHub repo so every merge to `main` publishes. `vercel.json` rewrites every path to `index.html` so deep links like `/places/:id` load. *(Changed from Cloudflare Pages on 2026-11-30: Vercel was already connected to Ricky's GitHub.)*

## Rollout

Who does what *(my call)*: Claude creates the two GitHub repos (`gh`), writes the code, opens PRs, and deploys Pages with wrangler (already logged in). Ricky does everything that involves creating an account or handling a secret, and every irreversible step.

1. **Claude:** create `hbnb-api` and `hbnb-web` on GitHub; build `hbnb-api` locally; get the tests green.
2. **Ricky:** create the Neon database; create the new Render web service from `hbnb-api`; set `DATABASE_URL`, `JWT_SECRET_KEY` (Claude provides a command to generate one locally), and `ALLOWED_ORIGINS`. Checkpoint: Ricky sends the service URL.
3. **Claude:** smoke-test the live API.
4. **Ricky:** import `hbnb-web` into Vercel and set `VITE_API_URL` to the live API. Checkpoint: Ricky adds the Vercel URL to `ALLOWED_ORIGINS`.
5. **Claude:** update both READMEs with both links (PRs).
6. **Ricky, after Claude asks for a go-ahead:** archive `holbertonschool-hbnb-db`, `holbertonschool-hbnb-client`, and `holbertonschool-hbnb`, and delete the old Render service.
7. Run rederive.

## Decided by Ricky

- **Git history of `hbnb-api`: fresh.** The first commit is today's code from `holbertonschool-hbnb` `main`. The README's credits say the project began as a Holberton School team project. `holbertonschool-hbnb` keeps the full history until it's archived.

## Calls Claude made (check these)

- Neon for Postgres; React context plus `localStorage` for the token.
- Public user responses hide `email`; `GET /auth/me` added.
- Seed rows are protected from edit and delete; the cap stays without auto-cleanup.
- Who does which rollout step (above).
- No average rating or review count (not in the designs).

## Left to the builder

File layout inside each repo, exact CSS values sampled from the designs, test names, and the wording of error messages.
