# 梵 · 吧台桌宠 / Fan Bar Desktop Pet

从《PUKEY_GODDESS_SHOT_TRICK》里提取「梵（Fam）」的美术与语音，做成的一个 Windows 桌面宠物：
一块圆角的吧台小场景，她站在台后，会呼吸、敬酒、欢呼、转身、害羞、打盹，点头像还会有不同反应。

![screenshot](预览/桌宠效果.png)

---

## 特性

- **逐像素透明**的置顶窗口（Win32 layered window + UpdateLayeredWindow），透明处能点到桌面图标
- **10 个动作**：待机呼吸 / 小晃 / 凑近吧台 / 点头 / 抿一口 / 敬你一杯 / 欢呼 / 转身回眸 / 害羞 / 打盹
- 左侧单击随机动作（权重表，不连续重复）、双击敬酒、右键菜单、拖动记忆位置
- 3 分钟无操作自动打盹，点一下醒
- 纯 Python 标准库实现（ctypes + Win32），**没有第三方运行时依赖**；用 PyInstaller 打成 exe
- 语音 870 条（709 配音 + 21 BGM + 140 SE）、图片 48 张原图 + 5 个 GIF

![actions](预览/动作一览.png)

---

## 目录结构

```
梵桌宠.exe              ← 双击运行（onedir 构建）
_internal\              ← 运行库与内置素材，和 exe 必须在一起
素材\
├─ 图片\                精选 2 张立绘 + 5 个 GIF
├─ 全部图片\             48 张透明底 PNG（立绘 / 胜利 / 待机 / 欢呼 / 结算）
├─ 语音\                709 条配音 .ogg
├─ 音乐\                21 首 BGM .ogg
├─ 音效\                140 个 SE .ogg
├─ 图片索引.csv
└─ 音频索引.csv
预览\                   动作一览 / 素材总览 / 立绘预览
源码\
├─ fanpet.pyw          桌宠本体（Win32 分层窗口 + 动作状态机）
├─ build_bar.py        生成吧台场景 + 全部动作帧（改构图/加动作都在这里）
├─ build_views.py      生成全身站姿视图（旧版，可选用）
├─ build_exe.py        PyInstaller 打包
├─ package.py          组装发布目录
├─ cut_hooray.py       抠图脚本（欢呼那一帧）
└─ assets\             生成的帧数据（views/*.bin + meta.json）
```

---

## 运行 / 开发

**直接玩**：双击 `梵桌宠.exe`。`_internal` 不能和 exe 分离。

**改代码**：

```powershell
pip install pillow numpy pyinstaller
cd 源码
python build_bar.py          # 重新生成场景与动作帧（输出到 assets/）
python -m PyInstaller --noconfirm --onedir --windowed --name FanPetApp ^
    --add-data "assets;assets" fanpet.pyw
```

调构图：`build_bar.py` 顶部的 `W, H`（画布）、`COUNTER_TOP`（台面高度）、`CHAR_H`（人物高度）。
加动作：在 `main()` 里 `frames["名字"] = (帧列表, fps, loop)`，再到 `fanpet.pyw` 的 `ACTIONS` 里加一行权重。

---

## 素材是怎么来的（技术流程）

游戏是 **UE5 + IoStore** 打包（`.utoc/.ucas`，Oodle 压缩），资源是 `.uasset/.ubulk`：

1. **解包**：`retoc` 直接读 IoStore 容器，解出 5970 个 chunk（解压后约 1.25 GB）。
2. **贴图 → PNG**：这批 Texture2D 是 UE5.6 的 unversioned-property 包，没有 usmap 时通用工具读不了；
   于是按平台数据头结构（`SizeX / SizeY / PackedData / FString PixelFormat` + 紧跟的 mip0）直接定位像素块，
   BC7 / DXT5 用 BCn 解码成 RGBA 写 PNG。184 张梵的贴图全部成功。
3. **语音 → OGG**：音频是 **RAD Bink Audio**（容器头 `ABEU` + `SEEK` 帧表）。
   用 FFmpeg 9.1 的 `binka` 解复用器（内置 Unreal 变体 `UEBA`）把 `.ubulk` 重新拼成合法 `.binka` 再解码。
   880 个音频转出 870 个，0 解码失败。
4. **动作合成**：FRONT/BACK 两层按帧号对齐做 alpha 合成 → 裁共同包围盒 → 摆进程序化绘制的吧台场景
   → 预乘 alpha → 打包成 `views/*.bin`，运行时直接贴到 DIB 上。
5. **欢呼那一帧**：来自一张截图（游戏里这段是骨骼动画，没有透明序列），
   用她的黑色线稿当围栏做泛洪抠图，再取最大连通块、补洞、羽化。

游戏目录没有被修改一个字节。

---

## 版权与分发 ⚠️

- **代码**（`源码/`、`fanpet.pyw`、`build_*.py`）可以随便改、随便传。
- **美术与语音素材**（`素材/`、`_internal/assets/` 里的帧和 wav）**来自商业游戏《PUKEY_GODDESS_SHOT_TRICK》**，
  版权属于原作方。请**只在自己的设备 / 私下小范围**使用，不要公开传播、不要商用。
- 因为这个原因，仓库建议保持 **private**；如果要公开，请先删掉 `素材/`、`_internal/assets/views/`、
  `_internal/assets/voices/` 与 `源码/assets/`，只保留代码和说明。

---

## 已知限制

- 仅 Windows 10/11 x64（依赖 Win32 分层窗口）。
- 窗口默认置顶；如果别的软件也是置顶，会互相遮挡。
- 动作帧率按游戏原序列（敬酒 9fps、打盹 1.6fps、欢呼 10fps），不是逐帧手绘动画。
- `素材/全部图片` 已剔除游戏里的成人向「TRICK 卡面」贴图。
