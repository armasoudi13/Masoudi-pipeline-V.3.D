# First run

1. Launch Masoudi-Pipeline. Set distribution to Ubuntu and leave toolRoot empty so the app uses Ubuntu's installed tools.
2. Browse to the extracted **examples/reads** directory for input and **examples/reference.fa** for reference. Create a writable output directory outside the reads folder, for example Documents\MasoudiRuns.
3. Click **Check tools**. Confirm that the log lists Python, Minimap2, SAMtools and BCFtools. Each check or analysis creates a new run folder.
4. Click **Start analysis**. After completion, click **Open run folder**. Look inside the sample folders for qc_summary.html, variants_filtered.vcf and consensus.fasta. The synthetic expected sequence is in examples/expected.fa.

For your own data, select a FASTQ or compressed FASTQ directory and matching FASTA reference. Keep output separate from input. Save settings locally; saved paths depend on the computer. If a run fails, inspect pipeline.log and versions.txt before retrying. Failed runs can contain incomplete output.
