# Cloudflare Workers and D1

The portfolio runs as a Python Worker using Django's WSGI adapter. D1 is bound as `DB`; Django uses SQLite locally and the `django-cf` D1 backend on Workers. Static assets are collected into `public/static` and served through Workers Assets.

## Initial setup

1. Install Node.js, `uv`, and the project dependencies:

   ```sh
   npm install
   uv sync
   ```

2. Authorize Wrangler for Workers, routes, and D1:

   ```sh
   npx wrangler login --scopes workers:write workers_scripts:write workers_routes:write d1:write account:read zone:read
   ```

3. Create the D1 database and copy its returned ID into `wrangler.jsonc` at `d1_databases[0].database_id`:

   ```sh
   npx wrangler d1 create achiek-portfolio-db
   ```

4. Export the current local Django schema and portfolio/admin data, then import it into the new D1 database:

   ```sh
   python scripts/export_sqlite_for_d1.py db.sqlite3 /private/tmp/portfolio-d1.sql
   npx wrangler d1 execute achiek-portfolio-db --remote --file=/private/tmp/portfolio-d1.sql
   ```

   The export omits Django sessions, but preserves the admin user and portfolio records. It contains private database data and password hashes; keep it outside Git and delete it after import.

5. `.dev.vars` should contain a long random `DJANGO_SECRET_KEY`. Deploy from the local checkout so Wrangler uploads that secret:

   ```sh
   npm run cloudflare:deploy:local
   ```

The custom domains `achiek.info` and `www.achiek.info` are configured in `wrangler.jsonc`; they must be active in the Cloudflare account.

## Local development

```sh
uv sync
npm install
npm run cloudflare:dev
```

Wrangler uses a local D1 database under `.wrangler/`. To test with the existing content, import the same private SQL export with `--local` instead of `--remote`.

## Git-connected builds

For Cloudflare Workers Builds, use a blank root directory, `npm run cloudflare:build` as the build command, and `npm run cloudflare:deploy` as the deploy command. Configure `DJANGO_SECRET_KEY` as a Worker runtime secret in Cloudflare; build variables are not runtime secrets. The local deploy script is intentionally separate because `.dev.vars` is not committed.

## D1 notes

D1 does not provide transaction rollback, and some Django ORM/admin features are limited. This admin currently uses basic filters rather than date hierarchy or advanced SQL expressions. Model changes need an explicit D1 SQL migration; running `manage.py migrate` locally only updates the local SQLite database.
