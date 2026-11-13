# The boot screen shows exactly two hand-written entries

The boot screen is designed around two systems, Arch Linux and Windows: each has its own card, and the background is split at the screen's centre so that each card sits on its own system's colour. rEFInd centres its row of entries, so the cards line up with the split only when there are exactly two. We therefore write both entries by hand in `entries.conf` and turn automatic scanning off (`scanfor manual`), instead of letting rEFInd discover loaders.

## Consequences

- A USB stick or other external disk does not appear on the boot screen; it is started from the firmware's own boot menu.
- A new kernel (for example `linux-lts`) or a third system needs a new entry, a new card and a redrawn background.
- The kernel command line lives in `entries.conf` alone. `/boot/refind_linux.conf`, which rEFInd reads only for loaders it discovers itself, was removed so that there is one place to edit.

## Considered options

- **Scan external disks as well** (`scanfor manual,external`): rejected; a plugged-in stick adds a third, unthemed card and moves both cards off the split, on a screen seen every day, to serve a rare event.
- **Keep automatic scanning and hide the extras**: rejected; rEFInd cannot rename discovered entries, and fallback or submenu entries can still appear.
