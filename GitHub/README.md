# Masoudi Pipeline 3.0.5

Windows x64 desktop application for FASTQ quality reports, reference alignment, haploid variant calls and consensus sequences. The installer includes Java. Analysis runs locally in Ubuntu on WSL 2.

1. Download the repository ZIP and extract it completely.
2. Follow [Windows setup](INSTALL.md) to prepare Ubuntu, then double-click **Install.cmd**.
3. Open **Masoudi-Pipeline** from Start and follow the [first run guide](USAGE.md).

Research build. The haploid caller has only been checked with synthetic data. Example settings are not validated recommendations.

Developers: build from the repository root with JDK 21 and Maven 3.9.9 using `mvn clean package`. Run `java -jar target/app/pipeline-3.D.jar` on Windows with Ubuntu dependencies installed. Keep all sibling JARs together.
