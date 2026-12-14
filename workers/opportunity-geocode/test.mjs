import assert from "node:assert/strict";
import { readFile } from "node:fs/promises";
import test from "node:test";
import worker from "./src/index.ts";

const env = { ASSETS: { async fetch(request) {
  const url = new URL(request.url);
  assert.equal(url.search, "");
  assert.match(url.pathname, /^\/\d{2}\.json$/);
  return new Response(await readFile(new URL("./assets" + url.pathname, import.meta.url)));
} } };
const query = (q, bindings = env) => worker.fetch(new Request("https://test.invalid/?q=" + encodeURIComponent(q)), bindings);

test("street type, number, letter, CP, accents, abbreviations and numeric street names", async () => {
  for (const [q, expected] of [
    ["C/ Alcala, 48", "Calle de Alcalá 48, 28014 Madrid"],
    ["Gran Vía 28, 28013 Madrid", "Calle Gran Vía 28, 28013 Madrid"],
    ["P.º de las Delicias nº 100 B", "Paseo de las Delicias 100B, 28045 Madrid"],
    ["Calle del 26 de Abril 2", "Calle del 26 De Abril 2, 28022 Madrid"],
    ["paseo delicias 100, Madrid, 28045", "Paseo de las Delicias 100, 28045 Madrid"],
  ]) {
    const response = await query(q);
    assert.equal(response.status, 200, q);
    assert.equal(response.headers.get("access-control-allow-origin"), "*");
    const { result } = await response.json();
    assert.equal(result.display_name, expected);
    assert.equal(result.number_match, true);
    assert.ok(result.lat > 40 && result.lat < 41 && result.lng > -4 && result.lng < -3);
  }
});

test("no substitution for a missing number, street, letter, CP or municipality", async () => {
  for (const q of ["Calle Mayor", "Alcalá 9999", "Calle de Alcalá 48Z", "Gran Vía 28 28014",
                   "Gran Vía 28, Bilbao", "Gran Vía 28-30", "28", "26 de Abril", "Calle 28045"]) {
    const response = await query(q);
    assert.ok([400, 404].includes(response.status), q);
    assert.equal((await response.json()).ok, false);
  }
  assert.equal((await query("Delicias 28")).status, 409);
  const a = await (await query("Calle de las Delicias 28")).json();
  const b = await (await query("Paseo de las Delicias 28")).json();
  assert.notEqual(a.result.lat, b.result.lat);
});

test("missing index is a service error and preflight requires no data", async () => {
  assert.equal((await query("Gran Vía 28", { ASSETS: { fetch: () => Response.error() } })).status, 503);
  assert.equal((await worker.fetch(new Request("https://test.invalid/", { method: "OPTIONS" }), env)).status, 204);
});
