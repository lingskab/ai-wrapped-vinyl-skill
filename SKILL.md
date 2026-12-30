---
name: ai-wrapped-vinyl
description: Generate a Spotify/NetEase-style perpluml annual AI usage report as a self-contained 9:16 vinyl-themed interactive HTML deck from local logs (Codex, Claude Code, Antigravity) or user-provided numbers, with a 4-track Web Audio groove (drums, bass, lead, Rhodes) and built-in viral Skill sharing. Use when the user asks for an AI annual report, AI wrapped, token usage recap, or year-in-review for their AI tools.
---

# AI Wrapped Vinyl（年度 AI 黑胶使用报告生成器）

将用户一整年的 AI 使用数据（本机 Codex / Claude Code / Antigravity 日志，或用户口述/截图账单）压制成一份**单文件自包含、9:16 竖屏沉浸式黑胶音乐画册**，内置四轨 Web Audio 编曲（鼓 + 贝斯 + 主旋律 + 和弦）与终幕实体封盘存根（自带 Skill 裂变入口）。

## 执行步骤

### Step 1：采集真实数据（含无本地日志兜底）
运行零依赖采集脚本：
```bash
python3 <skill_dir>/scripts/collect_ai_usage.py --year <目标年份> --out ./ai_usage_stats.json
```
- **分支 A（检测到本机日志）**：读取 `./ai_usage_stats.json`，确认精确口径（计费 Token 与编排步数分开标明）。若用户还有云端 API 账单，一并合并。
- **分支 B（无本地 CLI 日志，例如用户主力用网页版 ChatGPT / Claude / DeepSeek 或 Cursor）**：直接请用户口述或贴一张年度/月度账单截图，收集 5 项最小输入即可继续：① 年度大致用量或主力工具 ② 2–3 个今年最折腾的项目 ③ 一个最爱摸鱼/好玩的副业项目 ④ 常熬夜的时间点 ⑤ 最常对 AI 说的一句口头禅。
- **事实红线**：所有数字与事实必须来自真实日志或用户明确提供，严禁凭空编造。

### Step 2：撰写极简吐槽文案并写入 `report_data.json`
参照 `<skill_dir>/assets/sample_report_data.json` 填充 `./report_data.json`：
- **四色流派（Track 03）**：归类为 `CORAL`（主力干活）、`OCHRE`（架构与规范）、`PLUM`（自动化分身）、`OLIVE`（卧室副业与摸鱼）。
- **少字、易读、有吐槽感**：不写解释性小字和过渡废话；每屏只留核心数字 + 一句 10–18 字的有梗短句。
- **保留裂变字段**：保留 `skill_repo`（默认 `https://github.com/lingskab/ai-wrapped-vinyl-skill`），使终幕实体票根自动带厂牌出处与「复制同款 Skill 指令」按钮。
- **隐私脱敏**：剔除密钥、真实姓名、客户隐私与本机绝对路径。

### Step 3：（可选）生成 2 张 6:4 水粉剪纸原画
- 若具备生图工具，读 `<skill_dir>/references/visual-and-prompts.md` 生成 `vinyl_hero.jpg` 与 `bside_studio.jpg`（核验零文字、零蓝色、零黑色描边）。
- 无生图工具直接跳过，打包脚本自动使用内置几何剪纸 SVG 兜底。

### Step 4：构建单文件 HTML 并交付
```bash
python3 <skill_dir>/scripts/build_report.py \
  --data ./report_data.json \
  --out ./2026-ai-usage-report.html \
  [--vinyl-img ./vinyl_hero.jpg --bside-img ./bside_studio.jpg]
```
- **验收标准**：单文件可离线双击运行；支持滚轮、触控上滑、鼠标拖拽与右侧 `↑/↓` 切屏；Track 02 四轨编曲正常发声且切屏自动停播；终幕票根可直接截图，点「复制同款 Skill 指令」可一键复制。

## 参考文档（按需读取）
- 色板、生图提示词与吐槽心法：[`references/visual-and-prompts.md`](references/visual-and-prompts.md)
- 字段结构示例：[`assets/sample_report_data.json`](assets/sample_report_data.json)
