# D-TECH University Eligibility Checker

A client-side web application (also packaged as an offline Android WebView app) for calculating South African NSC APS/FPS scores and checking course eligibility across all 26 South African public universities.

## Project Structure

```text
.
├── index.html               # Main dashboard (subject entry, APS/FPS gauges, recommendations, What-If)
├── *.html                   # University-specific pages & legal pages (privacy.html, terms.html)
├── core/                    # Shared frontend engine, calculator logic, PDF export, and styles
│   ├── engine.js            # UniversityModule base class & dynamic UniversityLoader
│   ├── shared_calculator.js # Eligibility & likelihood calculation engine
│   ├── engine_utils.js      # Subject matching, level/percentage helpers
│   ├── helper.json          # Standardized NSC subject list & aliases
│   ├── pdf-engine.js        # PDF export helper
│   └── styles.css           # Shared styling
├── universities/            # Per-university runtime files ONLY (bundled into web & APK)
│   └── <uni_id>/
│       ├── data.json        # Faculties, courses, APS/FPS and subject requirements
│       ├── module.js        # UniversityModule subclass (custom scoring/logic)
│       └── helper.json      # Optional per-university subject aliases
├── app/                     # Android WebView wrapper project (Gradle / Kotlin)
│   └── build.gradle         # Includes `copyWebAssets` task to bundle web files into the APK
├── scripts/                 # Maintenance, page-generation, and per-university scrapers (excluded from APK)
│   ├── generate_uni_pages.py
│   ├── legacy/              # Archived one-off maintenance scripts
│   └── scrapers/
│       ├── common/          # Shared parsing helpers, schema_validator.py, and run_uni_test.mjs
│       └── <uni_id>/        # Dedicated scraper.py, helpers.py, and validator.py per university
├── docs/                    # Architecture notes and data structure references
└── .github/workflows/       # CI for Android release APK/AAB builds and version bumping
```

## How the Web App & Android APK Stay in Sync

- **Web (GitHub Pages):** Served directly from the repository root (`uni.dtech-services.co.za`).
- **Android APK:** `app/build.gradle` defines a `copyWebAssets` task (hooked into `preBuild`) that syncs the runtime web files (`index.html`, `*.html`, `core/`, `universities/`) into `app/src/main/assets/www`, while excluding non-runtime files (`scripts/`, `docs/`, Gradle files, Node metadata, etc.). `MainActivity.kt` serves them locally via `WebViewAssetLoader`.

## Common Tasks

- **Regenerate university HTML pages:**
  ```bash
  npm run generate:pages
  ```
- **Run eligibility tests, unit tests & schema validation:**
  ```bash
  npm test
  npm run test:units
  npm run validate
  ```
- **Manual fallback for missing/incomplete university data:**
  See [docs/PROSPECTUS_EXTRACTION_PROMPT.md](docs/PROSPECTUS_EXTRACTION_PROMPT.md) for the Gemini PDF extraction prompt & JSON schema.
- **Build Android release APK:**
  ```bash
  ./gradlew assembleRelease
  ```
