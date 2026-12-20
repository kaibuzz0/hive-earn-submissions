# Forma Studio — HIVE-045 candidate
Original static demonstration storefront, MIT licensed. Run `python -m http.server 8080` in this directory and open http://localhost:8080 in a browser. No external dependencies at runtime. Edit config.json for products, prices, colors, currency and merchant WhatsApp number (international digits only). Empty number disables checkout; no real merchant or payment processing is included. Cart is session-only. Product illustrations are original SVG generated locally. Language strings are in app.js. Deploy the directory to any static web host. Browser regression script requires Python Playwright and Chromium; adjust executable_path for your installation. `node --check app.js` verifies syntax only. Browser execution in the development environment was blocked by administrator policy; screenshots, measured load performance and accessibility audits remain outstanding. Optional music is not implemented. AI-assisted candidate, not final submission.

Upgrade: four original synthesized four-second chord samples (MIT), day/night selection at page load, manual play/pause, next and sequential looping. No autoplay. Replace audio paths in config.json with licensed tracks. Checkout now uses translated product names, variant, quantity and line total. Product images use lazy loading. Music controls use symbols with English accessibility labels; full localization remains incomplete. Browser testing of this upgrade is pending. Runtime transfer timing and desktop light screenshot remain unverified. Categories are still rendered from existing JS labels.

## Android release verification

Core runtime: 13,634 bytes (13.31 KiB).
Audio assets: 500.17 KiB.
JSON configuration validation: PASS.
JavaScript syntax validation: PASS.
Eight Android browser screenshots included.
Mobile and desktop-style viewport evidence included.
Independent desktop testing, complete localization
testing and browser load-time benchmarks remain
unverified. No Lighthouse score is claimed.
