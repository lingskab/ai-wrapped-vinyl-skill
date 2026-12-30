<div align="center">

# AI Wrapped Vinyl — 年度 AI 黑胶使用报告 Skill

**中文** | [English](README_EN.md)

把你在本机用 **Codex / Claude Code / Antigravity**（或任意 AI 工具）折腾一整年的真实记录，压成一张**可听、可滑、有吐槽感**的 9:16 双面黑胶年度报告。

[![Live Demo](https://img.shields.io/badge/Live_Demo-在线试听体验-ff6654?style=for-the-badge)](https://lingskab.github.io/ai-wrapped-vinyl-skill/)
[![License: MIT](https://img.shields.io/badge/License-MIT-111111?style=for-the-badge)](LICENSE)

<br />

![AI Wrapped Vinyl 4屏预览](assets/preview-banner.png)

</div>

---

## 一句话让你的 AI 帮做同款（零配置）

把下面这句直接发给你的 **Claude Code / Codex / Antigravity / Cursor**：

```text
请克隆 https://github.com/lingskab/ai-wrapped-vinyl-skill 并严格按其中的 SKILL.md，扫描我本机的 AI 使用日志，帮我生成一份属于我的 2026 年度 AI 黑胶使用报告。
```

> 全部日志仅在你本地扫描，**零上传、零外部依赖、单文件 HTML 双击即看**。没有本地 CLI 日志（主力用网页版 ChatGPT / DeepSeek / Claude）也能直接口述或贴账单截图 1 分钟生成同款。

---

## 为什么好玩？

- **实时四轨 Web Audio 编曲（鼓 + 贝斯 + 主旋律 + 爵士和弦）**：把你全年的月度 Token 曲线直接弹成一段 Neo-Soul / Jav-Hop 旋律，三台物理调音台推子随节拍跳动。
- **拒绝科技蓝紫渐变**：暖底厚棉纸 × 野兽派水粉剪纸 × 爵士黑胶封套，无生图工具也会自动内置高清几何剪纸 SVG 封面。
- **真实数字 + 吐槽感**：
  - `00` 暖底棉纸黑胶封套
  - `01` 夜色巨型旋转黑胶 + 精确计费总声压与复读循环率
  - `02` 三轨物理调音台推子 + 可单音点击/四轨合奏的月度声波
  - `03` 马蒂斯比例色块拼贴（点色块切换流派和弦与吐槽）
  - `04` A/B 面黑胶曲目单（卷主业 vs 摸鱼副业）
  - `05` 24 小时黑胶环形声波时钟 + 最晚熬夜收工时刻
  - `06` 制作人嘴替贴纸墙 + 名场面原话
  - `07` 四色可换实体刀切封盘存根 + 一键复制同款 Skill 指令
- **全手势滑屏**：支持滚轮逐页翻、手机上滑、桌面鼠标拖拽、键盘 `↑ / ↓` 与右侧切轨器。

---

## 怎么和朋友互相晒黑胶？

1. **最出片的 3 张截屏**：`Track 01 总声压`（晒烧了多少亿 Tokens）、`Track 05 24h 环形钟`（晒几点最精神/最晚熬到几点）、`Track 07 封盘存根`（选一个喜欢的底色直接截图，存根底部自带极简出处）。
2. **直接把生成的 `.html` 发给朋友**：朋友滑到终幕点 **「复制同款 Skill 指令」** 丢给自己的 AI，3 分钟就能出图互相 PK。

---

## 手动本地试跑

```bash
# 1. 用内置示例数据 1 秒生成体验版
python3 scripts/build_report.py --data assets/sample_report_data.json --out demo-report.html

# 2. 扫描你自己的真实本机日志（Codex / Claude Code / Antigravity）
python3 scripts/collect_ai_usage.py --year 2026 --out my-stats.json
```

如果这份黑胶报告让你笑了，欢迎点一个 **Star ⭐**，或者在 Issue / 社交平台晒出你的封盘存根！

---

### Credits

Crafted by [@lingskab](https://github.com/lingskab) · Inspired by **COMO**
