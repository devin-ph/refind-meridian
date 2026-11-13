# Boot screen (Meridian)

The screen rEFInd shows at power-on on this two-system machine, where Arch Linux or Windows is chosen.

## Language

**Boot screen**:
The rEFInd menu shown before any system starts: a split background and one card per system.
_Avoid_: Boot menu, bootloader theme, GRUB screen

**Entry**:
One system the boot screen can start. There are exactly two: Arch Linux and Windows.
_Avoid_: Option, boot option, OS tile

**Card**:
The picture that stands for an entry: a rounded plate in that system's own colours, carrying its official logo and its name.
_Avoid_: Icon, tile, button

**Focus ring**:
The light outline around the card of the entry that Enter would start.
_Avoid_: Selection, highlight, glow

**Split background**:
The screen behind the cards, Arch's navy on the left and Windows' indigo-blue on the right, meeting at the meridian.
_Avoid_: Wallpaper, banner

**Meridian**:
The vertical centre line of the screen, where the two halves of the split background meet and between the two cards.
_Avoid_: Divider, seam

## Relationships

- The **Boot screen** shows exactly two **Entries**, each drawn as one **Card**
- Each **Card** sits on its own system's half of the **Split background**, on either side of the **Meridian**
- The **Focus ring** surrounds exactly one **Card** at a time

## Flagged ambiguities

- "Selection" in rEFInd's own configuration means the image drawn behind the focused entry; here that image is the **Focus ring**, and "selection" is not used otherwise.
