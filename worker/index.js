import { EmailMessage } from "cloudflare:email";

const MAX_BODY = 8192;
const MAX_MESSAGE = 3000;
const MIN_MESSAGE = 10;
const MAX_NAME = 80;
const MAX_EMAIL = 120;
const MIN_FILL_MS = 2500;
const WINDOW_MS = 3_600_000;
const PER_WINDOW = 5;
const FROM = "contact@gheymat.pl";
const ORIGINS = ["https://gheymatapp.com", "https://www.gheymatapp.com", "https://gheymat.pl", "https://www.gheymat.pl"];
const hits = new Map();

function reply(status, body, origin) {
  const headers = { "content-type": "application/json", "cache-control": "no-store" };
  if (origin && ORIGINS.includes(origin)) headers["access-control-allow-origin"] = origin;
  return new Response(JSON.stringify(body), { status, headers });
}

function clean(s, max) {
  return String(s ?? "").replace(/[\r\n\t]+/g, " ").replace(/[\u0000-\u001f\u007f]/g, "").trim().slice(0, max);
}

function b64(text) {
  const bytes = new TextEncoder().encode(text);
  let bin = "";
  for (const b of bytes) bin += String.fromCharCode(b);
  const raw = btoa(bin);
  return raw.replace(/.{1,76}/g, "$&\r\n");
}

export function encodeWord(text) {
  const enc = new TextEncoder();
  const words = [];
  let bin = "";
  for (const ch of text) {
    const bytes = enc.encode(ch);
    if (bin.length + bytes.length > (words.length ? 45 : 39)) { words.push(bin); bin = ""; }
    for (const b of bytes) bin += String.fromCharCode(b);
  }
  if (bin || !words.length) words.push(bin);
  return words.map((w) => "=?UTF-8?B?" + btoa(w) + "?=").join("\r\n ");
}

function limited(ip, now) {
  const recent = (hits.get(ip) || []).filter((t) => now - t < WINDOW_MS);
  if (recent.length >= PER_WINDOW) { hits.set(ip, recent); return true; }
  recent.push(now);
  hits.set(ip, recent);
  if (hits.size > 2000) hits.clear();
  return false;
}

export function validate(input, now) {
  const message = String(input?.message ?? "").replace(/\r\n/g, "\n").trim().slice(0, MAX_MESSAGE);
  const name = clean(input?.name, MAX_NAME);
  const email = clean(input?.email, MAX_EMAIL);
  if (String(input?.website ?? "") !== "") return { error: "spam" };
  const elapsed = Number(input?.elapsed);
  if (!Number.isFinite(elapsed) || elapsed < MIN_FILL_MS) return { error: "too_fast" };
  if (message.length < MIN_MESSAGE) return { error: "message_short" };
  if (!email) return { error: "email_required" };
  if (!/^[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z0-9-]+)*\.[A-Za-z]{2,}$/.test(email)) return { error: "email_invalid" };
  return { ok: { name, email, message } };
}

export function buildMime(to, form, now, id) {
  const subject = "Gheymat site message" + (form.name ? " from " + form.name : "");
  const lines = [
    `From: ${encodeWord("Gheymat site")} <${FROM}>`,
    `To: <${to}>`,
    `Reply-To: <${form.email}>`,
    `Subject: ${encodeWord(subject)}`,
    `Date: ${new Date(now).toUTCString()}`,
    `Message-ID: <${id}@gheymat.pl>`,
    "MIME-Version: 1.0",
    "Content-Type: text/plain; charset=utf-8",
    "Content-Transfer-Encoding: base64",
    "",
  ];
  const body = `Name: ${form.name || "-"}\nEmail: ${form.email}\n\n${form.message}\n`;
  return lines.join("\r\n") + "\r\n" + b64(body);
}

export default {
  async fetch(request, env) {
    const origin = request.headers.get("origin") || "";
    const url = new URL(request.url);
    if (url.pathname !== "/api/contact") return reply(404, { error: "not_found" }, origin);
    if (request.method === "OPTIONS") return new Response(null, { status: 204, headers: { ...(ORIGINS.includes(origin) ? { "access-control-allow-origin": origin } : {}), "access-control-allow-methods": "POST", "access-control-allow-headers": "content-type" } });
    if (request.method !== "POST") return reply(405, { error: "method_not_allowed" }, origin);
    if (origin && !ORIGINS.includes(origin)) return reply(403, { error: "forbidden" }, origin);
    if (!env.CONTACT_TO || !env.MAIL) return reply(503, { error: "not_configured" }, origin);

    if (Number(request.headers.get("content-length") || 0) > MAX_BODY) return reply(413, { error: "too_large" }, origin);
    const text = await request.text();
    if (text.length > MAX_BODY) return reply(413, { error: "too_large" }, origin);
    let input;
    try { input = JSON.parse(text); } catch { return reply(400, { error: "bad_json" }, origin); }

    const now = Date.now();
    const v = validate(input, now);
    if (v.error === "spam") return reply(200, { ok: true }, origin);
    if (v.error) return reply(400, { error: v.error }, origin);

    const ip = request.headers.get("cf-connecting-ip") || "unknown";
    if (limited(ip, now)) return reply(429, { error: "rate_limited" }, origin);

    const id = crypto.randomUUID();
    try {
      const raw = buildMime(env.CONTACT_TO, v.ok, now, id);
      await env.MAIL.send(new EmailMessage(FROM, env.CONTACT_TO, raw));
    } catch (e) {
      console.error("send_failed", String(e));
      return reply(502, { error: "send_failed" }, origin);
    }
    return reply(200, { ok: true }, origin);
  },
};
