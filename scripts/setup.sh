set -eu
mkdir -p .tools/linux
cd .tools
apt download minimap2 samtools bcftools libhts3t64 libhtscodecs2 libdeflate0 libncurses6
for package in minimap2_*.deb samtools_*.deb bcftools_*.deb libhts3t64_*.deb libhtscodecs2_*.deb libdeflate0_*.deb libncurses6_*.deb; do
  dpkg-deb -x "$package" linux
done
export LD_LIBRARY_PATH="$PWD/linux/usr/lib/x86_64-linux-gnu"
for tool in minimap2 samtools bcftools; do
  "linux/usr/bin/$tool" --version
done
