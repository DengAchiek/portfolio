import { DurableObject } from "cloudflare:workers";

const APP_PORT = 8000;
const STARTUP_TIMEOUT_MS = 30_000;
const POLL_INTERVAL_MS = 200;

export class PortfolioContainer extends DurableObject {
  starting;

  async fetch(request) {
    this.starting ??= this.startAndWaitForPort().finally(() => {
      this.starting = undefined;
    });
    await this.starting;

    const externalUrl = new URL(request.url);
    const containerUrl = new URL(request.url);
    containerUrl.protocol = "http:";
    containerUrl.host = "container";

    const forwarded = new Request(containerUrl, request);
    forwarded.headers.delete("host");
    forwarded.headers.set("x-forwarded-host", request.headers.get("host") || externalUrl.host);
    forwarded.headers.set("x-forwarded-proto", externalUrl.protocol.slice(0, -1));

    return this.ctx.container.getTcpPort(APP_PORT).fetch(forwarded);
  }

  async startAndWaitForPort() {
    if (!this.env.DATABASE_URL || !this.env.DJANGO_SECRET_KEY) {
      throw new Error("Set DATABASE_URL and DJANGO_SECRET_KEY as Worker secrets before serving traffic.");
    }

    const container = this.ctx.container;
    if (!container.running) {
      container.start({
        image: container.images.base,
        enableInternet: true,
        env: {
          DATABASE_URL: this.env.DATABASE_URL,
          DJANGO_SECRET_KEY: this.env.DJANGO_SECRET_KEY,
          DJANGO_DEBUG: this.env.DJANGO_DEBUG,
          ALLOWED_HOSTS: this.env.ALLOWED_HOSTS,
          CUSTOM_DOMAINS: this.env.CUSTOM_DOMAINS,
          CSRF_TRUSTED_ORIGINS: this.env.CSRF_TRUSTED_ORIGINS,
          CLOUDFLARE_CONTAINER: "1",
        },
      });
    }

    await container.setInactivityTimeout(10 * 60 * 1000);
    let lastError;
    const attempts = STARTUP_TIMEOUT_MS / POLL_INTERVAL_MS;
    for (let attempt = 0; attempt < attempts; attempt += 1) {
      try {
        const response = await container.getTcpPort(APP_PORT).fetch("http://container/health/");
        await response.body?.cancel();
        if (response.ok) return;
        lastError = new Error(`Health check returned ${response.status}`);
      } catch (error) {
        lastError = error;
      }
      await scheduler.wait(POLL_INTERVAL_MS);
    }

    throw new Error("Django container did not become ready on port 8000.", { cause: lastError });
  }
}

export default {
  fetch(request, env) {
    return env.PORTFOLIO_CONTAINER.getByName("portfolio").fetch(request);
  },
};
