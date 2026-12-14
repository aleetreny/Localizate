import type { OpportunitySection, OpportunitySectionFeatureCollection } from "@/lib/types";

export function normalizeSectionKey(value: unknown) {
  const key = String(value ?? "").trim();
  return /^\d{1,5}$/.test(key) && Number(key) > 0 ? key.padStart(5, "0") : null;
}

// Intersect the published geometry, including its boundary, just as the
// weekly exporter does. A shared edge or overlap has no unique section.
export function resolveSectionForCoordinate(
  sections: OpportunitySectionFeatureCollection,
  lng: number,
  lat: number,
  sectionsByKey: ReadonlyMap<string, OpportunitySection>,
) {
  if (!Number.isFinite(lng) || !Number.isFinite(lat)) return null;
  let match: string | null = null;
  for (const { geometry, properties } of sections.features) {
    if (!geometry) continue;
    const polygons = (geometry.type === "Polygon" ? [geometry.coordinates] : geometry.coordinates) as number[][][][];
    if (!polygons.some((rings) => intersectsPolygon(rings, lng, lat))) continue;
    if (match !== null) return null;
    match = normalizeSectionKey(properties.section_key);
    if (!match) return null;
  }
  return match ? sectionsByKey.get(match) ?? null : null;
}

function intersectsPolygon(rings: number[][][], lng: number, lat: number) {
  if (!rings.length) return false;
  const outer = ringLocation(rings[0], lng, lat);
  if (outer === "boundary") return true;
  if (outer === "outside") return false;
  return !rings.slice(1).some((hole) => ringLocation(hole, lng, lat) === "inside");
}

function ringLocation(ring: number[][], x: number, y: number) {
  let inside = false;
  for (let i = 0, j = ring.length - 1; i < ring.length; j = i++) {
    const [ax, ay] = ring[j];
    const [bx, by] = ring[i];
    if (ay === by && ax === bx) continue;
    if (y < Math.min(ay, by) || y > Math.max(ay, by)) continue;
    const cross = (y - ay) * (bx - ax) - (x - ax) * (by - ay);
    if (cross === 0 && x >= Math.min(ax, bx) && x <= Math.max(ax, bx)) return "boundary";
    if ((ay > y) !== (by > y) && ((cross > 0) === (by > ay))) inside = !inside;
  }
  return inside ? "inside" : "outside";
}
