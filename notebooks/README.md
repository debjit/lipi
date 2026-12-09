# 🌐 Lipi Free Cloud GPU Notebooks

<p align="center">
  <a href="https://lipi.debjit.in"><b>Official Website</b></a> ·
  <a href="https://github.com/debjit/lipi"><b>GitHub Repository</b></a> ·
  <a href="https://lipi.debjit.in#download"><b>Download Lipi</b></a>
</p>

Host your own state-of-the-art, private **Speech Recognition (ASR)** and **AI Writing Assistant (LLM)** backends for [**Lipi (lipi.debjit.in)**](https://lipi.debjit.in) using free cloud GPUs from **Kaggle** and **Google Colab**.

Both notebooks run an **OpenAI-compatible FastAPI server** and expose it to the internet securely via **Cloudflare Tunnel** (with both zero-setup free Quick Tunnels and custom domain named tunnels supported).

---

## 📊 Comparison & Resource Guide

| Feature | Kaggle Dual-GPU Notebook | Google Colab Notebook |
| :--- | :--- | :--- |
| **Notebook File** | [`kaggle_whisper_llm_dual_gpu.ipynb`](./kaggle_whisper_llm_dual_gpu.ipynb) | [`colab_lipi_ai_service.ipynb`](./colab_lipi_ai_service.ipynb) |
| **Free Quota** | **30 hours / week** | Dynamic free tier (~12-24h active sessions) |
| **GPU Hardware** | **2x NVIDIA Tesla T4** (32 GB total VRAM) | **1x NVIDIA Tesla T4** (15 GB total VRAM) |
| **Speech Engine** | **Whisper Quantized Q8 Turbo V3** (`ggml-large-v3-turbo-q8_0.bin`) via `whisper.cpp` CUDA | **Whisper Quantized Q8 Turbo V3** (`ggml-large-v3-turbo-q8_0.bin`) via `whisper.cpp` CUDA |
| **LLM Engine** | **`unsloth/DeepSeek-R1-Distill-Qwen-14B-bnb-4bit`** on GPU 1 | **`LiquidAI/LFM3-1.7B` (`LFM3-1.7B-Q8_0.gguf` via `llama.cpp` CUDA)** |
| **VRAM Footprint** | GPU 0: ~850 MB / 16 GB<br>GPU 1: ~9.0 GB / 16 GB | **Combined: ~3.5 GB / 15 GB** (Ultra-Lightweight!) |
| **Context Window** | 32K–128K tokens | **256K tokens** (Ultra-long context) |
| **Thinking Mode** | Automatic `<think>` stripping for clean text | Automatic `<think>` stripping for clean text |
| **Tunneling** | Cloudflare Quick Tunnel (`*.trycloudflare.com`) or Token | Cloudflare Quick Tunnel (`*.trycloudflare.com`) or Token |
| **Security** | Bearer Token (`API_KEY`) | Bearer Token (`API_KEY`) |
| **OpenAI Routes** | `/v1/audio/transcriptions`, `/v1/chat/completions` | `/v1/audio/transcriptions`, `/v1/chat/completions` |

---

## 🚀 Option 1: Kaggle Dual-GPU (Whisper Q8 Turbo V3 + DeepSeek-R1-Distill-14B)

Kaggle provides **30 hours per week** of free GPU compute with **2x Tesla T4 GPUs (32 GB total VRAM)**!

This allows running a massive **14-billion parameter reasoning model** alongside Whisper Quantized Q8 Turbo V3 with zero resource competition:
- **GPU 0 (`cuda:0`):** `whisper.cpp` with **Whisper Quantized Q8 Turbo V3** (`ggml-large-v3-turbo-q8_0.bin`, ~845 MB download, ~850 MB VRAM) for native CUDA-accelerated multilingual transcription with zero python overhead.
- **GPU 1 (`cuda:1`):** `unsloth/DeepSeek-R1-Distill-Qwen-14B-bnb-4bit` (pre-quantized 14B reasoning model, ~8.5 GB download, ~9.0 GB VRAM), providing deep logical reasoning, flawless grammar correction, tone adjustment, and meeting synthesis.
- **Clean Dictation Output:** Strips internal `<think>...</think>` traces so Lipi receives direct, clean polished text into your active app.

### Instructions:
1. Go to [kaggle.com](https://www.kaggle.com) and log in.
2. Click **Create** ➔ **New Notebook**.
3. In the notebook menu, go to **File** ➔ **Import Notebook** ➔ Upload [`kaggle_whisper_llm_dual_gpu.ipynb`](./kaggle_whisper_llm_dual_gpu.ipynb).
4. In the right-hand sidebar (**Notebook options**):
   - **Accelerator:** Select **GPU T4 x 2** *(Crucial for dual GPUs)*.
   - **Internet:** Toggle to **Internet ON** *(Required to download models and establish tunnel)*.
5. In **Step 2 (Configuration)**, set:
   - `API_KEY`: Secret key to protect your API (e.g. `lipi-secret-key-123`).
   - `CLOUDFLARE_TUNNEL_TOKEN`: Leave empty `""` for instant free quick tunnel, or paste your Cloudflare Zero Trust token.
6. Click **Run All** (or run cells sequentially).
7. Copy your live public URL from Step 6 (e.g. `https://xxxx.trycloudflare.com`).

> 💡 **Kaggle Pro-Tip (0-Second Instant Start):**
> Once compiled, Step 3 exports `whisper-server` and `ggml-large-v3-turbo-q8_0.bin` to `/kaggle/working/whisper_export`.
> 1. Click **Save Version** (top right) ➔ select **Quick Save**.
> 2. On your saved notebook page under **Output**, click **+ New Model** (or **+ New Dataset**) next to `whisper_export`, name it `lipi-whisper-cuda`.
> 3. In any future notebook, click **+ Add Input** in the sidebar ➔ select `lipi-whisper-cuda`.
> 4. The notebook will detect the model automatically and start in **0 seconds**, bypassing all compilation & downloading!

---

## ⚡ Option 2: Google Colab (Liquid AI LFM3 + Whisper Q8 Turbo V3)

Google Colab provides a single Tesla T4 GPU with ~15 GB VRAM.

This notebook pairs Whisper Quantized Q8 Turbo V3 with **Liquid AI's latest LFM3 (`LiquidAI/LFM3-1.7B`)** running natively via **`llama.cpp` CUDA (`LFM3-1.7B-Q8_0.gguf`)**:
- **Tri-Hybrid Architecture:** Combines gated short convolutions, sliding-window attention, and global attention (~80 tok/s on Tesla T4).
- **256K Context Window:** Enables processing lengthy meeting transcripts and extended notes.
- **Fast Parallel Setup (~40–60s cold start):** Downloads prebuilt CUDA `whisper-server`, `llama-server`, models, and `cloudflared` concurrently with zero compilation (or set `USE_GDRIVE_CACHE = True` for ~20s repeat startups).
- **Ultra-Lightweight Footprint:** LFM3 Q8 GGUF uses ~2.0 GB VRAM; combined with Whisper Quantized Q8 Turbo V3 (~1.3 GB), the entire service runs in **~3.5 GB VRAM**, leaving **over 11 GB buffer** on Colab's T4 GPU.

### Instructions:
1. Open Google Colab at [colab.research.google.com](https://colab.research.google.com).
2. Go to **File** ➔ **Upload notebook** ➔ Select [`colab_lipi_ai_service.ipynb`](./colab_lipi_ai_service.ipynb).
3. In the top menu, go to **Runtime** ➔ **Change runtime type** ➔ Select **T4 GPU**.
4. Set `API_KEY` and optional `CLOUDFLARE_TUNNEL_TOKEN`.
5. Click **Runtime** ➔ **Run all**.
6. Run the **Keep-Alive** cell (Step 8) to prevent Colab from disconnecting during idle periods.

---

## 🔒 Cloudflare Tunnel Options

Both notebooks support two tunneling modes:

### 1. Free Quick Tunnel (Zero Setup - Default)
- Leave `CLOUDFLARE_TUNNEL_TOKEN = ""` empty.
- Automatically launches `cloudflared` pointing to `http://127.0.0.1:8000`.
- Provides an instant public HTTPS URL: `https://[random-name].trycloudflare.com`.
- **No credit card, no account, and no sign-up required!**

### 2. Persistent Custom Domain (Named Tunnel)
If you want a fixed domain (e.g. `https://lipi.yourdomain.com`):
1. Sign in to [Cloudflare Zero Trust Dashboard](https://one.dash.cloudflare.com/).
2. Go to **Networks** ➔ **Tunnels** ➔ **Create a tunnel**.
3. Name your tunnel and copy the token after `--token`.
4. Paste it into the notebook: `CLOUDFLARE_TUNNEL_TOKEN = "eyJh..."`.
5. Map the hostname to `HTTP` on `localhost:8000`.

---

## 🛠️ How to Connect Lipi Desktop App

Once your notebook tunnel is active, enter the credentials into Lipi:

### 1. Speech Recognition (Whisper ASR)
- Open Lipi ➔ **Settings** ➔ **Speech Recognition** tab.
- Set **Engine** to **Remote API**.
- **Endpoint URL:** `https://<your-tunnel-url>/v1` (or `https://<your-tunnel-url>/v1/audio/transcriptions`)
- **Model:** `whisper-large-v3-turbo`
- **API Key:** Paste your `API_KEY` (e.g. `lipi-secret-key-123`).

### 2. AI Post-Processing (LLM Polish & Meeting Notes)
- Open Lipi ➔ **Settings** ➔ **AI Post-Processing** tab.
- Under **Providers**, click **Add Provider** or edit your custom server:
  - **Base URL:** `https://<your-tunnel-url>/v1`
  - **Model:**
    - Kaggle: `deepseek-ai/DeepSeek-R1-Distill-Qwen-14B`
    - Colab: `LiquidAI/LFM3-1.7B`
  - **API Key:** Paste your `API_KEY` (e.g. `lipi-secret-key-123`).

---

## 📡 API Reference & Testing (cURL)

### 1. Test Audio Transcription
```bash
curl -X POST "https://<your-tunnel-url>/v1/audio/transcriptions" \
  -H "Authorization: Bearer <YOUR_API_KEY>" \
  -F "file=@recording.wav" \
  -F "model=whisper-large-v3-turbo"
```

### 2. Test LLM Chat Completion
```bash
curl -X POST "https://<your-tunnel-url>/v1/chat/completions" \
  -H "Authorization: Bearer <YOUR_API_KEY>" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "default-llm",
    "messages": [
      {"role": "system", "content": "You are Lipi AI assistant. Fix grammar."},
      {"role": "user", "content": "she dont like going to store"}
    ]
  }'
```
