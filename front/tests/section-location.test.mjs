import test from "node:test";
import assert from "node:assert/strict";
import { readFileSync } from "node:fs";
import { normalizeSectionKey, resolveSectionForCoordinate } from "../lib/section-location.ts";

const read = (path) => JSON.parse(readFileSync(new URL("../public/data/opportunities/" + path, import.meta.url)));
const square = (x, y, edge) => [[x, y], [x + edge, y], [x + edge, y + edge], [x, y + edge], [x, y]];
const feature = (key, coordinates, type = "Polygon") => ({
  properties: { section_key: key },
  geometry: { type, coordinates },
});

test("holes, shared edges, multipolygons and closed rings have deterministic results", () => {
  const features = [feature(1, [square(0, 0, 1), square(0.2, 0.2, 0.2)]),
    feature(2, [[square(1, 0, 1)], [square(3, 0, 1)]], "MultiPolygon")];
  const sections = new Map([["00001", 1], ["00002", 2]]);
  for (const order of [features, [...features].reverse()]) {
    const at = (x, y) => resolveSectionForCoordinate({ features: order }, x, y, sections);
    assert.equal(at(0.3, 0.3), null);
    assert.equal(at(0.5, 0.5), 1);
    assert.equal(at(1, 0.5), null);
    assert.equal(at(1.00000001, 0.5), 2);
    assert.equal(at(3.5, 0.5), 2);
    assert.equal(at(-0.00000001, 0), null);
    assert.equal(at(NaN, 0), null);
  }
  assert.equal(normalizeSectionKey("foo123"), null);
});

test("each listing resolves to its own card in an independent address search", () => {
  const geo = read("sections/geometry.geojson");
  const sections = new Map(read("sections/index.json").sections.map((s) => [s.section_key, s]));
  const { points } = read("listings.json");
  assert.ok(points.length > 0);
  for (const point of points) {
    const resolved = resolveSectionForCoordinate(geo, point.lon_wgs84, point.lat_wgs84, sections);
    for (const field of ["section_key", "district_code", "barrio_code", "city_rank", "expected_survival_24m", "continuity_support"]) {
      assert.equal(resolved?.[field], point[field], point.listing_id + " / " + field);
    }
  }
});

test("municipal ranks, tied percentiles and activity samples match the section cards", () => {
  const { sections } = read("sections/index.json");
  const { points, stats } = read("listings.json");
  const ordered = sections.toSorted((a, b) => a.risk_score - b.risk_score);
  const fields = ["risk_score", "risk_percentile", "continuity_zone", "expected_survival_12m", "top_activities"];
  const byKey = new Map(sections.map((s) => [s.section_key, s]));
  assert.equal(sections.length, byKey.size);
  for (const point of points) {
    for (const field of fields) assert.deepEqual(point[field], byKey.get(point.section_key)[field]);
    assert.ok(point.area_m2 > 0 && point.price_eur > 0 && point.price_per_m2_eur > 0);
  }
  if (new Set(points.map((p) => p.operation)).size > 1) assert.equal(stats.median_price_per_m2, null);
  for (let i = 0; i < ordered.length;) {
    let j = i + 1;
    while (j < ordered.length && ordered[j].risk_score === ordered[i].risk_score) j++;
    for (const s of ordered.slice(i, j)) {
      assert.equal(s.city_rank, i + 1);
      assert.equal(s.risk_percentile, (i + j) / (2 * ordered.length));
      assert.equal(s.district_code, s.section_key.slice(0, 2));
      assert.equal(s.barrio_code.slice(0, 2), s.district_code);
      assert.ok(s.continuity_support >= 5 && ["section", "barrio"].includes(s.continuity_zone));
      assert.ok(Number.isFinite(s.expected_survival_24m) && s.expected_survival_24m >= 0);
      assert.ok(s.expected_survival_24m <= s.expected_survival_12m && s.expected_survival_12m <= 1);
      assert.equal(s.risk_score, 1 - s.expected_survival_24m);
      assert.ok(Number.isFinite(s.avisos_barrio_per_1000_prev_year));
      assert.ok(s.top_activities.length <= 5);
      let previous = 1;
      for (const a of s.top_activities) {
        assert.ok(a.supported_for_stats && a.n_locales >= (a.source_zone === "barrio" ? 40 : 80));
        assert.ok(a.survival_24m <= previous && a.survival_24m <= a.survival_12m);
        previous = a.survival_24m;
      }
    }
    i = j;
  }
});

test("each map resolution preserves cohort and event counts", () => {
  const loadMap = (path) => read("../map/" + path);
  const totals = (rows) => {
    for (const r of rows) {
      assert.ok(r.support_24m > 0 && r.support_24m <= r.n_locales);
      assert.ok(r.survival_24m >= 0 && r.survival_24m <= r.survival_12m && r.survival_12m <= 1);
      assert.ok(Math.abs(r.survival_24m - (1 - r.n_events / r.support_24m)) < 1e-12);
    }
    return rows.filter((r) => r.category_code === "__all__").reduce(
      ([n, exits], r) => [n + r.n_locales, exits + r.n_events], [0, 0]);
  };
  const { zones } = loadMap("shared.json");
  const district = totals(zones.district);
  assert.deepEqual(totals(zones.barrio), district);
  const small = totals(loadMap("hex/small.json").hexes);
  assert.ok(small[0] > 0 && small[0] <= district[0]);
  for (const size of ["medium", "large"]) assert.deepEqual(totals(loadMap("hex/" + size + ".json").hexes), small);
});
