# Madeira's FEX patches

Changes to FEX that Madeira needs and that live in this repository, not in
the FEX submodule's repository. `apply.sh` applies them, in file-name order,
to the FEX working tree before `build/fex-arm64ec/build.sh` and
`build/fex-wow64/build.sh` build `xtajit64.dll` and `xtajit.dll`; it skips a
patch that is already applied, and `apply.sh --revert` takes them out. The
FEX submodule pin does not change.

These patches are for Madeira only and are not to be sent to FEX-Emu.

| Patch | What it fixes |
|---|---|
| `0001-windows-ios-smc-traps-per-16k-host-page.patch` | Self-modifying-code write traps per 16 KB iOS host page, both modules (The Escapists 2, Project Zomboid) |

A patch must apply on the current FEX pin. When the pin moves, rebase the
patches onto it (or drop a patch the new pin already covers).

## BCD Windows translation modules

This fork integrates the game-facing FEX changes from BCD v0.1.1000 as of 2026-12-05.
Includes work from BCD by thebcd69 (https://github.com/thebcd69/bcd-games).

The BCD FEX pin is c2c6997d2397f450aa7837411fe08adf8fbabcba. The ARM64EC
and WoW64 build overlays are from bcd-games 5c2f089c1e350cfa583c87c7dd73acc129663590,
including the pooled-buffer allocation fix in both targets. The original source
and build scripts are at https://github.com/thebcd69/bcd-games/releases/tag/v0.1.1000 .
FEX and its contributors retain their upstream notices. See the bundled
app/Madeira/licenses/LICENSE-BCD.md for BCD's additional terms.

Each Windows build stages the pinned Madeira sources in its own directory, applies
the 16 KiB host-page fix first, then bcd/common.patch and its bcd/<target>.patch.
The port keeps Madeira's sub-floor image mappings, block ring and early image tracking.
Both emulators retain the pinned rpmalloc with 4 MiB iOS spans. The ARM64EC
memory notifications combine Madeira's shutdown state with BCD's CPU-area guards.
The native iOS FEX test harness uses the original Madeira pin.
