
"""
Turn an image into a 3D model (.glb) with Microsoft TRELLIS.2,
using the free Hugging Face demo Space. Nothing runs on your GPU.

Usage:
    python image_to_3d.py                      # converts every image in input/
    python image_to_3d.py input/chair.png      # converts one image
    python image_to_3d.py input/chair.png --resolution 512 --seed 42
"""

import argparse
import os
import shutil
import sys
import time
from pathlib import Path

from gradio_client import Client, handle_file

try:
    from dotenv import load_dotenv

    load_dotenv()
except ImportError:
    pass

SPACE = "microsoft/TRELLIS.2"
ROOT = Path(__file__).resolve().parent
INPUT_DIR = ROOT / "input"
OUTPUT_DIR = ROOT / "output"
IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".bmp"}


def connect() -> Client:
    token = os.getenv("HF_TOKEN") or None
    print(f"Connecting to {SPACE} ({'with' if token else 'without'} HF token)...")
    return Client(SPACE, token=token, verbose=False)


def image_to_glb(client: Client, image_path: Path, seed: int, resolution: str,
                 decimation: int, texture: int) -> Path:
    print(f"\n[{image_path.name}]")
    start = time.time()

    # Some Spaces keep per-user state; starting a session first is harmless.
    try:
        client.predict(api_name="/start_session")
    except Exception:
        pass

    print("  1/2 removing background...")
    pre = client.predict(input=handle_file(str(image_path)), api_name="/preprocess_image")
    pre_path = pre["path"] if isinstance(pre, dict) else pre

    print(f"  2/2 generating 3D model (resolution {resolution}, takes 1-3 min)...")
    glb = client.predict(
        image=handle_file(pre_path),
        seed=seed,
        resolution=resolution,
        decimation_target=decimation,
        texture_size=texture,
        api_name="/generate_glb",
    )
    glb_path = glb["path"] if isinstance(glb, dict) else glb

    OUTPUT_DIR.mkdir(exist_ok=True)
    out = OUTPUT_DIR / f"{image_path.stem}.glb"
    shutil.copy(glb_path, out)
    print(f"  done in {time.time() - start:.0f}s -> {out}")
    return out


def main() -> int:
    p = argparse.ArgumentParser(description="Image -> 3D (.glb) with TRELLIS.2 on Hugging Face")
    p.add_argument("images", nargs="*", help="image files (default: everything in input/)")
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--resolution", choices=["512", "1024", "1536"], default="1024",
                   help="512 is fastest and uses the least free GPU quota")
    p.add_argument("--decimation", type=int, default=300000,
                   help="target face count, 100000-500000")
    p.add_argument("--texture", type=int, default=2048, help="texture size, 1024-4096")
    args = p.parse_args()

    images = [Path(i) for i in args.images] or sorted(
        f for f in INPUT_DIR.iterdir() if f.suffix.lower() in IMAGE_EXTS
    )
    if not images:
        print(f"No images found. Put a .png/.jpg in {INPUT_DIR} or pass a path.")
        return 1

    client = connect()
    failed = 0
    for img in images:
        if not img.exists():
            print(f"Skipping {img}: file not found")
            failed += 1
            continue
        try:
            image_to_glb(client, img, args.seed, args.resolution, args.decimation, args.texture)
        except Exception as e:
            failed += 1
            msg = str(e)
            print(f"  FAILED: {msg}")
            if "quota" in msg.lower() or "gpu" in msg.lower():
                print("  Tip: you may be out of free GPU time. Add HF_TOKEN in .env, "
                      "try --resolution 512, or wait for the daily reset.")

    print(f"\nFinished: {len(images) - failed} ok, {failed} failed. Models are in {OUTPUT_DIR}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
