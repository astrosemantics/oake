"""Decorative inline SVGs; adjacent text provides accessible names."""
PATHS = {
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
    return f'<svg class="portal-icon" aria-hidden="true" focusable="false" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="{PATHS[key]}"/></svg>'
