import csv, gzip, hashlib, html, math, re, statistics
from collections import Counter, defaultdict
from pathlib import Path


def discover(source):
    if not source.exists():
        raise ValueError(f"Missing input: {source}")
    files = sorted(source.rglob("*")) if source.is_dir() else [source]
    groups, hashes = defaultdict(list), {}
    for path in files:
        if not path.is_file() or not path.name.lower().endswith((".fastq", ".fastq.gz")):
            continue
        with path.open("rb") as stream:
            digest = hashlib.file_digest(stream, "sha256").hexdigest()
        if digest in hashes:
            raise ValueError(f"Duplicate files: {hashes[digest]} and {path}")
        hashes[digest] = path
        barcode = next((p.name for p in path.parents if re.fullmatch(
            r"barcode\d+|unclassified", p.name, re.I)), "pooled")
        groups[barcode.lower()].append(path)
    if not groups:
        raise ValueError("No .fastq or .fastq.gz inputs")
    return groups


def records(path):
    opener = gzip.open if path.suffix.lower() == ".gz" else open
    with opener(path, "rt", encoding="ascii") as stream:
        count = 0
        for header in stream:
            count += 1
            seq, plus, qual = [stream.readline().rstrip("\r\n") for _ in range(3)]
            if not (header.startswith("@") and header[1:].strip() and
                    re.fullmatch("[ACGTNacgtn]+", seq) and plus.startswith("+") and
                    len(seq) == len(qual) and re.fullmatch("[!-~]+", qual)):
                raise ValueError(f"{path}: invalid FASTQ record {count}")
            yield header.rstrip(), seq, qual
        if not count:
            raise ValueError(f"Empty input: {path}")


def fasta(path):
    if path.suffix.lower() not in {".fa", ".fasta", ".fna"}:
        raise ValueError("Expected .fa, .fasta or .fna")
    sizes = {}
    with path.open(encoding="ascii") as stream:
        for line in stream:
            line = line.strip()
            if line.startswith(">"):
                fields = line[1:].split()
                if not fields or fields[0] in sizes:
                    raise ValueError("Missing or duplicate FASTA ID")
                name = fields[0]
                sizes[name] = 0
            elif line:
                if not sizes or not re.fullmatch("[ACGTRYSWKMBDHVN]+", line.upper()):
                    raise ValueError("Invalid FASTA bases or missing header")
                sizes[name] += len(line)
    if not sizes or not all(sizes.values()):
        raise ValueError("Empty FASTA sequence")
    return sizes


def chart(title, counts):
    peak = max(counts.values(), default=1)
    return "<h2>" + html.escape(title) + "</h2>" + "".join(
        f"<div>{key} <meter min='0' max='{peak}' value='{n}'></meter> {n}</div>"
        for key, n in sorted(counts.items()))


def process(files, dest, cfg, check):
    lengths, quality, bins = [], Counter(), Counter()
    gc = kept = 0
    total_q = 0.0
    probs = {chr(i): 10 ** ((33-i)/10) for i in range(33,127)}
    with (dest/"filtered.fastq").open("x") as out, (dest/"rejected.tsv").open("x") as rejected:
        for path in files:
            print("Reading", path, flush=True)
            for header, seq, qual in records(path):
                if len(lengths) % 1000 == 0:
                    check()
                size = len(seq)
                errors = math.fsum(probs[ch] for ch in qual)
                score = -10 * math.log10(errors/size)
                lengths.append(size)
                total_q += score
                quality[int(score)] += 1
                bins[size.bit_length()-1] += 1
                gc += seq.upper().count("G") + seq.upper().count("C")
                if len(lengths) % 10000 == 0:
                    print("Reads:", len(lengths), flush=True)
                if (size < cfg["minLength"] or cfg["maxLength"] and size > cfg["maxLength"]
                        or score < cfg["minQ"] or cfg["maxErrors"] and errors > cfg["maxErrors"]):
                    rejected.write(f"{header.split()[0]}\t{size}\t{score}\t{errors}\n")
                    continue
                kept += 1
                out.write(f"{header}\n{seq}\n+\n{qual}\n")
    bases = sum(lengths)
    running = 0
    for n50 in sorted(lengths, reverse=True):
        running += n50
        if running * 2 >= bases:
            break
    row = dict(reads=len(lengths), bases=bases, mean_length=bases/len(lengths),
               median_length=statistics.median(lengths), N50=n50,
               mean_read_Q=total_q/len(lengths), GC_percent=100*gc/bases,
               yield_Gb=bases/1e9, retained=kept, rejected=len(lengths)-kept)
    print("Reads:", len(lengths), flush=True)
    with (dest/"qc_summary.csv").open("x", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=row)
        writer.writeheader()
        writer.writerow(row)
    (dest/"qc_summary.html").write_text(
        "<meta charset=utf-8><style>body{font:16px Segoe UI;margin:5%;color:#104936}meter{width:50%}</style>"
        "<h1>Read quality · " + html.escape(dest.name) + "</h1>" +
        "".join(f"<p>{key}: {value}</p>" for key,value in row.items()) +
        chart("Length (log2 bases, rounded down)", bins) + chart("Read Q (rounded down)", quality),
        encoding="utf8")
    if not kept:
        raise ValueError("No reads passed filtering; inspect QC and rejected.tsv")
    return row
