# Project Context: Meshtastic SDR Decoder

## Purpose

A hobby/learning project for receiving and decoding Meshtastic LoRa packets from RTL-SDR IQ data using Python. The application supports both live RTL-SDR reception and analysis of recorded NumPy IQ captures. Development is on Windows, mainly in VS Code; the current decoder is Python-based and does not depend on GNU Radio or C++.

This file is working context for future development conversations. It is not intended to replace the public README.

## Environment and radio setup

- SDR: RTL-SDR Blog V4.
- Test band: 433 MHz; the known Meshtastic device has been used around 433.125 MHz.
- Development OS: Windows.
- Python: 3.14 has been used.
- Both live SDR reception and recorded one-dimensional complex `.npy` IQ captures are supported.
- Region, modem preset, frequency slot, and gain are selected in the GUI. LoRa parameters depend on the selected preset; do not assume one SF/BW combination applies to every preset.

## Application structure

The project has separate modules for radio acquisition, buffering, detection, LoRa PHY processing, packet decoding, configuration, and the Qt GUI.

Important modules include:

- `main_window.py` — PySide6 main window; selects live SDR or recorded-file analysis, displays decoded packets, and manages worker threads.
- `stream_worker.py` — live RTL-SDR acquisition and streaming packet detection/decoding.
- `capture_analysis_worker.py` — loads and analyzes recorded complex IQ `.npy` captures in a background QThread.
- `rtl_source_async.py` — asynchronous RTL-SDR source integration.
- `stream_buffer.py`, `detector.py`, `energy_detect.py` — buffering and signal/candidate detection.
- `extract_header.py`, `header.py`, `sfd.py`, `hamming.py` — LoRa synchronization and header processing.
- `payload.py`, `phy.py`, `payload_search.py`, `resample.py` — payload and PHY decoding helpers.
- `packet_decoder.py` — packet decoding, channel decryption, PKI processing, and protocol handoff.
- `crypto.py` — channel and PKI cryptographic helpers.
- `protocol.py` — Meshtastic packet/application parsing.
- `config.py` — radio and decoder constants.
- `app_settings.py` — persistent per-user application settings.
- `settings_dialog.py` — Channels, PKI, and Integrations settings UI.
- `telegram_publisher.py` — asynchronous Telegram message publishing.

The exact module boundaries may change. Always inspect the current uploaded/repository files before proposing code changes; older project notes and comments may be stale.

## Current application features and configuration

### Main GUI

- Source selection supports live RTL-SDR and recorded IQ file analysis.
- The GUI exposes Region, Modem preset, Frequency slot, and Gain controls, plus the derived frequency/modem parameters.
- UI selections and the capture-file path are saved and restored.
- Decoded packet results are displayed in the packet table.
- Live reception and saved-file analysis run in background worker threads.

A small UI improvement is currently being worked on: disable Source, Region, Modem preset, Frequency slot, and Gain while recognition/analysis is running. Do not assume this change is already implemented until the current `main_window.py` is checked.

### Persistent settings

- Settings are stored in a per-user `settings.json` under the operating system's application configuration directory, not in the source tree.
- The settings structure contains UI selections, channel definitions, PKI identity/peers, and integrations.
- The local settings file contains sensitive values in plain text. Never commit or share it.

### Channels and PKI

- Channels can be configured in the Settings dialog.
- PKI settings contain the local node ID, local private key, and a dictionary of peer public keys.
- Peer entries are keyed by node ID and can include `public_key`, `short_name`, and `long_name`. Example shape:

  ```python
  {
      "0079C5F1": {
          "public_key": "<base64 public key>",
          "short_name": "fsh2",
          "long_name": "Brofisher2",
      }
  }
  ```

- The multi-peer table in the PKI settings UI has columns for Node ID, Public key, Short name, and Long name.
- The user has tested saving/loading this peer structure and confirmed that the decoder receives and processes the configured peers. Recheck current code before changing this flow.

### Telegram integration

- Telegram publishing is configured in the Settings dialog under Integrations: enabled flag, bot token, and target chat/channel ID.
- Telegram credentials are stored in the local per-user settings file; do not hardcode them or commit them.
- `telegram_publisher.py` uses a bounded queue and a background thread so network requests do not block SDR decoding.
- The current strict publishing policy accepts PKI results only, because that path checks AES-CCM authentication. Broadcast/channel results are not published because the current path does not provide equivalent authenticated-integrity verification.
- Telegram publishing has been tested by the user. Do not weaken the publishability checks without first establishing equivalent verification.

## Known decoding progress

- The decoder has detected LoRa/Meshtastic-like bursts and recovered packet headers in test captures.
- A PKI decoding path has recovered a packet candidate whose AES-CCM authentication succeeded and whose plaintext could be parsed as a Meshtastic text message.
- The decoder supports broadcast/channel processing and a PKI path. Broadcast results may include successful decryption, unknown channel, or decryption failure; private packets not addressed to this decoder may be classified as foreign.
- Decoded result dictionaries are emitted to the GUI/table.
- Treat packet detection and full PHY decoding as experimental. A parsed header or a result dictionary alone does not prove that the entire radio packet is correct.

## Limitations and cautions

- Results may be wrong or incomplete with different captures, presets, signal levels, or radio conditions.
- Distinguish authenticated/decrypted results from unknown-key results, parse errors, and incomplete decoding.
- Successful AES-CCM authentication supports the integrity of the authenticated encrypted content. Fields not covered by authentication, such as some routing/header metadata, must not automatically be treated as cryptographically verified.
- Payload/PHY CRC and parity validation must be checked against the current implementation and test results before claiming full radio-packet validation.
- Preset-specific capture windows remain an area to review. Different modem presets can require different packet durations; do not assume a fixed window is sufficient for all presets.
- Keep SDR acquisition responsive. Network operations must remain outside the SDR/decoder worker, preferably behind a queue.

## Development approach

- Prefer small, focused changes over broad rewrites.
- Inspect the current version of relevant files before editing; uploaded files may be newer than repository copies.
- Preserve existing packet-table output and working decoder paths when adding features.
- Give step-by-step instructions and identify exact files/locations for manual changes.
- Use test captures and regression checks when available.
- Do not describe a feature as reliable or complete until it has been tested.

## Security and repository hygiene

- Never store private keys, Telegram bot tokens, channel PSKs, or other secrets in this file or source control.
- Keep local `settings.json`, private test captures, and identifying packet data out of the public repository unless intentionally reviewed for publication.
- Use environment variables or a local ignored configuration file for secrets.
