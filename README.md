# Meshtastic SDR Decoder

A hobby project exploring the decoding of Meshtastic LoRa packets from SDR recordings using Python.

The goal is to learn how the LoRa physical layer and Meshtastic packet format work, and to experiment with receiving and decoding packets from RTL-SDR IQ data.

## Project status

**Work in progress — experimental and incomplete.**

This is an early prototype, not a finished or universal decoder. Some parts have been tested with specific captures and settings, but decoding may be unreliable with other signals, devices, or radio configurations. Features and interfaces may change as development continues.

## Requirements

- Python
- RTL-SDR-compatible IQ recordings, or compatible SDR hardware for live reception

Additional Python dependencies may be required; see the imports in the source files.

## Build a Windows folder distribution

Build on Windows with a 64-bit Python environment. PyInstaller bundles the
application and its Python dependencies into a folder; the target computer does
not need Python installed.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-build.txt
.\build_windows.cmd
```

The application is created under `dist\MeshtasticSDRDecoder`. Distribute the
entire folder, not only the `.exe`. RTL-SDR hardware also needs a compatible
Windows USB driver on the target computer. The build includes the 64-bit Windows
`librtlsdr` DLL provided by `pyrtlsdrlib` and excludes unused Qt modules, optional
platform plugins, image codecs, and the software OpenGL renderer.
Unused Qt translations are also omitted; the application uses Qt's built-in
English strings. These packaging rules are maintained in
`packaging\MeshtasticSDRDecoder.spec`.

User settings remain outside the distribution and are resolved by Qt through
`QStandardPaths.AppConfigLocation`. The resolved path depends on the Qt
application identity; this project currently relies on Qt's default identity,
so confirm settings continuity when validating the packaged executable.

## Disclaimer

This project is intended for learning and experimentation. Successful decoding is not guaranteed. Use radio equipment and frequencies in accordance with local regulations.

## License

No license has been specified yet.
