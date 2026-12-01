# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [1.2.0] — 2026-12-01

### Added
- 📋 Copy button on the Raw JSON panel (Clipboard API, with select-and-copy fallback on non-HTTPS hosts)

## [1.1.0] — 2026-11-30

### Added
- 📺 Next-break asset lineup decoding (POC): segmentation descriptors whose MID UPID (`0x0D`) carries `CNNB` MPU entries (`0x0C`) gain a readable `next_break_assets` list (slot, asset GUID, name, duration) plus `next_break_duration`, both with timing helpers
- 🧩 Nested lists and objects (e.g. MID UPIDs, the asset lineup) render as tables instead of `[object Object]`

### Security
- 🔒 HTML-escape all parsed values, errors, and raw JSON in the UI, since payload strings (e.g. asset names) are untrusted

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

[Unreleased]: https://github.com/jj358mhz/scte-inspector/compare/v1.2.0...HEAD
[1.2.0]: https://github.com/jj358mhz/scte-inspector/compare/v1.1.0...v1.2.0
[1.1.0]: https://github.com/jj358mhz/scte-inspector/compare/v1.0.0...v1.1.0
[1.0.0]: https://github.com/jj358mhz/scte-inspector/releases/tag/v1.0.0
