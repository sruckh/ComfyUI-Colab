# ComfyUI on Google Colab

Run ComfyUI on a Colab GPU and open it in your browser. **Run all** installs the latest stable ComfyUI release, Manager, and their dependencies, then creates a password-protected Cloudflare link.

[![Open the ComfyUI notebook in Google Colab](./assets/readme/open-colab.svg)][colab]

## Start a session

1. [Open the notebook in Google Colab][colab] and sign in to Google if prompted. No upload is needed.
2. Under **Runtime → Change runtime type**, select an NVIDIA GPU. The notebook requests an A100 and High-RAM, but you can use another [available Colab GPU](https://research.google.com/colaboratory/faq.html).
3. Choose **Runtime → Run all**. The last cell checks that ComfyUI is using CUDA, Manager is responding, and the public link blocks anonymous access.
4. Click **Open ComfyUI** in that cell. Sign in as `comfy` with the password shown there. **Keep the cell running and its output private.**

Use the Colab button for the latest notebook, or choose **File → Save a copy in Drive** to keep your own edits.

## Load a model

Model weights aren’t included. Install a model through **Manager**, or use Colab’s **Files** pane to upload a trusted `.safetensors` checkpoint to `/content/ComfyUI/models/checkpoints/`. Refresh ComfyUI and select it in **Load Checkpoint**.

## Save your work and shut down

Save your workflows and download the files you want from `/content/ComfyUI/output/`. **Deleting the runtime erases its local files**, including models and custom nodes.

Stop the last cell to close the link. Run it again for a new link and password, or choose **Runtime → Disconnect and delete runtime** to release the GPU.

<details>
<summary>Optional: connect Claude Code to Colab</summary>

The notebook runs without MCP. To control it from Claude Code, install [uv](https://docs.astral.sh/uv/getting-started/installation/) and Git, open this project in Claude Code, and approve `colab-mcp`. The [project configuration](./.mcp.json) runs [Google’s Colab MCP server](https://github.com/googlecolab/colab-mcp) locally. Use `open_colab_browser_connection` to connect your browser session.

</details>

[colab]: https://colab.research.google.com/github/sruckh/ComfyUI-Colab/blob/main/ComfyUI-Colab.ipynb
