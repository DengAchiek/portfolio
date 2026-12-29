# Achiek Portfolio

A responsive portfolio built with Django templates, Tailwind CSS, and Cloudflare Workers. Portfolio content is editable through Django Admin and stored in Cloudflare D1.

## Run locally

Install Node.js and `uv`, then run:

```sh
npm install
uv sync
npm run cloudflare:dev
```

## Deploy

See [CLOUDFLARE.md](CLOUDFLARE.md) for D1 setup, transferring the existing SQLite data, secrets, and deployment steps.
