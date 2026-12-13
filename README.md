# ComfyUI on Google Colab

Run ComfyUI on a Colab GPU and open it in your browser. **Run all** installs the latest stable ComfyUI release, Manager, and their dependencies, then creates a password-protected Cloudflare link.

[![Open the ComfyUI notebook in Google Colab](./assets/readme/open-colab.svg)][colab]

## Start a session

1. [Open the notebook in Google Colab][colab] and sign in to Google if prompted. No upload is needed.
2. Under **Runtime → Change runtime type**, select an NVIDIA GPU. The notebook requests an A100 and High-RAM, but you can use another [available Colab GPU](https://research.google.com/colaboratory/faq.html).
3. In cell 3, select the workflows you want **before** choosing **Runtime → Run all**. Image to Video is on by default (~41 GiB). For [Face Fix](#pixelai-h3-face-fix) alone, uncheck `download_minimax_h3` and check `download_face_fix`. Leave both unchecked to skip downloads. Wait for **✅ ComfyUI is ready**.
4. Click **Open ComfyUI** and sign in as `comfy` with the password shown in the cell. The `/colab` page opens ComfyUI automatically. If the link doesn’t open, paste the full address into a new tab.

**The spinning cell is normal.** Leave it running to keep ComfyUI online, and keep its output private. The first launch may show a black loading screen before the editor opens.

Use the Colab button for the latest notebook, or choose **File → Save a copy in Drive** to keep your own edits.

## MiniMax H3: Image to Video

In ComfyUI, open **Templates**, search for [MiniMax H3: Image to Video](https://github.com/Comfy-Org/workflow_templates/blob/main/templates/video_minimax_h3_i2v.json), and load a starting image. All required nodes are built in. The notebook downloads the weights from [LightX2V](https://huggingface.co/lightx2v/Minimax-h3-Turbo) and [Comfy-Org](https://huggingface.co/Comfy-Org/MiniMax-H3) into `/content/ComfyUI/models/` before launch.

| Folder | Files |
| --- | --- |
| `loras/` | Turbo v1.0 LoRAs: 8-step and 4-step (768p) |
| `vae/` | FP32 audio VAE and INT8 ConvRot video VAE |
| `text_encoders/` | Qwen3-VL 32B NVFP4 AWQ |
| `diffusion_models/` | MiniMax H3 FL2VA pruned INT8 ConvRot |

Cell 3 checks free disk space and verifies SHA-256 checksums. Rerunning it in the same VM reuses verified files. A fresh VM needs the full download again.

Downloads work without an account. To use gated models or get higher Hub rate limits, add a [Hugging Face read token](https://huggingface.co/settings/tokens) as a Colab secret named `HF_TOKEN` (🔑 in the left sidebar) and allow notebook access. The notebook picks it up automatically.

## PixelAI H3 Face Fix

Check `download_face_fix` in cell 3. Allow **~75 GiB** of free space for Face Fix alone or **~113 GiB** for both workflows after installing ComfyUI. Both use the same audio and video VAEs. Choose a high-RAM runtime with a large NVIDIA GPU if available.

Open **Workflows → PixelAI_H3_FaceFix.json** in ComfyUI. Upload a clip **with audio** at **Load the clip to fix** and a reference photo at **Face picture**, then run the workflow. The saved copy uses Singularity Ref2VA v2 and the Linux detector path `segm/face_yolov8n.pt`. Reruns leave edits to that copy intact.

Cell 3 installs pinned versions of [PixelAI Face Fix](https://github.com/Pixelailabs/ComfyUI-H3-FaceFix-PixelAILabs), H3 FaceRefine, MaskVidExperiments, VOSR2, KJNodes, VideoHelperSuite and Impact Subpack. It downloads the INT8 Qwen3-VL encoder, Singularity v2, Pika Flex Turbo 8-step LoRA, SAM 3.1, YOLO face detector, VOSR2 bundle and InsightFace `buffalo_l`. [InsightFace pretrained weights](https://github.com/deepinsight/insightface/tree/master/model_zoo) are for non-commercial research only.

SageAttention 2 may take several minutes to compile. If its build or GPU test fails, open **PixelAI_H3_FaceFix_no_Sage.json** instead. That copy bypasses only the SageAttention patch and may use more VRAM.

## Save your work and shut down

Save your workflows and download the files you want from `/content/ComfyUI/output/`. **Deleting the runtime erases its local files**, including models and custom nodes.

Stop the last cell to close the link. Run it again for a new link and password, or choose **Runtime → Disconnect and delete runtime** to release the GPU.

<details>
<summary>Optional: connect Claude Code to Colab</summary>

The notebook runs without MCP. To control it from Claude Code, install [uv](https://docs.astral.sh/uv/getting-started/installation/) and Git, open this project in Claude Code, and approve `colab-mcp`. The [project configuration](./.mcp.json) runs [Google’s Colab MCP server](https://github.com/googlecolab/colab-mcp) locally. Use `open_colab_browser_connection` to connect your browser session.

</details>

[colab]: https://colab.research.google.com/github/sruckh/ComfyUI-Colab/blob/main/ComfyUI-Colab.ipynb
