# TRELLIS image-to-3D demo

> **Which model?** The UI and script default to the original **TRELLIS**
> ([trellis-community/TRELLIS](https://huggingface.co/spaces/trellis-community/TRELLIS)),
> which asks for 120 s of GPU per model and works with a free Hugging Face account.
> **TRELLIS.2** gives better results, but each call asks for more GPU time than a free
> account is allowed (error: "requested GPU duration ... is larger than the maximum
> allowed"), so it needs Hugging Face PRO.

Turn a picture into a textured 3D model (`.glb`) with Microsoft **TRELLIS.2**.
The heavy work runs on the free Hugging Face demo
([microsoft/TRELLIS.2](https://huggingface.co/spaces/microsoft/TRELLIS.2)),
so this works on any PC, with no GPU needed.

## Folder layout

```
trellis-demo/
├── app.py             # web UI: upload, preview in 3D, download
├── image_to_3d.py     # command-line script
├── requirements.txt   # Python packages
├── .env.example       # copy to .env to add your HF token (optional)
├── input/             # put your images here
└── output/            # .glb models are saved here
```

## Setup (once)

Open **Anaconda Prompt** (or the terminal in Antigravity) and run:

```bat
cd %USERPROFILE%\OneDrive\Documents\trellis-demo
conda create -n trellis-demo python=3.11 -y
conda activate trellis-demo
pip install -r requirements.txt
```

In Antigravity, pick the `trellis-demo` conda environment as the Python interpreter.

### Optional: free Hugging Face token (more GPU time)

The Space runs on shared "ZeroGPU" hardware with a daily limit:

| You are | Free GPU time per day |
|---|---|
| Not signed in | about 2 minutes |
| Free Hugging Face account + token | about 5 minutes |
| PRO account | much more |

With a free token you can expect a couple of TRELLIS models a day. The quota resets daily.

1. Create a free account at https://huggingface.co/join
2. Make a **Read** token at https://huggingface.co/settings/tokens
3. Copy `.env.example` to `.env` and paste the token after `HF_TOKEN=`

`.env` is in `.gitignore`, so your token never goes to GitHub.

## Run the web UI (easiest)

```bat
conda activate trellis-demo
python app.py
```

Your browser opens http://127.0.0.1:7860. Upload an image, click **Generate 3D model**,
wait 1 to 3 minutes, then spin the model with your mouse and click the file to download
the `.glb`. Every result is also saved in `output\`. Stop the UI with Ctrl+C.

## Run from the command line

```bat
conda activate trellis-demo
python image_to_3d.py                       & REM converts every image in input\
python image_to_3d.py input\chair.png       & REM one image
python image_to_3d.py input\chair.png --resolution 512 --seed 42
```

Options: `--resolution 512|1024|1536` (512 is fastest and cheapest on quota),
`--seed`, `--decimation 100000-500000` (face count), `--texture 1024-4096`.

## Viewing the result

Open the `.glb` from `output\` in Windows **3D Viewer**, drag it onto
https://gltf-viewer.donmccurdy.com, or import it into Blender.

## Tips for good results

- One object, centered, plain background, good lighting.
- The background is removed automatically.
- If you see a quota error, wait for the daily reset, add a token, or use `--resolution 512`.
- If the Space is busy or sleeping, the first call can take a few minutes. Just rerun.
