"""
Local web UI: upload an image, get a 3D model you can spin and download.
The 3D generation runs on the free Microsoft TRELLIS.2 Hugging Face Space.

Run:  python app.py   then open http://127.0.0.1:7860
"""

import time
from pathlib import Path

import gradio as gr

from image_to_3d import BACKENDS, DEFAULT_BACKEND, OUTPUT_DIR, connect, image_to_glb

_clients = {}


def get_client(backend):
    if backend not in _clients:
        _clients[backend] = connect(backend)
    return _clients[backend]


def generate(image_path, backend, resolution, seed, randomize, decimation, texture,
             progress=gr.Progress()):
    if not image_path:
        raise gr.Error("Upload an image first.")
    if randomize:
        seed = int(time.time()) % 2147483647
    progress(0.1, desc="Generating on Hugging Face (1-3 min)...")
    try:
        out = image_to_glb(get_client(backend), Path(image_path), int(seed), str(resolution),
                           int(decimation), int(texture))
    except Exception as e:
        _clients.pop(backend, None)  # reconnect next time
        msg = str(e)
        if "duration" in msg.lower() and backend == "trellis2":
            msg += "\n\nTRELLIS.2 needs HF PRO. Switch the backend to TRELLIS (free)."
        elif "quota" in msg.lower() or "gpu" in msg.lower():
            msg += ("\n\nYour free GPU time may be used up for today. "
                    "It resets daily; make sure HF_TOKEN is set in .env.")
        raise gr.Error(msg)
    # Keep a unique name so new results don't overwrite old ones
    final = out.with_name(f"{out.stem}_{int(time.time())}.glb")
    out.replace(final)
    return str(final), str(final), f"Saved to {final}  (seed {seed})"


with gr.Blocks(title="TRELLIS.2 Image to 3D") as demo:
    gr.Markdown("# Image to 3D\nUpload a picture of one object. Microsoft TRELLIS turns "
                "it into a textured 3D model (.glb). Runs on free Hugging Face demos.")
    with gr.Row():
        with gr.Column():
            image = gr.Image(label="Your image", type="filepath", height=360)
            backend = gr.Radio(
                [("TRELLIS (free account OK)", "trellis1"),
                 ("TRELLIS.2 (better, needs HF PRO)", "trellis2")],
                value=DEFAULT_BACKEND, label="Model")
            resolution = gr.Radio(["512", "1024", "1536"], value="512",
                                  label="Resolution (TRELLIS.2 only)")
            with gr.Accordion("Advanced", open=False):
                randomize = gr.Checkbox(value=False, label="Random seed")
                seed = gr.Number(value=0, precision=0, label="Seed")
                decimation = gr.Slider(100000, 500000, value=300000, step=10000,
                                       label="Face count")
                texture = gr.Slider(512, 2048, value=1024, step=512,
                                    label="Texture size")
            btn = gr.Button("Generate 3D model", variant="primary")
        with gr.Column():
            viewer = gr.Model3D(label="3D model (drag to rotate)", height=420,
                                clear_color=[0.95, 0.95, 0.95, 1.0])
            download = gr.File(label="Download .glb")
            status = gr.Markdown()

    btn.click(generate, [image, backend, resolution, seed, randomize, decimation, texture],
              [viewer, download, status])

if __name__ == "__main__":
    OUTPUT_DIR.mkdir(exist_ok=True)
    demo.queue().launch(inbrowser=True)
