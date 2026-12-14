import type { Metadata } from "next";
import { Manrope, Space_Grotesk } from "next/font/google";
import type { Viewport } from "next";

import { AboutProject } from "@/components/about-project";
import { mapMetadata, siteUrl } from "@/lib/site";
import "./globals.css";

const manrope = Manrope({
  subsets: ["latin"],
  variable: "--font-sans"
});

const spaceGrotesk = Space_Grotesk({
  subsets: ["latin"],
  variable: "--font-display"
});

export const metadata: Metadata = {
  metadataBase: siteUrl,
  applicationName: "Localízate",
  authors: [{ name: "Alejandro Treny Ortega", url: "https://aleetreny.github.io/" }],
  icons: {
    icon: { url: "/localizate.svg", type: "image/svg+xml", sizes: "any" },
  },
  ...mapMetadata(
    "/",
    "Localízate · Mapa del comercio de Madrid",
    "¿Qué actividades se mantienen en cada barrio de Madrid? Explora el censo de locales, compara zonas y consulta su evolución desde 2015.",
  ),
};

export const viewport: Viewport = {
  initialScale: 1,
  themeColor: "#f4f1ea",
  viewportFit: "cover",
  width: "device-width",
};

export default function RootLayout({ children }: Readonly<{ children: React.ReactNode }>) {
  return (
    <html lang="es">
      <body className={`${manrope.variable} ${spaceGrotesk.variable}`}>
        {children}
        <AboutProject />
      </body>
    </html>
  );
}
