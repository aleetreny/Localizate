import { OpportunityShell } from "@/components/opportunity-shell";
import { loadOpportunityArtifacts } from "@/lib/data";
import { HAS_EXTERNAL_PUBLIC_DATA_BASE_URL } from "@/lib/runtime-config";
import { mapMetadata } from "@/lib/site";

export const metadata = mapMetadata(
  "/oportunidades",
  "Locales en venta y alquiler en Madrid · Localízate",
  "Busca una dirección de Madrid o elige un anuncio. Compara precios por metro cuadrado, servicios y actividades que se mantuvieron en la zona.",
);

export const dynamic = "force-static";

export default async function OpportunityPage() {
  if (HAS_EXTERNAL_PUBLIC_DATA_BASE_URL) {
    return <OpportunityShell />;
  }

  const initialArtifacts = await loadOpportunityArtifacts();

  return <OpportunityShell initialArtifacts={initialArtifacts} />;
}
