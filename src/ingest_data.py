"""Stream verified local input into a dedicated HDFS directory, without staging in Docker."""
import argparse
import hashlib
import os
import subprocess
from download_data import DATA, EXPECTED

BASE = "/csci461-reviews"


def dfs(*args, **kwargs):
    options = ["-i"] if "stdin" in kwargs else []
    return subprocess.run(["docker", "exec", *options, os.getenv("NAMENODE_CONTAINER", "namenode"), "hdfs", "dfs",
                           "-Ddfs.replication=1", *args], **kwargs)


def ingest(mode):
    if dfs("-test", "-d", BASE).returncode:
        dfs("-mkdir", BASE, check=True)
        dfs("-chown", "jovyan", BASE, check=True)
    raw = f"{BASE}/{mode}/raw"
    dfs("-mkdir", "-p", raw, check=True)
    dfs("-chown", "jovyan", f"{BASE}/{mode}", check=True)
    for split, digest in EXPECTED.items():
        path = DATA / f"{split}.csv"
        with path.open("rb") as f:
            if hashlib.file_digest(f, "sha256").hexdigest() != digest:
                raise ValueError(f"Check {path} with download_data.py")
        if mode == "smoke":
            small = DATA / f"smoke_{split}.csv"
            with path.open("rb") as src, small.open("wb") as dst:
                # Embedded newlines in this source are escaped literal characters.
                for _ in range(10001 if split == "train" else 2001):
                    dst.write(next(src))
            path = small
        target = f"{raw}/{split}.csv"
        if dfs("-test", "-e", target).returncode == 0:
            size = int(dfs("-stat", "%b", target, capture_output=True, check=True).stdout)
            if size != path.stat().st_size:
                raise ValueError(f"Conflicting HDFS input: {target}")
        else:
            with path.open("rb") as f:
                dfs("-put", "-", target, stdin=f, check=True)
        print(target, path.stat().st_size, flush=True)
    dfs("-ls", raw, check=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("mode", choices=["smoke", "full"])
    ingest(parser.parse_args().mode)
