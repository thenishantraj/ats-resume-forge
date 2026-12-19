"""
Lightweight auto-downloader for Tectonic (single-binary LaTeX compiler) on Windows.
Downloads the latest Windows x86_64 release zip from GitHub and extracts tectonic.exe
into ATS_Resume_Forge/bin/ without creating any virtual environments.
"""
import io
import json
import os
import platform
import shutil
import urllib.request
import zipfile

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BIN_DIR = os.path.join(BASE_DIR, "bin")
TECTONIC_EXE = os.path.join(BIN_DIR, "tectonic.exe")
GITHUB_API_LATEST = "https://api.github.com/repos/tectonic-typesetting/tectonic/releases/latest"


def is_compiler_available() -> str | None:
    if shutil.which("tectonic"):
        return shutil.which("tectonic")
    if os.path.isfile(TECTONIC_EXE):
        return TECTONIC_EXE
    if shutil.which("pdflatex"):
        return shutil.which("pdflatex")
    return None


def download_tectonic_windows() -> str:
    if platform.system().lower() != "windows":
        raise RuntimeError("Auto-downloader is intended for Windows; install tectonic or texlive via apt/brew.")

    if os.path.isfile(TECTONIC_EXE):
        print(f"Tectonic already present at: {TECTONIC_EXE}")
        return TECTONIC_EXE

    os.makedirs(BIN_DIR, exist_ok=True)
    print("Querying latest Tectonic release from GitHub...")
    req = urllib.request.Request(
        GITHUB_API_LATEST,
        headers={"User-Agent": "ATS-Resume-Forge/1.0"},
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        release = json.loads(resp.read().decode("utf-8"))

    asset_url = None
    asset_name = None
    for asset in release.get("assets", []):
        name = asset.get("name", "")
        if "x86_64-pc-windows-msvc" in name and name.endswith(".zip"):
            asset_url = asset["browser_download_url"]
            asset_name = name
            break

    if not asset_url:
        raise RuntimeError("Could not find Windows x86_64 Tectonic zip in latest GitHub release.")

    print(f"Downloading {asset_name}...")
    dl_req = urllib.request.Request(asset_url, headers={"User-Agent": "ATS-Resume-Forge/1.0"})
    with urllib.request.urlopen(dl_req, timeout=120) as resp:
        data = resp.read()

    print("Extracting tectonic.exe...")
    with zipfile.ZipFile(io.BytesIO(data)) as zf:
        for member in zf.namelist():
            if member.lower().endswith("tectonic.exe"):
                with zf.open(member) as src, open(TECTONIC_EXE, "wb") as dst:
                    shutil.copyfileobj(src, dst)
                print(f"Successfully installed tectonic.exe to {TECTONIC_EXE}")
                return TECTONIC_EXE

    raise RuntimeError("tectonic.exe not found inside downloaded archive.")


if __name__ == "__main__":
    existing = is_compiler_available()
    if existing:
        print(f"LaTeX compiler already available: {existing}")
    else:
        download_tectonic_windows()
