# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [1.0.0] — 2026-08-23

### Added
- 📋 Paste-and-inspect web UI for base64 or hex SCTE-35 payloads
- 🔍 Structured section rendering of parsed messages, with raw JSON fallback
- ⏱️ Timing helpers on every PTS and duration: HH:MM:SS + 90 kHz ticks + Uplynk 48 kHz ticks (`* 8 // 15`)
- 🏷️ Segmentation type ID legend as a toggleable side panel, with live highlighting of types present in the current parse
- 🏷️ Decimal equivalents alongside hex in the legend (e.g. `0x30 (48)`)
- 🔎 Descriptor titles enriched with hex + human-readable name lookup
- 🧪 Example payloads dropdown for quick smoke tests
- ❤️ `/healthz` endpoint for container health checks
- 〰️ Inline SVG favicon (signal wave)
- 🐳 Multi-arch Docker image (arm64 + amd64) on GitHub Container Registry
- 🚢 Full CI/CD pipeline: GitHub Actions builds image, SSH deploy workflow updates target host
- 📓 README with badges (release, build, deploy, container, license) and this changelog
- 🔒 MIT license

[Unreleased]: https://github.com/jj358mhz/scte-inspector/compare/v1.0.0...HEAD
[1.0.0]: https://github.com/jj358mhz/scte-inspector/releases/tag/v1.0.0
