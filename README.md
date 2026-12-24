# 〰️ SCTE-35 Inspector

[![Release](https://img.shields.io/github/v/release/jj358mhz/scte-inspector?style=flat-square)](https://github.com/jj358mhz/scte-inspector/releases)
[![Build](https://img.shields.io/github/actions/workflow/status/jj358mhz/scte-inspector/docker-build.yml?branch=main&style=flat-square&label=build)](https://github.com/jj358mhz/scte-inspector/actions/workflows/docker-build.yml)
[![Deploy](https://img.shields.io/github/actions/workflow/status/jj358mhz/scte-inspector/deploy.yml?branch=main&style=flat-square&label=deploy)](https://github.com/jj358mhz/scte-inspector/actions/workflows/deploy.yml)
[![Container](https://img.shields.io/badge/ghcr.io-jj358mhz%2Fscte--inspector-blue?style=flat-square&logo=docker)](https://github.com/jj358mhz/scte-inspector/pkgs/container/scte-inspector)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=flat-square)](LICENSE)

Paste-and-inspect web UI for SCTE-35 messages. Decodes base64 or hex payloads, breaks down every field, and annotates timing values with human-readable formats. Companion tool to [scte-plugin-generator](https://github.com/jj358mhz/scte-plugin-generator).

## ✨ Features

- 📋 **Paste base64 or hex** SCTE-35 payload, hit parse — full breakdown in the browser
- ⏱️ **Timing helpers** on every PTS and duration: HH:MM:SS + 90 kHz ticks + Uplynk 48 kHz ticks (calculated as `* 8 // 15`)
- 🏷️ **Segmentation type ID legend** as a toggleable side panel, with live highlighting of types present in the current message
- 🔎 **Descriptor titles** enriched with hex + human-readable name lookup
- 📺 **Next-break asset lineup** (POC): decodes asset GUID, name, and duration from `CNNB` MPU entries inside a MID UPID — layout documented in [`next_break.py`](next_break.py)
- 🧪 **Example payloads** dropdown for quick smoke tests
- 📦 **Raw JSON fallback** for anything the structured renderer doesn't cover, with a one-click copy button
- 🐳 **Multi-arch Docker image** (arm64 + amd64) published to GitHub Container Registry

## 🚀 Quick start

```bash
git clone https://github.com/jj358mhz/scte-inspector.git
cd scte-inspector
docker compose up -d
```

Then open **http://localhost:5150/**

## 🔌 Endpoints

| Endpoint | Description |
|---|---|
| `GET /` | 🖥️ Web UI |
| `POST /parse` | 🔍 Parse a base64 or hex SCTE-35 payload (JSON in/out) |
| `GET /seg_types` | 📚 Full segmentation type ID legend (JSON) |
| `GET /healthz` | ❤️ Health check |

## 🏗️ Architecture

- **Backend**: Flask + gunicorn, [threefive](https://github.com/futzu/threefive) for SCTE-35 parsing
- **Frontend**: Server-rendered Jinja2 template + vanilla JS (no build step)
- **Timing helpers**: server-side walker over the parsed dict; appends a `<field>_timing` sibling to every PTS and duration value

## 🛠️ Development

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python app.py
```

Then open **http://localhost:5150/**

## 🚢 Deployment

Full CI/CD pipeline:

1. Push to `main` → GitHub Actions builds a multi-arch image
2. Image published to `ghcr.io/jj358mhz/scte-inspector:latest`
3. The deploy workflow joins the tailnet (Tailscale, ephemeral `tag:ci` node), SSHes to the utility Pi at its tailnet address, pulls the new image and redeploys via `docker compose`. No inbound port is open on the home network.

In production it runs from a clone at `~/git/scte-inspector` on the utility Pi, started with `docker compose` and updated only by the deploy workflow (it isn't a Portainer stack), fronted by [Caddy](https://caddyserver.com/) for TLS.

## 📄 License

MIT — see [LICENSE](LICENSE).
