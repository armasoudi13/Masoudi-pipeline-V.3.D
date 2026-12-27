import json, os, platform, shutil, subprocess, sys, time
from pathlib import Path
from qc import discover, fasta, process, Counter, chart

root = Path.cwd()
cfg = json.loads(Path("config.json").read_text(encoding="utf-8-sig"))


def convert(value):
    if value.startswith("/"):
        return Path(value)
    return Path(subprocess.check_output(["wslpath","-a","-u",value], text=True).strip())


def check():
    if (root/"cancel").exists():
        raise InterruptedError("Cancelled")


def run(*args, output=None):
    check()
    command = list(map(str,args))
    print("+", *command, flush=True)
    with open(output or os.devnull,"wb") as stream:
        with subprocess.Popen(command, stdout=stream if output else None) as proc:
            while proc.poll() is None:
                if (root/"cancel").exists():
                    proc.terminate()
                    try:
                        proc.wait(3)
                    except subprocess.TimeoutExpired:
                        proc.kill()
                    raise InterruptedError("Cancelled")
                time.sleep(.15)
            if proc.returncode:
                raise RuntimeError(f"{command[0]} exited {proc.returncode}")


def setup():
    if cfg["toolRoot"]:
        prefix = convert(cfg["toolRoot"])/"usr"
        os.environ["PATH"] = str(prefix/"bin")+":"+os.environ["PATH"]
        os.environ["LD_LIBRARY_PATH"] = str(prefix/"lib/x86_64-linux-gnu")
    versions = [platform.freedesktop_os_release()["PRETTY_NAME"],sys.version]
    for tool in ["minimap2","samtools","bcftools"]:
        if not shutil.which(tool):
            sys.exit(f"Missing {tool} in Ubuntu. Set toolRoot to the .tools/linux folder "
                     "containing usr/bin, then click Check tools.")
        version = subprocess.check_output([tool,"--version"],text=True, errors="replace")
        versions.append(version.splitlines()[0])
    print(*versions,sep="\n")
    Path("versions.txt").write_text("\n".join(versions))


def validate():
    for key in ("threads","minDepth","minConsensusDepth","maxDepth","sortMB"):
        if cfg[key] <= 0:
            raise ValueError(key+" must be positive")
    if not 0 <= cfg["minAF"] <= 1 or not (cfg["snps"] or cfg["indels"]):
        raise ValueError("Invalid frequency or no variant types selected")
    if cfg["preset"] not in ("map-ont","lr:hq") or cfg["mask"] not in ("N","n"):
        raise ValueError("Invalid preset or masking character")
    if cfg["maxLength"] and cfg["maxLength"] < cfg["minLength"]:
        raise ValueError("Length limits conflict")
    if min(cfg[key] for key in ("minLength","minQ","minMapQ","minBaseQ","maxErrors")) < 0:
        raise ValueError("Thresholds cannot be negative")


def analyze(ref, files):
    print("Stage: quality control")
    process(files, Path("."), cfg, check)
    shutil.copyfile(ref,"ref.fa")
    run("samtools","faidx","ref.fa")
    threads = cfg["threads"]
    print("Stage: mapping")
    run("minimap2","-t",threads,"-ax",cfg["preset"],
        "--secondary="+("yes" if cfg["secondary"] else "no"),
        "ref.fa","filtered.fastq",output="alignment.sam")
    run("samtools","view","-b","-q",cfg["minMapQ"],"-o","unsorted.bam","alignment.sam")
    bam = "alignment.bam"
    run("samtools","sort","-@",threads,"-m",str(cfg["sortMB"])+"M","-o",bam,"unsorted.bam")
    run("samtools","quickcheck","-v",bam)
    run("samtools","index",bam)
    run("samtools","idxstats",bam,output="stats.tsv")
    if not sum(int(row.split()[2]) for row in Path("stats.tsv").read_text().splitlines()):
        raise ValueError("No mapped reads")
    print("Stage: depth and haploid calls")
    run("samtools","depth","-aa","-q",cfg["minBaseQ"],"-Q",cfg["minMapQ"],bam,output="depth.tsv")
    histogram = Counter()
    with open("mask.bed","x") as bed, open("depth.tsv") as depth:
        for line in depth:
            chrom, pos, value = line.split()
            histogram[int(value)] += 1
            if int(value) < cfg["minConsensusDepth"]:
                print(chrom,int(pos)-1,pos,sep="\t",file=bed)
    run("bcftools","mpileup","-B","-q",cfg["minMapQ"],"-Q",cfg["minBaseQ"],
        "-d",cfg["maxDepth"],"-a","FORMAT/AD,FORMAT/DP","-Ob","-o","pileup.bcf","-f","ref.fa",bam)
    run("bcftools","call","--ploidy","1","-mv","-Ov","-o","variants.vcf","pileup.bcf")
    types = ",".join(k for k in ("snps","indels") if cfg[k])
    expr = f'FMT/DP>={cfg["minDepth"]} && FMT/AD[0:1]>=FMT/DP*{cfg["minAF"]} && GT="alt"'
    run("bcftools","view","-m2","-M2","-v",types,"-i",expr,"-Oz","-o","filtered.vcf.gz","variants.vcf")
    run("bcftools","index","filtered.vcf.gz")
    run("bcftools","view","-Ov","-o","variants_filtered.vcf","filtered.vcf.gz")
    run("bcftools","stats","filtered.vcf.gz",output="variant_summary.txt")
    print("Stage: consensus")
    mask = ["-m","mask.bed","--mask-with",cfg["mask"]] if Path("mask.bed").stat().st_size else []
    run("bcftools","consensus","-f","ref.fa","-c","coordinates.chain",*mask,
        "-o","consensus.fasta","filtered.vcf.gz")
    if fasta(Path("consensus.fasta")).keys() != fasta(ref).keys():
        raise ValueError("Consensus contig mismatch")
    positions = Counter()
    with open("variants_filtered.vcf") as variants:
        for line in variants:
            if not line.startswith("#"):
                positions[(int(line.split()[1])-1)//1000] += 1
    Path("plots.html").write_text(chart("Depth histogram",histogram)+chart(
        "Variants per kb (zero-based, pooled contigs)",positions))
    check()


def main():
    validate()
    setup()
    if "--check" in sys.argv:
        return
    ref = convert(cfg["reference"])
    fasta(ref)
    groups = discover(convert(cfg["input"]))
    if cfg["barcode"]:
        groups = {cfg["barcode"]:groups[cfg["barcode"]]}
    for name, files in groups.items():
        print("Sample:",name)
        dest = root/name
        dest.mkdir()
        os.chdir(dest)
        analyze(ref,files)
    print("All samples verified")


if __name__ == "__main__":
    main()

