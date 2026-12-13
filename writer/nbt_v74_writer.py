# NOTE: the encryption key bytes are zeroed in this public copy.
# The image payload (v74.enc) is NOT part of the repo - it ships inside the release exe.
# -*- coding: utf-8 -*-
"""NBT wireless CarPlay bridge image one-click writer.
Encrypted image embedded, decrypted in memory, written straight to physical disk.
"""
import ctypes
import json
import lzma
import os
import subprocess
import sys
import threading
import tkinter as tk
from tkinter import ttk, messagebox

from Crypto.Cipher import AES

# --- embedded obfuscated key (split+xor, casual-extraction barrier) ---
_K1 = bytes.fromhex('0000000000000000')
_K2 = bytes.fromhex('0000000000000000')
_K3 = bytes.fromhex('0000000000000000')
_K4 = bytes.fromhex('0000000000000000')
_K5 = bytes.fromhex('0000000000000000')
_PAD = bytes.fromhex  # placeholder: key bytes zeroed in the public repo('40' * 8)


def _key():
    part = bytes(a ^ b for a, b in zip(_K1, _PAD))
    return part + _K3 + _K4 + _K5


def res_path(name):
    base = getattr(sys, '_MEIPASS', os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, name)


INTRO_CN = (
    '【这是什么】\n'
    'NBT 主机无线 CarPlay 升级方案。本工具把桥接器系统一键写入 TF 卡，\n'
    '配合Radxa ZERO 3W 主板，让你的车从有线 CarPlay 升级为无线 CarPlay——\n'
    '比插线更快，冷热启动皆全程无感连接。\n'
    '对比有线 CarPlay：音质无延迟、无衰减，体验完全一致。\n'
    '\n'
    '适用对象：NBT 主机已刷有线 CarPlay 并能正常使用的车友。\n'
    '经过 74 个版本迭代优化，冷启动速度已快于车机启动！\n'
    '\n'
    '【需要准备】\n'
    '① 瑞莎 Radxa ZERO 3W 迷你主板（有无排针都可以，无 eMMC 版本，可插 TF 卡）\n'
    '② 品牌高速 TF 卡（推荐 A2）  ③ TF 读卡器\n'
    '④ USB A to C 数据线（插Radxa ZERO 3W 主板 OTG 口）  ⑤ 3D 打印外壳（可选）\n'
    '\n'
    '【怎么刷】\n'
    '① TF 卡插读卡器连电脑  ② 下方选择对应盘符  ③ 点「一键写入」等完成\n'
    '④ 拔出 TF 卡插进Radxa ZERO 3W 主板（Windows 提示格式化一律点取消）\n'
    '\n'
    '【怎么用】\n'
    '① Radxa ZERO 3W 主板用 USB A to C 线插车机 USB 口\n'
    '② 首次使用前：iPhone 设置 → 通用 → CarPlay 车载 → 可用的汽车，忽略旧车\n'
    '③ 手机蓝牙搜 NBT-CarPlay 配对，按提示连 WiFi，即进无线 CarPlay\n'
    '④ 之后上车全自动：冷启动约 10 秒连上，比车机开机还快，全程无感\n'
    '\n'
    '【注意】写入会清空目标盘全部数据，选错盘后果自负，请核对容量和盘符！\n'
    '\n'
    '布拉格原创 · 开源主页 github.com/qq80782636'
)

INTRO_EN = (
    '[What is this]\n'
    'Wireless CarPlay upgrade for BMW NBT head units. This tool writes the\n'
    'bridge system image to a TF card in one click. Paired with the bridge\n'
    'board, your wired CarPlay becomes wireless — faster than plugging in,\n'
    'seamless on both cold and warm starts.\n'
    'vs wired CarPlay: zero audio latency, zero quality loss.\n'
    '\n'
    'For: NBT owners who already have wired CarPlay working.\n'
    'After 74 iterations, cold boot is now faster than the head unit itself!\n'
    '\n'
    '[You need]\n'
    '1. Radxa ZERO 3W board (with/without pin header, non-eMMC, TF card slot)\n'
    '2. Brand-name high-speed TF card (A2 recommended)  3. TF card reader\n'
    '4. USB-A to USB-C cable (plugs into board OTG port)  5. 3D-printed case (optional)\n'
    '\n'
    '[How to flash]\n'
    '1. Insert TF card into reader, connect to PC  2. Select the drive below\n'
    '3. Click "Write Now" and wait  4. Move the TF card into the bridge board\n'
    '(If Windows asks to format the card, always click Cancel)\n'
    '\n'
    '[How to use]\n'
    '1. Connect the board to the car USB port via the OTG port\n'
    '2. First time: iPhone Settings -> General -> CarPlay -> Available Cars,\n'
    '   forget the old car\n'
    '3. Pair Bluetooth with NBT-CarPlay, join WiFi as prompted — wireless CarPlay\n'
    '4. Afterwards fully automatic: connects in ~10s from cold boot, seamless\n'
    '\n'
    '[Warning] Writing erases ALL data on the target disk. Double-check the\n'
    'drive letter and capacity — you are responsible for picking the right disk!\n'
    '\n'
    'By Prague (BulaGe) · Open source: github.com/qq80782636'
)

TR = {
    'title': ('布拉格 NBT 无线CarPlay 桥接器 · 一键写入工具',
              'Prague NBT Wireless CarPlay Bridge · One-Click Writer'),
    'subtitle': ('无线CarPlay · Radxa ZERO 3W 专用',
                 'Wireless CarPlay · for Radxa ZERO 3W'),
    'sig': ('布拉格原创 · 开源主页 github.com/qq80782636',
            'By Prague · Open source github.com/qq80782636'),
    'board_cap': ('主板（OTG口已标注）', 'Board (OTG port marked)'),
    'product_cap': ('成品效果（3D打印外壳+编织线）', 'Finished build (3D-printed case)'),
    'target': ('目标盘：', 'Target disk:'),
    'refresh': ('刷新', 'Refresh'),
    'write': ('一键写入', 'Write Now'),
    'free': ('本程序开源免费 · 自愿打赏', 'Free & open source · tips welcome'),
    'osite': ('开源主页 github.com/qq80782636', 'Open source github.com/qq80782636'),
    'contact': ('抖音号：布拉格381740018      微信：kk80782636',
                'Douyin: 381740018      WeChat: kk80782636'),
    'scan': ('扫码打赏 · 扫码进群 →', 'Scan to join or tip →'),
    'cap_group': ('抖音群', 'Douyin Group'),
    'cap_dy': ('抖音号', 'Douyin'),
    'cap_wx': ('微信号', 'WeChat'),
    'cap_pay': ('微信打赏', 'Tip (Ko-fi)'),
    'disclaimer': ('免责声明：本工具为开源免费项目，仅供学习交流，刷机有风险，操作后果由使用者自行承担',
                   'Disclaimer: free open-source project for learning purposes only. Flash at your own risk.'),
    'noletter': ('无盘符', 'no letter'),
    'diskfmt': ('磁盘{} · {} · {}GB · {}', 'Disk {} · {} · {}GB · {}'),
    'detected': ('检测到 {} 个 USB 磁盘', '{} USB disk(s) detected'),
    'notselected': ('未选择', 'Not selected'),
    'notselected_msg': ('请先选择目标盘', 'Please select a target disk first'),
    'confirm': ('最后确认', 'Final confirmation'),
    'confirm_msg': ('确定写入 磁盘{}（{} {}GB）？\n该盘全部数据将被清空！',
                    'Write to Disk {} ({} {}GB)?\nALL data on it will be erased!'),
    'decrypting': ('解密镜像（内存中）……', 'Decrypting image (in memory)...'),
    'dec_ok': ('解密完成，开始解压写入……', 'Decrypted, decompressing and writing...'),
    'locked': ('卷 {}: 已锁定卸载', 'Volume {}: locked and dismounted'),
    'openfail': ('打不开 {}（需要管理员权限运行本程序）', 'Cannot open {} (run as administrator)'),
    'defail': ('解压失败: {}', 'Decompression failed: {}'),
    'writefail': ('写入失败（已写 {} 字节），目标盘可能损坏或被占用',
                  'Write failed after {} bytes; disk may be damaged or in use'),
    'written': ('已写入 {:.0f} MB', 'Written {:.0f} MB'),
    'done': ('写入完成！共 {:.0f} MB', 'Done! {:.0f} MB written in total'),
    'done_tip': ('拔出读卡器，把 TF 卡插进Radxa ZERO 3W 主板上电即可。Windows 若提示格式化请点取消。',
                 'Move the TF card into the bridge board and power it up. Click Cancel if Windows asks to format.'),
    'done_title': ('完成', 'Done'),
    'done_msg': ('写入完成！插卡上电即可使用。', 'Write complete! Insert the card and power up.'),
    'error': ('错误：{}', 'Error: {}'),
    'fail_title': ('写入失败', 'Write failed'),
}

GENERIC_READ = 0x80000000
GENERIC_WRITE = 0x40000000
FILE_SHARE_READ = 0x1
FILE_SHARE_WRITE = 0x2
OPEN_EXISTING = 3
IOCTL_LOCK = 0x00090018
IOCTL_DISMOUNT = 0x00090020
INVALID_HANDLE = ctypes.c_void_p(-1).value


def list_usb_disks():
    ps = (
        "Get-Disk | Where-Object {$_.BusType -eq 'USB'} | ForEach-Object {"
        "$d=$_; $ls=@(); "
        "try { $ls = @(Get-Partition -DiskNumber $d.Number -ErrorAction SilentlyContinue | "
        "Get-Volume -ErrorAction SilentlyContinue | Where-Object {$_.DriveLetter} | "
        "ForEach-Object {$_.DriveLetter}) } catch {}; "
        "[PSCustomObject]@{Number=$d.Number; Name=$d.FriendlyName; SizeGB=[math]::Round($d.Size/1GB,1); Letters=$ls}"
        "} | ConvertTo-Json -Compress"
    )
    try:
        out = subprocess.run(['powershell', '-NoProfile', '-Command', ps],
                             capture_output=True, text=True, timeout=30,
                             creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
        txt = out.stdout.strip()
        if not txt:
            return []
        data = json.loads(txt)
        if isinstance(data, dict):
            data = [data]
        return data
    except Exception:
        return []


def lock_dismount(letter):
    path = '\\\\.\\{}:'.format(letter)
    h = ctypes.windll.kernel32.CreateFileW(
        path, GENERIC_READ | GENERIC_WRITE, FILE_SHARE_READ | FILE_SHARE_WRITE,
        None, OPEN_EXISTING, 0, None)
    if h == INVALID_HANDLE:
        return None
    br = ctypes.c_ulong(0)
    for ctl in (IOCTL_LOCK, IOCTL_DISMOUNT):
        ctypes.windll.kernel32.DeviceIoControl(h, ctl, None, 0, None, 0, ctypes.byref(br), None)
    return h


class WriterApp:
    def __init__(self, root):
        self.root = root
        self.lang = 'cn'
        root.configure(bg='#1b1e24')
        root.geometry('1080x1060')
        root.resizable(True, True)

        fg = '#e6e6e6'
        dim = '#9aa0a8'
        accent = '#3b82f6'

        toprow = tk.Frame(root, bg='#1b1e24')
        toprow.pack(fill='x', padx=20, pady=(10, 0))
        self.lang_btn = tk.Button(toprow, text='EN', command=self.toggle_lang,
                                  bg='#2c313a', fg='#cfd3da', font=('Microsoft YaHei UI', 8, 'bold'),
                                  relief='flat', width=4, cursor='hand2')
        self.lang_btn.pack(side='right')

        self.w_title = tk.Label(root, bg='#1b1e24', fg=fg, font=('Microsoft YaHei UI', 15, 'bold'))
        self.w_title.pack(pady=(4, 4))
        self.w_sub = tk.Label(root, bg='#1b1e24', fg=dim, font=('Microsoft YaHei UI', 9))
        self.w_sub.pack()
        self.w_sig = tk.Label(root, bg='#1b1e24', fg='#6b7280', font=('Microsoft YaHei UI', 8))
        self.w_sig.pack()

        mid = tk.Frame(root, bg='#1b1e24')
        mid.pack(fill='x', padx=20, pady=8)
        frame = tk.Frame(mid, bg='#23272f', bd=0)
        frame.pack(side='left', fill='both', expand=True)
        self.w_intro = tk.Label(frame, bg='#23272f', fg='#cfd3da', justify='left',
                                font=('Microsoft YaHei UI', 9))
        self.w_intro.pack(padx=12, pady=10, anchor='w')

        imgs = tk.Frame(mid, bg='#1b1e24')
        imgs.pack(side='right', padx=(10, 0))
        try:
            self.bd_img = tk.PhotoImage(file=res_path('board-ui.png'))
            self.pd_img = tk.PhotoImage(file=res_path('product-ui.png'))
            f1 = tk.Frame(imgs, bg='#1b1e24')
            f1.pack(pady=(0, 8))
            tk.Label(f1, image=self.bd_img, bg='#1b1e24', bd=0).pack()
            self.w_bcap = tk.Label(f1, bg='#1b1e24', fg='#9aa0a8', font=('Microsoft YaHei UI', 8))
            self.w_bcap.pack()
            f2 = tk.Frame(imgs, bg='#1b1e24')
            f2.pack()
            tk.Label(f2, image=self.pd_img, bg='#1b1e24', bd=0).pack()
            self.w_pcap = tk.Label(f2, bg='#1b1e24', fg='#9aa0a8', font=('Microsoft YaHei UI', 8))
            self.w_pcap.pack()
        except Exception:
            self.w_bcap = self.w_pcap = None

        style = ttk.Style(root)
        try:
            style.theme_use('clam')
        except Exception:
            pass
        style.configure('TCombobox', fieldbackground='#101318', background='#2c313a',
                        foreground='#e6e6e6', arrowcolor='#9aa0a8', bordercolor='#3a4048',
                        lightcolor='#101318', darkcolor='#101318', padding=4)
        style.map('TCombobox', fieldbackground=[('readonly', '#101318')],
                  foreground=[('readonly', '#e6e6e6')],
                  selectbackground=[('readonly', '#101318')],
                  selectforeground=[('readonly', '#e6e6e6')])
        root.option_add('*TCombobox*Listbox.background', '#23272f')
        root.option_add('*TCombobox*Listbox.foreground', '#e6e6e6')
        root.option_add('*TCombobox*Listbox.selectBackground', '#3b82f6')
        root.option_add('*TCombobox*Listbox.selectForeground', 'white')
        style.configure('Horizontal.TProgressbar', background='#3b82f6',
                        troughcolor='#101318', bordercolor='#101318',
                        lightcolor='#3b82f6', darkcolor='#3b82f6')

        row = tk.Frame(root, bg='#1b1e24')
        row.pack(fill='x', padx=20, pady=(4, 0))
        self.w_target = tk.Label(row, bg='#1b1e24', fg=fg, font=('Microsoft YaHei UI', 10))
        self.w_target.pack(side='left')
        self.disk_var = tk.StringVar()
        self.combo = ttk.Combobox(row, textvariable=self.disk_var, width=40, state='readonly',
                                  font=('Microsoft YaHei UI', 9))
        self.combo.pack(side='left', padx=8)
        self.disks = []
        self.w_refresh = tk.Button(row, command=self.refresh,
                                   bg='#2c313a', fg='#cfd3da', font=('Microsoft YaHei UI', 9),
                                   relief='flat', padx=14, cursor='hand2',
                                   activebackground='#3b82f6', activeforeground='white')
        self.w_refresh.pack(side='left', padx=4)

        self.write_btn = tk.Button(row, command=self.start_write,
                                   bg=accent, fg='white', font=('Microsoft YaHei UI', 10, 'bold'),
                                   relief='flat', padx=26, cursor='hand2',
                                   activebackground='#2563eb', activeforeground='white')
        self.write_btn.pack(side='left', padx=(14, 0))

        self.progress = ttk.Progressbar(root, mode='determinate',
                                        style='Horizontal.TProgressbar')
        self.progress.pack(padx=20, pady=(8, 0), fill='x')

        self.logbox = tk.Text(root, height=3, bg='#101318', fg='#8fd18f', bd=0,
                              font=('Consolas', 9), state='disabled')
        self.logbox.pack(padx=20, pady=8, fill='both', expand=True)

        footer = tk.Frame(root, bg='#23272f')
        footer.pack(padx=20, pady=(0, 10), fill='x')
        left = tk.Frame(footer, bg='#23272f')
        left.pack(side='left', padx=12, pady=10)
        self.w_free = tk.Label(left, bg='#23272f', fg='#e6e6e6', font=('Microsoft YaHei UI', 10, 'bold'))
        self.w_free.pack(anchor='w')
        self.w_osite = tk.Label(left, bg='#23272f', fg='#9aa0a8', font=('Microsoft YaHei UI', 9))
        self.w_osite.pack(anchor='w', pady=(6, 0))
        self.w_contact = tk.Label(left, bg='#23272f', fg='#9aa0a8', font=('Microsoft YaHei UI', 9))
        self.w_contact.pack(anchor='w', pady=(2, 0))
        self.w_scan = tk.Label(left, bg='#23272f', fg='#3b82f6', font=('Microsoft YaHei UI', 9))
        self.w_scan.pack(anchor='w', pady=(8, 0))

        self.qrs = tk.Frame(footer, bg='#23272f')
        self.qrs.pack(side='right', padx=(4, 12), pady=8)
        self._qr_imgs = []
        self.w_caps = {}
        self.qr_items = []
        self.pay_img_label = None
        try:
            self.pay_cn_img = tk.PhotoImage(file=res_path('qr.png'))
            self.pay_en_img = tk.PhotoImage(file=res_path('kofiqr.png'))
        except Exception:
            self.pay_cn_img = self.pay_en_img = None

        def _qr(parent, key, path, padx=6):
            f = tk.Frame(parent, bg='#23272f')
            img_lbl = None
            try:
                img = tk.PhotoImage(file=res_path(path))
                self._qr_imgs.append(img)
                img_lbl = tk.Label(f, image=img, bg='#23272f', bd=0)
                img_lbl.pack()
            except Exception:
                pass
            cap = tk.Label(f, bg='#23272f', fg='#9aa0a8', font=('Microsoft YaHei UI', 8))
            cap.pack(pady=(2, 0))
            self.w_caps[key] = cap
            self.qr_items.append((key, f, padx))
            return img_lbl

        _qr(self.qrs, 'cap_group', 'groupqr.png')
        _qr(self.qrs, 'cap_dy', 'dyqr.png')
        _qr(self.qrs, 'cap_wx', 'wxqr.png')
        self.pay_img_label = _qr(self.qrs, 'cap_pay', 'qr.png', padx=(30, 6))
        if self.pay_img_label is not None and self.pay_cn_img is not None:
            # keep extra refs so swapping images doesn't get gc'd
            self._qr_imgs.extend([self.pay_cn_img, self.pay_en_img])

        self.w_disc = tk.Label(root, bg='#1b1e24', fg='#5a6069', font=('Microsoft YaHei UI', 8))
        self.w_disc.pack(side='bottom', pady=(0, 6))

        self.apply_lang()
        self.refresh()

    def tr(self, key):
        pair = TR[key]
        return pair[0] if self.lang == 'cn' else pair[1]

    def toggle_lang(self):
        self.lang = 'en' if self.lang == 'cn' else 'cn'
        self.apply_lang()
        self.logbox.configure(state='normal')
        self.logbox.delete('1.0', 'end')
        self.logbox.configure(state='disabled')
        self.refresh()

    def apply_lang(self):
        L = self.tr
        self.root.title(L('title'))
        self.lang_btn.configure(text='EN' if self.lang == 'cn' else '中')
        self.w_title.configure(text=L('title'))
        self.w_sub.configure(text=L('subtitle'))
        self.w_sig.configure(text=L('sig'))
        self.w_intro.configure(text=INTRO_CN if self.lang == 'cn' else INTRO_EN)
        if self.w_bcap:
            self.w_bcap.configure(text=L('board_cap'))
        if self.w_pcap:
            self.w_pcap.configure(text=L('product_cap'))
        self.w_target.configure(text=L('target'))
        self.w_refresh.configure(text=L('refresh'))
        self.write_btn.configure(text=L('write'))
        self.w_free.configure(text=L('free'))
        self.w_osite.configure(text=L('osite'))
        self.w_contact.configure(text=L('contact'))
        self.w_scan.configure(text=L('scan'))
        for key, cap in self.w_caps.items():
            cap.configure(text=L(key))
        self.w_disc.configure(text=L('disclaimer'))

        # CN shows all four QRs; EN shows only the Ko-fi tip QR
        cn_only = {'cap_group', 'cap_dy', 'cap_wx'}
        for key, f, padx in self.qr_items:
            f.pack_forget()
        for key, f, padx in self.qr_items:
            if self.lang == 'en' and key in cn_only:
                continue
            f.pack(side='left', padx=padx)
        if self.pay_img_label is not None and self.pay_cn_img is not None:
            self.pay_img_label.configure(
                image=self.pay_cn_img if self.lang == 'cn' else self.pay_en_img)
        if self.lang == 'en':
            self.w_contact.pack_forget()
            self.w_scan.pack_forget()
        else:
            self.w_contact.pack(anchor='w', pady=(2, 0))
            self.w_scan.pack(anchor='w', pady=(8, 0))

    def log(self, msg):
        self.logbox.configure(state='normal')
        self.logbox.insert('end', msg + '\n')
        self.logbox.see('end')
        self.logbox.configure(state='disabled')

    def refresh(self):
        self.disks = list_usb_disks()
        items = []
        for d in self.disks:
            letters = ','.join(l + ':' for l in d.get('Letters', [])) or self.tr('noletter')
            items.append(self.tr('diskfmt').format(d['Number'], d['Name'], d['SizeGB'], letters))
        self.combo['values'] = items
        if items:
            self.combo.current(0)
        self.log(self.tr('detected').format(len(items)))

    def start_write(self):
        idx = self.combo.current()
        if idx < 0 or idx >= len(self.disks):
            messagebox.showwarning(self.tr('notselected'), self.tr('notselected_msg'))
            return
        d = self.disks[idx]
        if not messagebox.askyesno(self.tr('confirm'),
                                   self.tr('confirm_msg').format(d['Number'], d['Name'], d['SizeGB'])):
            return
        self.write_btn.configure(state='disabled')
        threading.Thread(target=self.do_write, args=(d,), daemon=True).start()

    def do_write(self, d):
        try:
            self.log(self.tr('decrypting'))
            t0 = open(res_path('v74.enc'), 'rb').read()
            nonce, enc = t0[:8], t0[8:]
            cipher = AES.new(_key(), AES.MODE_CTR, nonce=nonce)
            plain_xz = cipher.decrypt(enc)
            del enc, t0
            self.log(self.tr('dec_ok'))

            letters = d.get('Letters', [])
            handles = []
            for lt in letters:
                h = lock_dismount(lt)
                if h:
                    handles.append(h)
                    self.log(self.tr('locked').format(lt))

            phys = '\\\\.\\PhysicalDrive{}'.format(d['Number'])
            h = ctypes.windll.kernel32.CreateFileW(
                phys, GENERIC_WRITE, FILE_SHARE_READ | FILE_SHARE_WRITE,
                None, OPEN_EXISTING, 0, None)
            if h == INVALID_HANDLE:
                raise RuntimeError(self.tr('openfail').format(phys))

            dec = lzma.LZMADecompressor()
            buf = plain_xz
            pos = 0
            total_written = 0
            chunk_in = 1024 * 1024
            est_total = 760 * 1024 * 1024
            self.progress.configure(maximum=est_total)
            sector = 4096
            wchunk = 1024 * 1024  # multiple of 4096, aligned writes
            pending = bytearray()

            def write_aligned(data, flush=False):
                nonlocal total_written
                pending.extend(data)
                while len(pending) >= wchunk or (flush and len(pending) >= sector):
                    if len(pending) >= wchunk:
                        piece = bytes(pending[:wchunk])
                        del pending[:wchunk]
                    else:
                        plen = (len(pending) // sector) * sector
                        piece = bytes(pending[:plen])
                        del pending[:plen]
                    wlen = ctypes.c_ulong(0)
                    ok = ctypes.windll.kernel32.WriteFile(h, piece, len(piece), ctypes.byref(wlen), None)
                    if not ok or wlen.value != len(piece):
                        err = ctypes.windll.kernel32.GetLastError()
                        raise RuntimeError(self.tr('writefail').format(total_written) +
                                           ' (err {})'.format(err))
                    total_written += len(piece)
                    self.root.after(0, lambda tw=total_written: self.progress.configure(value=tw))

            try:
                while pos < len(buf) or not dec.eof:
                    data_in = b''
                    if pos < len(buf):
                        data_in = buf[pos:pos + chunk_in]
                        pos += len(data_in)
                    try:
                        out = dec.decompress(data_in)
                    except lzma.LZMAError as e:
                        raise RuntimeError(self.tr('defail').format(e))
                    if out:
                        write_aligned(out)
                    if dec.eof:
                        break
                # flush remainder, padding final partial sector with zeros
                if len(pending) % sector:
                    pad = sector - (len(pending) % sector)
                    pending.extend(b'\x00' * pad)
                write_aligned(b'', flush=True)
                self.root.after(0, lambda: self.log(self.tr('written').format(total_written / 1048576)))
            finally:
                ctypes.windll.kernel32.CloseHandle(h)
                for hh in handles:
                    ctypes.windll.kernel32.CloseHandle(hh)
                del buf, plain_xz

            self.progress.configure(value=est_total)
            self.log(self.tr('done').format(total_written / 1048576))
            self.log(self.tr('done_tip'))
            msg = self.tr('done_msg')
            ttl = self.tr('done_title')
            self.root.after(0, lambda: messagebox.showinfo(ttl, msg))
        except Exception as e:
            self.log(self.tr('error').format(e))
            ft = self.tr('fail_title')
            self.root.after(0, lambda: messagebox.showerror(ft, str(e)))
        finally:
            self.root.after(0, lambda: self.write_btn.configure(state='normal'))


def main():
    try:
        is_admin = ctypes.windll.shell32.IsUserAnAdmin()
    except Exception:
        is_admin = False
    if not is_admin:
        ctypes.windll.shell32.ShellExecuteW(None, 'runas', sys.executable, ' '.join(sys.argv), None, 1)
        return
    root = tk.Tk()
    try:
        root.iconphoto(True, tk.PhotoImage(file=res_path('appicon.png')))
    except Exception:
        pass
    WriterApp(root)
    root.mainloop()


if __name__ == '__main__':
    main()
