# Original SessionSpot demonstration posters

These fourteen PNGs are original geometric educational illustrations authored for this repository. They use the existing SessionSpot violet/sage/peach/blue visual language and the bundled Inter typeface (license: `assets/fonts/OFL.txt`). No third-party promotional image, remote image service, paid stock or external API is used at runtime. The original Figma discovery frame was inspected read-only for style reference; no Figma content or application CSS was changed.

Regenerate with the installed PHP/GD/FreeType binary:

```sh
php scripts/build_demo_posters.php
```

The committed PNGs are the reusable inputs; regeneration is optional. `scripts/seed_demo.php` passes them through the application's existing MIME/size/decode validation and installs sanitized PNG copies under protected `storage/posters/`. The application serves those installed copies through its existing authorized poster endpoint. Central text placement accommodates discovery-card and detail-page cover crops. All posters and associated descriptions identify fictional educational events; dates come from the database, not fixed poster artwork.
