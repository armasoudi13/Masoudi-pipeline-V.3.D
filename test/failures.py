import tempfile, os, sys, shutil, threading
from pathlib import Path
base = Path.cwd()
sys.path.insert(0,str(base/"src/main/resources"))
with tempfile.TemporaryDirectory(dir=base) as temp:
    os.chdir(temp)
    shutil.copy(base/"examples/config.json",".")
    import worker, qc
    def fails(action, kind):
        try:
            action()
        except kind:
            return
        raise AssertionError(kind)
    reads = Path("bad.fastq")
    reads.write_text("@read\nACGT\n+\nII\n")
    fails(lambda:list(qc.records(reads)),ValueError)
    shutil.copy(reads,"duplicate.fastq")
    fails(lambda:qc.discover(Path(".")),ValueError)
    fails(lambda:worker.run("false"),RuntimeError)
    threading.Timer(.3,lambda:Path("cancel").touch()).start()
    fails(lambda:worker.run("sleep","15"),InterruptedError)
    os.chdir(base)
    print("PASS malformed quality, duplicate input, nonzero exit, cancellation")

