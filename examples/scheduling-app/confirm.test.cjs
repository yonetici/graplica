// Exercise the shipped page script with Node's built-in Intl and a minimal DOM.
const assert = require("node:assert/strict");
const fs = require("node:fs");
const path = require("node:path");
const vm = require("node:vm");
const example = __dirname;
const html = fs.readFileSync(path.join(example, "confirm.html"), "utf8");
const elements = new Map();
for (const [, id] of html.matchAll(/\bid="([^"]+)"/g)) {
  elements.set(id, {
    addEventListener(type, listener) { this[type] = listener; }
  });
}
const zone = elements.get("zone");
zone.value = "America/New_York";
const document = { getElementById(id) { return elements.get(id); } };
const [, script] = html.match(/<script src="([^"]+)"><\/script>/);
vm.runInNewContext(fs.readFileSync(path.join(example, script), "utf8"), { document, Intl, Date, URLSearchParams, location: { hash: "" } });
assert.match(elements.get("guest").textContent, /3 December 2026.*18:30/);
assert.match(elements.get("host").textContent, /4 December 2026.*00:30/);
zone.value = "Europe/Istanbul";
zone.change();
assert.match(elements.get("guest").textContent, /4 December 2026.*02:30/);
elements.get("confirm").click();
assert.match(elements.get("status").textContent, /02:30.*Europe\/Istanbul/);

async function verifyRetryAfterLostResponse() {
  const requests = [];
  const storage = new Map();
  const context = {
    document, Intl, Date, URLSearchParams, location: { hash: "#team=studio&token=test" },
    crypto: { randomUUID: () => "106bdee0-f618-4870-9246-bdd46b4366ae" },
    sessionStorage: { getItem: key => storage.get(key), setItem: (key, value) => storage.set(key, value) },
    fetch: async (url, options) => {
      requests.push({ url, options });
      if (requests.length === 1) throw new Error("Simulated lost response");
      return { ok: true, json: async () => ({ receipt: "same-receipt" }) };
    }
  };
  vm.runInNewContext(fs.readFileSync(path.join(example, script), "utf8"), context);
  await elements.get("confirm").click();
  assert.match(elements.get("status").textContent, /Retry/);
  await elements.get("confirm").click();
  assert.equal(requests.length, 2);
  assert.equal(requests[0].url, requests[1].url);
  assert.equal(requests[1].options.headers.Authorization, "Bearer test");
  assert.equal(requests[1].options.method, "PUT");
  assert.equal(requests[1].options.headers["X-Appointment-UTC"], "2026-12-03T23:30:00.000Z");
  assert.match(elements.get("status").textContent, /same-receipt/);
}
verifyRetryAfterLostResponse()
  .then(() => console.log("Appointment preview and lost-response retry passed for the demo."))
  .catch(error => { console.error(error); process.exitCode = 1; });
