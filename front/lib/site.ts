import type { Metadata } from "next";

const configured = process.env.NEXT_PUBLIC_SITE_URL?.trim() || "https://localizate.pages.dev";
export const siteUrl = new URL(configured.includes("://") ? configured : `https://${configured}`);

export function mapMetadata(path: string, title: string, description: string): Metadata {
  const image = {
    url: "/localizate-madrid.png",
    alt: "Localízate · Mapa de la continuidad comercial en Madrid",
    width: 1200,
    height: 630,
  };
  return {
    title, description,
    alternates: { canonical: path },
    openGraph: {
      type: "website", locale: "es_ES", siteName: "Localízate",
      title, description, url: path, images: [image],
    },
    twitter: { card: "summary_large_image", title, description, images: [image] },
  };
}
