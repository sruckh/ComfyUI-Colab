<h1 align="center">
  <img src="./assets/readme/hero.svg" width="100%" alt="MiniMax H3 video in ComfyUI: an illustrated workflow turns a reference picture and a camera prompt into a video with sound">
</h1>

Turn a still image and a motion prompt into a video with sound using **MiniMax H3** in **ComfyUI**. Start on **Google Colab** or use the **Runpod** template for Singularity V3.

[![Open the ComfyUI notebook in Google Colab](./assets/readme/open-colab.svg)][colab]

[Open the Runpod template: ComfyUI Singularity V3 on an RTX 5090](https://console.runpod.io/deploy?template=ipijmz3yhk)

[Colab](#start-a-session) · [Runpod](#runpod-singularity-v3-on-an-rtx-5090) · [Workflows](#choose-a-workflow) · [FAST](#singularity-v3-fast)

## Start a session

1. [Open the notebook in Colab][colab]. Under **Runtime → Change runtime type**, select an NVIDIA GPU. The notebook requests an A100 and High-RAM; [availability varies](https://research.google.com/colaboratory/faq.html).
2. For a first clip, leave **Image to Video** selected in cell 3 (~42 GiB of models). To use a [different workflow](#choose-a-workflow), select it now and uncheck `download_minimax_h3` if you don't need the default. Leave all boxes unchecked to skip model downloads.
3. Choose **Runtime → Run all**. The notebook installs the latest stable ComfyUI release, Manager and the selected models and nodes. Wait for **✅ ComfyUI is ready**.
4. Click **Open ComfyUI** and sign in as `comfy` with the password shown in the last cell. If the Cloudflare link doesn't open, paste the full `/colab` URL into a new tab.

**Keep the last cell running and its output private.** A spinning cell is normal. Choose **File → Save a copy in Drive** to keep notebook edits. [Download your results](#save-your-work-and-shut-down) before deleting the runtime.

## MiniMax H3: Image to Video

On Colab, open **Templates → [MiniMax H3: Image to Video](https://github.com/Comfy-Org/workflow_templates/blob/main/templates/video_minimax_h3_i2v.json)**. On [Runpod](#runpod-singularity-v3-on-an-rtx-5090), open **Workflows → `H3_Singularity_Image_to_Video.json`** instead. The two use different model files.

Load a starting image, enter a motion prompt and click **Run**. For a scene like the illustration above, try:

> Use `<Picture 1>` as the visual reference. Slowly push in as the balloon drifts over the lake. Keep the mountains still. Gentle wind and water lapping at the shore.

<details>
<summary>Default Colab model files, disk space and Hugging Face access</summary>

The stock workflow uses built-in nodes. The notebook also installs [RES4LYF](https://github.com/ClownsharkBatwing/RES4LYF) for extra samplers and schedulers. Weights from [LightX2V](https://huggingface.co/lightx2v/Minimax-h3-Turbo) and [Comfy-Org](https://huggingface.co/Comfy-Org/MiniMax-H3) go into `/content/ComfyUI/models/`.

| Folder | Files |
| --- | --- |
| `loras/` | Turbo v1.0 LoRAs: 8-step and 4-step (768p) |
| `vae/` | FP32 audio VAE and INT8 ConvRot video VAE |
| `text_encoders/` | Qwen3-VL 32B NVFP4 AWQ |
| `diffusion_models/` | MiniMax H3 FL2VA pruned INT8 ConvRot |
| `latent_upscale_models/` | H3 3D v1 BF16 latent upscaler |

Cell 3 checks disk space and verifies SHA-256 checksums. Rerunning it on the same VM reuses verified files. A fresh VM needs the full download again.

The default models don't require an account. For gated files or higher Hub rate limits, add a [Hugging Face read token](https://huggingface.co/settings/tokens) as the Colab secret `HF_TOKEN` and allow notebook access.

</details>

## Choose a workflow

| What you want to do | Workflow |
| --- | --- |
| **Start here:** animate a picture, including fast motion, several shots and cartoons | [GOAT Realism](#minimax-h3-goat-realism) |
| Animate one picture with a smaller or faster workflow | [Image to Video](#minimax-h3-image-to-video) or [Singularity V3 FAST](#singularity-v3-fast) |
| Start from a prompt and double size and frame rate | [Steppe H3 Video](#steppe-h3-video) |
| Upscale using a reference image | [TaoMate RefVSR](#taomate-refvsr) |
| Use reference pictures, video or voices | [GOAT Realism](#minimax-h3-goat-realism) |
| Build a continuous take from segments | [GOAT Director](#pm-goat-director) |
| Fix a face in a clip or refine one during generation | [Face Fix](#pixelai-h3-face-fix) or [Perfect Face Refine](#h3-perfect-face-refine) |
| Show a person wearing an outfit from several angles | [H3 Look Sheet](#h3-look-sheet) |
| Change the acting in a face video and use the head to guide H3 | [PixelEasel GNM Studio](#pixeleasel-gnm-studio) |

## Singularity V3 FAST

On Colab, check `download_fast_h3` in cell 3. For FAST alone, uncheck `download_minimax_h3`. You don't need to select Steppe or either face workflow. The [Runpod template](#runpod-singularity-v3-on-an-rtx-5090) includes FAST by default on new pods. Both setups install all four files under **Workflows** without a manual upload.

The [CrispVAE license](https://huggingface.co/indhic-ai/MiniMax-H3-CrispVAE#license) requires separate authorization in the EU, UK, South Korea and US. The INT8 encoder/decoder adds **2.23 GiB** to a full install.

| Workflow | Sampling and output |
|---|---|
| [FAST](./workflows/H3_Singularity_Image_to_Video-FAST.json) | The simplest of the four. Heun, 8-step Turbo, 1.5× latent upscale with uncached refinement, 24 fps. |
| [SELFLIFT-FAST](./workflows/H3_Singularity_Image_to_Video-SELFLIFT-FAST.json) | Euler with beta scheduling and Sol sparse attention. Four steps at half resolution, four at the selected size, 24 fps. |
| [STEPPE-FAST](./workflows/H3_Singularity_Image_to_Video-STEPPE-FAST.json) | Heun, 8-step Turbo, then Steppe doubles width, height and frame rate to 48 fps. For slow, gentle motion. |
| [SELFLIFT-REALISM](./workflows/H3_Singularity_Image_to_Video-SELFLIFT-REALISM.json) | For fast motion. Three steps at 75% scale, five at the selected size, or all eight at the selected size with **Use SelfLift** off. LiteCa, sparse attention, CrispVAE and Realism V2 start off, 24 fps. |

Upload a picture and refer to it as `<Picture 1>` in the prompt. All four start at **5 seconds** with fixed seeds. Change the seed or select **randomize** for new takes. These workflows use Singularity V3 pruned INT8 and Pika Flex Turbo HD. The [SelfLift](https://github.com/facok/comfyui-SelfLift) variant follows [amao2001’s two-stage example](https://github.com/amao2001/ganloss-latent-space/blob/be0fe2e7cd11f21109cd2b62af560789fdf1142c/workflow/2026-12-28%20liteca%2Bcrisp%20vae/h3_acc_ref2va_2_stage_with_liteca_withcrispnode.json).

- **Sampling:** select the green [LiteCa Feature Cache](https://github.com/WASasquatch/liteca-comfyui) node and press **Ctrl+B** to bypass or restore it. It starts in `quality` mode (`0.15` to `0.70`) with caches in system RAM, except in SELFLIFT-REALISM, where it starts bypassed. For more caching try `balanced` with end `1.0`. Leave context windows and SelfLift tiling off. The step map shows which steps used the cache.
- **Decoding:** if you run out of VRAM or see unwanted texture, switch **Use CrispVAE** off to return to the stock video VAE. Keep the dedicated [CrispVAE loader](https://github.com/dheeai/ComfyUI-H3-CrispVAE) for the CrispVAE file. Stock **Load VAE** skips its detail processing. Audio uses the original FP32 VAE either way.
- **Smeared hands or ghost edges in motion:** try SELFLIFT-REALISM. If they remain, turn **Use SelfLift** off, which is slower.
- **Fast cartoon motion:** use [GOAT Realism](#minimax-h3-goat-realism). In one test with the same picture and prompt, it kept faces and props intact. [TAOMATE](./workflows/H3_Singularity_Image_to_Video-TAOMATE.json) had clean lines but duplicated a carried bucket. FAST had clean close-ups but smeared the bucket and feet in the wide shot. STEPPE-FAST broke up faces and hair, and its 48 fps mostly repeated drawings.
- **Storyboard prompts:** render one shot at a time, or set a duration that runs past the last timestamp. Shorter clips squeeze the later shots.
- **Realism V2:** turn it on for live action and leave it off for animation. It needs the [Civitai key](#minimax-h3-goat-realism). Without it, the LoRA node is bypassed.

<details>
<summary>Compare render time and quality</summary>

These workflows haven't been benchmarked on the target hardware. Keep the picture, prompt, size, duration and seeds fixed, including Steppe's seed. Try both optimizations off, LiteCa only, CrispVAE only, then both on. Compare faces, motion and speech. Clear ComfyUI's execution cache between full timing runs so changing the decoder doesn't reuse earlier work.

</details>

## Steppe H3 Video

Check `download_steppe_h3` in cell 3 (**~38 GiB** alone). Open **Workflows → `H3_Steppe_Video_Upscale.json`**, write a prompt and click **Run**. It saves the original clip and a second clip with twice the width, height and frame rate. For a reference picture instead of text alone, use [STEPPE-FAST](#singularity-v3-fast).

The notebook adapts [TensorForger’s video example](https://github.com/TensorForger/ComfyUI-Steppe/blob/cc222d13a104fa80c2729422766076dccc12e586/example_workflows/h3_video_steppe_upscale_spatiotemporal.json) to [Singularity V3](https://huggingface.co/DataifyResearch/Minimax-h3_Singularity_V3) pruned INT8. It installs [ComfyUI-Steppe 2.1.0](https://github.com/TensorForger/ComfyUI-Steppe/tree/cc222d13a104fa80c2729422766076dccc12e586), the [4-step video upscaler](https://huggingface.co/TensorForger/Steppe-H3-Video) (~496 MiB), the NVFP4 text encoder and H3 VAEs. The [MiniMax H3 Community License](https://huggingface.co/TensorForger/Steppe-H3-Video/blob/main/LICENSE) applies.

<details>
<summary>Add Steppe to another H3 workflow</summary>

Connect **Load Steppe Upscaler** and the video output of **Separate AV Latent** to **Steppe Upscale Latent**, then use **VAE Decode**. With **temporal** enabled, double the output FPS in **Create Video**. The still-image AyVAE models aren't needed or installed.

</details>

## TaoMate RefVSR

Check `download_taomate` in cell 3. It installs [1Kynx/ComfyUI-TaoMate-RefVSR](https://github.com/1Kynx/ComfyUI-TaoMate-RefVSR/tree/e7c2195a6122a82453abad9da3a724edbc85b4bd) and downloads about **1.5 GiB** from [Denoche/ComfyUI-TaoMate-RefVSR](https://huggingface.co/Denoche/ComfyUI-TaoMate-RefVSR): the PCA r16 LoRA to `loras/` and the latent upsampler to `latent_upscale_models/`. It adds no H3 model. The nodes run a reference-guided two-step upscale on an H3 Ref2VA model you already have, such as Singularity V3. On Colab this box installs only the nodes and files; the ready-made **H3_Singularity_Image_to_Video-TAOMATE.json** workflow comes with the [Runpod template](#runpod-singularity-v3-on-an-rtx-5090).

The PCA r16 LoRA was calibrated for Comfy-Org’s Ref2VA INT8 ConvRot checkpoint, so results on Singularity V3 may differ. The files are for academic research and demonstration only, under the [MiniMax H3 Community License](https://huggingface.co/MiniMaxAI/MiniMax-H3/blob/main/LICENSE).

## H3 Look Sheet

Check `download_looksheets` in cell 3. Open [H3_LookSheets_Singularity.json](./workflows/H3_LookSheets_Singularity.json) under **Workflows**. Load one person photo in **Picture 1 - Person** and one outfit photo in **image_0** to make a contact sheet from several angles.

**Photo privacy:** the two **Image Caption (VLM)** nodes send images to an external vision API. The default is Omniroute (`QwenCloud/qwen4-max`), using an Omniroute key stored as `OPENAI_API_KEY`. Review or change the provider in Prompt Assistant settings and refresh the page before running.

The workflow shares [GOAT Realism](#minimax-h3-goat-realism) models (~42 GiB alone). It runs Pika Flex, latent upscale and DMD Turbo, with Realism V2 at 0.75 on both passes. Without the [Civitai key](#minimax-h3-goat-realism) or a local Realism V2 file, bypass both Realism V2 LoRA nodes inside the sampling subgraph with **Ctrl+B**.

<details>
<summary>More outfit photos and installed nodes</summary>

For up to eight outfits, duplicate the `image_0` LoadImage and caption nodes, connect the images to the aggregator and join the captions as `{"outfit_0": "...", "outfit_1": "..."}` for `outfit_description`.

Cell 3 installs [ComfyUI-H3LookSheets 1.4](https://github.com/shisa84/ComfyUI-H3LookSheets/tree/51c27286f34ab3fe332c74ef0e2ee91b84a170e7), [H3-Optimizations 0.4.0](https://github.com/Zironic/H3-Optimizations/tree/c86419305a4563b54aa988722ef7c0dcb465a385) and [Prompt Assistant](https://github.com/yawiii/ComfyUI-Prompt-Assistant/tree/7c40382d2e4d708f719b522d7671c8b81081bf23). It writes the provider configuration to `user/default/prompt-assistant/config/config.json`. The workflow doesn't use SeedVR2, RelayVSR or Face Refine.

</details>

## PixelEasel GNM Studio

Check `download_pixeleasel` in cell 3. It installs [ComfyUI-PixelEasel 0.3.1](https://github.com/pixel-easel/ComfyUI-PixelEasel/tree/29195bfd72217b7587065e86861c5a377bc793bd) (Apache-2.0) and its one requirement, `ai-edge-litert`. GNM Studio reads the face in a video, lets you change the acting, and makes a 3D head video plus depth, normal and landmark maps. It downloads Google's GNM head (54 MB) when you press the button in the node, and the face reader (33 MB) the first time it reads a photo or video, into `models/gnm/`. On Runpod, if the global volume already holds `models/gnm/gnm_head_v4.npz`, the launcher links `models/gnm/` to it, so nothing downloads. Put new GNM files on the global volume by hand: the pack's own download can't save there.

Open **PixelEasel_GNM_Change_the_Acting.json** under **Workflows**. The pack's other five examples are under **Templates → ComfyUI-PixelEasel**, and the [guide](https://github.com/pixel-easel/ComfyUI-PixelEasel/blob/main/docs/GNM_GUIDE.md) explains every button.

To guide H3 with the new acting, choose **Same as input** in GNM Studio and save the head video. Then open [GOAT Realism](#minimax-h3-goat-realism), upload the head video to **VIDEO REFERENCE 1**, switch it on with **Ctrl+B**, and use a photo of the person as **Reference picture 1**. In the prompt, describe what the face muscles do, not the emotion. GNM makes only a head: no hair, body or hands, and only one clearly visible face per video. Long clips and all maps need a lot of memory. Only use faces of people who agreed.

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

Open **Workflows → H3_GOAT_Realism.json**. Upload **Reference picture 1**, write the prompt, set the draft size (the final video is twice that size) and the duration, then run it. Switch on extra pictures, voice clips or **VIDEO REFERENCE 1** (a 2–15 s clip, `<Video 1>` in the prompt) with **Ctrl+B**. The first pass uses `heun`, which gave livelier faces and motion than `lcm` in our cartoon test. For faster drafts, set the **Sampler: heun** node to `lcm`. The notes inside the workflow explain the prompt tags. The saved copy comes from [`workflows/H3_GOAT_Realism.json`](./workflows/H3_GOAT_Realism.json) and is fetched from this repo's `main` branch. It points its upscaler loader at `minimax_h3_latent_upscaler_3d_conv_v1_bf16.safetensors`.

Keep the default **960×544** draft for a 1920×1088 final video. These notes come from tests of one 13-second cartoon scene on an RTX PRO 6000 (96 GB):

- **Blocking videos:** for complex camera moves or staging, use a plain grey 3D blocking clip as `<Video 1>`. A colored clip passed its 3D look on to the cartoon. Export the clip at **960×544** and 24 fps. A 1280×720 clip took 11 minutes in pass 1, against about 6 at 960×544 and under 2 with no video. Render one shot at a time, because cuts drifted and one close-up went missing in a four-shot clip. The characters also copy the stand-ins' movement, so stiff blocking gives stiff animation.
- **Tiling:** with enough VRAM, turn **enable_tiling** off in the **PASS 2** sampler. With a reference video, pass 2 took 127 seconds instead of 176. We haven't tested this on a 32 GB card, so leave it on there. Raising **tile_overlap** only adds work.
- **Samplers:** `res_2s` from RES4LYF is a slower alternative to `heun` in pass 1. It took 1.8 times as long, with similar quality. Keep `euler` in pass 2, where `res_2s` added colored fringes to the ink lines.

Cell 3 adds the pinned [Goohai MiniMax H3 Integration](https://github.com/goohai/Goohai-MiniMax-H3_Integration) pack (GPL-3.0) for the second-pass tiled sampler, plus KJNodes and VideoHelperSuite. If SageAttention fails to build, open **H3_GOAT_Realism_no_Sage.json** instead.

## PM GOAT Director

Check `download_goat_director` in cell 3. It uses the same files as GOAT Realism, so with both checked nothing extra downloads (~42 GiB on its own). Its Realism V2 LoRA follows the same `CIVITAI_TOKEN` rule.

Open **Workflows → PM_GOAT_Director.json**, not the unmodified copy under Templates. Write the take as segments in the storyboard panel, then make, review and approve one segment at a time; each one continues from the approved segment before it. Segments can lip-sync to an uploaded audio track. Projects are saved in `output/PM-GOAT/<name>/`. See the [Director README](https://github.com/promptmastery/ComfyUI-PM-GOAT-Director) for the panel and prompt tips.

The saved copy of the pack's example workflow uses Singularity V3 pruned INT8 instead of the FL2VA/Ref2VA hybrid model and the NVFP4 text encoder instead of INT8. It also adds Realism V2 at 0.75 after the SageAttention patch. Cell 3 adds pinned [PM GOAT Director](https://github.com/promptmastery/ComfyUI-PM-GOAT-Director), [H3 Motion Context](https://github.com/NikoDemon80/ComfyUI-H3-Motion-Context) 0.9.3 and [MMH3 Ultimate Upscale](https://github.com/bbaudio-2025/Comfyui-MMH3-UltimateUpscale), plus KJNodes. If SageAttention fails to build, open **PM_GOAT_Director_no_Sage.json** instead.

## Runpod: Singularity V3 on an RTX 5090

New pods include the original Singularity workflows and all four [FAST variants](#singularity-v3-fast). The launcher downloads about **125.5 GiB** of models on an empty volume. Review the [CrispVAE license](https://huggingface.co/indhic-ai/MiniMax-H3-CrispVAE#license) before deploying.

1. In [Runpod Secrets](https://console.runpod.io/user/secrets), set `HF_TOKEN` (Hugging Face read token), `CIVITAI_TOKEN` (Civitai API key) and `COMFY_PASSWORD` (16–64 printable ASCII characters, no surrounding whitespace). For [Look Sheet captions](#h3-look-sheet), set `OPENAI_API_KEY` to your Omniroute key.
2. Open the [Runpod template](https://console.runpod.io/deploy?template=ipijmz3yhk) (**ComfyUI Singularity V3 - RTX 5090**). Select **one RTX 5090** with at least 80 GB host RAM. Set a stop time for this deployment.
3. Keep the **80 GB container disk** for ComfyUI. Mount the **300 GB volume disk** at `/workspace-global` for models. If you attach a global volume instead, it replaces the volume disk. Keep **Set overrides → Volume mount path** at `/workspace-global`. A global volume at `/workspace` breaks installation because it doesn't support the required file permissions.
4. Wait for `ComfyUI ready` in the logs. Open the printed `/open` URL and sign in as `comfy` with `COMFY_PASSWORD`. If a failed login was cached, try a private window.

**Use Workflows, not the stock Image to Video template.** The Runpod install omits the stock FL2VA model. Start with **[H3_GOAT_Realism.json](#minimax-h3-goat-realism)**, or choose a file starting with `H3_Singularity_Image_to_Video`:

- **`H3_Singularity_Image_to_Video.json`** uses one picture, Heun and a 1.5× latent upscale. If the installed ComfyUI starter template has changed, the launcher skips this file. Use [FAST](./workflows/H3_Singularity_Image_to_Video-FAST.json) with LiteCa bypassed and **Use CrispVAE** off for a comparable baseline.
- **[FAST, SELFLIFT-FAST or STEPPE-FAST](#singularity-v3-fast)** use LiteCa and CrispVAE with independent controls.
- **[SELFLIFT-REALISM](#singularity-v3-fast)** starts with those shortcuts off, for clips with fast motion.
- **[STEPPE](./workflows/H3_Singularity_Image_to_Video-STEPPE.json)** saves one clip at twice the draft width, height and frame rate (48 fps).
- **[TAOMATE](./workflows/H3_Singularity_Image_to_Video-TAOMATE.json)** runs two reference-guided steps at the final resolution. It saves a 24 fps clip at 2× size, adjustable up to 3× with **Float (upscale factor)**. If `comfy kitchen attention` is unavailable, bypass **Model Attention Backend** and **Block Sparse Attention** with **Ctrl+B**.

The launcher also installs both Singularity V3 variants, the face workflows, GOAT Realism, GOAT Director, Steppe H3 Video, Look Sheet, PixelEasel GNM Studio and RES4LYF. The volume caches Hugging Face models and compatible SageAttention builds. **Videos and edited workflows are on the container disk, not the model volume.**

<details>
<summary>Rebuild the public template from runpod.py</summary>

Use the NVIDIA Pod image `runpod/pytorch:3.1.0-cu1320-torch2150-ubuntu2404` with the disk layout above. The public template allows CUDA 13.2, 13.4 and 13.5. Expose HTTP port `8188` for ComfyUI. Disable SSH and Jupyter.

Map each secret to its matching environment variable, e.g. `HF_TOKEN` = `{{ RUNPOD_SECRET_HF_TOKEN }}`. **Never paste secret values into a public template.** Set `CUDA_HOME=/usr/local/cuda` and `TORCH_CUDA_ARCH_LIST=12.0` for this GPU.

From a clean checkout of the published commit, run [runpod.py](./runpod.py) with `--check` to test the launcher without deploying, then with `--template` to print the fields. The generated template pins downloads to the checkout's commit; don't deploy a preview from an edited notebook or workflow. If you use RTK, use its `proxy` mode to avoid truncating the output.

1. Paste only the JSON object after **Container Start Command:** into that field. The whole Python file exceeds Runpod's 4,000-character `dockerArgs` limit.
2. Add `H3_CORE`, `H3_SETUP` and `H3_SERVER` as ordinary environment variables. Copy each value after its colon, **including the surrounding double quotes**. These are launcher code, not secrets.
3. Save all four fields together. The command verifies their combined SHA-256 before running the launcher. Regenerate all four whenever the launcher changes.

</details>

## Save your work and shut down

- **Colab:** save your workflows and download clips from `/content/ComfyUI/output/`. Stop the last cell to close the link. Run it again for a new link and password, or choose **Runtime → Disconnect and delete runtime** to release the GPU and erase local files.
- **Runpod:** export edited workflows and download clips from `/workspace/ComfyUI/output/` **before stopping or terminating the pod**. Stopping the pod does not stop storage charges.

<details>
<summary>Optional: connect Claude Code to Colab</summary>

The notebook runs without MCP. To control it from Claude Code, install [uv](https://docs.astral.sh/uv/getting-started/installation/) and Git, open this project in Claude Code, and approve `colab-mcp`. The [project configuration](./.mcp.json) runs [Google’s Colab MCP server](https://github.com/googlecolab/colab-mcp) locally. Use `open_colab_browser_connection` to connect your browser session.

</details>

[colab]: https://colab.research.google.com/github/sruckh/ComfyUI-Colab/blob/main/ComfyUI-Colab.ipynb
