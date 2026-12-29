# Bosch in India — home page redesign concept

A cleaner, one-page redesign of the Bosch India home page.
It uses public Bosch India content and links to the official Bosch pages.

## Live site

- GitHub Pages: `https://kamalesh-007-coder.github.io/bosch-india-redesign/`
  (Settings → Pages → Source: Deploy from a branch → main → / (root))

## Tech

Plain HTML, CSS and JavaScript. No build step, no framework, no server.

- `index.html` — page markup
- `styles.css` — design tokens and all styles
- `app.js` — scroll story, reveal, CTA states, grid overlay
- `hero3d.js` — Three.js card fan, lazy loaded
- `assets/` — Three.js module and Inter font
- `images/` — photos and logo (WebP / PNG)
- `DESIGN-SYSTEM.md` — design system and pitch notes
- `design-tokens.json` — tokens for Figma Tokens Studio

## Run locally

```sh
python3 -m http.server 3002
```

Open `http://localhost:3002/`.

## Keyboard

- `Tab` — move through links
- `G` — show or hide the 12-column grid overlay

## Open the design in Figma (plugin)

1. Open Figma and install the free plugin **html.to.design**.
2. Run the plugin and paste the public GitHub Pages URL from above.
3. Wait for the import. You get editable layers for the page.

You can also install **Tokens Studio** and import `design-tokens.json` to get
the colors, type, spacing and radius as Figma variables.

## Notes

- The company owns the Bosch name and logo. This is a concept, not an official page.
- Numbers and news are from public Bosch sources (FY 2025–26).
- Do not use this in production without Bosch approval.
