# Masoudi-Pipeline V.3.D
Development build. Release gate closed.
1. Inspect Windows and Ubuntu; establish Java build.
2. Build desktop controls, settings and WSL transport.
3. Validate inputs and produce quality reports.
4. Integrate analysis and check output integrity.
5. Run acceptance tests, package and verify clean installation.

## Current checkpoint
Implemented the JavaFX shell, JSON settings, WSL runner, local dependencies, QC, filtering, mapping, haploid BCFtools calls, consensus, synthetic tests and MSI build. See TESTING.md for evidence.

## Next work in order
1. Validate ONT datasets and model metadata. Medaka integration, chemistry checks, adapter trimming and library-aware duplicate handling are absent.
2. Test indels, low depth and index queries; bound memory for large inputs and reject overlapping input/output folders.
3. Complete installer wizard, distribution discovery, resource limits, result views, scientific tooltips, restart support and per-sample settings. Setup script currently targets Ubuntu 26.04 x86-64 only.
4. Exercise final packaged GUI, controls and dependency setup on clean Windows with WSL2 before release.

