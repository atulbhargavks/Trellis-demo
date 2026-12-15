"""
Local web UI: upload an image, get a 3D model you can spin and download.
The 3D generation runs on free Microsoft TRELLIS Hugging Face Spaces.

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
    started = time.time()
    progress(0.1, desc="Sculpting your model on Hugging Face (1-3 min)...")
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
    secs = time.time() - started
    status = (
        '<div class="done-card">'
        '<div class="done-title">✨ Your model is ready</div>'
        f'<div class="done-meta"><span>⏱ {secs:.0f}s</span><span>🎲 seed {seed}</span>'
        f'<span>🧠 {"TRELLIS.2" if backend == "trellis2" else "TRELLIS"}</span></div>'
        f'<div class="done-path">Saved to <code>output/{final.name}</code></div></div>'
    )
    return str(final), str(final), status


THEME = gr.themes.Soft(
    primary_hue="violet",
    secondary_hue="cyan",
    neutral_hue="slate",
    font=[gr.themes.GoogleFont("Inter"), "system-ui", "sans-serif"],
    radius_size="lg",
).set(
    body_background_fill="#0b0b14",
    body_background_fill_dark="#0b0b14",
    body_text_color="#e5e7eb",
    body_text_color_dark="#e5e7eb",
    body_text_color_subdued="#9ca3af",
    body_text_color_subdued_dark="#9ca3af",
    block_background_fill="rgba(255,255,255,0.04)",
    block_background_fill_dark="rgba(255,255,255,0.04)",
    block_border_color="rgba(255,255,255,0.08)",
    block_border_color_dark="rgba(255,255,255,0.08)",
    block_label_text_color="#c4b5fd",
    block_label_text_color_dark="#c4b5fd",
    block_title_text_color="#e5e7eb",
    block_title_text_color_dark="#e5e7eb",
    input_background_fill="rgba(255,255,255,0.06)",
    input_background_fill_dark="rgba(255,255,255,0.06)",
    border_color_primary="rgba(255,255,255,0.12)",
    border_color_primary_dark="rgba(255,255,255,0.12)",
    button_primary_background_fill="linear-gradient(90deg,#7c3aed,#06b6d4)",
    button_primary_background_fill_dark="linear-gradient(90deg,#7c3aed,#06b6d4)",
    button_primary_background_fill_hover="linear-gradient(90deg,#8b5cf6,#22d3ee)",
    button_primary_background_fill_hover_dark="linear-gradient(90deg,#8b5cf6,#22d3ee)",
    block_label_background_fill="rgba(124,58,237,.18)",
    block_label_background_fill_dark="rgba(124,58,237,.18)",
    block_title_background_fill="transparent",
    block_title_background_fill_dark="transparent",
    checkbox_label_background_fill="rgba(255,255,255,0.06)",
    checkbox_label_background_fill_dark="rgba(255,255,255,0.06)",
    checkbox_label_background_fill_hover="rgba(255,255,255,0.10)",
    checkbox_label_background_fill_hover_dark="rgba(255,255,255,0.10)",
    checkbox_label_text_color="#e5e7eb",
    checkbox_label_text_color_dark="#e5e7eb",
    button_primary_text_color="white",
    button_primary_text_color_dark="white",
)

CSS = """
.gradio-container { max-width: 1200px !important; margin: auto; background: transparent !important; }
body, gradio-app {
  background:
    radial-gradient(1200px 600px at 10% -10%, rgba(124,58,237,.25), transparent 60%),
    radial-gradient(900px 500px at 110% 10%, rgba(6,182,212,.18), transparent 60%),
    #0b0b14 !important;
}
#hero { text-align:center; padding: 36px 12px 8px; }
#hero .badge {
  display:inline-block; padding:6px 14px; border-radius:999px; font-size:13px;
  color:#c4b5fd; background:rgba(124,58,237,.15); border:1px solid rgba(124,58,237,.35);
}
#hero h1 {
  font-size: 52px; line-height:1.05; margin:16px 0 10px; font-weight:800; letter-spacing:-1.5px;
  background: linear-gradient(90deg,#a78bfa,#22d3ee,#a78bfa); background-size:200% auto;
  -webkit-background-clip:text; background-clip:text; color:transparent;
  animation: shine 6s linear infinite;
}
@keyframes shine { to { background-position: 200% center; } }
#hero p { color:#9ca3af; font-size:17px; max-width:640px; margin:0 auto; }
.steps { display:flex; gap:10px; justify-content:center; flex-wrap:wrap; margin:22px 0 6px; }
.steps span {
  padding:8px 14px; border-radius:12px; font-size:14px; color:#e5e7eb;
  background:rgba(255,255,255,.05); border:1px solid rgba(255,255,255,.08);
}
.card {
  background: rgba(255,255,255,.03) !important; border:1px solid rgba(255,255,255,.08) !important;
  border-radius: 20px !important; padding: 18px !important;
  box-shadow: 0 10px 40px rgba(0,0,0,.35); backdrop-filter: blur(8px);
}
.card-title { font-weight:700; font-size:18px; margin:0 0 6px; color:#f3f4f6; }
#gen-btn button, #gen-btn {
  font-size:18px !important; font-weight:700 !important; padding:16px !important;
  box-shadow: 0 8px 30px rgba(124,58,237,.45); transition: transform .15s ease, box-shadow .15s ease;
}
#gen-btn:hover { transform: translateY(-2px); box-shadow: 0 12px 40px rgba(6,182,212,.45); }
#viewer { border-radius:16px; overflow:hidden; }
.done-card {
  margin-top:6px; padding:16px 18px; border-radius:16px;
  background: linear-gradient(135deg, rgba(124,58,237,.18), rgba(6,182,212,.12));
  border:1px solid rgba(167,139,250,.35);
}
.done-title { font-size:18px; font-weight:700; color:#f5f3ff; }
.done-meta { display:flex; gap:14px; margin:8px 0 6px; color:#c4b5fd; font-size:14px; flex-wrap:wrap; }
.done-path { color:#9ca3af; font-size:13px; word-break:break-all; }
.hint { color:#9ca3af; font-size:14px; text-align:center; padding:28px 8px; }
#footer { text-align:center; color:#6b7280; font-size:13px; padding:18px 0 30px; }
#footer a { color:#a78bfa; }
footer { display:none !important; }
"""

HERO = """
<div id="hero">
  <span class="badge">⚡ Powered by Microsoft TRELLIS · free on Hugging Face</span>
  <h1>Turn any photo into 3D</h1>
  <p>Drop in a picture of a single object and get a textured, ready-to-use
     <b>.glb</b> model you can spin, download and drop into Blender, Unity or the web.</p>
  <div class="steps"><span>① Upload an image</span><span>② Pick a model</span>
  <span>③ Generate</span><span>④ Spin &amp; download</span></div>
</div>
"""

EXAMPLES = sorted(
    str(p) for p in (Path(__file__).resolve().parent / "input").glob("*")
    if p.suffix.lower() in {".png", ".jpg", ".jpeg", ".webp"}
)

with gr.Blocks(title="Photo to 3D · TRELLIS") as demo:
    gr.HTML(HERO)
    with gr.Row(equal_height=False):
        with gr.Column(scale=5, elem_classes="card"):
            gr.HTML('<div class="card-title">🖼️ Your image</div>')
            image = gr.Image(show_label=False, type="filepath", height=340,
                             sources=["upload", "clipboard"])
            if EXAMPLES:
                gr.Examples(EXAMPLES, inputs=image, label="Or try one of these")
            backend = gr.Radio(
                [("TRELLIS · free account OK", "trellis1"),
                 ("TRELLIS.2 · sharper, needs HF PRO", "trellis2")],
                value=DEFAULT_BACKEND, label="Model")
            with gr.Accordion("⚙️ Advanced settings", open=False):
                resolution = gr.Radio(["512", "1024", "1536"], value="512",
                                      label="Resolution (TRELLIS.2 only)")
                with gr.Row():
                    seed = gr.Number(value=0, precision=0, label="Seed")
                    randomize = gr.Checkbox(value=False, label="🎲 Random seed")
                decimation = gr.Slider(100000, 500000, value=300000, step=10000,
                                       label="Face count")
                texture = gr.Slider(512, 2048, value=1024, step=512, label="Texture size")
            btn = gr.Button("✨ Generate 3D model", variant="primary", elem_id="gen-btn")
        with gr.Column(scale=7, elem_classes="card"):
            gr.HTML('<div class="card-title">🧊 Your 3D model</div>')
            viewer = gr.Model3D(show_label=False, height=470, elem_id="viewer",
                                clear_color=[0.07, 0.07, 0.11, 1.0])
            status = gr.HTML('<div class="hint">Your model will appear here. '
                             'Drag to rotate, scroll to zoom.</div>')
            download = gr.File(label="⬇️ Download .glb", height=80)

    gr.HTML('<div id="footer">Made with Microsoft '
            '<a href="https://github.com/microsoft/TRELLIS.2" target="_blank">TRELLIS</a> '
            '· runs on free Hugging Face Spaces · models saved to <code>output/</code></div>')

    btn.click(generate, [image, backend, resolution, seed, randomize, decimation, texture],
              [viewer, download, status])

if __name__ == "__main__":
    OUTPUT_DIR.mkdir(exist_ok=True)
    # Always use dark mode, whatever the browser prefers
    dark = "<script>document.documentElement.classList.add('dark');" \
           "document.addEventListener('DOMContentLoaded',()=>document.body.classList.add('dark'));</script>"
    demo.queue().launch(inbrowser=True, theme=THEME, css=CSS, head=dark)
