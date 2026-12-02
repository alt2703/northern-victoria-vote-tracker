# Northern Victoria 2026 Vote Tracker

A static dashboard for the Victorian Electoral Commission's Northern Victoria Region Legislative Council results.

- The dashboard is published with GitHub Pages.
- GitHub Actions retrieves the VEC results page every 10 minutes and stores timestamped vote snapshots in `data/history.json`.
- The browser refreshes the published data every 10 minutes while the page is open.
- Official source: https://www.vec.vic.gov.au/results/2026-results/region-election-page/region-summary-page/Northern-Victoria-Region-results

Figures are provisional and may be revised by the VEC. Scheduled GitHub Actions runs can be delayed by GitHub and are not guaranteed to start at the exact minute.
