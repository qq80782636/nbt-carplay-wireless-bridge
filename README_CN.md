# NBT-CarPlay 无线桥接 · 一键写入工具

[![中文](https://img.shields.io/badge/%F0%9F%87%A8%F0%9F%87%B3%20%E4%B8%AD%E6%96%87%E7%89%88-%E7%82%B9%E8%BF%99%E9%87%8C-red?style=for-the-badge)](README_CN.md) [![English](https://img.shields.io/badge/EN-English-blue?style=for-the-badge)](README.md)



> **v2026.12.14 正式发布 —— 断联回连修复版**：在12.13断联修复的基础上，进一步修复**断开后回连有概率卡在主界面（显示已连接但画面不出）**的问题。镜像系统整体重做，开机更快、连接更稳。刷过旧版的车友请用最新写入器重新刷写。
**让老款宝马用上无线 CarPlay** —— 一键写入工具 + 即插即用桥接镜像，把一块 Radxa ZERO 3W 小Radxa ZERO 3W 主板变成无线 CarPlay 桥。

**实际体验：钥匙一解锁，USB 就有电，Radxa ZERO 3W 主板自动开机。等你坐进车里点火，CarPlay 已经直接显示在屏幕上——全程不用掏手机，不用点任何按键。经过 74 个版本迭代优化，冷启动速度快于车机开机，比插线还快。**

配合车机端开源项目使用：**推荐中文增强版 [nbt-carplay-headunit-cn](https://github.com/qq80782636/nbt-carplay-headunit-cn)**（仪表中文导航、菜单汉化、按键定制、一键安装），也兼容原版 [valinet/nbt-android-auto](https://github.com/valinet/nbt-android-auto) 或 [JayJay3071/nbt-android-auto](https://github.com/JayJay3071/nbt-android-auto)。

## v2026.12.14 断联回连修复说明

12.13 解决了"每隔几分钟掉线"，但实测发现**掉线后自动回连时有概率卡在主界面**——显示已连接、画面却不出来，只能插拔板子。本版针对回连链路整体重做镜像系统，回连稳定进入画面，开机更快、连接更稳。

### 附：12.13 断联修复的三处根因

上一版镜像每隔几分钟掉线的根因已定位并修复，三点缺一不可：

1. **补上 DHCP 服务**：精简系统里热点没有分配 IP 的服务，iPhone 连上 WiFi 拿不到地址，CarPlay 会话无法维持，约一分钟后 iOS 主动断开 WiFi——之前所有的"断联"其实是手机拿不到网络后自救。现由 dnsmasq 分配 10.42.0.x 地址。
2. **修复服务发现**：精简系统的 avahi-browse 不支持 `-k` 参数导致浏览进程秒退，已兼容处理。
3. **关闭网桥组播嗅探**：`br0` 的 multicast snooping 会掐断 mDNS 与 IPv6 邻居发现的组播流量。

启动速度同步大幅优化：boot.scr 直读固定扇区加载内核，U-Boot 到内核仅需约 2.2 秒，**插电约 8 秒蓝牙就绪**，车机还没起来 CarPlay 已经在等你。

## 一键写入工具

不用解压、不用 Rufus、不用任何第三方软件——**下载一个 exe，选盘，点一下，完事**。

![中文界面](docs/images/writer-cn.png)

- **开箱即用**：镜像已内嵌在程序里，单文件免安装，Win7–Win11 通用
- **中英双语**：右上角一键切换界面语言
- **防呆设计**：自动识别 USB 盘、写入前二次确认、全程进度与日志
- **安全干净**：镜像加密内嵌，内存中解密直写 TF 卡，不在硬盘落任何临时文件

![English UI](docs/images/writer-en.png)

**去 [Releases](../../releases) 下载最新版写入器 exe，右键管理员运行即可。**

> 开源说明：写入器完整源码在 [writer/](writer/) 目录。镜像加密密钥已脱敏、镜像文件不随仓库发布——正版镜像只通过 Release 里的官方 exe 分发。

## 支持车型

搭载 **NBT 主机**（非 NBT EVO）的宝马车型，常见包括：

- 3系 F30/F31/F35（2012–2015）
- 5系 F10/F11/F18（2013–2016）
- X3 F25、X5 F15、X1 E84 等同时期 E/F 底盘车型

> 前提：车机已刷入 CarPlay 程序（有线已能用）。推荐直接刷中文增强版 [nbt-carplay-headunit-cn](https://github.com/qq80782636/nbt-carplay-headunit-cn)。

## 特点

- **快于车机**：冷启动约 10 秒就位，车机自己还没开完机，桥已经准备好了
- **无感连接**：冷热启动全程自动，上车即连，体验和原厂无线 CarPlay 一致
- **音质零损耗**：对比有线 CarPlay 无延迟、无衰减，体验完全一致
- **零配置**：写入 TF 卡插上就用，iPhone 配对一次终身自动连

## 实测速度（Radxa ZERO 3W + 高速 TF 卡）

| 项目 | 最新版 | 早期版本 |
|---|---|---|
| 通电 → 蓝牙/热点就位 | **约 10 秒** | 21 秒 |
| 通电 → CarPlay 画面出现 | 快于车机自身启动，上车即见 | — |

> ⚠️ **TF 卡速度很关键**：请务必使用闪迪/三星等大牌高速卡（认准 A2 / U3 标识），杂牌慢卡会拖慢开机。

## 硬件清单（全部淘宝可买，总价约 200 元）

| 硬件 | 说明 | 参考价 |
|---|---|---|
| 瑞莎 Radxa ZERO 3W | 有无排针都可以，无 eMMC 版本，可插 TF 卡 | 约 110–175 元 |
| TF 卡 | 品牌高速卡（推荐 A2） | 约 20 元 |
| TF 读卡器 | 写入镜像用 | 约 10 元 |
| USB A to C 数据线 | 插Radxa ZERO 3W 主板 OTG 口连车机 | 家里一般都有 |
| 3D 打印外壳 | 可选，美观防呆 | — |

## 刷机与使用

**刷机 3 步：**
1. TF 卡插读卡器连电脑，打开写入工具（管理员运行）
2. 下拉选 TF 卡对应盘符，点「一键写入」等完成
3. 卡插进Radxa ZERO 3W 主板（Windows 提示格式化**一律点取消**）

**首次使用 3 步：**
1. Radxa ZERO 3W 主板用 USB A to C 线插车机 USB 口
2. iPhone 设置 → 通用 → CarPlay 车载 → 可用的汽车，**忽略旧车**
3. 蓝牙搜 `NBT-CarPlay` 配对，按提示连 WiFi，即进无线 CarPlay

之后上车全自动，什么都不用管。

详细图文教程：[docs/刷机教程.md](docs/刷机教程.md) ｜ 常见问题：[docs/常见问题.md](docs/常见问题.md) ｜ 技术细节：[docs/技术细节.md](docs/技术细节.md)

## 原理

```
iPhone 〈蓝牙配对 + WiFi 数据〉 Radxa ZERO 3W 〈USB 模拟有线 CarPlay〉 NBT 车机
```

Radxa ZERO 3W 主板通过蓝牙向 iPhone 广播 CarPlay 配对信息，iPhone 自动连上Radxa ZERO 3W 主板的 5GHz WiFi 热点后，Radxa ZERO 3W 主板把无线 CarPlay 流量桥接到 USB 网络接口传给车机。对车机来说，效果和插了一根线完全一样。系统基于 Buildroot 手工定制的超精简 Linux（约 50MB），从内核到启动脚本为开机速度逐字节优化。

## 打赏与支持

项目开源免费。如果帮到你，欢迎打赏支持持续迭代：

- 微信/抖音：见写入器界面二维码
- 海外用户：[Ko-fi](https://ko-fi.com/80782636)

## 致谢

- [valinet/nbt-android-auto](https://github.com/valinet/nbt-android-auto) —— NBT 主机 CarPlay/Android Auto 原版项目，无线桥接方案的设计者
- [JayJay3071/nbt-android-auto](https://github.com/JayJay3071/nbt-android-auto) —— 支持 CarPlay 仪表导航的中文友好分支

## 免责与协议

本项目仅用于学习研究，与宝马官方、Apple 公司无任何关联。刷机有风险，操作需自担。仓库文档与写入器源码以 MIT 协议发布，镜像内各组件遵循其原有开源协议。
