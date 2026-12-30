const SOURCE = "https://data.gheymatapp.com/v1/rates";
const FALLBACK = "https://gheymat-site.pages.dev/live/rates.json";
const QUOTES = { usd: "toman", eur: "toman", aed: "toman", gbp: "toman", try: "toman", gram: "toman", emami: "toman", btc: "usd", eth: "toman" };
const TTL = 300;

const positive = (v) => typeof v === "number" && Number.isFinite(v) && v > 0;

export function shape(body) {
  if (!body || !Array.isArray(body.rates) || !(Date.parse(body.updatedAt) > 0)) return null;
  const rates = {};
  const buy = {};
  for (const row of body.rates) {
    if (!Object.hasOwn(QUOTES, row.code) || row.quote !== QUOTES[row.code] || (row.unit != null && row.unit !== 1)) continue;
    const value = row.sell ?? row.price;
    if (!positive(value)) continue;
    rates[row.code] = value;
    if (row.sell != null && positive(row.buy)) buy[row.code] = row.buy;
  }
  return rates.usd ? { updatedAt: body.updatedAt, rates, buy } : null;
}

async function latest(key) {
  const response = await fetch(SOURCE, { headers: { Authorization: "Bearer " + key }, signal: AbortSignal.timeout(8000) });
  return response.ok ? shape(await response.json()) : null;
}

export default {
  async fetch(request, env, ctx) {
    if (request.method !== "GET" && request.method !== "HEAD") return new Response(null, { status: 405, headers: { Allow: "GET, HEAD" } });
    const key = new Request("https://gheymatapp.com/live/rates.json");
    const cached = await caches.default.match(key);
    if (cached) {
      const hit = new Response(request.method === "HEAD" ? null : cached.body, cached);
      hit.headers.set("Cache-Control", "public, max-age=60");
      return hit;
    }
    let body = null;
    if (env.GHEYMAT_API_KEY) body = await latest(env.GHEYMAT_API_KEY).catch(() => null);
    const fresh = body !== null;
    if (!fresh) body = await fetch(FALLBACK, { signal: AbortSignal.timeout(8000) }).then((r) => (r.ok ? r.json() : null)).catch(() => null);
    const headers = { "Content-Type": "application/json", "X-Content-Type-Options": "nosniff" };
    if (!body) return new Response("{}", { status: 503, headers: { ...headers, "Cache-Control": "no-store" } });
    const response = new Response(JSON.stringify(body), { headers: { ...headers, "Cache-Control": "public, max-age=" + (fresh ? TTL : 60) } });
    ctx.waitUntil(caches.default.put(key, response.clone()));
    return request.method === "HEAD" ? new Response(null, response) : response;
  },
};
