# `SAVE.DAT` Layout (ULJS00441 — Nendoroid Generation)

Verified against `EBOOT.ELF` (`0x166ff4` write header/checksum, `0x167034` verify header/checksum, `0x1670e8` 64-bit checksum, `0x167348..0x1673c4` load unpack, `0x1676c0..0x167748` save pack) and real game-written saves with PPSSPP `[SystemParam] EncryptSave = False`.

## Checksum (`0x1670e8`)

Over `buf[0x08 : total_size]` (little-endian `u32 lo, u32 hi` stored at `0x00..0x08`):

```python
t0 = 0
a3 = 1
for idx, b in enumerate(data, start=1):
    t0 = (t0 + b * idx) & 0xFFFFFFFF
    a3 = (a3 * ((t0 + b) & 0xFFFFFFFF)) & 0xFFFFFFFF
# offset 0x00 = a3 ($v0), offset 0x04 = t0 ($v1)
```

Applies identically to both:
- `ULJS00441GAME0000/SAVE.DAT` (magic `b"NNDG"`, version `0x00010000`, size `0x9b28` = 39,720 bytes)
- `ULJS00441SYSTEM/SAVE.DAT` (magic `b"NNDS"`, version `0x00010000`, size `0x20` = 32 bytes)

## `ULJS00441GAME0000/SAVE.DAT` Structure (`0x9b28` bytes)

| File Offset | Size | Runtime RAM Target | Contents |
|---|---:|---|---|
| `0x0000` | `0x0008` | — | `u32 csum_lo`, `u32 csum_hi` |
| `0x0008` | `0x0004` | — | Magic `b"NNDG"` (`0x47444e4e`) |
| `0x000c` | `0x0004` | — | Version `0x00010000` |
| `0x0010` | `0x0004` | — | Total size `0x00009b28` |
| `0x0014` | `0x0004` | — | Reserved (`0`) |
| `0x0018` | `0x3840` | `*(base+0x234538) + 0x0000` | Character stats table (stride `0x154` = 340 B per slot, slots `0..41`; playable IDs `0..8, 10..20, 22..23`) |
| `0x3858` | `0x0018` | `*(base+0x234538) + 0x3fc0` | Active party: `+0x00` u32 init flag (`1`), `+0x04..+0x14` `u32[4]` active char IDs (`0xffffffff`=empty), `+0x14` u32 count (`1..4`) |
| `0x3870` | `0x0084` | `*(base+0x234538) + 0x3fd8` | Bench roster: `+0x00..+0x80` `u32[32]` bench char IDs (`0xffffffff`=empty), `+0x80` u32 bench count |
| `0x38f8` | `0x5ea8` | `CProgressManager + 0x0010` | Progress, missions, maps, flags, money, inventory (`save_off = 0x38e8 + pm_off`) |
| `0x97a0` | `0x0384` | `CProgressManager + 0x5ed8` | Save point / map state (`0x97b8`: ASCII current script/map name, e.g. `ch00_Gakkou_main00`) |

### Character Slot (`0x0018 + slot * 0x154`)
- `+0x00` (`u32`): character data/model ID (slot index is the game's character ID used in active party / Lua)
- `+0x04` (`u32`): EXP
- `+0x08` (`u16`): Level (`1..99`)
- `+0x0a` (`u16`): Current HP
- `+0x0c` (`u16`): Max HP
- `+0x0e` (`u16`): Heart / Mood (`0..600`+)
- `+0x10..+0x1c` (`u16[6]`): STR, CUTE, VIT, AGI, MIND, LUCK

### `CProgressManager` Fields inside `SAVE.DAT` (`save_off = 0x38e8 + pm_off`)
- `0x38f8..0x3a78` (`pm+0x0010`, `0x180` B): Mission status bytes:
  - `0x38f8..0x3977`: Main scenarios `0..127` (33 valid in `mainscenario_00.bin`)
  - `0x3978..0x39f7`: Sub-missions `0..127` (62 disc + 5 DLC in `submission_00.bin`)
  - `0x39f8..0x3a77`: Freemaps `0..127` (11 in `freemap_00.bin`)
  - Bits: `0x01` active, `0x02` unlocked/released, `0x04` inspected, `0x08` cleared (`GetChapter` checks cleared main scenarios)
- `0x3a78..0x3b78` (`pm+0x0190`, `0x100` B): Map release/usable/inspected flags (`0x07` = fully unlocked & inspected)
- `0x3b78..0x3b98` (`pm+0x0290`, `0x20` B): System flags bitset (256 bits)
- `0x3b98..0x3bd8` (`pm+0x02b0`, `0x40` B): Event flags bitset (512 bits)
- `0x3bd8..0x3c38` (`pm+0x02f0`, `0x60` B): Local flags bitsets (3 × 32 B)
- `0x3c98` (`pm+0x03b0`, `u32`): Money (`G`)
- `0x3c9c..0x89dc` (`pm+0x03b4`, `0x670` × 12 B): Inventory slots `(u32 type, u32 id, u32 count)`, `type=0xffffffff` = empty
- `0x9018` (`pm+0x5730`): Extra unlock bitset
