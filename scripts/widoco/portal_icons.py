"""Decorative inline SVGs; adjacent text provides accessible names."""
PATHS = {
 'link':'M10 13l4-4 M8 16l-2 2a4 4 0 0 1-6-6l5-5a4 4 0 0 1 6 0 M16 8l2-2a4 4 0 0 1 6 6l-5 5a4 4 0 0 1-6 0',
 'roadmap':'M4 20V4h5l3 5h8l-3 5h-8l-3-5',
 'license':'M12 3v18 M5 21h14 M3 7h18 M6 7l-4 8h8z M18 7l-4 8h8z',
 'contributing':'M9 3a4 4 0 1 0 0 8 4 4 0 0 0 0-8 M2 21v-3a7 7 0 0 1 14 0v3 M17 4a4 4 0 0 1 0 8 M18 15q5 1 4 6',
 'cq':'M12 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20 M9 8a3 3 0 1 1 4 3l-1 2 M12 17h.01',
 'sitemap':'M9 2h6v5H9z M2 17h6v5H2z M16 17h6v5h-6z M12 7v5H5v5 M12 12h7v5',

 'docs':'M3 4h7l2 2 2-2h7v15h-7l-2 2-2-2H3z M12 6v15',
 'downloads':'M12 3v12m-5-5 5 5 5-5M4 16v5h16v-5',
 'resources':'M3 6h7l2 3h9v12H3z',
 'dashboards':'M3 3h8v8H3z M13 3h8v8h-8z M3 13h8v8H3z M13 13h8v8h-8z',
 'releases':'M3 8l9-5 9 5-9 5z M3 12l9 5 9-5 M3 16l9 5 9-5',
 'fairness':'M3 3v18h18 M6 16l5-6 4 3 6-8',
 'registries':'M12 2a10 10 0 1 0 0 20 10 10 0 0 0 0-20z M2 12h20 M12 2q-10 10 0 20 M12 2q10 10 0 20',
 'graphs':'M6 6l12 6-12 6z M6 3a3 3 0 1 0 0 6 3 3 0 0 0 0-6 M18 9a3 3 0 1 0 0 6 3 3 0 0 0 0-6 M6 15a3 3 0 1 0 0 6 3 3 0 0 0 0-6',
 'quality':'M12 2l9 4v6q0 6-9 10-9-4-9-10V6z M7 12l3 3 7-7',
}

def icon(key):
    if key == 'github':
        return '<svg class="portal-icon" aria-hidden="true" focusable="false" viewBox="0 0 24 24" fill="currentColor"><path d="M12 .75a11.25 11.25 0 0 0-3.56 21.92c.56.1.77-.24.77-.54v-2.1c-3.13.68-3.79-1.33-3.79-1.33-.51-1.3-1.25-1.65-1.25-1.65-1.02-.7.08-.69.08-.69 1.13.08 1.72 1.16 1.72 1.16 1 1.72 2.64 1.22 3.28.93.1-.73.39-1.22.71-1.5-2.5-.29-5.13-1.25-5.13-5.56 0-1.23.44-2.23 1.16-3.02-.12-.28-.5-1.43.11-2.98 0 0 .95-.3 3.1 1.15a10.8 10.8 0 0 1 5.64 0c2.15-1.45 3.09-1.15 3.09-1.15.62 1.55.23 2.7.12 2.98.72.79 1.15 1.79 1.15 3.02 0 4.32-2.63 5.27-5.14 5.55.4.35.76 1.03.76 2.08v3.11c0 .3.2.65.78.54A11.25 11.25 0 0 0 12 .75Z"/></svg>'
    return f'<svg class="portal-icon" aria-hidden="true" focusable="false" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="{PATHS[key]}"/></svg>'
