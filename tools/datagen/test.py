from common import *

import os
import subprocess
import urllib.request
import tarfile
import tempfile
import shutil

def build_mpich(workdir):
    """
    Build and install MPICH in a given workdir if not already built.
    Equivalent to the provided shell script.
    """

    mpich_dir = os.path.join(workdir, "mpich")
    tarball = os.path.join(workdir, "mpich-4.1.2.tar.gz")
    install_dir = os.path.join(mpich_dir, "install")

    os.makedirs(workdir, exist_ok=True)
    os.chdir(workdir)

    if not os.path.isdir(mpich_dir):
        # Download tarball if not present
        url = "https://www.mpich.org/static/downloads/4.1.2/mpich-4.1.2.tar.gz"
        if not os.path.exists(tarball):
            print(f"Downloading {url}...")
            urllib.request.urlretrieve(url, tarball)

        # Extract with strip-components=1 equivalent
        print("Extracting tarball (strip-components=1)...")
        os.makedirs(mpich_dir, exist_ok=True)
        with tarfile.open(tarball, "r:gz") as tf:
            # Extract to a temp dir first
            with tempfile.TemporaryDirectory() as tmpdir:
                tf.extractall(tmpdir)
                extracted_root = os.path.join(tmpdir, os.listdir(tmpdir)[0])
                for item in os.listdir(extracted_root):
                    src = os.path.join(extracted_root, item)
                    dst = os.path.join(mpich_dir, item)
                    if os.path.isdir(src):
                        shutil.copytree(src, dst)
                    else:
                        shutil.copy2(src, dst)

        # Build
        os.makedirs(os.path.join(mpich_dir, "build"), exist_ok=True)
        os.chdir(os.path.join(mpich_dir, "build"))
        subprocess.run(
            ["../configure", f"--prefix={install_dir}", "--disable-fortran", "--with-ucx=embedded"],
            check=True
        )
        subprocess.run(["make", "-j16"], check=True)
        subprocess.run(["make", "install"], check=True)

    print(f"MPICH installed at: {install_dir}")
    return install_dir

if __name__ == "__main__":
    workdir = "/home/amd/apotnuru/rtautomation/temp"
    clone_rccl(workdir)
    rccl_dir = os.path.join(workdir,"rccl")
    rccl_build = build_rccl(rccl_dir)
    mpich_install = build_mpich(workdir)
    rccl_tests = build_rccl_tests(rccl_tests_dir="../../",mpi_dir=mpich_install,custom_rccl=rccl_build)
    print(rccl_tests)