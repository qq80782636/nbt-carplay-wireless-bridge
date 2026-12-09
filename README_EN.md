# NBT-CarPlay Wireless Bridge Image

**Wireless CarPlay for older BMWs** — a ready-to-flash system image for the Radxa ZERO 3W board.

**Real-world experience: the moment you unlock the car, USB power comes on and the board boots. By the time you sit down and start the engine, the CarPlay screen is already up — your phone never leaves your pocket, and you never touch a single button. Just like factory wireless CarPlay.**

Designed to work with [valinet/nbt-android-auto](https://github.com/valinet/nbt-android-auto) or [JayJay3071/nbt-android-auto](https://github.com/JayJay3071/nbt-android-auto). Those projects bring CarPlay / Android Auto to BMW NBT head units, but the head unit itself only supports **wired** connections. This image turns a ~170 CNY (~$25) Radxa ZERO 3W board into a "wireless bridge": your iPhone connects to the board wirelessly, and the board emulates a wired CarPlay connection to the head unit over USB. The result: **CarPlay connects automatically every time you get in the car — your phone never leaves your pocket.**

[中文文档](README.md)

## Supported Vehicles

BMWs with the **NBT head unit** (not NBT EVO), commonly including:

- 3 Series F30/F31/F35 (2012–2015)
- 5 Series F10/F11/F18 (2013–2016)
- X3 F25, X5 F15, X1 E84 and other E/F-chassis models of the same era

> Prerequisite: your NBT head unit must already run valinet's or JayJay's nbt-android-auto (i.e. wired CarPlay already works). See the upstream project docs for head-unit flashing.

## Features

- **Fast boot**: hotspot up in ~21 seconds from power-on; in-car measured **~18 s to "connected" on the head unit, ~32 s to the CarPlay screen**
- **Seamless experience**: the board powers on as soon as you unlock the car; CarPlay is already up by the time you start the engine — zero interaction needed
- **Zero configuration**: flash to a TF card and plug in — Bluetooth and WiFi share the name `NBT-CarPlay`; pair once and it connects forever
- **Stable**: based on the official Radxa Debian image, heavily stripped down — no desktop, no unrelated services, only what the bridge needs

## Measured Speed (Radxa ZERO 3W + high-speed TF card)

> ⚠️ **TF card speed matters a lot**: the system boots from the TF card, so card speed directly affects boot time. The numbers above were measured with a high-speed card. Use a brand-name **high-speed card** (SanDisk/Samsung, look for Class 10 / U3 / A2 ratings) — a cheap slow card can double boot time.

| Milestone | Final release v2026.12.08 | Stock Radxa OS |
|---|---|---|
| Power-on → head unit shows connected | **~18 s** | — |
| Connected → CarPlay screen | ~15 s (fixed handshake time between head unit and iPhone — no solution can compress this) | — |
| Power-on → CarPlay screen | **~32 s** | — |
| Re-entry reconnect | ~20 s, fully automatic (~5 s discovery + ~15 s fixed handshake) | — |

> The 18→32 s gap is the NBT head unit negotiating with the iPhone — no bridge solution can compress it. Everything on the board side has already been optimized.

## Hardware (approx. $25-30 total)

| Item | Notes |
|---|---|
| Radxa ZERO 3W | 1GB or 2GB RAM both fine (~170 CNY) |
| TF card | 8GB+, brand-name high-speed card recommended — card speed directly affects boot time |
| USB Type-C cable | connects the board's OTG port to the car's USB port |

## Download & Flashing

Download the latest image from [Releases](../../releases). **Rufus can flash the `.img.xz` file directly — no need to decompress.**

Detailed guide (Chinese): [docs/刷机教程.md](docs/刷机教程.md)

Quick steps:
1. Insert TF card reader, open [Rufus](https://rufus.ie/) as administrator
2. Select your TF card (double-check the capacity!), choose the downloaded `nbt-aggr2.img.xz`
3. Click Start, wait for "READY"
4. If Windows asks to format the drive — **always click Cancel**
5. Insert the card into the board, plug the board into the car's USB, pair `NBT-CarPlay` in iPhone Bluetooth settings

**Important**: if you previously used wired CarPlay, you must first remove the old vehicle in iPhone Settings → General → CarPlay ("Forget This Car"), otherwise pairing will fail.

## How It Works

```
iPhone 〈Bluetooth pairing + WiFi data〉 Radxa ZERO 3W 〈USB-emulated wired CarPlay〉 NBT head unit
```

The board broadcasts CarPlay pairing information over Bluetooth. Once the iPhone joins the board's 5GHz WiFi hotspot, the board bridges the wireless CarPlay traffic to the head unit through a USB NCM network interface. To the head unit it looks exactly like a wired connection. See [docs/技术细节.md](docs/技术细节.md) (Chinese) for boot-time optimization analysis.

## FAQ

**Q: Can't find the hotspot/Bluetooth after powering on?**
A: It should appear within 30 seconds. If it doesn't, the system failed to boot — reflash, try another TF card, or use the backup image.

**Q: Bluetooth pairs but CarPlay never appears?**
A: Most common cause: stale wired-CarPlay vehicle record on the iPhone. Remove it in Settings → General → CarPlay, then re-pair in the car. Also note pairing must be done with the board plugged into the car, not at home.

**Q: Does it support Android phones?**
A: Wireless Android Auto doesn't need this board — the NBT project supports off-the-shelf adapters (e.g. E-Boda AA30). This image is purpose-built for wireless CarPlay.

More in [docs/常见问题.md](docs/常见问题.md) (Chinese).

## Credits

- [valinet/nbt-android-auto](https://github.com/valinet/nbt-android-auto) — the original NBT CarPlay/Android Auto project and designer of the wireless bridge approach
- [JayJay3071/nbt-android-auto](https://github.com/JayJay3071/nbt-android-auto) — fork with CarPlay instrument-cluster navigation
- Based on the official Radxa Debian image

## Disclaimer & License

Built on Debian Linux and various open-source components. For research and educational use only. Not affiliated with BMW or Apple. Flash at your own risk. Documentation in this repository is MIT-licensed; components inside the image retain their original licenses.
