# 原始提取 / Raw extraction

这里是从游戏里拆出来的**原生素材**，命名沿用游戏内资源名，方便对照。

```
原始提取/
├─ 图片/      190 张 —— Character/Fam/Texture 下全部 Texture2D 解码结果（BC7/DXT5 → RGBA PNG）
├─ 预览帧/     13 张 —— build_bar.py 生成的每个动作首帧（700×560）
└─ 调试图/      9 张 —— 序列对齐/合成过程中的对照用图（WIN、CHEERS、RESULT_C 等）
```

## 图片/ 里都是什么

| 前缀 | 内容 | 备注 |
| --- | --- | --- |
| `T_FAM_STAND1/2_I_TYPEA` | 全身立绘（2220×4312） | STAND2 是同姿势的另一套表情 |
| `T_FAM_CHEERS_A_TYPEA_*` | 敬酒序列 7 帧 | 桌宠「敬你一杯」用的就是它 |
| `T_FAM_STANDBY_A_TYPEC_02_*` | 趴着打盹序列（FRONT/BACK 各 3 帧） | 需要前后两层合成 |
| `T_FAM_WIN_A_TYPEA_*` | 胜利/转身序列（BACK 9 帧 + FRONT 4 帧） | 后几帧会伸出怪物手 |
| `T_FAM_RESULT_A_TYPEA/B/C_*` | 结算姿势（每人 3–4 帧） | 桌宠「害羞」取的是 TYPEC |
| `T_FamMouth_STANDBY_A_TYPEA_*` | 嘴型遮罩（A1/A2） | 粉色遮罩，配合材质 `MF_FamMouthOverlay` 做口型 |
| `T_FAM_PUKE_A_01/A_02_*` | 呕吐序列（FRONT/BACK） | 前后层合成 |
| `T_FAM_TRICK_*` | 技能卡面 / 双牌特效 | ⚠️ **成人向内容** |

> ⚠️ `T_FAM_TRICK_*` 是一组成人向的技能卡面插画（游戏本身是 R18 作品）。如果你不想要，
> 直接删掉 `原始提取/图片/T_FAM_TRICK*` 即可，桌宠本身不依赖它们。

## 缺的那一块

游戏包里还有 5365 个原始 chunk（`.uasset/.ubulk`，解压后约 1.25 GB），已经完整解出来了，
但体积太大，放在单独仓库：`fan-bar-pet-raw`。要重新跑一遍提取流程才需要它；
只想改桌宠的话，`原始提取/图片/` + `素材/` 已经够用。
