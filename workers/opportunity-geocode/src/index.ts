// Callejero oficial del Ayuntamiento de Madrid. See ../README.md for provenance.
type Env = { ASSETS: { fetch(request: Request): Promise<Response> } };
type Point = [lat: number, lng: number, postalCode: number];
type Road = [type: string, article: string, name: string, numbers: Record<string, Point>];
type Bucket = Record<string, Road[]>;

const headers = {
  "Cache-Control": "no-store",
  "Access-Control-Allow-Origin": "*",
  "Access-Control-Allow-Methods": "GET, OPTIONS",
};

function failure(status: number, error: string) {
  return Response.json({ ok: false, error }, { status, headers });
}

function normalize(value: string) {
  // Preserve ñ as a separate letter. Both the generator and lookup use this key.
  return value.toLowerCase().normalize("NFC").replaceAll("ñ", "\u0001")
    .normalize("NFD").replace(/[\u0300-\u036f]/g, "").replaceAll("\u0001", "ñ")
    .replace(/[^a-z0-9ñ]+/g, " ").trim();
}

const roadTypes: Record<string, string> = {
  c: "calle", cl: "calle", av: "avenida", avda: "avenida", avd: "avenida",
  p: "paseo", po: "paseo", ps: "paseo", pso: "paseo", pl: "plaza", plz: "plaza",
  pza: "plaza", gta: "glorieta", ctra: "carretera", trav: "travesia",
};

function parseAddress(raw: string) {
  if (raw.length > 220 || /\d\s*[-/]\s*\d/.test(raw)) return null;
  const text = normalize(raw).replace(/ españa$/, "").replace(/ madrid$/, "");
  const parts = text.match(/^(.+?) (?:n|no|num|numero)? *(\d{1,4}) *([a-zñ])?(?: (?:madrid )?(\d{5}))?$/);
  if (!parts || Number(parts[2]) === 0) return null;
  const street = parts[1].replace(/^[a-z]+(?= )/, (key) => Object.hasOwn(roadTypes, key) ? roadTypes[key] : key);
  const word = street.split(" ").at(-1)!;
  const bucket = [...word].reduce((total, c) => total + c.charCodeAt(0), 0) % 32;
  return {
    word, street, bucket, number: String(Number(parts[2])) + (parts[3] ?? ""),
    postcode: parts[4] ? Number(parts[4]) : null,
  };
}

function matchesStreet(street: string, [kind, article, name]: Road) {
  return [name, kind + " " + name, article + " " + name, kind + " " + article + " " + name]
    .some((label) => normalize(label) === street);
}

export default {
  async fetch(request: Request, env: Env): Promise<Response> {
    if (request.method === "OPTIONS") return new Response(null, { status: 204, headers });
    if (request.method !== "GET") return failure(405, "Método no permitido.");
    const url = new URL(request.url);
    const address = parseAddress((url.searchParams.get("q") ?? "").trim());
    if (!address) return failure(400, "Escribe la calle y el número, por ejemplo Gran Vía 28.");

    // The asset request only contains the shard number, never the user's address.
    const path = "/" + String(address.bucket).padStart(2, "0") + ".json";
    let data: Bucket;
    try {
      const response = await env.ASSETS.fetch(new Request(new URL(path, url.origin)));
      if (!response.ok) throw new Error("Street index unavailable");
      data = await response.json() as Bucket;
    } catch {
      return failure(503, "El callejero no está disponible. Inténtalo de nuevo o elige un punto en el mapa.");
    }
    const roads = Object.hasOwn(data, address.word) ? data[address.word] : [];
    const matches = roads.filter((road) => {
      const point = road[3][address.number];
      return point && (!address.postcode || address.postcode === point[2]) && matchesStreet(address.street, road);
    });
    if (matches.length > 1) {
      return failure(409, "Hay varias coincidencias. Indica el tipo de vía y el código postal.");
    }
    if (!matches.length) {
      return failure(404, "No figura esa dirección en el callejero de Madrid. Revisa la vía, el número y la letra o elige el punto en el mapa.");
    }

    const [kind, article, name, numbers] = matches[0];
    const [lat, lng, postcode] = numbers[address.number];
    const street = [kind, article, name, address.number.toUpperCase()].filter(Boolean).join(" ");
    return Response.json({
      ok: true,
      result: { lat, lng, display_name: `${street}, ${postcode} Madrid`, number_match: true, source: "callejero_madrid" },
    }, { headers });
  },
};
