<div align="center">

# 🧊 Photo → 3D

**Turn a single photo into a textured, ready-to-use 3D model (`.glb`) in about 30 seconds, on any laptop, with no GPU.**

Built on Microsoft's [TRELLIS](https://github.com/microsoft/TRELLIS) and [TRELLIS.2](https://github.com/microsoft/TRELLIS.2), running on free Hugging Face ZeroGPU Spaces.

![Python](https://img.shields.io/badge/python-3.11-blue)
![Gradio](https://img.shields.io/badge/UI-Gradio%206-orange)
![GPU](https://img.shields.io/badge/local%20GPU-not%20needed-brightgreen)
![Cost](https://img.shields.io/badge/cost-free-brightgreen)

![Demo: photo to 3D model in the app](docs/demo.gif)

**🚀 Live demo:** _coming soon on Hugging Face Spaces_

</div>

---

## ✨ What it does

1. **Upload** a photo of one object (or click one of the built-in examples).
2. **Generate**: the background is removed and TRELLIS builds a full 3D mesh with textures.
3. **Spin it** in the browser, then **download the `.glb`** for Blender, Unity, Unreal, three.js or AR.

In the demo above, each model (crown, robot tank, flower pot) took **about 26 seconds** end to end.

## 🧠 The story: state-of-the-art 3D generation on a weak PC

TRELLIS officially needs Linux, CUDA and an NVIDIA GPU with **24 GB+ of VRAM**. I wanted it on an ordinary Windows laptop.

- **Offload the GPU work.** The app is a thin client (`gradio_client`) that calls Microsoft's public demo Spaces on Hugging Face's shared ZeroGPU hardware. Nothing heavy runs locally.
- **Hitting the free-tier wall.** TRELLIS.2 reserves a fixed GPU block per request (`@spaces.GPU(duration=240)` in the Space's code), which is larger than a free account's per-task limit. Every call failed with *"requested GPU duration is larger than the maximum allowed"*, at any resolution.
- **Engineering around it.** I read both Spaces' source and API schemas, then added a **pluggable backend**. The default is the original TRELLIS Space, which reserves 120 s and fits the free tier. TRELLIS.2 stays one click away for anyone with HF PRO.
- **One code path, two APIs.** The two Spaces name their inputs differently (`input` vs `image`) and return different outputs. The client normalizes both, so the UI and CLI don't care which model runs.

## 🖥️ Features

- Polished dark UI (Gradio 6) with a live 3D viewer, example images, progress and a result card
- Two backends: **TRELLIS** (free tier) and **TRELLIS.2** (sharper, needs HF PRO)
- Command-line batch mode: convert a whole folder of images in one go
- Optional Hugging Face token for more daily GPU quota, kept in a git-ignored `.env`
- Every result is saved to `output/` with a unique name

## ⚡ Quick start

```bat
git clone https://github.com/atulbhargavks/Trellis-demo.git
cd Trellis-demo
conda create -n trellis-demo python=3.11 -y
conda activate trellis-demo
pip install -r requirements.txt
python app.py
```

Your browser opens http://127.0.0.1:7860. Upload an image, click **Generate 3D model**, then drag to rotate and download the `.glb`. Stop the app with Ctrl+C.

### Optional: free Hugging Face token (more GPU time)

The Spaces run on shared ZeroGPU hardware with a daily quota (roughly 2 GPU-minutes a day without an account and 5 with a free account). A free token raises it.

1. Create a free account at https://huggingface.co/join
2. Make a **Read** token at https://huggingface.co/settings/tokens
3. Copy `.env.example` to `.env` and paste the token after `HF_TOKEN=`

`.env` is in `.gitignore`, so the token never gets committed.

### Command line

```bat
python image_to_3d.py                          & REM converts every image in input\
python image_to_3d.py input\crown.png          & REM one image
python image_to_3d.py input\crown.png --seed 42
python image_to_3d.py input\crown.png --backend trellis2   & REM needs HF PRO
```

Options: `--backend trellis1|trellis2`, `--seed`, `--texture 512-2048`, and for TRELLIS.2 `--resolution 512|1024|1536` and `--decimation 100000-500000`.

## 🗂️ Project layout

```
Trellis-demo/
├── app.py             # web UI: upload, 3D preview, download
├── image_to_3d.py     # backend client + command-line tool
├── requirements.txt
├── .env.example       # copy to .env for your HF token (optional)
├── docs/demo.gif
├── input/             # example images (from the TRELLIS.2 repo)
└── output/            # generated .glb models
```

## 💡 Tips for good results

- One object, centered, plain background, good lighting.
- Background removal is automatic.
- On a quota error, wait for the daily reset or add a token. If a Space is waking up, the first call can take a few minutes, so just retry.
- View `.glb` files in Windows 3D Viewer, https://gltf-viewer.donmccurdy.com, or Blender.

## 🗺️ Roadmap

- [ ] Public live demo on Hugging Face Spaces
- [ ] Multi-image input (several views of one object)
- [ ] Gallery of past generations
- [ ] Optional paid backend for faster, unlimited runs

## 🙏 Credits

All the 3D generation is done by **TRELLIS** from Microsoft Research. This project is an independent client and UI built on top of it.

- TRELLIS: *Structured 3D Latents for Scalable and Versatile 3D Generation*, Jianfeng Xiang et al., Microsoft Research ([code](https://github.com/microsoft/TRELLIS), [project page](https://microsoft.github.io/TRELLIS/))
- TRELLIS.2: [github.com/microsoft/TRELLIS.2](https://github.com/microsoft/TRELLIS.2), demo Space [microsoft/TRELLIS.2](https://huggingface.co/spaces/microsoft/TRELLIS.2)
- Free-tier backend: [trellis-community/TRELLIS](https://huggingface.co/spaces/trellis-community/TRELLIS) on Hugging Face
- Example images come from the TRELLIS.2 repository.

Built by [Atul Bhargav](https://github.com/atulbhargavks). Feedback and stars welcome ⭐
