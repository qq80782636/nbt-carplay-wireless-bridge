# NBT Wireless CarPlay Bridge · One-Click Writer

[![中文](https://img.shields.io/badge/%F0%9F%87%A8%F0%9F%87%B3%20%E4%B8%AD%E6%96%87%E7%89%88-%E7%82%B9%E8%BF%99%E9%87%8C-red?style=for-the-badge)](README_CN.md) [![English](https://img.shields.io/badge/EN-English-blue?style=for-the-badge)](README.md)



> **Release v2026.12.14 — the reconnect-fix build**: on top of the drop fixes, this build fixes **reconnecting after a disconnect sometimes hanging on the idle screen (connected but no video)**. The system image was rebuilt from scratch — faster boot, more stable connection. If you flashed an earlier build, reflash with the latest writer below.
**Wireless CarPlay for classic BMWs** — a one-click writer tool plus a plug-and-play bridge image that turns a Radxa ZERO 3W board into a wireless CarPlay bridge.

**The experience: unlock the car, USB powers up, the board boots. By the time you sit down and start the engine, CarPlay is already on screen — no phone out of your pocket, no buttons pressed. After 74 iterations, cold boot is faster than the head unit itself, faster than plugging in a cable.**

Works with the head-unit-side open source projects: **the Chinese-enhanced edition [nbt-carplay-headunit-cn](https://github.com/qq80782636/nbt-carplay-headunit-cn) is recommended**, and it is also compatible with the original [valinet/nbt-android-auto](https://github.com/valinet/nbt-android-auto) or [JayJay3071/nbt-android-auto](https://github.com/JayJay3071/nbt-android-auto).

## v2026.12.14 — the reconnect fix

12.13 stopped the drops-every-few-minutes, but real-car testing showed **the automatic reconnect afterwards could hang on the idle screen** — connected, yet no video, forcing you to unplug the board. This build rebuilds the system image around the reconnect chain: reconnects reliably bring the picture back, with faster boot and a more stable link.

### What fixed the drops in 12.13

The previous image dropped the connection every few minutes. Root causes, all three required:

1. **Missing DHCP service**: the trimmed-down system ran the access point with no DHCP server, so the iPhone never got an IP address on the Wi-Fi link. The CarPlay session could not survive and iOS tore down Wi-Fi about a minute later — every "drop" was the phone rescuing itself. dnsmasq now hands out 10.42.0.x leases.
2. **Broken service discovery**: the stripped avahi-browse does not support `-k`, so the browsing process exited instantly; handled with a compatibility wrapper.
3. **Bridge multicast snooping disabled**: `br0` multicast snooping was eating the multicast traffic that mDNS and IPv6 neighbor discovery depend on.

Boot time got a major upgrade too: boot.scr reads the kernel straight from fixed sectors, U-Boot hands over in ~2.2 seconds, and **Bluetooth is up about 8 seconds after power-on** — CarPlay is waiting for you before the head unit even wakes up.

## One-Click Writer

No extraction, no Rufus, no third-party tools — **download one exe, pick the drive, click once, done**.

![English UI](docs/images/writer-en.png)

- **Zero setup**: the bridge image is embedded in the program; single portable file, works on Windows 7–11
- **Bilingual**: switch between Chinese and English with one click (top-right corner)
- **Safe by design**: auto-detects USB drives, double confirmation before writing, live progress and logs
- **Clean**: the image is encrypted inside the exe, decrypted in memory and streamed straight to the TF card — nothing ever touches your disk

![中文界面](docs/images/writer-cn.png)

**Grab the latest writer exe from [Releases](../../releases) and run it as administrator.**

> Open-source notes: the full writer source lives in [writer/](writer/). The image encryption key is redacted and the image itself is not part of this repo — genuine images are distributed only through the official exe in Releases.

## Supported cars

BMW models with the **NBT** head unit (not NBT EVO), commonly:

- 3 Series F30/F31/F35 (2012–2015)
- 5 Series F10/F11/F18 (2013–2016)
- X3 F25, X5 F15, X1 E84 and other E/F-chassis cars of the same era

> Prerequisite: the head unit already runs wired CarPlay (via the nbt-android-auto project).

## Highlights

- **Faster than the head unit**: ready in ~10 seconds from power-on — the bridge is up before the iDrive screen finishes booting
- **Seamless**: fully automatic on cold and warm starts, indistinguishable from factory wireless CarPlay
- **Zero audio compromise**: no latency, no quality loss compared to wired CarPlay
- **Zero configuration**: flash the TF card, plug in, pair the iPhone once — automatic forever after

## Measured speed (Radxa ZERO 3W + high-speed TF card)

| Metric | Latest | Early version |
|---|---|---|
| Power-on → Bluetooth/hotspot ready | **~10 s** | 21 s |
| Power-on → CarPlay on screen | Faster than the head unit boot itself | — |

> ⚠️ **TF card speed matters**: use a brand-name high-speed card (look for A2 / U3 ratings). Cheap slow cards will noticeably slow down boot.

## Hardware list (~$30 total)

| Item | Notes |
|---|---|
| Radxa ZERO 3W | with or without pin header, non-eMMC version with TF slot |
| TF card | brand-name high-speed (A2 recommended) |
| TF card reader | for flashing the image |
| USB-A to USB-C cable | connects the board's OTG port to the car |
| 3D-printed case | optional |

## Flashing & usage

**Flash in 3 steps:**
1. Insert the TF card into a reader connected to your PC, open the writer (as administrator)
2. Pick the card's drive from the dropdown, click "Write Now" and wait
3. Move the card into the board (if Windows asks to format the card, **always click Cancel**)

**First use in 3 steps:**
1. Connect the board to the car's USB port via the OTG port
2. iPhone Settings → General → CarPlay → Available Cars — **forget the old car**
3. Pair Bluetooth with `NBT-CarPlay`, join WiFi as prompted — wireless CarPlay starts

Afterwards everything is automatic.

## How it works

```
iPhone 〈Bluetooth pairing + WiFi data〉 Radxa ZERO 3W 〈USB emulating wired CarPlay〉 NBT head unit
```

The board advertises CarPlay pairing over Bluetooth; the iPhone joins the board's 5GHz WiFi hotspot, and the board bridges wireless CarPlay traffic onto the USB network interface feeding the head unit. To the car, it is indistinguishable from a cable. The system is a hand-crafted, ultra-minimal Buildroot Linux (~50 MB) — kernel and boot scripts optimized byte by byte for boot speed.

## Support the project

Free and open source. If it helped you, tips are welcome via [Ko-fi](https://ko-fi.com/80782636).

## Credits

- [valinet/nbt-android-auto](https://github.com/valinet/nbt-android-auto) — the original NBT CarPlay/Android Auto project, designer of the wireless bridge scheme
- [JayJay3071/nbt-android-auto](https://github.com/JayJay3071/nbt-android-auto) — Chinese-friendly fork with cluster navigation support

## Disclaimer & license

For learning and research only. Not affiliated with BMW or Apple. Flash at your own risk. Documentation and writer source in this repo are MIT-licensed; components inside the image keep their original licenses.
