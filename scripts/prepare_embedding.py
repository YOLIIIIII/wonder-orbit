"""Install pinned public model assets; explicit CLI only, never app startup."""

import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
from pathlib import Path
import httpx

ROOT = Path(__file__).resolve().parents[1]
REVISION = "614241f622f53c4eeff9890bdc4f31cfecc418b3"
ASSETS = {
    "model.onnx": (
        "model_qint8_avx512_vnni.onnx",
        118346824,
        "dd476dd0c2514e9b9be83aeb3853fac0763e0bdf4a71645407587d77c48a2d88",
    ),
    "tokenizer.json": (
        "tokenizer.json",
        17082730,
        "0b44a9d7b51c3c62626640cda0e2c2f70fdacdc25bbbd68038369d14ebdf4c39",
    ),
}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mirror", action="store_true", help="Use hf-mirror.com with the same pinned SHA256")
    args = parser.parse_args()
    directory = ROOT / ".cache/embedding/multilingual-e5-small"
    directory.mkdir(parents=True, exist_ok=True)
    host = "hf-mirror.com" if args.mirror else "huggingface.co"
    for name, (remote, size, expected) in ASSETS.items():
        target = directory / name
        if target.exists() and sha256(target.read_bytes()).hexdigest() == expected:
            print(name, "already verified")
            continue

        def download(index):
            start = index * size // 8
            end = (index + 1) * size // 8 - 1
            part = directory / (name + f".part{index}")
            with httpx.Client(timeout=120, follow_redirects=True, trust_env=False) as client:
                with client.stream(
                    "GET",
                    f"https://{host}/intfloat/multilingual-e5-small/resolve/{REVISION}/onnx/{remote}",
                    headers={"Range": f"bytes={start}-{end}"},
                ) as response:
                    response.raise_for_status()
                    if response.status_code != 206:
                        raise RuntimeError("range_download_unavailable")
                    count = 0
                    with part.open("wb") as stream:
                        for data in response.iter_bytes():
                            count += len(data)
                            if count > end - start + 1:
                                raise RuntimeError("asset_size_exceeded")
                            stream.write(data)
            if count != end - start + 1:
                raise RuntimeError("incomplete_asset")
            return part

        with ThreadPoolExecutor(max_workers=8) as executor:
            parts = list(executor.map(download, range(8)))
        pending = directory / (name + ".pending")
        with pending.open("wb") as stream:
            for part in parts:
                stream.write(part.read_bytes())
        if sha256(pending.read_bytes()).hexdigest() != expected:
            raise RuntimeError("asset_integrity_failed")
        pending.replace(target)
        for part in parts:
            part.unlink()
        print(name, size, "bytes SHA256 verified")


if __name__ == "__main__":
    main()
