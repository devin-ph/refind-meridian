# Meridian

A rEFInd boot screen for a machine with two systems, Arch Linux and Windows 11.

![Meridian](screenshot.png)

Each system has its own card in its own colours, with its official logo: Arch flat and exact on a navy plate, Windows soft and lit in Fluent blue. The background is split down the centre: navy behind Arch, indigo behind Windows. A thin ring marks the focused card. There are no tool icons, hints or labels.

rEFInd draws only still images, so the whole design is in the PNGs. `build.py` draws them at 2x and scales them down to 1920x1080.

## Layout

| Path | What it is |
| --- | --- |
| `build.py` | Draws `dist/meridian/` (background, cards, focus ring, `theme.conf`) |
| `src/logos/` | The Arch logo (from Arch's `filesystem` package) and the Windows 11 mark |
| `refind.conf` | rEFInd's main configuration: two manual entries, no tools, previous boot preselected |
| `entries.conf.example` | The two entries and the kernel command line, with the machine-specific values left blank; copy it to `entries.conf` (not tracked) |
| `preview` | Boots rEFInd with the theme in QEMU/OVMF from a throwaway ESP and saves a screenshot |
| `install` | Backs up `refind.conf` and `entries.conf`, then installs the theme and both files into `/boot/EFI/refind` |
| `docs/adr/` | Why the boot screen has exactly two hand-written entries |

## Use

```sh
cp entries.conf.example entries.conf   # then fill in the UUIDs
./build.py                 # needs python-pillow, python-numpy, librsvg and the Inter font
./preview                  # needs qemu-base, edk2-ovmf, refind, imagemagick; PREVIEW_KEYS=right to focus Windows
sudo ./install --dry-run   # shows each step
sudo ./install
```

To change the kernel command line, edit `entries.conf` and run `sudo ./install` again.

## Notes

- Requires rEFInd 0.14 and a 1920x1080 screen. Cards are 448 px (`big_icon_size`), so a tile is 504 px.
- rEFInd 0.14.2 ignores a bare `showtools` line. `refind.conf` fills all twelve tool slots with `netboot` instead, which shows nothing when there is no `ipxe.efi`.
- USB sticks are not shown. Boot them from the firmware's boot menu (see `docs/adr/0001-fixed-two-entry-boot-screen.md`).

Arch Linux and the Arch Linux logo are trademarks of the Arch Linux project. Windows and the Windows logo are trademarks of Microsoft. Both are used here only to identify the systems.
