#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
跨平台本地 AI 使用年度数据采集器（零第三方依赖，仅用 Python 标准库）
自动扫描本机 Codex、Claude Code 与 Antigravity 的指定年份使用日志，
输出脱敏汇总 JSON，供 Agent 编排《年度 AI 使用报告》使用。
"""
import argparse
import glob
import json
import os
import re
import sqlite3
import urllib.parse
from collections import Counter, defaultdict
from datetime import datetime, timedelta, timezone
from pathlib import Path

LOCAL_TZ = datetime.now().astimezone().tzinfo or timezone(timedelta(hours=8))


def parse_timestamp(ts):
    if ts is None or ts == "":
        return None
    if isinstance(ts, (int, float)):
        v = float(ts)
        if v > 1e12:
            v /= 1000.0
        try:
            return datetime.fromtimestamp(v, tz=LOCAL_TZ)
        except Exception:
            return None
    s = str(ts).strip()
    if s.isdigit():
        v = float(s)
        if v > 1e12:
            v /= 1000.0
        try:
            return datetime.fromtimestamp(v, tz=LOCAL_TZ)
        except Exception:
            return None
    try:
        if s.endswith("Z"):
            s = s[:-1] + "+00:00"
        dt = datetime.fromisoformat(s)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(LOCAL_TZ)
    except Exception:
        return None


def safe_project_name(raw_path):
    """仅保留末级或倒数两级目录名，避免泄露本机绝对路径或用户名。"""
    if not raw_path:
        return "workspace"
    s = urllib.parse.unquote(str(raw_path)).replace("file://", "").strip()
    if s.startswith("claude_proj:"):
        s = s.split("claude_proj:", 1)[1].strip("-")
        parts = [p for p in s.split("-") if p]
        return "-".join(parts[-2:]) if len(parts) >= 2 else (parts[-1] if parts else "claude")
    parts = [p for p in re.split(r"[\\/]+", s) if p]
    if not parts:
        return "workspace"
    return parts[-1]


def collect_all(target_year: int):
    home = Path.home()
    active_days = set()
    hourly = Counter()
    monthly_tokens = defaultdict(lambda: {"codex": 0, "claude": 0, "total": 0})
    monthly_sessions = defaultdict(lambda: {"codex": 0, "claude": 0, "agy": 0, "total": 0})
    monthly_agy_steps = Counter()
    daily_tokens = Counter()
    daily_sessions = Counter()
    project_tokens = Counter()
    project_sessions = Counter()
    model_tokens = Counter()
    late_night_samples = []
    prompt_texts = []

    # ---------------------------------------------------------
    # 1. Codex (~/.codex/state_5.sqlite & thread_history_1.sqlite)
    # ---------------------------------------------------------
    codex_stats = {
        "detected": False,
        "threads": 0,
        "subthreads": 0,
        "turns": 0,
        "duration_hours": 0.0,
        "total_tokens": 0,
        "max_thread": None,
    }
    codex_db = home / ".codex" / "state_5.sqlite"
    if codex_db.exists():
        codex_stats["detected"] = True
        try:
            conn = sqlite3.connect(f"file:{codex_db}?mode=ro", uri=True)
            conn.row_factory = sqlite3.Row
            for r in conn.execute("SELECT * FROM threads").fetchall():
                dt = parse_timestamp(r["created_at_ms"] or r["created_at"])
                if not dt or dt.year != target_year:
                    continue
                codex_stats["threads"] += 1
                tok = int(r["tokens_used"] or 0)
                codex_stats["total_tokens"] += tok
                mk, dk = f"{dt.month:02d}", dt.strftime("%Y-%m-%d")
                monthly_tokens[mk]["codex"] += tok
                monthly_tokens[mk]["total"] += tok
                monthly_sessions[mk]["codex"] += 1
                monthly_sessions[mk]["total"] += 1
                daily_tokens[dk] += tok
                daily_sessions[dk] += 1
                active_days.add(dk)
                hourly[dt.hour] += 1

                pname = safe_project_name(r["cwd"])
                project_tokens[pname] += tok
                project_sessions[pname] += 1
                mdl = r["model"] or "codex-default"
                model_tokens[f"Codex:{mdl}"] += tok

                msg = (r["first_user_message"] or "").strip()
                if msg:
                    prompt_texts.append((dt.strftime("%Y-%m-%d %H:%M"), "Codex", msg[:240]))
                if 0 <= dt.hour < 6:
                    snippet = (r["title"] or msg)[:80].replace("\n", " ")
                    late_night_samples.append({
                        "time": dt.strftime("%Y-%m-%d %H:%M"),
                        "minutes_after_midnight": dt.hour * 60 + dt.minute,
                        "source": "Codex",
                        "snippet": snippet,
                        "tokens": tok,
                    })
                if codex_stats["max_thread"] is None or tok > codex_stats["max_thread"]["tokens"]:
                    codex_stats["max_thread"] = {
                        "date": dk,
                        "project": pname,
                        "title": (r["title"] or msg)[:80].replace("\n", " "),
                        "tokens": tok,
                    }
            try:
                codex_stats["subthreads"] = int(
                    conn.execute("SELECT count(*) FROM thread_spawn_edges").fetchone()[0]
                )
            except Exception:
                pass
            conn.close()
        except Exception as exc:
            codex_stats["error"] = str(exc)

    th_db = home / ".codex" / "thread_history_1.sqlite"
    if th_db.exists():
        try:
            c2 = sqlite3.connect(f"file:{th_db}?mode=ro", uri=True)
            dur_ms = 0
            for started_at, dur in c2.execute("SELECT started_at, duration_ms FROM thread_turns").fetchall():
                dt = parse_timestamp(started_at)
                if dt and dt.year == target_year:
                    codex_stats["turns"] += 1
                    hourly[dt.hour] += 1
                    active_days.add(dt.strftime("%Y-%m-%d"))
                    if dur and dur > 0:
                        dur_ms += dur
            codex_stats["duration_hours"] = round(dur_ms / 3_600_000.0, 1)
            c2.close()
        except Exception:
            pass

    # ---------------------------------------------------------
    # 2. Claude Code (~/.claude/projects/**/*.jsonl)
    # ---------------------------------------------------------
    claude_stats = {
        "detected": False,
        "sessions": 0,
        "assistant_turns": 0,
        "input_tokens": 0,
        "cache_read_tokens": 0,
        "cache_create_tokens": 0,
        "output_tokens": 0,
        "total_tokens": 0,
    }
    claude_files = glob.glob(str(home / ".claude" / "projects" / "**" / "*.jsonl"), recursive=True)
    if claude_files:
        claude_stats["detected"] = True
        for cf in claude_files:
            proj_name = safe_project_name(f"claude_proj:{os.path.basename(os.path.dirname(cf))}")
            has_year = False
            first_dt = None
            sess_tok = 0
            seen_ids = set()
            try:
                with open(cf, "r", encoding="utf-8", errors="ignore") as f:
                    for line in f:
                        if not line.strip():
                            continue
                        d = json.loads(line)
                        dt = parse_timestamp(d.get("timestamp"))
                        if not dt or dt.year != target_year:
                            continue
                        if not has_year:
                            has_year = True
                            first_dt = dt
                        active_days.add(dt.strftime("%Y-%m-%d"))
                        if d.get("type") == "user":
                            hourly[dt.hour] += 1
                            c_raw = d.get("message", {}).get("content", "")
                            if isinstance(c_raw, str) and c_raw.strip() and not c_raw.startswith("<"):
                                prompt_texts.append((dt.strftime("%Y-%m-%d %H:%M"), "Claude", c_raw[:240]))
                                if 0 <= dt.hour < 6:
                                    late_night_samples.append({
                                        "time": dt.strftime("%Y-%m-%d %H:%M"),
                                        "minutes_after_midnight": dt.hour * 60 + dt.minute,
                                        "source": "Claude",
                                        "snippet": c_raw[:80].replace("\n", " "),
                                        "tokens": 0,
                                    })
                        msg = d.get("message")
                        if isinstance(msg, dict) and "usage" in msg:
                            mid = msg.get("id") or f"{d.get('uuid')}_{d.get('timestamp')}"
                            if mid in seen_ids:
                                continue
                            seen_ids.add(mid)
                            u = msg.get("usage") or {}
                            inp = int(u.get("input_tokens") or 0)
                            cr = int(u.get("cache_read_input_tokens") or 0)
                            cc = int(u.get("cache_creation_input_tokens") or 0)
                            out = int(u.get("output_tokens") or 0)
                            tot = inp + cr + cc + out
                            claude_stats["input_tokens"] += inp
                            claude_stats["cache_read_tokens"] += cr
                            claude_stats["cache_create_tokens"] += cc
                            claude_stats["output_tokens"] += out
                            claude_stats["assistant_turns"] += 1
                            sess_tok += tot
                            mk, dk = f"{dt.month:02d}", dt.strftime("%Y-%m-%d")
                            monthly_tokens[mk]["claude"] += tot
                            monthly_tokens[mk]["total"] += tot
                            daily_tokens[dk] += tot
                            mdl = msg.get("model") or "claude"
                            model_tokens[f"Claude:{mdl}"] += tot
                if has_year and first_dt:
                    claude_stats["sessions"] += 1
                    mk, dk = f"{first_dt.month:02d}", first_dt.strftime("%Y-%m-%d")
                    monthly_sessions[mk]["claude"] += 1
                    monthly_sessions[mk]["total"] += 1
                    daily_sessions[dk] += 1
                    project_tokens[proj_name] += sess_tok
                    project_sessions[proj_name] += 1
            except Exception:
                continue
        claude_stats["total_tokens"] = (
            claude_stats["input_tokens"]
            + claude_stats["cache_read_tokens"]
            + claude_stats["cache_create_tokens"]
            + claude_stats["output_tokens"]
        )

    # ---------------------------------------------------------
    # 3. Antigravity (~/.gemini/antigravity/conversation_summaries.db)
    # ---------------------------------------------------------
    agy_stats = {
        "detected": False,
        "sessions": 0,
        "main_sessions": 0,
        "sub_sessions": 0,
        "total_steps": 0,
        "top_step_sessions": [],
    }
    agy_db = home / ".gemini" / "antigravity" / "conversation_summaries.db"
    if agy_db.exists():
        agy_stats["detected"] = True
        try:
            conn = sqlite3.connect(f"file:{agy_db}?mode=ro", uri=True)
            conn.row_factory = sqlite3.Row
            for r in conn.execute("SELECT * FROM conversation_summaries").fetchall():
                dt = parse_timestamp(r["last_modified_time"] or r["last_user_input_time"])
                if not dt or dt.year != target_year:
                    continue
                agy_stats["sessions"] += 1
                if r["parent_conversation_id"]:
                    agy_stats["sub_sessions"] += 1
                else:
                    agy_stats["main_sessions"] += 1
                sc = int(r["step_count"] or 0)
                agy_stats["total_steps"] += sc
                mk, dk = f"{dt.month:02d}", dt.strftime("%Y-%m-%d")
                monthly_sessions[mk]["agy"] += 1
                monthly_sessions[mk]["total"] += 1
                monthly_agy_steps[mk] += sc
                daily_sessions[dk] += 1
                active_days.add(dk)

                dt_u = parse_timestamp(r["last_user_input_time"]) or dt
                if dt_u.year == target_year:
                    hourly[dt_u.hour] += 1

                w_raw = r["workspace_uris"] or "[]"
                try:
                    w_list = json.loads(w_raw)
                    pname = safe_project_name(w_list[0] if w_list else "")
                except Exception:
                    pname = safe_project_name(w_raw)
                project_sessions[pname] += 1
                title = (r["title"] or r["preview"] or "").strip().replace("\n", " ")[:80]
                agy_stats["top_step_sessions"].append({
                    "date": dk,
                    "steps": sc,
                    "project": pname,
                    "title": title,
                })
            agy_stats["top_step_sessions"].sort(key=lambda x: x["steps"], reverse=True)
            agy_stats["top_step_sessions"] = agy_stats["top_step_sessions"][:8]
            conn.close()
        except Exception as exc:
            agy_stats["error"] = str(exc)

    # ---------------------------------------------------------
    # 4. 汇总通用高频词（中英文常见指令口头禅）
    # ---------------------------------------------------------
    watch_words = [
        "不要", "重构", "测试", "修复", "优化", "规范", "审查", "部署",
        "设计", "报错", "bug", "fix", "refactor", "test", "clean", "简化",
    ]
    kw_counts = Counter()
    for _, _, txt in prompt_texts:
        low = txt.lower()
        for w in watch_words:
            c = low.count(w)
            if c > 0:
                kw_counts[w] += c

    # 深夜最晚样本按距午夜分钟数倒序排列（02:00 - 05:30 优先）
    late_deep = [x for x in late_night_samples if 120 <= x["minutes_after_midnight"] <= 330]
    late_deep.sort(key=lambda x: x["minutes_after_midnight"], reverse=True)

    # 按出现月份生成有序月度数组
    all_months = sorted(set(monthly_tokens.keys()) | set(monthly_sessions.keys()) | set(monthly_agy_steps.keys()))
    monthly_series = []
    for mk in all_months:
        monthly_series.append({
            "month": mk,
            "codex_tokens": monthly_tokens[mk]["codex"],
            "claude_tokens": monthly_tokens[mk]["claude"],
            "billed_tokens": monthly_tokens[mk]["total"],
            "agy_steps": monthly_agy_steps[mk],
            "total_sessions": monthly_sessions[mk]["total"],
        })

    total_billed = codex_stats["total_tokens"] + claude_stats["total_tokens"]
    total_sessions = codex_stats["threads"] + claude_stats["sessions"] + agy_stats["sessions"]
    cache_ratio = 0.0
    if claude_stats["total_tokens"] > 0:
        cache_ratio = round(
            (claude_stats["cache_read_tokens"] + claude_stats["cache_create_tokens"])
            * 100.0
            / claude_stats["total_tokens"],
            1,
        )

    return {
        "year": target_year,
        "summary": {
            "total_billed_tokens": total_billed,
            "total_sessions": total_sessions,
            "active_days": len(active_days),
            "first_day": min(active_days) if active_days else None,
            "last_day": max(active_days) if active_days else None,
            "claude_cache_ratio_pct": cache_ratio,
        },
        "platforms": {
            "codex": codex_stats,
            "claude": claude_stats,
            "antigravity": agy_stats,
        },
        "monthly": monthly_series,
        "hourly_24": [hourly[h] for h in range(24)],
        "top_projects_by_tokens": project_tokens.most_common(15),
        "top_projects_by_sessions": project_sessions.most_common(15),
        "top_models_by_tokens": model_tokens.most_common(10),
        "top_token_days": daily_tokens.most_common(5),
        "top_session_days": daily_sessions.most_common(5),
        "keyword_counts": dict(kw_counts.most_common(12)),
        "late_night_samples": late_deep[:10],
        "sample_prompts_count": len(prompt_texts),
    }


def main():
    parser = argparse.ArgumentParser(description="采集本机年度 AI 使用数据（Codex / Claude Code / Antigravity）")
    parser.add_argument("--year", type=int, default=datetime.now().year, help="统计年份，默认当前年份")
    parser.add_argument("--out", type=str, default="stats.json", help="输出 JSON 文件路径")
    args = parser.parse_args()

    result = collect_all(args.year)
    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")

    s = result["summary"]
    print(f"已写入 {out_path}")
    print(f"统计年份: {result['year']} | 活跃天数: {s['active_days']} ({s['first_day']} -> {s['last_day']})")
    print(f"精确计费总 Tokens: {s['total_billed_tokens']:,} | 总会话数: {s['total_sessions']:,}")
    print(f"Antigravity 编排步数: {result['platforms']['antigravity']['total_steps']:,}")


if __name__ == "__main__":
    main()
