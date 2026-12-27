from pathlib import Path
import random, gzip
base = Path(__file__).resolve().parent
seq = "".join(random.Random(103).choices("ACGT", k=2000))
alt = seq[:999]+("A" if seq[999]!="A" else "C")+seq[1000:]
(base/"reference.fa").write_text(">synthetic\n"+seq+"\n")
(base/"expected.fa").write_text(">synthetic\n"+alt+"\n")
for barcode in ["barcode01","barcode02"]:
    folder = base/"reads"/barcode
    folder.mkdir(parents=True,exist_ok=True)
    for part in range(2):
        with (gzip.open(folder/"second.fastq.gz","wt") if part else open(folder/"first.fastq","w")) as stream:
            for index in range(12):
                stream.write(f"@{barcode}_{part}_{index}\n{alt}\n+\n{'I'*2000}\n")

