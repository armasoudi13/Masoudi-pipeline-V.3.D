# Windows installation

Use a Windows 11 x64 PC with virtualization enabled, internet access and permission to enable WSL. Java is bundled. No separate Windows Python or Maven installation is needed.

1. Run `wsl -l -v` in PowerShell. If **Ubuntu** is already listed with version **2**, skip to step 3.
2. In Administrator PowerShell run `wsl --install -d Ubuntu`. Restart if prompted. Open Ubuntu, create a Linux username and password, then type `exit`. For an existing version 1 Ubuntu use `wsl --set-version Ubuntu 2` instead. Check the list again.
3. Extract the download to a writable local folder. Keep the installer subfolder beside Install.cmd. Run **Install.cmd** as your normal Windows user. Enter your Ubuntu password when sudo asks (typing is invisible). Review and accept the package list. This installs Python 3, Minimap2, SAMtools and BCFtools in Ubuntu, shared with other projects in that distribution.
4. Setup verifies Python 3.11+ and all three programs before opening the per-user MSI wizard. Finish the wizard, then follow [First run](USAGE.md).

## Troubleshooting

- **Distribution not found:** the scripts expect the exact name Ubuntu. For a differently named distribution, open it directly, run `sudo apt-get update` then `sudo apt-get install python3 minimap2 samtools bcftools`. Verify with `python3 --version` and each tool's `--version`, run the MSI manually and enter that distribution name in the app.
- **Setup stopped:** run `.\Check.cmd` in PowerShell from the extracted folder. If Python is older than 3.11, use a newer Ubuntu release. For package errors, check connectivity and that Ubuntu's universe repository is enabled. Retry Install.cmd.
- **Missing MSI:** extract the complete archive again. To compare its SHA-256 with SHA256SUMS.txt, run `Get-FileHash .\installer\*.msi`.
- **Uninstall:** remove Masoudi-Pipeline from Windows Settings > Apps. Ubuntu packages and analysis folders remain available.
