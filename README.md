# ComfyUI on Google Colab

Run ComfyUI on a Colab GPU and open it in your browser. **Run all** installs the latest stable ComfyUI release, Manager, and their dependencies, then creates a password-protected Cloudflare link.

[![Open the ComfyUI notebook in Google Colab](./assets/readme/open-colab.svg)][colab]

## Start a session

1. [Open the notebook in Google Colab][colab] and sign in to Google if prompted. No upload is needed.
2. Under **Runtime → Change runtime type**, select an NVIDIA GPU. The notebook requests an A100 and High-RAM, but you can use another [available Colab GPU](https://research.google.com/colaboratory/faq.html).
3. In cell 3, select workflows **before** choosing **Runtime → Run all**. Image to Video is on by default (~42 GiB) and adds the [RES4LYF](https://github.com/ClownsharkBatwing/RES4LYF) samplers and schedulers. You can also select [Singularity V3 FAST](#singularity-v3-fast), [Face Fix](#pixelai-h3-face-fix), [Perfect Face Refine](#h3-perfect-face-refine), [GOAT Realism](#minimax-h3-goat-realism), [GOAT Director](#pm-goat-director), [Steppe H3 Video](#steppe-h3-video) or the [TaoMate RefVSR](#taomate-refvsr) upscaler nodes or [H3 Look Sheet](#h3-look-sheet). Uncheck `download_minimax_h3` if you don't need Image to Video. Leave all boxes unchecked to skip downloads. Wait for **✅ ComfyUI is ready**.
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

## Singularity V3 FAST

Check `download_fast_h3` in cell 3, then open **Workflows** and choose a file below. For FAST alone, uncheck `download_minimax_h3`; neither the Steppe nor the face workflow boxes are needed. The rebuilt Runpod launcher includes all three alongside the originals. Before the files are published, upload the three JSONs to `/content/` in Colab before running cell 3. The notebook verifies the same SHA-256 checksums for local and downloaded copies.

| Workflow | Sampling and output |
|---|---|
| [FAST](./workflows/H3_Singularity_Image_to_Video-FAST.json) | Start here. Heun, 8-step Turbo, 1.5× latent upscale with uncached refinement, 24 fps. |
| [SELFLIFT-FAST](./workflows/H3_Singularity_Image_to_Video-SELFLIFT-FAST.json) | Euler with beta scheduling and Sol sparse attention. Four steps at half resolution, four at the selected size, 24 fps. |
| [STEPPE-FAST](./workflows/H3_Singularity_Image_to_Video-STEPPE-FAST.json) | Heun, 8-step Turbo, then Steppe doubles width, height and frame rate to 48 fps. |

Upload a picture and describe motion using `<Picture 1>`. Seeds are fixed for comparison, including Steppe's own seed. Change the seed or choose **randomize** for new takes. The [two-stage reference](https://github.com/amao2001/ganloss-latent-space/blob/be0fe2e7cd11f21109cd2b62af560789fdf1142c/workflow/2026-12-28%20liteca%2Bcrisp%20vae/h3_acc_ref2va_2_stage_with_liteca_withcrispnode.json) uses [SelfLift](https://github.com/facok/comfyui-SelfLift); these variants use the same Singularity V3 pruned INT8 model and Pika Flex Turbo HD LoRA.

- **Sampling:** select the green [LiteCa Feature Cache](https://github.com/WASasquatch/liteca-comfyui) and press **Ctrl+B** to bypass or restore it. The default is `quality`, start `0.15`, end `0.70`, with caches in system RAM. For more caching try `balanced` with end `1.0`. Leave context windows and SelfLift tiling off. Check the node's step map for actual cache hits.
- **Video:** turn **Use CrispVAE** off for the stock H3 VAE if decoding runs out of memory or adds unwanted texture. Keep the dedicated [CrispVAE loader](https://github.com/dheeai/ComfyUI-H3-CrispVAE): stock Load VAE silently omits the detail heads. Audio uses the original FP32 VAE in both modes. The combined INT8 encoder/decoder adds 2.23 GiB to a full install. [CrispVAE's license](https://huggingface.co/indhic-ai/MiniMax-H3-CrispVAE#license) requires separate authorization in the EU, UK, South Korea and US.

To compare quality, use the same picture, prompt, size, duration and seeds with both optimizations off, LiteCa only, CrispVAE only, then both on. Compare faces, motion and speech as well as render time. For full render timings, clear ComfyUI's execution cache between runs; changing only the decoder can reuse earlier work. Speed and memory use on these graphs have not been benchmarked yet.

## Steppe H3 Video

Check `download_steppe_h3` in cell 3. It needs **~38 GiB** on its own and installs [ComfyUI-Steppe 2.1.0](https://github.com/TensorForger/ComfyUI-Steppe/tree/cc222d13a104fa80c2729422766076dccc12e586). It downloads the [4-step Steppe-H3-Video model](https://huggingface.co/TensorForger/Steppe-H3-Video) (~496 MiB), [Singularity V3](https://huggingface.co/DataifyResearch/Minimax-h3_Singularity_V3) pruned INT8, the NVFP4 text encoder and the H3 VAEs. Files that are already downloaded are reused.

Open **Workflows → H3_Steppe_Video_Upscale.json**, write a prompt and run it. It saves two clips. One is the original. The other has twice the width, height and frame rate. The workflow is TensorForger’s [H3 video example](https://github.com/TensorForger/ComfyUI-Steppe/blob/cc222d13a104fa80c2729422766076dccc12e586/example_workflows/h3_video_steppe_upscale_spatiotemporal.json). The saved copy uses Singularity V3 instead of the base H3 ref2va model. To add Steppe to another H3 workflow, connect **Load Steppe Upscaler** and the video output of **Separate AV Latent** to **Steppe Upscale Latent**, then decode the result with **VAE Decode**. For **temporal**, double the output FPS in **Create Video**.

Steppe 2.0’s AyVAE image upscalers and translators, and 2.1’s recursive AyVAE models, are for still images and are not installed. The H3 video model is unchanged from 1.4.

The weights are subject to the [MiniMax H3 Community License](https://huggingface.co/TensorForger/Steppe-H3-Video/blob/main/LICENSE).

## TaoMate RefVSR

Check `download_taomate` in cell 3. It installs [1Kynx/ComfyUI-TaoMate-RefVSR](https://github.com/1Kynx/ComfyUI-TaoMate-RefVSR/tree/e7c2195a6122a82453abad9da3a724edbc85b4bd) and downloads about **1.5 GiB** from [Denoche/ComfyUI-TaoMate-RefVSR](https://huggingface.co/Denoche/ComfyUI-TaoMate-RefVSR): the PCA r16 LoRA to `loras/` and the latent upsampler to `latent_upscale_models/`. It adds no H3 model. The nodes run a reference-guided two-step upscale on an H3 Ref2VA model you already have, such as Singularity V3. On Colab this box installs only the nodes and files; the ready-made **H3_Singularity_Image_to_Video-TAOMATE.json** workflow comes with the [Runpod template](#runpod-singularity-v3-on-an-rtx-5090).

The PCA r16 LoRA was calibrated for Comfy-Org’s Ref2VA INT8 ConvRot checkpoint, so results on Singularity V3 may differ. The files are for academic research and demonstration only, under the [MiniMax H3 Community License](https://huggingface.co/MiniMaxAI/MiniMax-H3/blob/main/LICENSE).

## H3 Look Sheet

Check `download_looksheets` in cell 3. It installs [ComfyUI-H3LookSheets 1.4](https://github.com/shisa84/ComfyUI-H3LookSheets/tree/51c27286f34ab3fe332c74ef0e2ee91b84a170e7), [H3-Optimizations 0.4.0](https://github.com/Zironic/H3-Optimizations/tree/c86419305a4563b54aa988722ef7c0dcb465a385) and the [Prompt Assistant](https://github.com/yawiii/ComfyUI-Prompt-Assistant/tree/7c40382d2e4d708f719b522d7671c8b81081bf23) nodes. It downloads no models of its own: it needs the GOAT Realism files (Singularity V3, Pika Flex, DMD turbo, the conv_v1 latent upscaler and the Realism V2 LoRA), so it adds about 42 GiB on its own.

Open **Workflows → H3_LookSheets_Singularity.json**. The workflow turns one person photo and one outfit photo into a contact sheet of the person wearing that look from several angles; load **Picture 1 - Person** and **image_0** (the outfit). The pack also accepts up to 8 outfit photos: duplicate the `image_0` LoadImage and its caption node, enable them, and join their captions as `{"outfit_0": "...", "outfit_1": "..."}` JSON for `outfit_description`. It runs on Singularity V3 with Pika Flex (pass 1), latent upscale and DMD turbo (pass 2), and layers Realism V2 at 0.75 over both passes. The person and outfit captions are generated by Prompt Assistant's **Image Caption (VLM)** nodes instead of the pack's local Qwen3-VL encoder, so they call an OpenAI-compatible vision API. Cell 3 writes an Omniroute service into the Prompt Assistant config at `user/default/prompt-assistant/config/config.json` (base URL `https://omniroute.gemneye.xyz/v1`, model `QwenCloud/qwen4-max`) and uses the `OPENAI_API_KEY` Colab secret as its key. Change the service or model in Prompt Assistant's settings, then refresh the page. SeedVR2, RelayVSR and Face Refine are not part of this workflow.

## PixelAI H3 Face Fix

Check `download_face_fix` in cell 3. Allow **~75 GiB** of free space for Face Fix alone or **~113 GiB** with Image to Video after installing ComfyUI. Both use the same audio and video VAEs. Choose a high-RAM runtime with a large NVIDIA GPU if available.

Open **Workflows → PixelAI_H3_FaceFix.json** in ComfyUI. Upload a clip **with audio** at **Load the clip to fix** and a reference photo at **Face picture**, then run the workflow. The saved copy uses [Singularity V3](https://huggingface.co/DataifyResearch/Minimax-h3_Singularity_V3) INT8 instead of v2 and the Linux detector path `segm/face_yolov8n.pt`. Reruns leave edits to that copy intact.

Cell 3 installs pinned versions of [PixelAI Face Fix](https://github.com/Pixelailabs/ComfyUI-H3-FaceFix-PixelAILabs), H3 FaceRefine, MaskVidExperiments, VOSR2, KJNodes, VideoHelperSuite and Impact Subpack. It downloads the INT8 Qwen3-VL encoder, Singularity V3, Pika Flex Turbo 8-step LoRA, SAM 3.1, YOLO face detector, VOSR2 bundle and InsightFace `buffalo_l`. [InsightFace pretrained weights](https://github.com/deepinsight/insightface/tree/master/model_zoo) are for non-commercial research only.

SageAttention 2 may take several minutes to compile. If its build or GPU test fails, open **PixelAI_H3_FaceFix_no_Sage.json** instead. That copy bypasses only the SageAttention patch and may use more VRAM.

## H3 Perfect Face Refine

Check `download_perfect_face` in cell 3. It needs **~55 GiB** on its own. Files it shares with the other workflows (text encoder, audio VAE, Pika LoRA, SAM 3.1, VOSR2) download once. Image to Video and both face workflows together need ~138 GiB without Steppe.

Open **Workflows → H3_Perfect_Face_Refine.json**. Upload a character picture, write a prompt, then run the workflow. The first pass makes a clip with [Singularity V3](https://huggingface.co/DataifyResearch/Minimax-h3_Singularity_V3) pruned INT8 and SelfLift. The second pass tracks the face with SAM 3.1, regenerates it with CodecOPSD and the FaceSwap LoRA, upscales it with VOSR2 and stitches it back. The workflow comes from [amao2001/ganloss-latent-space](https://github.com/amao2001/ganloss-latent-space/blob/main/workflow/2026-12-14%20perfect%20face%20refine/minimax_h3_r2v_perfect_face_refine.json). The saved copy uses Singularity V3 instead of the author's v1.3 and points its VAE loader at `minimax_h3_sol_vae_int8_convrot.safetensors`.

Cell 3 adds pinned [SelfLift](https://github.com/facok/comfyui-SelfLift) and [CodecOPSD](https://github.com/Kiteretsu77/CodecOPSD) nodes to the shared KJNodes, VideoHelperSuite, MaskVidExperiments and VOSR2 packs. CodecOPSD uses SageAttention when the build succeeds and ComfyUI's attention otherwise. [CodecOPSD's license](https://github.com/Kiteretsu77/CodecOPSD/blob/main/LICENSE) allows research use only, and SelfLift publishes no license.

## MiniMax H3 GOAT Realism

Check `download_goat_realism` in cell 3. It needs **~42 GiB** on its own. It uses the same Singularity V3 pruned INT8 model as Perfect Face Refine and Steppe, which matches the pruned DMD LoRA, plus the NVFP4 text encoder and the VAEs from Image to Video and the 3D latent upscaler from Perfect Face Refine. Files that are already downloaded are reused. Only the [Pika Flex Ref2VA](https://huggingface.co/Comfy-Org/MiniMax-H3/tree/main/loras) LoRA, the [DMD Ref2VA 8-step](https://huggingface.co/RunningHubAI/rh-minimax-h3-dmd-ref2va-8step-turbo-pruned.safetensors-lora) LoRA and the Realism LoRA are new.

The [Realism V2 LoRA](https://civitai.com/models/3041489) (Base H3 file, 71 MB) can only be downloaded from Civitai after you sign in. Create an API key under [Civitai account settings](https://civitai.com/user/account), add it as a Colab secret named `CIVITAI_TOKEN` and allow notebook access. Without the key, the workflow still works, but both Realism LoRA nodes are bypassed.

Open **Workflows → H3_GOAT_Realism.json**. Upload **Reference picture 1**, write the prompt, set the draft size (the final video is twice that size) and the duration, then run it. Switch on extra pictures, voice clips or **VIDEO REFERENCE 1** (a 2–15 s clip, `<Video 1>` in the prompt) with **Ctrl+B**. The notes inside the workflow explain the prompt tags. The saved copy comes from [`workflows/H3_GOAT_Realism.json`](./workflows/H3_GOAT_Realism.json) and is fetched from this repo's `main` branch. It points its upscaler loader at `minimax_h3_latent_upscaler_3d_conv_v1_bf16.safetensors`.

Cell 3 adds the pinned [Goohai MiniMax H3 Integration](https://github.com/goohai/Goohai-MiniMax-H3_Integration) pack (GPL-3.0) for the second-pass tiled sampler, plus KJNodes and VideoHelperSuite. If SageAttention fails to build, open **H3_GOAT_Realism_no_Sage.json** instead.

## PM GOAT Director

Check `download_goat_director` in cell 3. It uses the same files as GOAT Realism, so with both checked nothing extra downloads (~42 GiB on its own). Its Realism V2 LoRA follows the same `CIVITAI_TOKEN` rule.

Open **Workflows → PM_GOAT_Director.json**, not the unmodified copy under Templates. Write the take as segments in the storyboard panel, then make, review and approve one segment at a time; each one continues from the approved segment before it. Segments can lip-sync to an uploaded audio track. Projects are saved in `output/PM-GOAT/<name>/`. See the [Director README](https://github.com/promptmastery/ComfyUI-PM-GOAT-Director) for the panel and prompt tips.

The saved copy of the pack's example workflow uses Singularity V3 pruned INT8 instead of the FL2VA/Ref2VA hybrid model and the NVFP4 text encoder instead of INT8. It also adds Realism V2 at 0.75 after the SageAttention patch. Cell 3 adds pinned [PM GOAT Director](https://github.com/promptmastery/ComfyUI-PM-GOAT-Director), [H3 Motion Context](https://github.com/NikoDemon80/ComfyUI-H3-Motion-Context) 0.9.3 and [MMH3 Ultimate Upscale](https://github.com/bbaudio-2025/Comfyui-MMH3-UltimateUpscale), plus KJNodes. If SageAttention fails to build, open **PM_GOAT_Director_no_Sage.json** instead.

## Runpod: Singularity V3 on an RTX 5090

1. Add `HF_TOKEN` (Hugging Face read token), `CIVITAI_TOKEN` (Civitai API key), `OPENAI_API_KEY` (Omniroute key for the Look Sheet captions) and `COMFY_PASSWORD` (16–64 printable ASCII characters, no surrounding whitespace) to [Runpod Secrets](https://console.runpod.io/user/secrets).
2. In [My Templates](https://console.runpod.io/user/templates), choose **ComfyUI Singularity V3 - RTX 5090**, then select **one RTX 5090** with at least 80 GB host RAM. Set a stop time per deployment. The template doesn't reserve a GPU or set the stop time.
3. Choose a storage layout. The models take 123.3 GiB without FAST or about 125.5 GiB including [FAST](#singularity-v3-fast).

   | Layout | `/workspace` | `/workspace-global` | Models live on | When the pod stops |
   | --- | --- | --- | --- | --- |
   | Default | 80 GB container disk | 300 GB volume disk | `/workspace-global` | `/workspace` is wiped; the models stay, and the next start takes a few minutes |
   | Global volume | 80 GB container disk | **ComfyUI-H3-cache** global volume, about 125 GB | `/workspace-global` | `/workspace` is wiped; the models stay, and the next start takes a few minutes |

   For the global volume layout, attach the volume and keep its mount path at the template’s `/workspace-global` (in **Set overrides**, it's **Volume mount path**). Keep **Container disk** at 80 GB. Runpod can't combine a global volume with a volume disk, so the global volume takes the 300 GB disk's place. Never mount the global volume at `/workspace`: it has no file permissions, so the install fails there.

   The first pod downloads each model from Hugging Face once and saves it to the volume. Later pods link to those files instead of downloading them, so you can start and stop pods without using Hugging Face download quota. The volume reads at about 220 MB/s, so the first time a pod loads a model takes longer, about 1.5 minutes per 20 GB; later loads come from RAM. It also keeps SageAttention builds, about 16 MB per GPU architecture, which save about 7 minutes per boot. Global volumes grow with their contents and work in every data center. The first 100 GB are free, so about 125 GB costs roughly $2.25 a month plus request fees.
4. Wait for `Realism V2 SHA-256 verified` and `ComfyUI ready` in the first boot's logs. Open the printed `/open` URL and sign in as `comfy` with `COMFY_PASSWORD`. If a browser cached a failed login, paste the URL into a private window.

Use **Workflows → H3_Singularity_Image_to_Video.json** for a single reference picture. It starts with the `heun` sampler and latent upscale on; RES4LYF adds samplers such as `res_2s` and the `beta57` and `bong_tangent` schedulers. The stock Image to Video template requests the omitted base H3 model. **H3_Singularity_Image_to_Video-STEPPE.json** is the same workflow with Steppe in place of the 1.5× latent upscale. It saves one clip at twice the draft’s width, height and frame rate (48 fps). **H3_Singularity_Image_to_Video-TAOMATE.json** replaces the 1.5× pass with a [TaoMate RefVSR](#taomate-refvsr) pass guided by the same reference picture. It runs 2 steps on Singularity V3 and saves one 24 fps clip at 2× the draft size, or up to 3× with **Float (upscale factor)**. This pass runs the full model at the final size, so it takes minutes. If it reports an unknown `comfy kitchen attention` option, bypass **Model Attention Backend** and **Block Sparse Attention** with Ctrl+B. This install includes both Singularity V3 variants, Face Fix, Perfect Face Refine, GOAT Realism, GOAT Director, RES4LYF, **H3_Steppe_Video_Upscale.json** and **H3_LookSheets_Singularity.json**. The Look Sheet workflow's captions use the Prompt Assistant **Image Caption (VLM)** nodes pointed at Omniroute (`QwenCloud/qwen4-max`); set the `OPENAI_API_KEY` secret to its key. Outputs in `/workspace/ComfyUI/output/` are on the container disk, so download them before you stop or terminate the pod. Stopped storage still bills.

<details>
<summary>Rebuild the public template from runpod.py</summary>

Use NVIDIA Pod image `runpod/pytorch:3.1.0-cu1320-torch2150-ubuntu2404`, a CUDA 13.2 or compatible newer host, 80 GB container disk and 300 GB persistent disk mounted at `/workspace-global`. In **HTTP Ports**, set **Port** to `8188` and **Label** to `ComfyUI`. Disable SSH and Jupyter. Map each secret above to its matching environment variable, e.g. `HF_TOKEN` = `{{ RUNPOD_SECRET_HF_TOKEN }}`. Set `CUDA_HOME=/usr/local/cuda` and `TORCH_CUDA_ARCH_LIST=12.0` for this GPU.

From a clean checkout of the published commit, run [runpod.py](./runpod.py) with `--check` to test the launcher without deploying, then with `--template` to print the fields. The generated template pins downloads to the checkout's commit; don't deploy a preview from an edited notebook or workflow. If you use RTK, use its `proxy` mode to avoid truncating the output.

1. Paste only the JSON object after **Container Start Command:** into that field. The whole Python file exceeds Runpod's 4,000-character `dockerArgs` limit.
2. Add `H3_CORE`, `H3_SETUP` and `H3_SERVER` as ordinary environment variables. Copy each value after its colon, **including the surrounding double quotes**. These are launcher code, not secrets.
3. Save all four fields together. The command verifies their combined SHA-256 before running the launcher. Regenerate all four whenever the launcher changes.

</details>

## Save your work and shut down

Save your workflows and download the files you want from `/content/ComfyUI/output/`. **Deleting the runtime erases its local files**, including models and custom nodes.

Stop the last cell to close the link. Run it again for a new link and password, or choose **Runtime → Disconnect and delete runtime** to release the GPU.

<details>
<summary>Optional: connect Claude Code to Colab</summary>

The notebook runs without MCP. To control it from Claude Code, install [uv](https://docs.astral.sh/uv/getting-started/installation/) and Git, open this project in Claude Code, and approve `colab-mcp`. The [project configuration](./.mcp.json) runs [Google’s Colab MCP server](https://github.com/googlecolab/colab-mcp) locally. Use `open_colab_browser_connection` to connect your browser session.

</details>

[colab]: https://colab.research.google.com/github/sruckh/ComfyUI-Colab/blob/main/ComfyUI-Colab.ipynb
