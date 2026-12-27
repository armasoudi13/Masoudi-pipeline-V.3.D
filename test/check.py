import subprocess, tempfile, shutil, sys, csv
from pathlib import Path
base = Path.cwd()
subprocess.run(["python3","examples/generate.py"],check=True)
with tempfile.TemporaryDirectory(dir=base,prefix="analysis test ") as temp:
    root = Path(temp)
    shutil.copy("examples/config.json",root)
    worker = base/"src/main/resources/worker.py"
    subprocess.run(["python3","-u",worker],cwd=root,check=True)
    for group in ("barcode01","barcode02"):
        folder = root/group
        def seq(path):
            return "".join(path.read_text().splitlines()[1:])
        assert seq(folder/"consensus.fasta")==seq(base/"examples/expected.fa")
        assert next(csv.DictReader((folder/"qc_summary.csv").open()))["reads"]=="24"
        assert [row.split()[1] for row in (folder/"variants_filtered.vcf").read_text().splitlines() if not row.startswith("#")]==["1000"]
        assert (folder/"alignment.bam.bai").stat().st_size>0
        assert {row.split()[2] for row in (folder/"depth.tsv").read_text().splitlines()}=={"24"}
    print("PASS both barcodes")

