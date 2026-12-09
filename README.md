# NBT-CarPlay 无线桥接镜像

[English README](README_EN.md)

**让老款宝马用上无线 CarPlay** —— 刷进 Radxa ZERO 3W 小板子的即插即用系统镜像。

**实际体验：钥匙一解锁，USB 就有电，板子自动开机。等你坐进车里点火，CarPlay 界面基本已经直接显示在屏幕上——全程不用掏手机，不用点任何按键，和原厂无线 CarPlay 体验一致。**

配合车机端开源项目使用：**推荐中文增强版 [nbt-carplay-headunit-cn](https://github.com/qq80782636/nbt-carplay-headunit-cn)**（仪表中文导航、菜单汉化、按键定制、倒车花屏修复，一键安装），也兼容原版 [valinet/nbt-android-auto](https://github.com/valinet/nbt-android-auto) 或 [JayJay3071/nbt-android-auto](https://github.com/JayJay3071/nbt-android-auto)。这两个项目让宝马 NBT 主机原生运行 CarPlay / Android Auto，但车机本身只支持有线连接。本镜像把一块 170 元左右的 Radxa ZERO 3W 小板子变成"无线桥"：iPhone 无线连板子，板子通过 USB 模拟有线 CarPlay 接入车机，实现**上车自动连接无线 CarPlay，手机全程不用掏出来**。

## 支持车型

搭载 **NBT 主机**（非 NBT EVO）的宝马车型，常见包括：

- 3系 F30/F31/F35（2012–2015）
- 5系 F10/F11/F18（2013–2016）
- X3 F25、X5 F15、X1 E84 等同时期 E/F 底盘车型

> 前提：车机已刷入 CarPlay 程序（有线已能用）。推荐直接刷中文增强版 [nbt-carplay-headunit-cn](https://github.com/qq80782636/nbt-carplay-headunit-cn)，exe一键安装+全中文教程。

## 特点

- **开机快**：冷启动约 21 秒开出热点，实测上车通电 **18 秒车机显示已连接、32 秒进入 CarPlay 界面**
- **无缝体验**：钥匙解锁车辆时 USB 即通电，板子提前开机；坐进车里点火时 CarPlay 已就位，无需掏手机、无需任何操作
- **零配置**：烧录到 TF 卡插上就用，蓝牙/WiFi 同名 `NBT-CarPlay`，iPhone 配对一次终身自动连
- **稳定**：基于 Radxa 官方 Debian 深度裁剪，砍掉桌面及全部无关组件，只跑桥接必需服务

## 实测速度（Radxa ZERO 3W + 高速 TF 卡）

> ⚠️ **TF 卡速度非常关键**：系统从 TF 卡启动，卡速直接影响开机时间。上面数据用的是高速卡实测。请务必使用闪迪/三星等大牌 **高速卡（认准 Class 10 / U3 / A2 标识，杂牌慢卡别用）**——用杂牌慢卡，开机时间可能翻倍。

| 项目 | 最终版 v2026.12.08 | 官方原版系统 |
|---|---|---|
| 通电 → 车机显示已连接 | **约 18 秒** | — |
| 已连接 → CarPlay 画面出现 | 约 15 秒（车机与手机握手固定耗时，任何方案都无法压缩） | — |
| 通电 → CarPlay 画面出现 | **约 32 秒** | — |
| 重新上车回连 | 约 20 秒全程自动（扫描发现约 5 秒 + 握手固定约 15 秒） | — |

> 其中 18→32 秒这段是 NBT 车机自己与 iPhone 握手的时间，任何方案都省不掉；板子本身已经把能压缩的都压缩了。

## 硬件清单（全部淘宝可买，总价约 200 元）

| 硬件 | 说明 | 参考价 |
|---|---|---|
| Radxa ZERO 3W | 1GB 或 2GB 内存版本均可 | 约 170 元 |
| TF 卡 | 8GB 以上，建议闪迪/三星等品牌高速卡，卡速直接影响开机速度，杂牌慢卡会让开机时间翻倍 | 约 20 元 |
| USB Type-C 数据线 | 连板子 OTG 口和车机 USB 口 | 家里一般都有 |

## 下载与刷机

去 [Releases](../../releases) 下载最新版镜像，**Rufus 直接选 `.img.xz` 文件刷入即可，不用解压**。

详细图文教程：[docs/刷机教程.md](docs/刷机教程.md)

刷机 5 分钟速览：
1. TF 卡插读卡器，打开 [Rufus](https://rufus.ie/zh/)
2. 设备选 TF 卡（认准容量），引导类型选下载的 `nbt-aggr2.img.xz`
3. 点开始，等显示"准备就绪"
4. Windows 弹"需要格式化磁盘"**一律点取消**
5. 卡插进板子，板子插车上 USB，iPhone 蓝牙搜 `NBT-CarPlay` 配对即可

## 原理

```
iPhone 〈蓝牙配对 + WiFi 数据〉 Radxa ZERO 3W 〈USB 模拟有线 CarPlay〉 NBT 车机
```

板子通过蓝牙向 iPhone 广播 CarPlay 配对信息，iPhone 自动连上板子的 5GHz WiFi 热点后，板子把无线 CarPlay 流量桥接到 USB 网络接口传给车机。对车机来说，效果和插了一根线完全一样。技术细节与启动优化分析见 [docs/技术细节.md](docs/技术细节.md)。

## 常见问题

**Q：在家插电搜不到热点/蓝牙？**
A：半分钟内出现都正常。超过半分钟还没搜到就是没起来，重刷一次，或换卡，或刷备用版镜像。

**Q：连上蓝牙但不出 CarPlay？**
A：最常见原因：**以前连过有线 CarPlay，旧车辆记录没删**。去「设置 → 通用 → CarPlay 车载」把旧车辆"忽略此车辆"后再配对。另外配对必须在车上进行，别在家提前配。

**Q：支持 Android 手机吗？**
A：无线 Android Auto 不需要这个板子——NBT 项目本身支持用成品适配器（如 E-Boda AA30）。本镜像专为无线 CarPlay 设计。

更多问题见 [docs/常见问题.md](docs/常见问题.md)。

## 致谢

- [valinet/nbt-android-auto](https://github.com/valinet/nbt-android-auto) —— NBT 主机 CarPlay/Android Auto 原版项目，无线桥接方案的设计者
- [JayJay3071/nbt-android-auto](https://github.com/JayJay3071/nbt-android-auto) —— 支持 CarPlay 仪表导航的中文友好分支
- Radxa 官方 Debian 系统为本镜像基础

## 免责与协议

本镜像基于 Debian Linux 及若干开源组件构建，仅用于学习研究，与宝马官方、Apple 公司无任何关联。刷机有风险，操作需自担。仓库文档以 MIT 协议发布，镜像内各组件遵循其原有开源协议。
