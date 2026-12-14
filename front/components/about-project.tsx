"use client";

import { useState, useRef, useEffect } from "react";

const TABS = [
  { id: "intro", label: "El proyecto" },
  { id: "tour", label: "Recorrido" },
  { id: "data", label: "Datos y método" },
  { id: "context", label: "Limitaciones" },
];

export function AboutProject() {
  const [isOpen, setIsOpen] = useState(false);
  const [activeTab, setActiveTab] = useState("intro");
  const contentRef = useRef<HTMLDivElement>(null);
  const closeButtonRef = useRef<HTMLButtonElement>(null);

  useEffect(() => {
    // Correct scroll position on tab change
    if (contentRef.current) {
      contentRef.current.scrollTo(0, 0);
    }
  }, [activeTab]);

  useEffect(() => {
    if (!isOpen) {
      return;
    }

    const previouslyFocused = document.activeElement instanceof HTMLElement ? document.activeElement : null;
    document.body.classList.add("about-project-open");
    const frameId = window.requestAnimationFrame(() => closeButtonRef.current?.focus());

    function handleKeyDown(event: KeyboardEvent) {
      if (event.key === "Escape") {
        setIsOpen(false);
      }
    }

    window.addEventListener("keydown", handleKeyDown);

    return () => {
      window.cancelAnimationFrame(frameId);
      window.removeEventListener("keydown", handleKeyDown);
      document.body.classList.remove("about-project-open");
      previouslyFocused?.focus();
    };
  }, [isOpen]);

  return (
    <>
      <button
        aria-expanded={isOpen}
        aria-haspopup="dialog"
        aria-label="Abrir información sobre el proyecto"
        className="about-project-trigger"
        onClick={() => setIsOpen(true)}
        type="button"
      >
        <span className="about-project-trigger-label">Sobre el proyecto</span>
        <span aria-hidden="true" className="about-project-trigger-label-mobile">Proyecto</span>
      </button>

      {isOpen && (
        <div className="about-project-overlay">
          <div 
            aria-hidden="true" 
            className="about-project-backdrop" 
            onClick={() => setIsOpen(false)}
          />
          
          <div 
            aria-labelledby="about-project-title"
            aria-modal="true" 
            className="about-project-dialog"
            role="dialog"
          >
            <header className="about-project-header">
              <h2 id="about-project-title">Sobre Localízate</h2>
              <button 
                aria-label="Cerrar vista" 
                className="about-project-close explain-banner-close" 
                onClick={() => setIsOpen(false)}
                ref={closeButtonRef}
                type="button"
              >
                <svg aria-hidden="true" className="about-project-close-icon" viewBox="0 0 16 16">
                  <path d="M3 3l10 10M13 3L3 13" fill="none" stroke="currentColor" strokeLinecap="round" strokeWidth="1.8" />
                </svg>
                Cerrar
              </button>
            </header>

            <nav aria-label="Secciones sobre el proyecto" className="about-project-tabs toggle-row" role="tablist">
              {TABS.map((tab) => (
                <button
                  key={tab.id}
                  data-active={activeTab === tab.id}
                  onClick={() => setActiveTab(tab.id)}
                  aria-selected={activeTab === tab.id}
                  role="tab"
                  type="button"
                >
                  {tab.label}
                </button>
              ))}
            </nav>

            <div className="about-project-content" ref={contentRef}>
              {activeTab === "intro" && (
                <div className="about-project-section">
                  <h3>¿Dónde abrirías una cafetería?</h3>
                  <p>
                    Puedes empezar por un barrio o por el local que acabas de ver en una calle. Localízate te enseña qué actividades se mantuvieron allí, qué otros negocios hay alrededor y cuánto piden por los locales anunciados.
                  </p>
                  <p>
                    En Histórico puedes seguir la evolución del comercio desde 2015. En Oportunidades puedes buscar una dirección, comparar anuncios de venta o alquiler y consultar los datos de la zona.
                  </p>
                  <h3>El proyecto</h3>
                  <p>
                    Creado por <a href="https://aleetreny.github.io/">Alejandro Treny Ortega</a>. Localízate quedó en 4.º lugar en la categoría de servicios web, aplicaciones y visualizaciones de los <a href="https://datos.madrid.es/pages/candidatos-2026">Premios a la Reutilización de Datos Abiertos del Ayuntamiento de Madrid 2026</a>.
                  </p>
                  <div className="project-links">
                    <a href="https://github.com/aleetreny/Localizate">Código en GitHub</a>
                    <a href="https://github.com/aleetreny/Localizate/blob/main/docs/modeling/continuidad-publicada.md">Metodología</a>
                    <a href="https://www.youtube.com/watch?v=oI6ChgJu5iE">Vídeo</a>
                    <a href="https://www.linkedin.com/in/aleetreny/">LinkedIn</a>
                    <a href="mailto:alejandrotreny100@gmail.com">Contacto</a>
                  </div>
                </div>
              )}

              {activeTab === "tour" && (
                <div className="about-project-section">
                  <h3>Recorrido rápido</h3>
                  <div className="tour-grid">
                    <div className="tour-card stat-card">
                      <h4 className="label">1. Pestaña "Histórico"</h4>
                      <p>Elige una actividad para ver qué porcentaje de locales se mantuvo en cada zona. El color compara su posición en Madrid. Pulsa una zona para ver la muestra y su evolución.</p>
                    </div>
                    <div className="tour-card stat-card">
                      <h4 className="label">2. Escalas del mapa</h4>
                      <p>Para ver el pulso de la ciudad de forma agregada, puedes ver los datos por <strong>Distrito</strong> o por <strong>Barrio</strong>. Pero si necesitas hilar fino, puedes bajar al nivel de <strong>Hexágono (H3)</strong> y cambiar su tamaño (celdas que equivalen a un par de manzanas).</p>
                    </div>
                    <div className="tour-card stat-card">
                      <h4 className="label">3. Pestaña "Oportunidades"</h4>
                      <p>Compara anuncios de venta o alquiler. Elige uno y consulta las actividades con mayor continuidad en su barrio o distrito.</p>
                    </div>
                    <div className="tour-card stat-card">
                      <h4 className="label">4. Búsqueda de dirección</h4>
                      <p>Escribe una dirección o pulsa en el mapa. La ficha describe su sección censal, que puede abarcar varias calles.</p>
                    </div>
                  </div>
                </div>
              )}

              {activeTab === "data" && (
                <div className="about-project-section">
                  <h3>Fuentes de Datos</h3>
                  <p>
                    La mayor parte de los datos procede del <a href="https://datos.madrid.es/">Ayuntamiento de Madrid</a>. También usamos datos del INE y anuncios de locales.es.
                  </p>
                  <ul>
                    <li>Censo de locales y actividades desde 2015.</li>
                    <li><a href="https://datos.madrid.es/dataset/213605-0-callejero-oficial-madrid/downloads">Callejero oficial de Madrid</a> para las búsquedas por dirección. Diciembre de 2026, <a href="https://creativecommons.org/licenses/by/4.0/deed.es">CC BY 4.0</a>.</li>
                    <li>Padrón municipal (habitantes, rangos de edad, población extranjera).</li>
                    <li>Renta neta media anual por persona, según el INE.</li>
                    <li>Avisos ciudadanos en el barrio/distrito (ej: limpieza, vía pública).</li>
                    <li>Equipamientos públicos y privados de la ciudad (colegios, salud, deporte, zonas verdes).</li>
                    <li>Distancias calculadas a la red de Metro oficial de Madrid y su densidad.</li>
                    <li>Inspecciones de consumo e índices de vulnerabilidad (IGUALA).</li>
                  </ul>

                  <h3>Cómo calculamos la continuidad</h3>
                  <p>
                    Seguimos locales que figuraban abiertos en marzo de 2024 con una actividad identificable. Para contar como continuidad a dos años, debían seguir abiertos con la misma categoría en marzo de 2025 y marzo de 2026. Si falta información para decidirlo, excluimos el caso del cálculo.
                  </p>
                  <p>
                    En Histórico ves la proporción observada. Para comparar zonas y ordenar actividades, ajustamos la proporción hacia la media de Madrid. Esa media pesa más cuando hay pocos locales. El índice de riesgo indica una posición relativa entre 0 y 1. Cuanto más bajo, mayor continuidad ajustada.
                  </p>
                </div>
              )}

              {activeTab === "context" && (
                <div className="about-project-section">
                  <h3>Contexto y Limitaciones</h3>
                  <p>
                    El censo permite seguir un local, pero no conocer sus ventas ni saber si cambió de propietario entre dos revisiones.
                  </p>
                  <ul className="limitations-list">
                    <li><strong>Fechas.</strong> Los cambios pueden tardar en aparecer en el censo. Entre dos revisiones anuales puede haber cierres y reaperturas.</li>
                    <li><strong>Renta.</strong> Usamos datos de 2023. Si falta la cifra de una sección, indicamos cuándo usamos el distrito o Madrid.</li>
                    <li><strong>Actividad.</strong> Agrupamos negocios similares. Un cambio dentro del mismo grupo puede pasar inadvertido.</li>
                    <li><strong>Muestra.</strong> Con pocos locales, un solo cambio altera mucho el porcentaje. En Oportunidades usamos el barrio si la sección tiene menos de cinco casos.</li>
                    <li><strong>Anuncios.</strong> Mostramos una selección de locales.es con ubicación aproximada. Confirma dirección, precio y disponibilidad con el anunciante.</li>
                    <li><strong>Direcciones.</strong> Si la búsqueda no reconoce una dirección, puedes elegir el punto en el mapa.</li>
                  </ul>
                  
                  <h3>Evolución anual</h3>
                  <p>
                    La evolución anual usa el último corte disponible de cada año desde 2015. La continuidad se calcula con las mismas fechas de inicio y seguimiento para todos los locales comparados.
                  </p>
                </div>
              )}
            </div>
          </div>
        </div>
      )}
    </>
  );
}
