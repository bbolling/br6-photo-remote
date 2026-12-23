# BR-6 photo remote for Fujifilm

![Illustration of the AODELAN BR-6 remote: front, cold-shoe mount, in hand, and mounted on a handheld rig below a Fujifilm X100VI](images/br6-remote.jpg)

*Illustration, not a product photo.*

The AODELAN BR-6 is a small Bluetooth remote that fits in a cold shoe. On my Fujifilm X100VI its button only started and stopped video, even with the camera in photo mode. I wanted it to take photos, so this patch changes the one instruction that sets the video command.

The script here patches the official firmware file, which you download from AODELAN yourself. Their firmware files aren't in this repo.

The patch changes three bytes: one for the button and two for the file's checksums. Everything else in the file stays exactly as AODELAN shipped it, including the pairing and radio code.

> [!WARNING]
> This could permanently kill your remote, and it may void the warranty. It's unofficial, AODELAN and Fujifilm have nothing to do with it, and there's no guarantee it will work for you. Only use it on a remote you own and can afford to lose.

## Tested on

| Remote | Firmware | Camera | Result |
|---|---|---|---|
| BR-6 (camera version) | 1.10 | Fujifilm X100VI | Takes photos |

That's one remote and one camera, updated with AodelanUSB on a Mac. The script's output is byte-for-byte the same as the file running on that remote.

If you try it on another Fujifilm body, open an issue and say how it went. I haven't tested it with any other camera brand.

## Before you start

You need a BR-6 on firmware 1.10, a Mac, a USB data cable and Python 3. AODELAN has a Windows updater too, but I haven't tried it.

Skip the "Camera and Phone" firmware (VP.10). I couldn't find the Fujifilm remote's Bluetooth ID anywhere in it.

Keep the official file after you patch it, since you'll need it to go back to stock.

## Install

1. Download "BR-6 (Supported Camera Versions)", firmware V1.10, from [AODELAN's firmware page](https://en.cn-aodelan.com/download/shanguangdeng521.html) and unzip it.
2. Patch it:

   ```bash
   python3 patch_br6.py BR6_PC_UPDATA_V1d10.bin
   ```

   This writes `BR6_V1.10_PHOTO.bin`. If your file isn't the exact official version, the script stops without writing anything.
3. Install AodelanUSB from the Mac App Store and open it.
4. Slide the remote to OFF and plug it into the Mac.
5. Within 10 seconds, press the red button twice, then hold it until the app shows the remote's details.
6. Check that the Product ID is BR-6 and the Application Version is 1.10. If either one is different, stop here.

   ![AodelanUSB showing Product ID BR-6 and Application Version 1.10](images/aodelanusb.png)

7. Click Download and choose `BR6_V1.10_PHOTO.bin`. The update starts right away.
8. **Don't unplug anything until it says "Download OK!"**

The app will still say 1.10 afterward because the patch leaves the version number alone.

## Undo

Repeat steps 3 to 8 with the official `BR6_PC_UPDATA_V1d10.bin`. That should bring the video button back, though I haven't needed to try it. Installing any official update will also remove the patch.

## How it behaves

On my X100VI, in single-shot mode with AF-S, a quick tap focuses the camera. If it's already in focus, the tap takes the photo. Holding the button down also takes one.

Don't hold it much past 2 seconds. At around 2.5 seconds the remote drops the connection and goes into pairing mode, which the stock firmware does as well. I got that timing from the code and a simulation of it, so treat it as approximate.

The button is a plain on/off switch, so a real half-press isn't possible. The patched remote also can't start video on the camera anymore.

## How it works

The BR-6 tells the camera it's a TG-BT1, Fujifilm's own Bluetooth tripod grip. Each time the button changes, it sends three bytes, `00 00 XX`:

| `XX` | Meaning |
|---|---|
| `00` | Released |
| `10` | Half-press (focus) |
| `30` | Full press (photo) |
| `40` | Video record |

The firmware is unencrypted RISC-V code, and file offsets from `0x8000` match flash addresses. This is the instruction that adds the video code when the button is down, before and after the patch:

```text
0x8788:  13 64 04 04   ori s0, s0, 0x40   ; video
0x8788:  13 64 04 03   ori s0, s0, 0x30   ; photo
```

The update file has a 16-byte header at `0x200` with two checksums in it:

| Offset | Contents |
|---|---|
| `0x207` to `0x208` | Sum of bytes `0x8000` to `0x73FFF`, low 16 bits, big-endian |
| `0x20F` | Sum of bytes `0x200` to `0x20E`, low 8 bits |

Both sums check out in all four official AODELAN files I compared: BR-6 1.10, BR-6 VP.10, BR-3 1.13 and BR3B 4.01. I didn't find a signature, and the remote accepted the patched file.

Fixing the checksums brings the patch to three bytes:

| Offset | Before | After | Why |
|---|---|---|---|
| `0x878B` | `04` | `03` | Video code to photo code |
| `0x208` | `E4` | `E3` | Firmware checksum |
| `0x20F` | `D7` | `D6` | Header checksum |

SHA-256 of the official file:

```text
c44cb0337f5763f2df46f1f2842f77d957ae9663a69fe9d2cd0694c324819766
```

## Credits

These two projects had already worked out the TG-BT1 button codes:

- [bruuno-studio/cyd-fuji-power-zoom](https://github.com/bruuno-studio/cyd-fuji-power-zoom)
- [openfugaku/openfugaku-tools](https://github.com/openfugaku/openfugaku-tools)

## License

The script and this write-up are under the [MIT License](LICENSE). That doesn't cover AODELAN's firmware, which isn't included. AODELAN, Fujifilm and the other names here belong to their owners.
