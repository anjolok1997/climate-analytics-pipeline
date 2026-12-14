# Data and licences

[← Back to README](../README.md)

All data is real and public; credits and licences are in [ATTRIBUTION.md](../ATTRIBUTION.md).
The Apache-2.0 licence covers this repository's code, not the data.

CI runs on small samples cut from the published files, unchanged
([tests/fixtures/README.md](../tests/fixtures/README.md)). One test copies sample rows and
breaks two values on purpose to prove the quality gate blocks bad data; that copy exists
only inside the test and the build's deliberate check.

**Known data notes**
- OWID's 2026 energy method change lowers renewables shares; before/after numbers in
  [docs/changes/owid-catalog-migration.md](changes/owid-catalog-migration.md).
- Ember revised recent years in its 17 Nov 2026 release (e.g. Pakistan's 2024 power
  intensity 374 → 334 g/kWh), which raised F6 from 15 to 23 countries versus the
  September data.
- Kosovo has no ISO code in OWID's files; it's mapped to the World Bank's `XKX`. Taiwan
  (not in the World Bank list) and Venezuela (no World Bank PPP GDP) show as n/a, with
  the reason, wherever GDP is needed.
- NOAA CO₂ in the air (loaded and tested, not on the site yet) is the yearly *rise* in
  the air and the yearly mean, not countries' emissions. Mauna Loa's growth uncertainty
  is one value (0.11 ppm) for every year; the global series is approximated from Mauna
  Loa and the South Pole before 1980. Dec 2022 to Jul 2023 were measured at Maunakea
  after the Mauna Loa eruption (flagged `partly_measured_at_maunakea` for 2022-2023).
  The latest year is provisional.
- NOAA Europe summer temperature (loaded and tested, not on the site yet) uses NOAA's
  1901-2000 baseline, not the site's 1880-1900: it must never share an axis with the
  world temperature series. Its URL is not a documented API; an end year past the latest
  data returns a 404 web page, so the loader asks for this year and then last year, and
  only loads a file whose first line is NOAA's title for this series. Until each
  summer's data is published (around September), the latest year is last year's. The
  latest year is preliminary.
