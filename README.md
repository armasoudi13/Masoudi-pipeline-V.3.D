# Masoudi-Pipeline V.3.D
Windows research build. The haploid caller has passed a synthetic fixture only. Do not interpret the example thresholds as validated ONT recommendations.

*I KNOW INSTALLATION IS A little HARD BUT YOU CAN GMAIL ME AND I WILL GUIDE YOU TO INSTALL AND ENJOY THE ANALYSIS😂💕*
Alireza.masoudi133@gmail.com

## Run on this workstation
Start.cmd also checks the local installation if a saved Windows tool folder is incomplete. The log shows the effective folder.
With Start.cmd, a blank toolRoot automatically selects the project's .tools\linux directory when Minimap2 is present. For an installed copy, select D:\masoudi-pipeline\.tools\linux explicitly and click Check tools.
Double-click Start.cmd, then Load JSON and select examples/config.json. Click Check tools, then Start analysis. Open run folder shows the newest run. Each launch of an analysis or dependency check creates a new directory. Keep output outside the reads directory so a later run cannot ingest previous filtered files.

## Installation and WSL
installer/Masoudi-Pipeline-3.0.4.msi is a per-user installer with a bundled Java runtime. WSL2, Ubuntu, Python 3.11+ and analysis tools are external. This build was tested from the JAR on Ubuntu 26.04 x86-64 under WSL2. The example points to the extracted Ubuntu binaries under D:\masoudi-pipeline\.tools\linux. On another PC enable WSL2 and install Ubuntu through Windows, complete Ubuntu first launch and change all example paths. Leave toolRoot empty to use tools already on the Ubuntu PATH. For the tested Ubuntu release run SetupTools.cmd from the project to download local packages. A missing library or executable will surface in the log; check the distribution name and toolRoot before retrying.

## Inputs and settings
Select one four-line ASCII FASTQ or FASTQ.gz, or a directory. Read bases must be ACGTN. Files under barcodeNN directories are grouped by directory name; other reads are pooled unless under unclassified. No sequence demultiplexing is performed. Leave barcode empty for all or enter one lowercase group. Use a FASTA reference with unique IDs. Sample names accept letters, digits, hyphens and underscores. Save JSON exports all fields and Reset restores defaults.

- minQ is Phred of mean base error probability. minLength and maxLength are bases. Zero disables maximum length or maxErrors (expected errors per read). Rejected rows list ID, length, Q and errors.
- threads controls mapping and sorting, sortMB is sort memory per thread. preset selects map-ont or lr:hq; secondary controls reporting of secondary alignments. minMapQ filters mapped records and minBaseQ filters depth and pileup.
- maxDepth caps pileup; minDepth and minAF (0–1) filter called biallelic alternate genotypes by depth and alternate read fraction. snps and indels accept true or false. Multiallelic calls remain only in raw VCF. This is not a minor allele detector.
- minConsensusDepth masks lower depth including uncovered positions with N or n. Other positions without passing variants retain reference sequence. Indels change FASTA offsets; use coordinates.chain to relate coordinates.

## Architecture and outputs
JavaFX launches a Java virtual thread with ProcessBuilder, passes arguments individually to WSL and streams merged output into pipeline.log. Each run retains config.json, versions.txt and a copy of its Python worker. The worker checks FASTQ and calculates raw QC, runs Minimap2 and Samtools, then BCFtools. Per-group reports include qc_summary.html, qc_summary.csv, plots.html, alignment SAM, sorted BAM and BAI, variants.vcf, variants_filtered.vcf, variant_summary.txt and consensus.fasta. Cancel signals the worker via a file. Checks during scanning are periodic and some operations delay cancellation. Failed folders contain partial files; retry in a fresh run.

## Build
Use JDK 21 and Maven 3.9.9: mvn package. The project-local build uses .tools/jdk21.0.13_1 and .tools/apache-maven-3.9.9. Run scripts/package.ps1 with WiX 3 binaries in .tools/wix and an empty installer destination. See TESTING.md and DEVELOPMENT_STATUS.md.

