"""
Turn an image into a 3D model (.glb) with Microsoft TRELLIS,
using a free Hugging Face demo Space. Nothing runs on your GPU.

Usage:
    python image_to_3d.py                      # converts every image in input/
    python image_to_3d.py input/chair.png      # converts one image
    python image_to_3d.py input/chair.png --seed 42
    python image_to_3d.py input/chair.png --backend trellis2   # needs HF PRO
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

# Which free Hugging Face Space does the work.
#   trellis1: original TRELLIS (trellis-community/TRELLIS). Asks for 120s of GPU,
#             which fits a free account. Default.
#   trellis2: TRELLIS.2 (microsoft/TRELLIS.2). Better quality, but it asks for more
#             GPU time per call than a free account allows (needs HF PRO).
BACKENDS = {
    "trellis1": "trellis-community/TRELLIS",
    "trellis2": "microsoft/TRELLIS.2",
}
DEFAULT_BACKEND = "trellis1"
ROOT = Path(__file__).resolve().parent
INPUT_DIR = ROOT / "input"
OUTPUT_DIR = ROOT / "output"
IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".bmp"}


def connect(backend: str = DEFAULT_BACKEND) -> Client:
    space = BACKENDS[backend]
    token = os.getenv("HF_TOKEN") or None
    print(f"Connecting to {space} ({'with' if token else 'without'} HF token)...")
    client = Client(space, token=token, verbose=False)
    client.backend = backend
    return client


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
    # Passed by position: the parameter is "input" on TRELLIS.2 but "image" on TRELLIS
    pre = client.predict(handle_file(str(image_path)), api_name="/preprocess_image")
    pre_path = pre["path"] if isinstance(pre, dict) else pre

    backend = getattr(client, "backend", DEFAULT_BACKEND)
    if backend == "trellis2":
        print(f"  2/2 generating 3D model with TRELLIS.2 (resolution {resolution}, 1-3 min)...")
        glb = client.predict(
            image=handle_file(pre_path),
            seed=seed,
            resolution=resolution,
            decimation_target=decimation,
            texture_size=texture,
            api_name="/generate_glb",
        )
    else:
        print("  2/2 generating 3D model with TRELLIS (about 1 min)...")
        result = client.predict(
            image=handle_file(pre_path),
            multiimages=[],
            seed=seed,
            ss_guidance_strength=7.5,
            ss_sampling_steps=12,
            slat_guidance_strength=3,
            slat_sampling_steps=12,
            multiimage_algo="stochastic",
            mesh_simplify=0.95,
            texture_size=min(int(texture), 2048),
            api_name="/generate_and_extract_glb",
        )
        glb = result[2] or result[1]  # (preview video, 3D model, download GLB)
    glb_path = glb["path"] if isinstance(glb, dict) else glb

    OUTPUT_DIR.mkdir(exist_ok=True)
    out = OUTPUT_DIR / f"{image_path.stem}.glb"
    shutil.copy(glb_path, out)
    print(f"  done in {time.time() - start:.0f}s -> {out}")
    return out


def main() -> int:
    p = argparse.ArgumentParser(description="Image -> 3D (.glb) with TRELLIS.2 on Hugging Face")
    p.add_argument("images", nargs="*", help="image files (default: everything in input/)")
    p.add_argument("--backend", choices=list(BACKENDS), default=DEFAULT_BACKEND,
                   help="trellis1 works on a free account; trellis2 needs HF PRO")
    p.add_argument("--seed", type=int, default=0)
    p.add_argument("--resolution", choices=["512", "1024", "1536"], default="1024",
                   help="TRELLIS.2 only. 512 is fastest")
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

    client = connect(args.backend)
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
                print("  Tip: free GPU time may be used up (it resets daily), or this "
                      "backend needs HF PRO. Try --backend trellis1.")

    print(f"\nFinished: {len(images) - failed} ok, {failed} failed. Models are in {OUTPUT_DIR}")
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
