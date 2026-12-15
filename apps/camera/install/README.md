# Raspberry Pi installation

Follow the [device setup](../../../docs/software/Setup.md) and [feed installation](../../../docs/software/Install.md) guides. Run the installer on the Pi only.

The [renderer](../src/render_config.py) reads templates from this directory and writes its preview to ignored `apps/camera/build/config/` by default. Run `make test-camera` from the repository root to check the templates and profile switch without a Pi.
