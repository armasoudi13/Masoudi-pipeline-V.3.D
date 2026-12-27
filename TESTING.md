# Verification • 2026-12-27
Windows host, Corretto 21.0.13, Maven 3.9.9, JavaFX 21.0.6, WSL2 Ubuntu 26.04.1, Python 3.14.4, Minimap2 2.27, Samtools 1.22.1, BCFtools 1.22.

|Check|Expected|Observed|Status|
|---|---|---|---|
|Maven package|JAR and dependencies|Exit 0, target/app populated|Pass|
|Tool preflight|Versions returned|Missing ncurses and deflate initially; extracted both locally, then versions returned|Pass after fix|
|WSL python3 test/check.py|Two groups, 24 reads each, depth 24 at all 2000 sites, position 1000 variant, exact consensus, nonempty index|All assertions passed; quickcheck succeeded|Pass|
|Java JAR --smoke|Open JavaFX, select advanced tab, load config, start worker, receive completion|Analysis complete, run sample-7156058291842699828; JavaFX unnamed module warning|Pass before icon addition|
|WSL python3 test/failures.py|Reject malformed quality, byte duplicates, nonzero process, interrupt sleep|Four expected exceptions caught|Pass|
|jpackage MSI|Successful exit and installer|Exit 0, MSI produced|Pass|

The generated fixture is deterministic artificial data with perfect reads, not observed ONT data. No accuracy benchmark, low-depth or indel acceptance test, independent BAI fetch, interactive picker, saved configuration round trip, GUI cancellation, setup wrapper or clean machine installation was verified. MSI creation does not verify installed startup, shortcuts or icon appearance.

