import json
import os

def md_cell(source_lines):
    if isinstance(source_lines, str):
        source_lines = [line + "\n" for line in source_lines.split("\n")]
        if source_lines and source_lines[-1] == "\n":
            source_lines.pop()
    return {
        "cell_type": "markdown",
        "metadata": {},
        "source": source_lines
    }

def code_cell(source_lines):
    if isinstance(source_lines, str):
        source_lines = [line + "\n" for line in source_lines.split("\n")]
        if source_lines and source_lines[-1] == "\n":
            source_lines.pop()
    return {
        "cell_type": "code",
        "execution_count": None,
        "metadata": {},
        "outputs": [],
        "source": source_lines
    }

def make_notebook(cells):
    return {
        "cells": cells,
        "metadata": {
            "accelerator": "GPU",
            "colab": {
                "provenance": []
            },
            "kernelspec": {
                "display_name": "Python 3",
                "language": "python",
                "name": "python3"
            },
            "language_info": {
                "name": "python",
                "version": "3.10"
            }
        },
        "nbformat": 4,
        "nbformat_minor": 4
    }

# ==============================================================================
# 1. KAGGLE DUAL-GPU NOTEBOOK (Whisper Quantized Q8 Turbo V3 + DeepSeek-R1-14B 4-Bit)
# ==============================================================================

kaggle_cells = [
    md_cell("""# 🎙️ Lipi AI Dual-GPU Server (Kaggle Edition)
### Run Whisper Quantized Q8 Turbo V3 (GPU 0) + DeepSeek-R1-Distill-14B 4-Bit (GPU 1) with Kaggle's 30h/week Free GPU!

[**Website: lipi.debjit.in**](https://lipi.debjit.in) · [**GitHub: debjit/lipi**](https://github.com/debjit/lipi) · [**Download Lipi**](https://lipi.debjit.in#download)

This notebook hosts an **OpenAI-compatible AI speech and reasoning backend** for [**Lipi (lipi.debjit.in)**](https://lipi.debjit.in) on Kaggle utilizing its **2x NVIDIA Tesla T4 GPUs (32 GB total VRAM)**:
- **GPU 0 (`cuda:0` / ~16 GB VRAM):** Serves **Whisper Quantized Q8 Turbo V3** (`ggml-large-v3-turbo-q8_0.bin`) powered natively by `whisper.cpp` with CUDA. Near Large-v3 accuracy, tiny 845 MB footprint, ultra-low latency, and no python overhead!
- **GPU 1 (`cuda:1` / ~16 GB VRAM):** Serves **`unsloth/DeepSeek-R1-Distill-Qwen-14B-bnb-4bit`** in **4-bit NF4 precision** (~9 GB VRAM) for state-of-the-art reasoning, grammar polish, meeting synthesis, and tone transformation.
- **Unified FastAPI Server (Port 8000):** Standard OpenAI endpoints (`/v1/audio/transcriptions`, `/v1/chat/completions`, `/v1/models`).
- **Cloudflare Tunneling:** Instant public HTTPS access with **no account or token required** (free Quick Tunnel) or your persistent custom domain with a **Cloudflare Tunnel Token**.
- **Bearer Token Security:** Protect your endpoints with an `API_KEY`.
- **Reasoning Clean Mode:** Automatically separates internal `<think>` reasoning traces from the final output so Lipi pastes clean, polished text.

---
> ⚠️ **KAGGLE SETUP REQUIREMENT:**
> In Kaggle's right-hand sidebar under **Notebook options**:
> 1. Set **ACCELERATOR** to **GPU T4 x 2** (Dual T4).
> 2. Turn **INTERNET** to **Internet ON** (Required to download models and establish the tunnel).
---"""),

    md_cell("""## Step 1: Verify Hardware & Dual GPUs
Verify that Kaggle has allocated 2x NVIDIA Tesla T4 GPUs (`cuda:0` and `cuda:1`)."""),

    code_cell("""import os
import torch

print(f"PyTorch version: {torch.__version__}")
cuda_available = torch.cuda.is_available()
device_count = torch.cuda.device_count()

print(f"CUDA Available: {cuda_available}")
print(f"GPU Count: {device_count}")

if not cuda_available or device_count == 0:
    print("❌ ERROR: No GPU detected! Please change Kaggle Accelerator to 'GPU T4 x 2'.")
elif device_count == 1:
    print(f"⚠️ Warning: Only 1 GPU detected ({torch.cuda.get_device_name(0)}).")
    print("   For peak dual-model performance, select 'GPU T4 x 2' in Kaggle settings.")
    print("   The server will fall back to running both models on GPU 0.")
else:
    for i in range(device_count):
        prop = torch.cuda.get_device_properties(i)
        vram_gb = prop.total_memory / (1024**3)
        print(f"✅ GPU {i}: {prop.name} | Total VRAM: {vram_gb:.2f} GB")
    print("🚀 Perfect! 2 GPUs detected. Whisper Q8 will run on GPU 0, 14B Quantized LLM on GPU 1.")"""),

    md_cell("""## Step 2: Configuration
Configure your models, security API key, and Cloudflare tunnel options."""),

    code_cell("""# ==============================================================================
# CONFIGURATION SETTINGS
# ==============================================================================

# 1. API Security Key: Protect your server from unauthorized public requests.
#    Enter your secret key or keep the default. Set to "" to disable authentication.
API_KEY = "lipi-secret-key-123"

# 2. Cloudflare Tunnel Token (OPTIONAL):
#    - If left EMPTY (""), a FREE Cloudflare Quick Tunnel (*.trycloudflare.com)
#      will be generated automatically (NO signup or account required!).
#    - If you have a Cloudflare Zero Trust Tunnel Token, paste it here for a custom domain.
CLOUDFLARE_TUNNEL_TOKEN = ""

# 3. Whisper Model (Runs on GPU 0):
#    Whisper Quantized Q8 Turbo V3 (~845 MB) powered by whisper.cpp with CUDA.
#    Near Large-v3 quality, fast, and only ~850 MB VRAM!
WHISPER_MODEL = "turbo_q8"

# 4. Capable Quantized LLM (Runs on GPU 1, 16GB VRAM):
#    Options:
#    - "unsloth/DeepSeek-R1-Distill-Qwen-14B-bnb-4bit" (RECOMMENDED: Pre-quantized 14B, only ~8.5GB download, fits in ~9GB VRAM!)
#    - "unsloth/DeepSeek-R1-Distill-Llama-8B-bnb-4bit" (8B reasoning model, ~4.9GB download, fits in ~5.5GB VRAM!)
#    - "mistralai/Mistral-Nemo-Instruct-2407"          (12B general model, 128k context, ~7.5GB VRAM in 4-bit)
LLM_MODEL = "unsloth/DeepSeek-R1-Distill-Qwen-14B-bnb-4bit"

# 5. Enable 4-Bit NF4 Quantization (bitsandbytes):
#    (Automatically applied for unquantized models; pre-quantized models load directly)
QUANTIZATION_4BIT = True

# 6. Clean Thinking Tags:
#    DeepSeek-R1 outputs <think>...</think> reasoning traces.
#    When True, strips internal reasoning so Lipi pastes the final polished text directly.
STRIP_THINKING_TAGS = True

# 7. Server Ports
PORT = 8000
WHISPER_PORT = 8001

# 8. Optional: Precompiled Binary or Custom Download URL
#    - If you attached a Kaggle Model / Dataset with 'whisper-server', it is detected automatically!
#    - Or paste a direct download URL to fetch the binary in seconds.
PRECOMPILED_WHISPER_URL = ""

print("Configuration saved!")
print(f"• Whisper:  {WHISPER_MODEL} (whisper.cpp CUDA) -> GPU 0")
print(f"• LLM:      {LLM_MODEL} (4-bit NF4) -> GPU 1")
print(f"• API Key:  {'[Configured]' if API_KEY else '[Disabled - Public Access]'}")
print(f"• Thinking: {'Stripping <think> tags for clean dictation' if STRIP_THINKING_TAGS else 'Preserving reasoning'}")
print(f"• Prebuilt: {'[Configured URL]' if PRECOMPILED_WHISPER_URL else '[Auto-Detect Kaggle Model / Fast Build]'}")
print(f"• Tunnel:   {'Custom Cloudflare Token' if CLOUDFLARE_TUNNEL_TOKEN else 'Free Quick Tunnel (trycloudflare.com)'}")"""),

    md_cell("""## Step 3: Setup whisper.cpp & Download Q8 Model
Supports **instant reuse via Kaggle Models / Datasets** (0 seconds build!), pre-compiled binary download, or fast local CUDA compilation with FlashAttention disabled."""),

    code_cell("""import subprocess
import shutil
import glob
import sys
import os

print("📦 Installing Python dependencies...")
packages = [
    "fastapi>=0.100.0",
    "uvicorn[standard]>=0.23.0",
    "python-multipart>=0.0.6",
    "torch",
    "transformers>=4.48.0",
    "accelerate>=0.28.0",
    "bitsandbytes>=0.43.0",
    "requests",
    "pydantic"
]
subprocess.run([sys.executable, "-m", "pip", "install", "-q"] + packages, check=True)
print("✅ Python dependencies installed!")

# -------------------------------------------------------------------------
# 1. Obtain whisper-server binary (Kaggle Model/Dataset -> URL -> Fast Build)
# -------------------------------------------------------------------------
built_bin = None

# A. Auto-detect from attached Kaggle Model or Dataset (/kaggle/input/**/whisper-server)
input_servers = glob.glob("/kaggle/input/**/whisper-server", recursive=True)
if input_servers:
    candidate = input_servers[0]
    print(f"⚡ Found pre-existing whisper-server in Kaggle Model/Dataset: {candidate}")
    local_bin = "/kaggle/working/whisper-server"
    if not os.path.exists(local_bin):
        shutil.copy(candidate, local_bin)
    os.chmod(local_bin, 0o755)
    built_bin = local_bin
    print("🚀 Using attached Kaggle Model/Dataset binary! 0 seconds compilation needed!")

# B. Download pre-compiled binary if URL provided
if not built_bin and globals().get("PRECOMPILED_WHISPER_URL"):
    url = globals()["PRECOMPILED_WHISPER_URL"].strip()
    if url:
        print(f"📥 Downloading pre-compiled whisper-server from: {url}")
        local_bin = "/kaggle/working/whisper-server"
        try:
            subprocess.run(f"curl -fsSL '{url}' -o {local_bin} && chmod +x {local_bin}", shell=True, check=True)
            built_bin = local_bin
            print("✅ Pre-compiled whisper-server downloaded successfully!")
        except Exception as e:
            print(f"⚠️ Download failed ({e}), falling back to building from source...")

# C. Check existing local working paths
if not built_bin:
    whisper_bins = [
        "/kaggle/working/whisper-server",
        "whisper.cpp/build/bin/whisper-server",
        "whisper.cpp/build/bin/server",
        "whisper.cpp/server"
    ]
    built_bin = next((b for b in whisper_bins if os.path.exists(b)), None)

# D1. Fast prebuilt CUDA binary from official whisper.cpp GHCR image (~11s vs slow source build)
if not built_bin:
    print("⚡ Trying official prebuilt whisper-server (CUDA) from ghcr.io/ggml-org/whisper.cpp:main-cuda...")
    try:
        import urllib.request
        import json as _json
        tok_req = urllib.request.Request("https://ghcr.io/token?scope=repository:ggml-org/whisper.cpp:pull")
        token = _json.loads(urllib.request.urlopen(tok_req, timeout=15).read().decode())["token"]
        idx_req = urllib.request.Request(
            "https://ghcr.io/v2/ggml-org/whisper.cpp/manifests/main-cuda",
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/vnd.oci.image.index.v1+json, application/vnd.docker.distribution.manifest.list.v2+json"
            }
        )
        idx_data = _json.loads(urllib.request.urlopen(idx_req, timeout=15).read().decode())
        amd_digest = next(
            m["digest"] for m in idx_data.get("manifests", [])
            if m.get("platform", {}).get("architecture") == "amd64" and m.get("platform", {}).get("os") == "linux"
        )
        mf_req = urllib.request.Request(
            f"https://ghcr.io/v2/ggml-org/whisper.cpp/manifests/{amd_digest}",
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/vnd.oci.image.manifest.v1+json, application/vnd.docker.distribution.manifest.v2+json"
            }
        )
        mf_data = _json.loads(urllib.request.urlopen(mf_req, timeout=15).read().decode())
        candidate_layers = [l for l in reversed(mf_data.get("layers", [])) if 20 * 1024 * 1024 < l.get("size", 0) < 700 * 1024 * 1024]
        prebuilt_dir = "/kaggle/working/whisper_prebuilt"
        shutil.rmtree(prebuilt_dir, ignore_errors=True)
        os.makedirs(prebuilt_dir, exist_ok=True)
        for layer in candidate_layers:
            blob_url = f"https://ghcr.io/v2/ggml-org/whisper.cpp/blobs/{layer['digest']}"
            tar_path = "/tmp/whisper_layer.tar.gz"
            subprocess.run(["curl", "-fsSL", "-H", f"Authorization: Bearer {token}", blob_url, "-o", tar_path], check=True)
            subprocess.run(["tar", "-xzf", tar_path, "-C", prebuilt_dir], check=True)
            if os.path.exists(tar_path):
                os.remove(tar_path)
            found = glob.glob(f"{prebuilt_dir}/**/whisper-server", recursive=True)
            if found:
                src_dir = os.path.dirname(found[0])
                test_env = os.environ.copy()
                test_env["LD_LIBRARY_PATH"] = f"{src_dir}:{test_env.get('LD_LIBRARY_PATH', '')}"
                chk = subprocess.run([found[0], "--help"], env=test_env, capture_output=True)
                if chk.returncode == 0:
                    for so_file in glob.glob(f"{src_dir}/*.so*"):
                        shutil.copy2(so_file, "/usr/local/lib/")
                    subprocess.run(["ldconfig"], check=False)
                    os.makedirs("/kaggle/working", exist_ok=True)
                    shutil.copy2(found[0], "/kaggle/working/whisper-server")
                    os.chmod("/kaggle/working/whisper-server", 0o755)
                    built_bin = "/kaggle/working/whisper-server"
                    print(f"✅ Prebuilt CUDA whisper-server ready at {built_bin}!")
                    break
        if not built_bin:
            shutil.rmtree(prebuilt_dir, ignore_errors=True)
    except Exception as e:
        print(f"⚠️ Prebuilt GHCR whisper-server unavailable ({e}), falling back to source build...")

# D2. Build from source if not found (skips FlashAttention to avoid heavy compilation & OOM)
if not built_bin:
    print("🔨 Compiling whisper.cpp with CUDA support for Q8 Turbo V3...")
    if not os.path.exists("whisper.cpp"):
        subprocess.run("git clone --depth 1 https://github.com/ggml-org/whisper.cpp.git", shell=True, check=True)

    # Clean any stale/corrupted CMake build directory from previous attempts
    shutil.rmtree("whisper.cpp/build", ignore_errors=True)

    build_env = os.environ.copy()
    cuda_stubs = "/usr/local/cuda/lib64/stubs"
    if os.path.exists(cuda_stubs):
        build_env["LD_LIBRARY_PATH"] = cuda_stubs + ":" + build_env.get("LD_LIBRARY_PATH", "")

    arch_flag = ""
    try:
        import torch
        if torch.cuda.is_available():
            major, minor = torch.cuda.get_device_capability(0)
            arch_flag = f"-DCMAKE_CUDA_ARCHITECTURES={major}{minor}"
    except Exception:
        pass

    # -DGGML_CUDA_NO_VMM=1: resolves 'CUDA::cuda_driver not found' error
    # -DGGML_CUDA_FA=OFF: completely disables FlashAttention kernels (skips fattn-tile, fattn-vec), cutting build time & avoiding OOM
    # -j 2: limits parallel nvcc workers to 2 to prevent Kaggle RAM exhaustion
    cmake_cmd = f"cd whisper.cpp && cmake -B build -DGGML_CUDA=1 -DGGML_CUDA_NO_VMM=1 -DGGML_CUDA_FA=OFF {arch_flag} && cmake --build build --config Release -j 2 --target whisper-server"
    res = subprocess.run(cmake_cmd, shell=True, env=build_env)

    if res.returncode != 0:
        print("⚠️ CMake target whisper-server had an issue, trying fallback build with make...")
        make_cmd = "cd whisper.cpp && make GGML_CUDA=1 GGML_CUDA_NO_VMM=1 GGML_CUDA_FA=OFF server -j 2"
        subprocess.run(make_cmd, shell=True, env=build_env, check=True)

    local_candidates = [
        "whisper.cpp/build/bin/whisper-server",
        "whisper.cpp/build/bin/server",
        "whisper.cpp/server"
    ]
    built_bin = next((b for b in local_candidates if os.path.exists(b)), None)
    if built_bin:
        os.makedirs("/kaggle/working", exist_ok=True)
        shutil.copy(built_bin, "/kaggle/working/whisper-server")
        os.chmod("/kaggle/working/whisper-server", 0o755)
        built_bin = "/kaggle/working/whisper-server"
        print(f"✅ whisper-server binary successfully compiled at {built_bin}!")
    else:
        raise RuntimeError("Failed to build whisper-server binary with CUDA!")
else:
    print(f"✅ whisper-server binary ready at {built_bin}.")

# -------------------------------------------------------------------------
# 2. Setup Whisper Quantized Q8 Turbo V3 model (~845 MB)
# -------------------------------------------------------------------------
os.makedirs("models", exist_ok=True)
q8_model_file = "models/ggml-large-v3-turbo-q8_0.bin"

# Check if Q8 model is attached via Kaggle Model or Dataset
input_models = glob.glob("/kaggle/input/**/ggml-large-v3-turbo-q8_0.bin", recursive=True)
if input_models and not os.path.exists(q8_model_file):
    print(f"⚡ Found Q8 model in Kaggle Model/Dataset: {input_models[0]}")
    try:
        os.symlink(input_models[0], q8_model_file)
        print("🚀 Using attached Q8 model! 0 download time needed!")
    except Exception:
        shutil.copy(input_models[0], q8_model_file)

if not os.path.exists(q8_model_file):
    print("📥 Downloading Whisper Quantized Q8 Turbo V3 (ggml-large-v3-turbo-q8_0.bin, ~845 MB)...")
    model_url = "https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-large-v3-turbo-q8_0.bin"
    subprocess.run(f"curl -fsSL '{model_url}' -o {q8_model_file}", shell=True, check=True)
    print("✅ Whisper Quantized Q8 Turbo V3 model downloaded!")
else:
    print("✅ Whisper Quantized Q8 Turbo V3 model ready.")

# -------------------------------------------------------------------------
# 3. Export Bundle for Kaggle Model / Dataset (One-Time Creation)
# -------------------------------------------------------------------------
export_dir = "/kaggle/working/whisper_export"
os.makedirs(export_dir, exist_ok=True)
if os.path.exists(built_bin) and not os.path.exists(f"{export_dir}/whisper-server"):
    shutil.copy(built_bin, f"{export_dir}/whisper-server")
if os.path.exists(q8_model_file) and not os.path.exists(f"{export_dir}/ggml-large-v3-turbo-q8_0.bin"):
    try:
        shutil.copy(q8_model_file, f"{export_dir}/ggml-large-v3-turbo-q8_0.bin")
    except Exception:
        pass

print("📦 Kaggle Model Export bundle ready at: /kaggle/working/whisper_export")

# -------------------------------------------------------------------------
# 4. Download cloudflared for Linux x86_64
# -------------------------------------------------------------------------
if not shutil.which("cloudflared"):
    print("📥 Downloading cloudflared binary...")
    cmd = "curl -fsSL https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64 -o /usr/local/bin/cloudflared && chmod +x /usr/local/bin/cloudflared"
    subprocess.run(cmd, shell=True, check=True)
    print("✅ cloudflared binary installed successfully!")
else:
    print("✅ cloudflared is already installed!")"""),

    md_cell("""### 💡 Kaggle Pro-Tip: How to Create a Kaggle Model Once & Reuse It Forever (0s Wait)
You can save the compiled binary and model as a **Kaggle Model** or **Dataset** so every future notebook starts in **0 seconds**:
1. Click **Save Version** (top right of Kaggle) ➔ choose **Quick Save**.
2. Once saved, open the saved notebook viewer ➔ scroll to the **Output** section.
3. Next to the `whisper_export` folder, click **+ New Model** (or **+ New Dataset**).
4. Give it a name like `whisper-cuda-server`.
5. In any future notebook, just click **+ Add Input** in the right sidebar ➔ search `whisper-cuda-server` ➔ click **Add**.
6. Step 3 will automatically detect it and skip compilation & downloading completely!"""),

    md_cell("""## Step 4: Generate Dual-GPU Server Script (`server.py`)
Creates the FastAPI server with:
- `whisper-server` lifecycle management for **Whisper Quantized Q8 Turbo V3** on GPU 0
- `POST /v1/audio/transcriptions` (OpenAI format, audio converted via ffmpeg, Q8 inference on GPU 0)
- `POST /v1/chat/completions` (OpenAI format, 14B Quantized LLM on GPU 1)
- Automatic extraction of clean output from `<think>` reasoning blocks
- `GET /v1/models` (OpenAI model listing)
- `GET /health` (GPU VRAM stats and health status)
- CORS Middleware enabled for all origins
- Bearer token authentication."""),

    code_cell("""server_code = f'''# Dual-GPU FastAPI Server for Lipi (Whisper Q8 Turbo V3 + DeepSeek-R1-14B)
import os
import sys
import time
import json
import uuid
import glob
import tempfile
import threading
import subprocess
import requests
import torch
from typing import Optional, List
from fastapi import FastAPI, UploadFile, File, Form, Header, HTTPException, Depends
from fastapi.responses import JSONResponse, PlainTextResponse, StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn

API_KEY = "{API_KEY}"
WHISPER_MODEL_NAME = "{WHISPER_MODEL}"
LLM_MODEL_NAME = "{LLM_MODEL}"
QUANTIZATION_4BIT = {QUANTIZATION_4BIT}
STRIP_THINKING_TAGS = {STRIP_THINKING_TAGS}
PORT = {PORT}
WHISPER_PORT = {WHISPER_PORT}

app = FastAPI(title="Lipi AI Dual-GPU Server", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def verify_api_key(authorization: Optional[str] = Header(None)):
    if not API_KEY:
        return True
    if not authorization:
        raise HTTPException(status_code=401, detail="Missing Authorization header")
    scheme, _, token = authorization.partition(" ")
    if scheme.lower() != "bearer" or token.strip() != API_KEY:
        raise HTTPException(status_code=401, detail="Invalid API Key")
    return True

device_count = torch.cuda.device_count() if torch.cuda.is_available() else 0
whisper_device_idx = 0 if device_count > 0 else "cpu"
llm_device_str = "cuda:1" if device_count > 1 else ("cuda:0" if device_count > 0 else "cpu")

print(f"=== Initializing Dual Models ===")
print(f"-> Whisper Target: GPU {{whisper_device_idx}} (Whisper Quantized Q8 Turbo V3)")
print(f"-> LLM Target:     {{llm_device_str}} (4-bit: {{QUANTIZATION_4BIT}})")

# ---------------------------------------------------------
# 1. Start whisper.cpp native server for Q8 Turbo V3 on GPU 0
# ---------------------------------------------------------
found_input_servers = glob.glob("/kaggle/input/**/whisper-server", recursive=True)
whisper_candidates = found_input_servers + [
    "/kaggle/working/whisper-server",
    "whisper-server",
    "whisper.cpp/build/bin/whisper-server",
    "whisper.cpp/build/bin/server",
    "whisper.cpp/server"
]
whisper_bin = "whisper-server"
for c in whisper_candidates:
    if os.path.exists(c):
        whisper_bin = c
        break

found_input_models = glob.glob("/kaggle/input/**/ggml-large-v3-turbo-q8_0.bin", recursive=True)
model_candidates = found_input_models + [
    "models/ggml-large-v3-turbo-q8_0.bin"
]
model_path = "models/ggml-large-v3-turbo-q8_0.bin"
for m in model_candidates:
    if os.path.exists(m):
        model_path = m
        break

def start_whisper_server():
    try:
        r = requests.get(f"http://127.0.0.1:{{WHISPER_PORT}}/", timeout=1)
        print("whisper-server is already running.")
        return
    except Exception:
        pass

    if not os.path.exists(whisper_bin) or not os.path.exists(model_path):
        print(f"⚠️ Warning: {{whisper_bin}} or {{model_path}} not found!")
        return

    print(f"Launching whisper-server with Q8 Turbo V3 on GPU {{whisper_device_idx}}...")
    env = os.environ.copy()
    if whisper_device_idx != "cpu":
        env["CUDA_VISIBLE_DEVICES"] = str(whisper_device_idx)

    cmd = [
        whisper_bin,
        "-m", model_path,
        "--host", "127.0.0.1",
        "--port", str(WHISPER_PORT),
        "-l", "auto"
    ]
    subprocess.Popen(cmd, env=env, stdout=open("/tmp/whisper.log", "w"), stderr=subprocess.STDOUT)

    for _ in range(30):
        time.sleep(1)
        try:
            requests.get(f"http://127.0.0.1:{{WHISPER_PORT}}/", timeout=1)
            print("✅ whisper-server (Q8 Turbo V3) online and healthy on port", WHISPER_PORT)
            break
        except Exception:
            pass

start_whisper_server()

# ---------------------------------------------------------
# 2. Load 14B Quantized LLM on GPU 1
# ---------------------------------------------------------
is_prequantized = any(x in LLM_MODEL_NAME.lower() for x in ["bnb-4bit", "4bit", "awq", "gptq"])
print(f"Loading LLM model: {{LLM_MODEL_NAME}} on {{llm_device_str}} (Pre-quantized: {{is_prequantized}})...")
from transformers import AutoModelForCausalLM, AutoTokenizer, TextIteratorStreamer

tokenizer = AutoTokenizer.from_pretrained(LLM_MODEL_NAME, trust_remote_code=True)
if tokenizer.pad_token_id is None:
    tokenizer.pad_token_id = tokenizer.eos_token_id

load_kwargs = {{
    "trust_remote_code": True,
}}

if torch.cuda.is_available():
    if is_prequantized:
        load_kwargs["device_map"] = {{ "": llm_device_str }}
    elif QUANTIZATION_4BIT:
        from transformers import BitsAndBytesConfig
        bnb_config = BitsAndBytesConfig(
            load_in_4bit=True,
            bnb_4bit_quant_type="nf4",
            bnb_4bit_use_double_quant=True,
            bnb_4bit_compute_dtype=torch.float16
        )
        load_kwargs["quantization_config"] = bnb_config
        load_kwargs["device_map"] = {{ "": llm_device_str }}
    else:
        load_kwargs["torch_dtype"] = torch.float16
        load_kwargs["device_map"] = {{ "": llm_device_str }}
else:
    load_kwargs["torch_dtype"] = torch.float32

llm_model = AutoModelForCausalLM.from_pretrained(LLM_MODEL_NAME, **load_kwargs)
llm_model.eval()
print(f"LLM loaded successfully on {{llm_device_str}}!")

class ChatMessage(BaseModel):
    role: str
    content: str

class ChatCompletionRequest(BaseModel):
    model: Optional[str] = None
    messages: List[ChatMessage]
    temperature: Optional[float] = 0.6
    top_p: Optional[float] = 0.95
    max_tokens: Optional[int] = 2048
    stream: Optional[bool] = False

@app.get("/")
@app.get("/health")
async def health():
    whisper_ready = False
    try:
        r = requests.get(f"http://127.0.0.1:{{WHISPER_PORT}}/", timeout=1)
        whisper_ready = True
    except Exception:
        pass

    gpu_stats = []
    if torch.cuda.is_available():
        for i in range(torch.cuda.device_count()):
            gpu_stats.append({{
                "index": i,
                "name": torch.cuda.get_device_name(i),
                "memory_allocated_mb": round(torch.cuda.memory_allocated(i) / (1024**2), 2),
                "memory_reserved_mb": round(torch.cuda.memory_reserved(i) / (1024**2), 2)
            }})
    return {{
        "status": "healthy",
        "service": "Lipi Dual-GPU Server",
        "whisper_model": "Whisper Quantized Q8 Turbo V3 (ggml-large-v3-turbo-q8_0.bin)",
        "whisper_engine": "whisper.cpp (CUDA)",
        "whisper_ready": whisper_ready,
        "llm_model": LLM_MODEL_NAME,
        "quantization": "4-bit NF4",
        "gpus": gpu_stats
    }}

@app.get("/v1/models")
@app.get("/models")
async def list_models(auth: bool = Depends(verify_api_key)):
    return {{
        "object": "list",
        "data": [
            {{"id": "turbo_q8", "object": "model", "owned_by": "whisper.cpp"}},
            {{"id": "large-v3-turbo-q8_0", "object": "model", "owned_by": "whisper.cpp"}},
            {{"id": "whisper-large-v3-turbo", "object": "model", "owned_by": "openai"}},
            {{"id": LLM_MODEL_NAME, "object": "model", "owned_by": "deepseek"}},
            {{"id": "default-llm", "object": "model", "owned_by": "lipi"}}
        ]
    }}

@app.post("/v1/audio/transcriptions")
@app.post("/audio/transcriptions")
@app.post("/inference")
async def transcribe_audio(
    file: UploadFile = File(...),
    model: Optional[str] = Form(None),
    language: Optional[str] = Form(None),
    prompt: Optional[str] = Form(None),
    temperature: Optional[float] = Form(0.0),
    response_format: Optional[str] = Form("json"),
    auth: bool = Depends(verify_api_key)
):
    suffix = os.path.splitext(file.filename or "")[1] or ".wav"
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp_in = tmp.name
        content = await file.read()
        tmp.write(content)

    tmp_wav = tmp_in + "_16k.wav"
    try:
        # Convert any audio format to 16kHz mono 16-bit PCM WAV using ffmpeg
        cmd = ["ffmpeg", "-y", "-i", tmp_in, "-ar", "16000", "-ac", "1", "-c:a", "pcm_s16le", tmp_wav]
        subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)

        with open(tmp_wav, "rb") as f:
            wav_bytes = f.read()

        files = {{"file": ("audio.wav", wav_bytes, "audio/wav")}}
        data = {{"response_format": "json"}}
        if language and language.strip().lower() not in ["auto", ""]:
            data["language"] = language.strip()
        if temperature is not None:
            data["temperature"] = str(temperature)

        r = requests.post(f"http://127.0.0.1:{{WHISPER_PORT}}/inference", files=files, data=data, timeout=120)
        if r.status_code == 200:
            res_json = r.json()
            full_text = res_json.get("text", "").strip()
            if response_format == "text":
                return PlainTextResponse(full_text)
            return {{"text": full_text}}
        else:
            raise HTTPException(status_code=r.status_code, detail=f"Whisper inference error: {{r.text}}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        for p in [tmp_in, tmp_wav]:
            if os.path.exists(p):
                os.remove(p)

@app.post("/v1/chat/completions")
@app.post("/chat/completions")
async def chat_completions(
    req: ChatCompletionRequest,
    auth: bool = Depends(verify_api_key)
):
    try:
        messages = [{{"role": m.role, "content": m.content}} for m in req.messages]
        try:
            prompt = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True, enable_thinking=False)
        except TypeError:
            prompt = tokenizer.apply_chat_template(messages, tokenize=False, add_generation_prompt=True)
            
        inputs = tokenizer(prompt, return_tensors="pt").to(llm_device_str)

        input_len = inputs["input_ids"].shape[1]
        max_tokens = req.max_tokens or 2048
        temp = req.temperature if req.temperature and req.temperature > 0 else 0.6
        request_id = f"chatcmpl-{{uuid.uuid4().hex[:12]}}"
        created_time = int(time.time())

        if req.stream:
            streamer = TextIteratorStreamer(tokenizer, skip_prompt=True, skip_special_tokens=True)
            gen_kwargs = dict(
                **inputs,
                streamer=streamer,
                max_new_tokens=max_tokens,
                temperature=temp,
                top_p=req.top_p or 0.95,
                do_sample=True if temp > 0 else False,
                pad_token_id=tokenizer.eos_token_id
            )
            thread = threading.Thread(target=llm_model.generate, kwargs=gen_kwargs)
            thread.start()

            async def sse_event_generator():
                for new_token in streamer:
                    chunk = {{
                        "id": request_id,
                        "object": "chat.completion.chunk",
                        "created": created_time,
                        "model": req.model or LLM_MODEL_NAME,
                        "choices": [
                            {{
                                "index": 0,
                                "delta": {{"content": new_token}},
                                "finish_reason": None
                            }}
                        ]
                    }}
                    yield "data: " + json.dumps(chunk) + chr(10) + chr(10)
                done_chunk = {{
                    "id": request_id,
                    "object": "chat.completion.chunk",
                    "created": created_time,
                    "model": req.model or LLM_MODEL_NAME,
                    "choices": [{{"index": 0, "delta": {{}}, "finish_reason": "stop"}}]
                }}
                yield "data: " + json.dumps(done_chunk) + chr(10) + chr(10) + "data: [DONE]" + chr(10) + chr(10)

            return StreamingResponse(sse_event_generator(), media_type="text/event-stream")

        with torch.no_grad():
            outputs = llm_model.generate(
                **inputs,
                max_new_tokens=max_tokens,
                temperature=temp,
                top_p=req.top_p or 0.95,
                do_sample=True if temp > 0 else False,
                pad_token_id=tokenizer.eos_token_id
            )

        gen_tokens = outputs[0][input_len:]
        reply = tokenizer.decode(gen_tokens, skip_special_tokens=True).strip()

        # Clean thinking tags so voice dictation gets direct output
        if STRIP_THINKING_TAGS and "</think>" in reply:
            reply = reply.split("</think>", 1)[1].strip()

        return {{
            "id": request_id,
            "object": "chat.completion",
            "created": created_time,
            "model": req.model or LLM_MODEL_NAME,
            "choices": [
                {{
                    "index": 0,
                    "message": {{
                        "role": "assistant",
                        "content": reply
                    }},
                    "finish_reason": "stop"
                }}
            ],
            "usage": {{
                "prompt_tokens": input_len,
                "completion_tokens": len(gen_tokens),
                "total_tokens": input_len + len(gen_tokens)
            }}
        }}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=PORT, log_level="info")
'''

with open("server.py", "w", encoding="utf-8") as f:
    f.write(server_code)

print("✅ 'server.py' successfully generated!")"""),

    md_cell("""## Step 5: Launch the Server in Background
Starts `server.py` in the background (which launches `whisper-server` for Q8 Turbo V3 and loads DeepSeek-R1-14B) and probes `/health`."""),

    code_cell("""import subprocess
import time
import requests
import os

subprocess.run("pkill -f 'python3 server.py' || true", shell=True)
subprocess.run("pkill -f whisper-server || true", shell=True)
time.sleep(1)

log_file = "/tmp/server.log"
if os.path.exists(log_file):
    os.remove(log_file)

print("🚀 Starting FastAPI Server in the background...")
server_process = subprocess.Popen(
    f"python3 server.py > {log_file} 2>&1",
    shell=True,
    preexec_fn=os.setsid
)

print("⏳ Loading Whisper Q8 Turbo V3 (GPU 0) and 14B Quantized LLM (GPU 1)... (monitoring /health)")
healthy = False
for attempt in range(120):
    time.sleep(3)
    
    # Check if server process crashed or logged an unhandled error
    if os.path.exists(log_file):
        with open(log_file, "r") as f:
            logs = f.read()
            if "Traceback (most recent call last):" in logs:
                print("\\n❌ Server process crashed during startup! Log output:\\n")
                print(logs[-2000:])
                break

    try:
        r = requests.get(f"http://127.0.0.1:{PORT}/health", timeout=2)
        if r.status_code == 200:
            healthy = True
            data = r.json()
            print("\\n🎉 DUAL-GPU SERVER ONLINE AND HEALTHY!")
            print(f"Service:        {data.get('service')}")
            print(f"Whisper Engine: {data.get('whisper_engine')} ({data.get('whisper_model')})")
            print(f"LLM Model:      {data.get('llm_model')} ({data.get('quantization')})")
            print(f"GPU Status:     {data.get('gpus')}")
            break
    except Exception:
        print(".", end="", flush=True)

if not healthy and os.path.exists(log_file):
    with open(log_file, "r") as f:
        logs = f.read()
        if "Traceback" not in logs:
            print("\\n❌ Server failed to respond in time. Recent log output:")
            print(logs[-1500:])"""),

    md_cell("""## Step 6: Start Cloudflare Tunnel
Exposes the server to the internet over public HTTPS.
- If `CLOUDFLARE_TUNNEL_TOKEN` is blank: spins up a **Free Cloudflare Quick Tunnel** (`https://*.trycloudflare.com`) with zero signup required.
- If a token is provided: launches your **Persistent Named Tunnel**."""),

    code_cell("""import re
import time
import subprocess
import os

subprocess.run("pkill -f cloudflared || true", shell=True)
time.sleep(1)

cf_log = "/tmp/cloudflared.log"
if os.path.exists(cf_log):
    os.remove(cf_log)

token = CLOUDFLARE_TUNNEL_TOKEN.strip()
PUBLIC_URL = None

if token:
    print("🔒 Launching Named Cloudflare Tunnel with your token...")
    cmd = f"cloudflared tunnel run --token {token} > {cf_log} 2>&1 &"
    subprocess.Popen(cmd, shell=True)
    time.sleep(4)
    print("✅ Named Tunnel started!")
    print("👉 Connect using your domain configured in Cloudflare Zero Trust.")
    PUBLIC_URL = "https://your-configured-domain.com"
else:
    print("🌐 Launching Free Cloudflare Quick Tunnel (no account required)...")
    cmd = f"cloudflared tunnel --url http://127.0.0.1:{PORT} --no-autoupdate > {cf_log} 2>&1 &"
    subprocess.Popen(cmd, shell=True)
    
    print("⏳ Waiting for public tunnel URL...")
    for _ in range(30):
        time.sleep(1)
        if os.path.exists(cf_log):
            with open(cf_log, "r", encoding="utf-8", errors="ignore") as f:
                logs = f.read()
                matches = re.findall(r"https://[a-zA-Z0-9-]+\\.trycloudflare\\.com", logs)
                if matches:
                    PUBLIC_URL = matches[0]
                    break

if PUBLIC_URL:
    print("\\n" + "="*70)
    print("🌟 YOUR PUBLIC API TUNNEL IS LIVE!")
    print(f"🔗 Public Base URL: {PUBLIC_URL}")
    print("="*70)
else:
    print("⚠️ Could not extract Cloudflare URL. Tunnel logs:")
    if os.path.exists(cf_log):
        with open(cf_log, "r") as f:
            print(f.read()[-800:])"""),

    md_cell("""## Step 7: How to Connect Lipi (Desktop App)
Use this setup in Lipi to route both speech transcription and AI polish through your Kaggle server!

### 1. Speech Recognition Setup
- Open Lipi ➔ **Settings** ➔ **Speech Recognition**
- Set **Engine** to **Remote API**
- **API Endpoint:** `{PUBLIC_URL}/v1`
- **Model:** `turbo_q8` (or `large-v3-turbo-q8_0`)
- **API Key:** Paste your `API_KEY` (e.g. `lipi-secret-key-123`)

### 2. AI Post-Processing (LLM) Setup
- Open Lipi ➔ **Settings** ➔ **AI Post-Processing**
- Click **Add Provider** or edit Custom Provider:
- **Base URL:** `{PUBLIC_URL}/v1`
- **Model:** `unsloth/DeepSeek-R1-Distill-Qwen-14B-bnb-4bit` (or click fetch models)
- **API Key:** Paste your `API_KEY` (e.g. `lipi-secret-key-123`)"""),

    code_cell("""from IPython.display import display, HTML

api_base = PUBLIC_URL if PUBLIC_URL else f"http://127.0.0.1:{PORT}"
html_card = f\"\"\"
<div style="background: #1e1e2e; color: #cdd6f4; padding: 22px; border-radius: 12px; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; border: 1px solid #45475a; max-width: 780px;">
  <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 14px;">
    <h2 style="color: #89b4fa; margin: 0; font-size: 1.4em;">🚀 Lipi Dual-GPU Connection Card</h2>
    <a href="https://lipi.debjit.in" target="_blank" style="background: #89b4fa; color: #11111b; padding: 6px 12px; border-radius: 6px; text-decoration: none; font-weight: bold; font-size: 0.85em;">Visit App: lipi.debjit.in</a>
  </div>
  <table style="width: 100%; border-collapse: collapse; margin-bottom: 16px;">
    <tr>
      <td style="padding: 10px; font-weight: bold; width: 220px; color: #a6e3a1; border-bottom: 1px solid #313244;">🎙️ ASR Endpoint URL:</td>
      <td style="padding: 10px; font-family: monospace; background: #313244; border-radius: 6px; border-bottom: 1px solid #313244;"><code>{api_base}/v1</code></td>
    </tr>
    <tr>
      <td style="padding: 10px; font-weight: bold; color: #a6e3a1; border-bottom: 1px solid #313244;">🎙️ ASR Model:</td>
      <td style="padding: 10px; font-family: monospace; background: #313244; border-radius: 6px; border-bottom: 1px solid #313244;"><code>turbo_q8</code> (whisper.cpp CUDA)</td>
    </tr>
    <tr>
      <td style="padding: 10px; font-weight: bold; color: #f9e2af; border-bottom: 1px solid #313244;">🤖 LLM Base URL:</td>
      <td style="padding: 10px; font-family: monospace; background: #313244; border-radius: 6px; border-bottom: 1px solid #313244;"><code>{api_base}/v1</code></td>
    </tr>
    <tr>
      <td style="padding: 10px; font-weight: bold; color: #f9e2af; border-bottom: 1px solid #313244;">🤖 LLM Model:</td>
      <td style="padding: 10px; font-family: monospace; background: #313244; border-radius: 6px; border-bottom: 1px solid #313244;"><code>{LLM_MODEL}</code></td>
    </tr>
    <tr>
      <td style="padding: 10px; font-weight: bold; color: #f38ba8;">🔑 API Key (Bearer):</td>
      <td style="padding: 10px; font-family: monospace; background: #313244; border-radius: 6px;"><code>{API_KEY if API_KEY else '(No Auth Required)'}</code></td>
    </tr>
  </table>
  <p style="margin: 0; color: #a6adc8; font-size: 0.9em;">Whisper Q8 on GPU 0 (~850 MB VRAM) | 14B Quantized LLM on GPU 1 (32 GB total VRAM)</p>
</div>
\"\"\"
display(HTML(html_card))"""),

    md_cell("""## Step 8: Interactive Test (ASR & LLM)
Verifies both `/v1/audio/transcriptions` and `/v1/chat/completions` directly inside the notebook."""),

    code_cell("""import io
import wave
import requests

test_url = PUBLIC_URL if PUBLIC_URL else f"http://127.0.0.1:{PORT}"
headers = {"Authorization": f"Bearer {API_KEY}"} if API_KEY else {}

print("1️⃣ Testing /v1/models endpoint...")
res_models = requests.get(f"{test_url}/v1/models", headers=headers)
print(f"Status: {res_models.status_code}")
print(res_models.json())

print("\\n2️⃣ Testing 14B LLM Chat Completion (/v1/chat/completions)...")
llm_payload = {
    "model": LLM_MODEL,
    "messages": [
        {"role": "system", "content": "You are Lipi's AI writing assistant. Fix grammar and polish with high clarity."},
        {"role": "user", "content": "i speaks english and bengali very good i wants to write fast"}
    ],
    "temperature": 0.2
}
res_llm = requests.post(f"{test_url}/v1/chat/completions", json=llm_payload, headers=headers)
print(f"Status: {res_llm.status_code}")
if res_llm.status_code == 200:
    reply = res_llm.json()["choices"][0]["message"]["content"]
    print(f"🤖 14B LLM Polish Result:\\n{reply}")
else:
    print(res_llm.text)

print("\\n3️⃣ Testing Whisper Quantized Q8 Turbo V3 Transcription (/v1/audio/transcriptions)...")
wav_buf = io.BytesIO()
with wave.open(wav_buf, 'wb') as wf:
    wf.setnchannels(1)
    wf.setsampwidth(2)
    wf.setframerate(16000)
    wf.writeframes(b'\\x00\\x00' * 16000)
wav_buf.seek(0)

files = {"file": ("test.wav", wav_buf, "audio/wav")}
data = {"model": "turbo_q8", "response_format": "json"}
res_asr = requests.post(f"{test_url}/v1/audio/transcriptions", files=files, data=data, headers=headers)
print(f"Status: {res_asr.status_code}")
print(f"🎙️ ASR Result: {res_asr.json()}")"""),

    md_cell("""## Step 9: Server Logs & Management
Review live logs or restart the server."""),

    code_cell("""# Display recent server logs
print("=== SERVER LOGS (Last 25 lines) ===")
subprocess.run("tail -n 25 /tmp/server.log", shell=True)

# Helper function to restart server if needed
def restart_server():
    subprocess.run("pkill -f 'python3 server.py' || true", shell=True)
    subprocess.run("pkill -f whisper-server || true", shell=True)
    subprocess.Popen(f"python3 server.py > /tmp/server.log 2>&1", shell=True, preexec_fn=os.setsid)
    print("Server restarted. Check /health.")""")
]

# ==============================================================================
# 2. GOOGLE COLAB NOTEBOOK (Liquid AI LFM3 + Whisper Quantized Q8 Turbo V3)
# ==============================================================================

colab_cells = [
    md_cell("""# ⚡ Lipi AI Service with LFM3 & Whisper Q8 Turbo V3 (Google Colab Edition)
### Run Liquid AI's LFM3-1.7B & Whisper Quantized Q8 Turbo V3 on Colab's Free 15GB Tesla T4 GPU!

[![Open In Colab](https://colab.research.google.com/assets/colab-badge.svg)](https://colab.research.google.com/) · [**Website: lipi.debjit.in**](https://lipi.debjit.in) · [**GitHub: debjit/lipi**](https://github.com/debjit/lipi) · [**Download Lipi**](https://lipi.debjit.in#download)

This notebook sets up a cutting-edge cloud backend for [**Lipi (lipi.debjit.in)**](https://lipi.debjit.in) on Google Colab's free **15 GB Tesla T4 GPU**:
- **Whisper Quantized Q8 Turbo V3 (`ggml-large-v3-turbo-q8_0.bin`):** Powered natively by `whisper.cpp` with CUDA. Near Large-v3 accuracy, tiny ~845 MB file, blazing fast transcription, using only ~850 MB VRAM!
- **Liquid AI LFM3 (`LiquidAI/LFM3-1.7B`):** Powered by **`llama.cpp` CUDA (`LFM3-1.7B-Q8_0.gguf`)** at **~80 tok/s**, featuring Liquid AI's tri-hybrid architecture (gated short convolutions + attention) and massive **256K context window**!
- **Ultra-Lightweight Footprint:** Both models run simultaneously on CUDA in **~3.5 GB VRAM**, leaving **over 11 GB headroom** on Colab's 15 GB Tesla T4!
- **Fast Prebuilt Setup:** Automatically pulls official prebuilt CUDA `whisper-server` & `llama-server` binaries (~20–30 seconds setup vs 30+ min compilation)!
- **Cloudflare Tunnel:** Free quick tunnel (`*.trycloudflare.com`, zero setup) or persistent token.

---
> ⚠️ **GOOGLE COLAB SETUP REQUIREMENT:**
> In the top menu: Go to **Runtime** ➔ **Change runtime type** ➔ Select **T4 GPU**!
---"""),

    md_cell("""## Step 1: Verify Colab GPU
Check that a GPU runtime (Tesla T4) is connected."""),

    code_cell("""import subprocess
import torch

print(f"PyTorch version: {torch.__version__}")
if not torch.cuda.is_available():
    print("❌ ERROR: No GPU attached! Go to 'Runtime' -> 'Change runtime type' -> Select 'T4 GPU'.")
else:
    gpu_name = torch.cuda.get_device_name(0)
    vram_gb = torch.cuda.get_device_properties(0).total_memory / (1024**3)
    print(f"✅ GPU Connected: {gpu_name} ({vram_gb:.2f} GB VRAM)")"""),

    md_cell("""## Step 2: Configuration & Mode Selection
Choose your operating mode, API key, and Cloudflare tunnel options."""),

    code_cell("""# ==============================================================================
# COLAB SERVICE CONFIGURATION
# ==============================================================================

# 1. Choose Operating Mode:
#    - "all_in_one": Runs Whisper Q8 (~850MB) + LFM3 (~3.5GB) together in ~4.3GB VRAM (RECOMMENDED)
#    - "whisper_only": Dedicated Whisper Q8 ASR endpoint
#    - "llm_only": Dedicated LFM3 LLM endpoint
SERVICE_MODE = "all_in_one"

# 2. API Security Key:
#    Protects your server from unauthorized requests. Leave as default or customize.
API_KEY = "lipi-secret-key-123"

# 3. Cloudflare Tunnel Token (OPTIONAL):
#    - Leave EMPTY ("") for instant FREE Quick Tunnel (*.trycloudflare.com, no account needed!).
#    - Or paste your Cloudflare Zero Trust Tunnel Token for a persistent custom domain.
CLOUDFLARE_TUNNEL_TOKEN = ""

# 4. Speech Recognition Model:
#    Whisper Quantized Q8 Turbo V3 (~845 MB) powered by whisper.cpp with CUDA.
WHISPER_MODEL = "turbo_q8"

# 5. Liquid AI LFM3 Model:
#    "LiquidAI/LFM3-1.7B" (State-of-the-art 2025/2026 tri-hybrid non-transformer model with 256K context)
LLM_MODEL = "LiquidAI/LFM3-1.7B"

# 6. Clean Thinking Tags:
#    LFM3 supports internal reasoning traces (<think>...</think>).
#    When True, strips reasoning blocks so Lipi pastes direct, clean polished text into your apps.
STRIP_THINKING_TAGS = True

PORT = 8000
WHISPER_PORT = 8001

# 7. Optional: Precompiled Binary or Custom Download URL
#    - Set USE_GDRIVE_CACHE = True to mount Google Drive and cache downloaded models (~20-30s repeat startup!)
#    - Leave False for zero-click unattended "Run all" (~60-90s fresh startup with parallel downloads).
USE_GDRIVE_CACHE = False
PRECOMPILED_WHISPER_URL = ""

whisper_status = f"{WHISPER_MODEL} (whisper.cpp CUDA)" if SERVICE_MODE in ['all_in_one', 'whisper_only'] else "[Disabled]"
llm_status = f"{LLM_MODEL} (LFM3 Tri-Hybrid)" if SERVICE_MODE in ['all_in_one', 'llm_only'] else "[Disabled]"
print(f"Configured Mode: {SERVICE_MODE.upper()}")
print(f"Whisper Model:   {whisper_status}")
print(f"LLM Model:       {llm_status}")
print(f"API Key:         {'[Configured]' if API_KEY else '[Disabled]'}")"""),

    md_cell("""## Step 3: Fast Parallel Setup (Whisper Q8 & LFM3 GGUF on CUDA)
Downloads prebuilt CUDA `whisper-server`, `llama-server`, **Whisper Q8 Turbo V3**, **LFM3-1.7B-Q8_0.gguf**, and `cloudflared` **in parallel** (~40–60s cold start, or ~20s with `USE_GDRIVE_CACHE = True`)."""),

    code_cell("""import subprocess
import importlib.util
import concurrent.futures
import urllib.request
import shutil
import time
import glob
import json
import sys
import os

t_step3_start = time.time()
os.makedirs("models", exist_ok=True)
os.makedirs("/content", exist_ok=True)

if globals().get("USE_GDRIVE_CACHE") and not os.path.exists("/content/drive/MyDrive"):
    try:
        from google.colab import drive
        drive.mount("/content/drive")
    except Exception as e:
        print(f"⚠️ Google Drive mount skipped: {e}")

gdrive_cache_dir = "/content/drive/MyDrive/lipi"
if globals().get("USE_GDRIVE_CACHE") and os.path.exists("/content/drive/MyDrive"):
    os.makedirs(gdrive_cache_dir, exist_ok=True)

def ensure_python_deps():
    required = [
        ("fastapi", "fastapi>=0.100.0"),
        ("uvicorn", "uvicorn[standard]>=0.23.0"),
        ("multipart", "python-multipart>=0.0.6"),
        ("torch", "torch"),
        ("requests", "requests"),
        ("pydantic", "pydantic"),
    ]
    missing = [pkg for mod, pkg in required if importlib.util.find_spec(mod) is None]
    if not glob.glob("/usr/local/lib/python*/dist-packages/nvidia/cublas/lib/libcublas.so.12"):
        missing.extend(["nvidia-cuda-runtime-cu12", "nvidia-cublas-cu12"])
    if missing:
        print(f"📦 Installing missing packages: {missing}...")
        subprocess.run([sys.executable, "-m", "pip", "install", "-q"] + missing, check=True)
    print("✅ Python dependencies ready!")

def setup_whisper_binary():
    for g in ["/content/drive/MyDrive/whisper-server", "/content/drive/MyDrive/lipi/whisper-server"]:
        if os.path.exists(g):
            shutil.copy2(g, "/content/whisper-server")
            os.chmod("/content/whisper-server", 0o755)
            print(f"⚡ Loaded whisper-server from Google Drive: {g}")
            return "/content/whisper-server"

    url = (globals().get("PRECOMPILED_WHISPER_URL") or "").strip()
    if url:
        local_bin = "/content/whisper-server"
        try:
            subprocess.run(["curl", "-fsSL", url, "-o", local_bin], check=True)
            os.chmod(local_bin, 0o755)
            print("✅ Downloaded custom PRECOMPILED_WHISPER_URL binary.")
            return local_bin
        except Exception as e:
            print(f"⚠️ Custom URL download failed ({e}), trying GHCR prebuilt...")

    existing = next((b for b in [
        "/content/whisper-server",
        "/content/whisper_prebuilt/app/build/bin/whisper-server",
        "whisper.cpp/build/bin/whisper-server",
        "whisper.cpp/build/bin/server",
    ] if os.path.exists(b)), None)
    if existing:
        print(f"✅ whisper-server binary ready at {existing}.")
        return existing

    # Fast prebuilt CUDA binary from official whisper.cpp GHCR image (~11s)
    print("⚡ Downloading prebuilt CUDA whisper-server (GHCR main-cuda)...")
    try:
        tok_req = urllib.request.Request("https://ghcr.io/token?scope=repository:ggml-org/whisper.cpp:pull")
        token = json.loads(urllib.request.urlopen(tok_req, timeout=15).read().decode())["token"]
        idx_req = urllib.request.Request(
            "https://ghcr.io/v2/ggml-org/whisper.cpp/manifests/main-cuda",
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/vnd.oci.image.index.v1+json, application/vnd.docker.distribution.manifest.list.v2+json"
            }
        )
        idx_data = json.loads(urllib.request.urlopen(idx_req, timeout=15).read().decode())
        amd_digest = next(
            m["digest"] for m in idx_data.get("manifests", [])
            if m.get("platform", {}).get("architecture") == "amd64" and m.get("platform", {}).get("os") == "linux"
        )
        mf_req = urllib.request.Request(
            f"https://ghcr.io/v2/ggml-org/whisper.cpp/manifests/{amd_digest}",
            headers={
                "Authorization": f"Bearer {token}",
                "Accept": "application/vnd.oci.image.manifest.v1+json, application/vnd.docker.distribution.manifest.v2+json"
            }
        )
        mf_data = json.loads(urllib.request.urlopen(mf_req, timeout=15).read().decode())
        candidate_layers = [l for l in reversed(mf_data.get("layers", [])) if 20 * 1024 * 1024 < l.get("size", 0) < 700 * 1024 * 1024]
        prebuilt_dir = "/content/whisper_prebuilt"
        os.makedirs(prebuilt_dir, exist_ok=True)
        for layer in candidate_layers:
            blob_url = f"https://ghcr.io/v2/ggml-org/whisper.cpp/blobs/{layer['digest']}"
            tar_path = "/tmp/whisper_layer.tar.gz"
            subprocess.run(["curl", "-fsSL", "-H", f"Authorization: Bearer {token}", blob_url, "-o", tar_path], check=True)
            subprocess.run(["tar", "-xzf", tar_path, "-C", prebuilt_dir], check=True)
            if os.path.exists(tar_path):
                os.remove(tar_path)
            found = glob.glob(f"{prebuilt_dir}/**/whisper-server", recursive=True)
            if found:
                src_dir = os.path.dirname(found[0])
                test_env = os.environ.copy()
                test_env["LD_LIBRARY_PATH"] = f"{src_dir}:{test_env.get('LD_LIBRARY_PATH', '')}"
                if subprocess.run([found[0], "--help"], env=test_env, capture_output=True).returncode == 0:
                    for so_file in glob.glob(f"{src_dir}/*.so*"):
                        shutil.copy2(so_file, "/usr/local/lib/")
                    subprocess.run(["ldconfig"], check=False)
                    shutil.copy2(found[0], "/content/whisper-server")
                    os.chmod("/content/whisper-server", 0o755)
                    if os.path.exists(gdrive_cache_dir) and not os.path.exists(f"{gdrive_cache_dir}/whisper-server"):
                        try:
                            shutil.copy2("/content/whisper-server", f"{gdrive_cache_dir}/whisper-server")
                        except Exception:
                            pass
                    print("✅ Prebuilt CUDA whisper-server ready!")
                    return "/content/whisper-server"
        shutil.rmtree(prebuilt_dir, ignore_errors=True)
    except Exception as e:
        print(f"⚠️ Prebuilt whisper-server failed ({e}), falling back to source build...")

    print("🔨 Compiling whisper.cpp with CUDA support for Q8 Turbo V3...")
    if not os.path.exists("whisper.cpp"):
        subprocess.run("git clone --depth 1 https://github.com/ggml-org/whisper.cpp.git", shell=True, check=True)
    shutil.rmtree("whisper.cpp/build", ignore_errors=True)
    build_env = os.environ.copy()
    if os.path.exists("/usr/local/cuda/lib64/stubs"):
        build_env["LD_LIBRARY_PATH"] = "/usr/local/cuda/lib64/stubs:" + build_env.get("LD_LIBRARY_PATH", "")
    arch_flag = ""
    try:
        import torch
        if torch.cuda.is_available():
            major, minor = torch.cuda.get_device_capability(0)
            arch_flag = f"-DCMAKE_CUDA_ARCHITECTURES={major}{minor}"
    except Exception:
        pass
    cmake_cmd = f"cd whisper.cpp && cmake -B build -DGGML_CUDA=1 -DGGML_CUDA_NO_VMM=1 -DGGML_CUDA_FA=OFF {arch_flag} && cmake --build build --config Release -j 2 --target whisper-server"
    subprocess.run(cmake_cmd, shell=True, env=build_env, check=True)
    shutil.copy2("whisper.cpp/build/bin/whisper-server", "/content/whisper-server")
    os.chmod("/content/whisper-server", 0o755)
    return "/content/whisper-server"

def setup_whisper_model():
    q8_model_file = "models/ggml-large-v3-turbo-q8_0.bin"
    for gm in ["/content/drive/MyDrive/ggml-large-v3-turbo-q8_0.bin", "/content/drive/MyDrive/lipi/ggml-large-v3-turbo-q8_0.bin"]:
        if os.path.exists(gm) and not os.path.exists(q8_model_file):
            os.symlink(gm, q8_model_file)
            print(f"⚡ Using cached Q8 model from Google Drive: {gm}")
            return
    if not os.path.exists(q8_model_file):
        print("📥 Downloading Whisper Q8 Turbo V3 (ggml-large-v3-turbo-q8_0.bin, ~845 MB)...")
        model_url = "https://huggingface.co/ggerganov/whisper.cpp/resolve/main/ggml-large-v3-turbo-q8_0.bin"
        subprocess.run(["curl", "-fsSL", model_url, "-o", q8_model_file], check=True)
        if os.path.exists(gdrive_cache_dir) and not os.path.exists(f"{gdrive_cache_dir}/ggml-large-v3-turbo-q8_0.bin"):
            try:
                shutil.copy2(q8_model_file, f"{gdrive_cache_dir}/ggml-large-v3-turbo-q8_0.bin")
            except Exception:
                pass
        print("✅ Whisper Q8 Turbo V3 model ready!")
    else:
        print("✅ Whisper Q8 Turbo V3 model ready.")

def setup_llama_binary():
    llama_dir = "/content/llama_prebuilt"
    llama_bin = f"{llama_dir}/llama-server"
    if os.path.exists(llama_bin):
        print("✅ Prebuilt llama-server ready.")
        return
    print("⚡ Downloading prebuilt llama-server (CUDA 12.8)...")
    llama_url = "https://github.com/ggml-org/llama.cpp/releases/download/b13024/llama-b13024-bin-ubuntu-cuda-12.8-x64.tar.gz"
    try:
        rel_req = urllib.request.Request(
            "https://api.github.com/repos/ggml-org/llama.cpp/releases/latest",
            headers={"Accept": "application/vnd.github+json", "User-Agent": "lipi-colab"}
        )
        rel_data = json.loads(urllib.request.urlopen(rel_req, timeout=10).read().decode())
        for a in rel_data.get("assets", []):
            name = a.get("name", "")
            if name.startswith("llama-") and "bin-ubuntu-cuda-12" in name and name.endswith("-x64.tar.gz"):
                llama_url = a["browser_download_url"]
                break
    except Exception:
        pass
    os.makedirs(llama_dir, exist_ok=True)
    subprocess.run(f"curl -fsSL '{llama_url}' | tar -xz --strip-components=1 -C {llama_dir}", shell=True, check=True)
    os.chmod(llama_bin, 0o755)
    print("✅ Prebuilt llama-server ready!")

def setup_lfm3_model():
    lfm3_gguf = "models/LFM3-1.7B-Q8_0.gguf"
    for gm in ["/content/drive/MyDrive/LFM3-1.7B-Q8_0.gguf", "/content/drive/MyDrive/lipi/LFM3-1.7B-Q8_0.gguf"]:
        if os.path.exists(gm) and not os.path.exists(lfm3_gguf):
            os.symlink(gm, lfm3_gguf)
            print(f"⚡ Using cached LFM3 GGUF from Google Drive: {gm}")
            return
    if not os.path.exists(lfm3_gguf):
        print("📥 Downloading LiquidAI/LFM3-1.7B-Q8_0.gguf (~1.84 GB)...")
        gguf_url = "https://huggingface.co/LiquidAI/LFM3-1.7B-GGUF/resolve/main/LFM3-1.7B-Q8_0.gguf"
        subprocess.run(["curl", "-fsSL", gguf_url, "-o", lfm3_gguf], check=True)
        if os.path.exists(gdrive_cache_dir) and not os.path.exists(f"{gdrive_cache_dir}/LFM3-1.7B-Q8_0.gguf"):
            try:
                shutil.copy2(lfm3_gguf, f"{gdrive_cache_dir}/LFM3-1.7B-Q8_0.gguf")
            except Exception:
                pass
        print("✅ LFM3-1.7B-Q8_0.gguf ready!")
    else:
        print("✅ LFM3-1.7B-Q8_0.gguf ready.")

def setup_cloudflared():
    if shutil.which("cloudflared"):
        print("✅ cloudflared ready.")
        return
    print("📥 Downloading cloudflared binary...")
    subprocess.run([
        "curl", "-fsSL",
        "https://github.com/cloudflare/cloudflared/releases/latest/download/cloudflared-linux-amd64",
        "-o", "/usr/local/bin/cloudflared"
    ], check=True)
    os.chmod("/usr/local/bin/cloudflared", 0o755)
    print("✅ cloudflared ready!")

tasks = [ensure_python_deps, setup_cloudflared]
if SERVICE_MODE in ["all_in_one", "whisper_only"]:
    tasks.extend([setup_whisper_binary, setup_whisper_model])
if SERVICE_MODE in ["all_in_one", "llm_only"]:
    tasks.extend([setup_llama_binary, setup_lfm3_model])

with concurrent.futures.ThreadPoolExecutor(max_workers=len(tasks)) as pool:
    futures = [pool.submit(fn) for fn in tasks]
    for fut in futures:
        fut.result()

print(f"🚀 All Step 3 binaries & models ready in {time.time() - t_step3_start:.1f}s!")"""),

    md_cell("""## Step 4: Generate Colab Server Script (`server.py`)
Generates the server script matching your selected `SERVICE_MODE` with native Q8 Turbo V3 & LFM3 support."""),

    code_cell("""server_code = f'''# Colab Single-GPU FastAPI Server for Lipi (LFM3 + Whisper Q8 Turbo V3)
import os
import sys
import time
import json
import uuid
import glob
import tempfile
import threading
import subprocess
import requests
import torch
from typing import Optional, List
from fastapi import FastAPI, UploadFile, File, Form, Header, HTTPException, Depends
from fastapi.responses import JSONResponse, PlainTextResponse, StreamingResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn

SERVICE_MODE = "{SERVICE_MODE}"
API_KEY = "{API_KEY}"
WHISPER_MODEL_NAME = "{WHISPER_MODEL}"
LLM_MODEL_NAME = "{LLM_MODEL}"
STRIP_THINKING_TAGS = {STRIP_THINKING_TAGS}
PORT = {PORT}
WHISPER_PORT = {WHISPER_PORT}
LLAMA_PORT = 8002

app = FastAPI(title="Lipi AI Colab Server (LFM3 + Q8)", version="1.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

def verify_api_key(authorization: Optional[str] = Header(None)):
    if not API_KEY:
        return True
    if not authorization:
        raise HTTPException(status_code=401, detail="Missing Authorization header")
    scheme, _, token = authorization.partition(" ")
    if scheme.lower() != "bearer" or token.strip() != API_KEY:
        raise HTTPException(status_code=401, detail="Invalid API Key")
    return True

whisper_candidates = [
    "/content/whisper-server",
    "/content/whisper_prebuilt/app/build/bin/whisper-server",
    "whisper-server",
    "/content/drive/MyDrive/whisper-server",
    "/content/drive/MyDrive/lipi/whisper-server",
    "whisper.cpp/build/bin/whisper-server",
    "whisper.cpp/build/bin/server",
    "whisper.cpp/server"
]
whisper_bin = next((c for c in whisper_candidates if os.path.exists(c)), "whisper-server")

model_candidates = [
    "models/ggml-large-v3-turbo-q8_0.bin",
    "/content/drive/MyDrive/ggml-large-v3-turbo-q8_0.bin",
    "/content/drive/MyDrive/lipi/ggml-large-v3-turbo-q8_0.bin"
]
model_path = next((m for m in model_candidates if os.path.exists(m)), "models/ggml-large-v3-turbo-q8_0.bin")

# Spawn whisper-server and llama-server concurrently so GPU initialization overlaps
want_whisper = SERVICE_MODE in ["all_in_one", "whisper_only"]
want_llm = SERVICE_MODE in ["all_in_one", "llm_only"]

if want_whisper:
    try:
        requests.get(f"http://127.0.0.1:{{WHISPER_PORT}}/", timeout=1)
        print("whisper-server is already running.")
    except Exception:
        if os.path.exists(whisper_bin) and os.path.exists(model_path):
            print("Launching whisper-server with Q8 Turbo V3 on GPU 0...")
            w_env = os.environ.copy()
            w_dirs = [os.path.dirname(whisper_bin), "/content/whisper_prebuilt/app/build/bin"]
            orig_ld = w_env.get("LD_LIBRARY_PATH", "")
            w_env["LD_LIBRARY_PATH"] = ":".join([d for d in w_dirs if d and os.path.exists(d)] + ([orig_ld] if orig_ld else []))
            subprocess.Popen([
                whisper_bin, "-m", model_path, "--host", "127.0.0.1", "--port", str(WHISPER_PORT), "-l", "auto"
            ], env=w_env, stdout=open("/tmp/whisper.log", "w"), stderr=subprocess.STDOUT)

llm_ready = False
if want_llm:
    try:
        if requests.get(f"http://127.0.0.1:{{LLAMA_PORT}}/health", timeout=1).status_code == 200:
            llm_ready = True
            print("llama-server (LFM3) is already running.")
    except Exception:
        pass
    if not llm_ready:
        llama_bin = "/content/llama_prebuilt/llama-server"
        gguf_candidates = [
            "models/LFM3-1.7B-Q8_0.gguf",
            "/content/models/LFM3-1.7B-Q8_0.gguf",
            "/content/drive/MyDrive/LFM3-1.7B-Q8_0.gguf",
            "/content/drive/MyDrive/lipi/LFM3-1.7B-Q8_0.gguf"
        ]
        gguf_path = next((g for g in gguf_candidates if os.path.exists(g)), "models/LFM3-1.7B-Q8_0.gguf")
        if os.path.exists(llama_bin) and os.path.exists(gguf_path):
            print(f"Launching llama-server for {{LLM_MODEL_NAME}} ({{gguf_path}}) on GPU 0...")
            nv_libs = glob.glob("/usr/local/lib/python*/dist-packages/nvidia/*/lib")
            l_env = os.environ.copy()
            orig_ld = l_env.get("LD_LIBRARY_PATH", "")
            parts = [os.path.dirname(llama_bin)] + nv_libs + ["/usr/lib64-nvidia", "/usr/local/nvidia/lib64"]
            l_env["LD_LIBRARY_PATH"] = ":".join([p for p in dict.fromkeys(parts) if os.path.exists(p)] + ([orig_ld] if orig_ld else []))
            subprocess.Popen([
                llama_bin, "-m", gguf_path, "--host", "127.0.0.1", "--port", str(LLAMA_PORT),
                "-ngl", "99", "-c", "8192", "--parallel", "1",
                "--temp", "0.1", "--top-k", "50", "--repeat-penalty", "1.1",
                "--reasoning", "off" if STRIP_THINKING_TAGS else "on"
            ], env=l_env, stdout=open("/tmp/llama.log", "w"), stderr=subprocess.STDOUT)

whisper_up = not want_whisper
for _ in range(150):
    if not whisper_up:
        try:
            requests.get(f"http://127.0.0.1:{{WHISPER_PORT}}/", timeout=0.5)
            whisper_up = True
            print("✅ whisper-server (Q8 Turbo V3) online on port", WHISPER_PORT)
        except Exception:
            pass
    if want_llm and not llm_ready:
        try:
            if requests.get(f"http://127.0.0.1:{{LLAMA_PORT}}/health", timeout=0.5).status_code == 200:
                llm_ready = True
        except Exception:
            pass
    if whisper_up and (not want_llm or llm_ready):
        break
    time.sleep(0.3)

if want_llm and llm_ready:
    try:
        requests.post(
            f"http://127.0.0.1:{{LLAMA_PORT}}/v1/chat/completions",
            json={{"messages": [{{"role": "user", "content": "hi"}}], "max_tokens": 1}},
            timeout=60
        )
    except Exception:
        pass
    print("✅ llama-server (Liquid AI LFM3-1.7B Q8 GGUF) online and warmed up on port", LLAMA_PORT)

class ChatMessage(BaseModel):
    role: str
    content: str

class ChatCompletionRequest(BaseModel):
    model: Optional[str] = None
    messages: List[ChatMessage]
    temperature: Optional[float] = 0.1
    top_p: Optional[float] = 0.95
    max_tokens: Optional[int] = 2048
    stream: Optional[bool] = False
    stop: Optional[List[str]] = None

def get_gpu_used_mb():
    try:
        out = subprocess.check_output(
            ["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits"],
            text=True, timeout=3
        ).strip().splitlines()[0]
        return float(out.strip())
    except Exception:
        return round(torch.cuda.memory_allocated(0)/(1024**2), 2) if torch.cuda.is_available() else 0

@app.get("/")
@app.get("/health")
async def health():
    whisper_ready = False
    try:
        requests.get(f"http://127.0.0.1:{{WHISPER_PORT}}/", timeout=1)
        whisper_ready = True
    except Exception:
        pass

    current_llm_ready = False
    try:
        current_llm_ready = requests.get(f"http://127.0.0.1:{{LLAMA_PORT}}/health", timeout=1).status_code == 200
    except Exception:
        pass

    return {{
        "status": "healthy",
        "service_mode": SERVICE_MODE,
        "whisper_model": "Whisper Quantized Q8 Turbo V3 (ggml-large-v3-turbo-q8_0.bin)",
        "whisper_engine": "whisper.cpp (CUDA)",
        "whisper_ready": whisper_ready,
        "llm_loaded": current_llm_ready,
        "llm_architecture": "LFM3-1.7B Q8 GGUF (llama.cpp CUDA)",
        "gpu_allocated_mb": get_gpu_used_mb()
    }}

@app.get("/v1/models")
@app.get("/models")
async def list_models(auth: bool = Depends(verify_api_key)):
    models = [
        {{"id": "turbo_q8", "object": "model", "owned_by": "whisper.cpp"}},
        {{"id": "large-v3-turbo-q8_0", "object": "model", "owned_by": "whisper.cpp"}},
        {{"id": "whisper-large-v3-turbo", "object": "model", "owned_by": "openai"}}
    ]
    if SERVICE_MODE in ["all_in_one", "llm_only"]:
        models.append({{"id": LLM_MODEL_NAME, "object": "model", "owned_by": "liquid-ai"}})
        models.append({{"id": "lfm3-1.7b", "object": "model", "owned_by": "liquid-ai"}})
        models.append({{"id": "default-llm", "object": "model", "owned_by": "lipi"}})
    return {{"object": "list", "data": models}}

@app.post("/v1/audio/transcriptions")
@app.post("/audio/transcriptions")
@app.post("/inference")
async def transcribe_audio(
    file: UploadFile = File(...),
    model: Optional[str] = Form(None),
    language: Optional[str] = Form(None),
    prompt: Optional[str] = Form(None),
    temperature: Optional[float] = Form(0.0),
    response_format: Optional[str] = Form("json"),
    auth: bool = Depends(verify_api_key)
):
    if SERVICE_MODE == "llm_only":
        raise HTTPException(status_code=400, detail="Whisper is not enabled in this service mode")

    suffix = os.path.splitext(file.filename or "")[1] or ".wav"
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp_in = tmp.name
        content = await file.read()
        tmp.write(content)

    tmp_wav = tmp_in + "_16k.wav"
    try:
        cmd = ["ffmpeg", "-y", "-i", tmp_in, "-ar", "16000", "-ac", "1", "-c:a", "pcm_s16le", tmp_wav]
        subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)

        with open(tmp_wav, "rb") as f:
            wav_bytes = f.read()

        files = {{"file": ("audio.wav", wav_bytes, "audio/wav")}}
        data = {{"response_format": "json"}}
        if language and language.strip().lower() not in ["auto", ""]:
            data["language"] = language.strip()
        if temperature is not None:
            data["temperature"] = str(temperature)

        r = requests.post(f"http://127.0.0.1:{{WHISPER_PORT}}/inference", files=files, data=data, timeout=120)
        if r.status_code == 200:
            res_json = r.json()
            full_text = res_json.get("text", "").strip()
            if response_format == "text":
                return PlainTextResponse(full_text)
            return {{"text": full_text}}
        else:
            raise HTTPException(status_code=r.status_code, detail=f"Whisper inference error: {{r.text}}")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        for p in [tmp_in, tmp_wav]:
            if os.path.exists(p):
                os.remove(p)

@app.post("/v1/chat/completions")
@app.post("/chat/completions")
async def chat_completions(
    req: ChatCompletionRequest,
    auth: bool = Depends(verify_api_key)
):
    if SERVICE_MODE == "whisper_only":
        raise HTTPException(status_code=400, detail="LLM is not enabled in this service mode")

    payload = {{
        "messages": [{{"role": m.role, "content": m.content}} for m in req.messages],
        "temperature": req.temperature if req.temperature is not None else 0.1,
        "top_p": req.top_p if req.top_p is not None else 0.95,
        "max_tokens": req.max_tokens or 2048,
        "stream": bool(req.stream),
    }}
    if req.stop:
        payload["stop"] = req.stop
    if STRIP_THINKING_TAGS:
        payload["chat_template_kwargs"] = {{"enable_thinking": False}}

    try:
        if req.stream:
            upstream = requests.post(
                f"http://127.0.0.1:{{LLAMA_PORT}}/v1/chat/completions",
                json=payload,
                stream=True,
                timeout=120
            )
            if upstream.status_code != 200:
                raise HTTPException(status_code=upstream.status_code, detail=upstream.text)

            async def sse_event_generator():
                for line in upstream.iter_lines(decode_unicode=True):
                    if line:
                        yield line + chr(10) + chr(10)

            return StreamingResponse(sse_event_generator(), media_type="text/event-stream")

        r = requests.post(f"http://127.0.0.1:{{LLAMA_PORT}}/v1/chat/completions", json=payload, timeout=120)
        if r.status_code != 200:
            raise HTTPException(status_code=r.status_code, detail=r.text)

        res_data = r.json()
        res_data["model"] = req.model or LLM_MODEL_NAME
        if STRIP_THINKING_TAGS:
            for choice in res_data.get("choices", []):
                msg = choice.get("message", {{}})
                content = msg.get("content") or ""
                if "</think>" in content:
                    msg["content"] = content.split("</think>", 1)[1].strip()
                msg.pop("reasoning_content", None)
        return res_data
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=PORT, log_level="info")
'''

with open("server.py", "w", encoding="utf-8") as f:
    f.write(server_code)

print("✅ 'server.py' successfully generated!")"""),

    md_cell("""## Step 5: Launch Colab Server in Background
Starts `server.py` in the background (which launches `whisper-server` for Q8 Turbo V3 and `llama-server` for Liquid AI LFM3) and monitors `/health`."""),

    code_cell("""import subprocess
import time
import requests
import os

subprocess.run("pkill -f 'python3 server.py' || true", shell=True)
subprocess.run("pkill -f whisper-server || true", shell=True)
subprocess.run("pkill -f llama-server || true", shell=True)
time.sleep(1)

log_file = "/tmp/server.log"
if os.path.exists(log_file):
    os.remove(log_file)

print("🚀 Starting Colab server...")
server_process = subprocess.Popen(
    f"python3 server.py > {log_file} 2>&1",
    shell=True,
    preexec_fn=os.setsid
)

print("⏳ Loading Whisper Q8 Turbo V3 and Liquid AI LFM3 into GPU memory...")
healthy = False
for attempt in range(180):
    time.sleep(1)
    
    # Check if server process crashed or logged an unhandled error
    if os.path.exists(log_file):
        with open(log_file, "r") as f:
            logs = f.read()
            if "Traceback (most recent call last):" in logs:
                print("\\n❌ Server process crashed during startup! Log output:\\n")
                print(logs[-2000:])
                break

    try:
        r = requests.get(f"http://127.0.0.1:{PORT}/health", timeout=2)
        if r.status_code == 200:
            healthy = True
            data = r.json()
            print("\\n🎉 COLAB SERVER READY!")
            print(f"Mode:           {data.get('service_mode')}")
            print(f"Whisper Engine: {data.get('whisper_engine')} ({data.get('whisper_model')})")
            print(f"LLM Model:      {data.get('llm_architecture')}")
            print(f"VRAM Allocated: {data.get('gpu_allocated_mb')} MB (Ultra-lightweight!)")
            break
    except Exception:
        print(".", end="", flush=True)

if not healthy and os.path.exists(log_file):
    with open(log_file, "r") as f:
        logs = f.read()
        if "Traceback" not in logs:
            print("\\n❌ Server failed to respond in time. Recent log output:")
            print(logs[-1500:])"""),

    md_cell("""## Step 6: Start Cloudflare Tunnel
Creates a secure public tunnel to your Colab session."""),

    code_cell("""import re
import time
import subprocess
import os

subprocess.run("pkill -f cloudflared || true", shell=True)
time.sleep(1)

cf_log = "/tmp/cloudflared.log"
if os.path.exists(cf_log):
    os.remove(cf_log)

token = CLOUDFLARE_TUNNEL_TOKEN.strip()
PUBLIC_URL = None

if token:
    print("🔒 Launching Named Cloudflare Tunnel with your token...")
    cmd = f"cloudflared tunnel run --token {token} > {cf_log} 2>&1 &"
    subprocess.Popen(cmd, shell=True)
    time.sleep(4)
    print("✅ Named Tunnel active! Use your configured Cloudflare domain.")
    PUBLIC_URL = "https://your-configured-domain.com"
else:
    print("🌐 Launching Free Cloudflare Quick Tunnel...")
    cmd = f"cloudflared tunnel --url http://127.0.0.1:{PORT} --no-autoupdate > {cf_log} 2>&1 &"
    subprocess.Popen(cmd, shell=True)
    
    print("⏳ Extracting public URL...")
    for _ in range(30):
        time.sleep(1)
        if os.path.exists(cf_log):
            with open(cf_log, "r", encoding="utf-8", errors="ignore") as f:
                logs = f.read()
                matches = re.findall(r"https://[a-zA-Z0-9-]+\\.trycloudflare\\.com", logs)
                if matches:
                    PUBLIC_URL = matches[0]
                    break

if PUBLIC_URL:
    print("\\n" + "="*70)
    print("🌟 YOUR PUBLIC API TUNNEL IS LIVE!")
    print(f"🔗 Public Base URL: {PUBLIC_URL}")
    print("="*70)
else:
    print("⚠️ Could not extract Cloudflare URL. Logs:")
    if os.path.exists(cf_log):
        with open(cf_log, "r") as f:
            print(f.read()[-800:])"""),

    md_cell("""## Step 7: Configure Lipi Desktop App
Use the settings card below in your Lipi desktop application."""),

    code_cell("""from IPython.display import display, HTML

api_base = PUBLIC_URL if PUBLIC_URL else f"http://127.0.0.1:{PORT}"
html_card = f\"\"\"
<div style="background: #1e1e2e; color: #cdd6f4; padding: 22px; border-radius: 12px; font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif; border: 1px solid #45475a; max-width: 780px;">
  <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 14px;">
    <h2 style="color: #89b4fa; margin: 0; font-size: 1.4em;">⚡ Colab Lipi Service Card (LFM3 + Whisper Q8)</h2>
    <a href="https://lipi.debjit.in" target="_blank" style="background: #89b4fa; color: #11111b; padding: 6px 12px; border-radius: 6px; text-decoration: none; font-weight: bold; font-size: 0.85em;">Visit App: lipi.debjit.in</a>
  </div>
  <table style="width: 100%; border-collapse: collapse; margin-bottom: 16px;">
    <tr>
      <td style="padding: 10px; font-weight: bold; width: 220px; color: #a6e3a1; border-bottom: 1px solid #313244;">🎙️ ASR Endpoint URL:</td>
      <td style="padding: 10px; font-family: monospace; background: #313244; border-radius: 6px; border-bottom: 1px solid #313244;"><code>{api_base}/v1</code></td>
    </tr>
    <tr>
      <td style="padding: 10px; font-weight: bold; color: #a6e3a1; border-bottom: 1px solid #313244;">🎙️ ASR Model:</td>
      <td style="padding: 10px; font-family: monospace; background: #313244; border-radius: 6px; border-bottom: 1px solid #313244;"><code>turbo_q8</code> (whisper.cpp CUDA)</td>
    </tr>
    <tr>
      <td style="padding: 10px; font-weight: bold; color: #f9e2af; border-bottom: 1px solid #313244;">🤖 LLM Base URL:</td>
      <td style="padding: 10px; font-family: monospace; background: #313244; border-radius: 6px; border-bottom: 1px solid #313244;"><code>{api_base}/v1</code></td>
    </tr>
    <tr>
      <td style="padding: 10px; font-weight: bold; color: #f9e2af; border-bottom: 1px solid #313244;">🤖 LLM Model:</td>
      <td style="padding: 10px; font-family: monospace; background: #313244; border-radius: 6px; border-bottom: 1px solid #313244;"><code>{LLM_MODEL}</code></td>
    </tr>
    <tr>
      <td style="padding: 10px; font-weight: bold; color: #f38ba8;">🔑 API Key (Bearer Auth):</td>
      <td style="padding: 10px; font-family: monospace; background: #313244; border-radius: 6px;"><code>{API_KEY if API_KEY else '(No Auth Required)'}</code></td>
    </tr>
  </table>
  <p style="margin: 0; color: #a6adc8; font-size: 0.9em;">Operating Mode: <strong>{SERVICE_MODE.upper()}</strong> | Engine: LFM3 Q8 GGUF (llama.cpp CUDA) + Whisper Q8 (~3.5 GB total VRAM)</p>
</div>
\"\"\"
display(HTML(html_card))"""),

    md_cell("""## Step 8: Colab Tab Keep-Alive
Google Colab may disconnect if you do not interact with the browser tab.
Run this cell to maintain an active connection while transcribing from your desktop."""),

    code_cell("""from IPython.display import Javascript, display

keep_alive_js = \"\"\"
function ConnectButton(){
    console.log("Lipi Keep-Alive active: maintaining Colab runtime"); 
    var colabConnect = document.querySelector("#top-toolbar > colab-connect-button");
    if (colabConnect) {
        colabConnect.shadowRoot.querySelector("#connect").click();
    }
}
setInterval(ConnectButton, 60000);
\"\"\"
display(Javascript(keep_alive_js))
print("✅ Colab Keep-Alive timer started (pings connect button every 60 seconds).")"""),

    md_cell("""## Step 9: In-Notebook API Test & Server Logs
Send a test request to verify the server."""),

    code_cell("""import io
import time
import wave
import requests

test_url = PUBLIC_URL if PUBLIC_URL else f"http://127.0.0.1:{PORT}"
headers = {"Authorization": f"Bearer {API_KEY}"} if API_KEY else {}

for _ in range(4):
    try:
        r = requests.get(f"{test_url}/health", timeout=10)
        break
    except requests.exceptions.ConnectionError:
        time.sleep(2)
else:
    if test_url != f"http://127.0.0.1:{PORT}":
        print(f"⚠️ Tunnel DNS not yet resolved inside Colab VM ({test_url}); testing localhost endpoint directly (external clients can use PUBLIC_URL)...")
        test_url = f"http://127.0.0.1:{PORT}"
    r = requests.get(f"{test_url}/health", timeout=10)

print("1️⃣ Testing /health...")
print(r.status_code, r.json())

if SERVICE_MODE in ["all_in_one", "whisper_only"]:
    print("\\n2️⃣ Testing Whisper Q8 Turbo V3 Transcription...")
    wav_buf = io.BytesIO()
    with wave.open(wav_buf, 'wb') as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(16000)
        wf.writeframes(b'\\x00\\x00' * 16000)
    wav_buf.seek(0)
    files = {"file": ("test.wav", wav_buf, "audio/wav")}
    data = {"model": "turbo_q8", "response_format": "json"}
    res_asr = requests.post(f"{test_url}/v1/audio/transcriptions", files=files, data=data, headers=headers, timeout=30)
    print(f"Status: {res_asr.status_code}")
    print(f"🎙️ ASR Result: {res_asr.json()}")

if SERVICE_MODE in ["all_in_one", "llm_only"]:
    print("\\n3️⃣ Testing LFM3 Completion...")
    res = requests.post(f"{test_url}/v1/chat/completions", headers=headers, timeout=30, json={
        "model": LLM_MODEL,
        "messages": [
            {"role": "system", "content": "Only output the corrected sentence."},
            {"role": "user", "content": "Fix grammar: she dont likes apples"}
        ]
    })
    print(f"Status: {res.status_code}")
    print("🤖 LLM Result:", res.json()["choices"][0]["message"]["content"])

print("\\n=== RECENT SERVER LOGS ===")
subprocess.run("tail -n 20 /tmp/server.log", shell=True)""")
]

# Write notebooks
os.makedirs("notebooks", exist_ok=True)

kaggle_path = os.path.join("notebooks", "kaggle_whisper_llm_dual_gpu.ipynb")
with open(kaggle_path, "w", encoding="utf-8") as f:
    json.dump(make_notebook(kaggle_cells), f, indent=1)
print(f"Generated: {kaggle_path}")

colab_path = os.path.join("notebooks", "colab_lipi_ai_service.ipynb")
with open(colab_path, "w", encoding="utf-8") as f:
    json.dump(make_notebook(colab_cells), f, indent=1)
print(f"Generated: {colab_path}")
