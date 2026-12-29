# Cloudflare deployment

This project runs Django in a Cloudflare Container and routes requests through a Worker. Cloudflare Containers require a Workers Paid plan. The Django app also requires a persistent PostgreSQL database; the container filesystem is not a database. Use the current PostgreSQL URL if it is reachable from Cloudflare, or move the data to another PostgreSQL provider before retiring the current database.

## Deploy

1. Use an account with a Workers Paid plan; Cloudflare Containers are not available on the free plan.
2. Install dependencies and refresh Wrangler authorization if it reports missing Container or route scopes:

   ```sh
   npm install
   npx wrangler login
   ```

3. Create an untracked `.dev.vars` file in the project root with the production secrets:

   ```sh
   DJANGO_SECRET_KEY=replace-with-a-long-random-secret
   DATABASE_URL=postgresql://user:password@host:5432/database
   ```

   `DATABASE_URL` must point to persistent PostgreSQL reachable from Cloudflare. Keep `.dev.vars` out of Git.
4. Deploy the Worker and Container, uploading those secrets directly to Cloudflare:

   ```sh
   npm run cloudflare:deploy -- --secrets-file .dev.vars
   ```

5. The custom domains `achiek.info` and `www.achiek.info` are declared in `wrangler.jsonc`. Make sure the domain is active in this Cloudflare account. The first container start applies Django migrations before starting Gunicorn.

If the current PostgreSQL database is on Render, its external connection URL can be used while the database remains there. To stop using Render completely, first migrate the data to a PostgreSQL provider reachable from Cloudflare, then update `DATABASE_URL`.

## Local development

Create an untracked `.dev.vars` file with `DJANGO_SECRET_KEY` and `DATABASE_URL`, then run:

```sh
npm run cloudflare:dev
```

The Worker proxies requests to the Django container on port 8000. Static files are collected while building the image and served by WhiteNoise.
