# Repo Context Pack（多仓上下文打包器）

`repo_context_pack` 是一个轻量 CLI，用来把多个 Git 仓库的核心信息打包成：

- `context-pack.json`（机器可读，方便自动化）
- `context-pack.md`（人类可读，可直接给 AI 作为上下文）

适合场景：
- 多仓项目（前后端/SDK/基础设施）联动开发
- 交接或外包时快速说明仓库结构
- 给 AI Coding Agent 一次性注入跨仓上下文，减少重复解释

---

## 1. 功能特性

- 扫描多个仓库（支持一次传多个路径）
- 自动过滤常见无关目录（`.git` / `node_modules` / `dist` / `build` / `.next` 等）
- 统计每仓：
  - 文件数
  - 估算总行数
  - 主要文件后缀分布
  - 大文件 Top 列表
- 输出 JSON + Markdown 双格式

---

## 2. 环境要求

- Python 3.9+
- 输入路径必须是 Git 仓库（目录下存在 `.git`）

---

## 3. 快速开始

```bash
cd niche_apps/repo_context_pack
python3 repo_context_pack.py /path/to/repoA /path/to/repoB
```

执行后默认输出当前目录：
- `context-pack.json`
- `context-pack.md`

---

## 4. 参数说明

```bash
python3 repo_context_pack.py <repo1> <repo2> ... \
  [--max-files 800] \
  [--out-json context-pack.json] \
  [--out-md context-pack.md]
```

- `repos`：必填，一个或多个仓库路径
- `--max-files`：每仓最多扫描文件数（默认 `800`）
- `--out-json`：JSON 输出路径
- `--out-md`：Markdown 输出路径

示例：

```bash
python3 repo_context_pack.py ~/proj/api ~/proj/web \
  --out-json /tmp/ctx.json \
  --out-md /tmp/ctx.md \
  --max-files 500
```

---

## 5. 输出结构说明

### JSON 关键字段

- `repo_count`：仓库数量
- `repos[]`：每个仓库摘要
  - `repo`：仓库名
  - `path`：绝对路径
  - `file_count`：扫描到的文本文件数
  - `line_count`：估算总行数
  - `top_extensions`：后缀分布（如 `.py/.ts/.md`）
  - `largest_files`：体积最大的文件相对路径
- `combined_top_extensions`：跨仓总体后缀分布

### Markdown 内容

按仓库分节展示：路径、规模、后缀、Top 大文件，便于人工阅读和直接粘贴给 AI。

---

## 6. 典型工作流（推荐）

1. 先运行打包器生成 `context-pack.md`
2. 在 AI 对话开头粘贴该文件核心段落
3. 再提开发任务（例如“跨仓改鉴权逻辑”）
4. AI 输出结果后，用同工具重跑一次，确认仓库结构变化是否符合预期

---

## 7. 错误处理

若输入路径不存在或不是 Git 仓库，会返回错误并退出码 `2`：

```text
以下路径不是 git 仓库或不存在:
- /bad/path
```

---

## 8. 测试

```bash
cd niche_apps/repo_context_pack
python3 -m unittest -v test_repo_context_pack.py
```

---

## 9. 已知限制

- 当前只做静态结构统计，不解析依赖图与调用关系
- 行数统计为近似值（按文本行计数）
- 大仓库建议调小 `--max-files` 控制耗时

---

## 10. 后续增强建议

- 增加 `--include-readme`：自动摘要 README 核心信息
- 增加 `--recent-commits`：注入近 N 条 commit 变化趋势
- 增加“跨仓关系图提示词模板”输出
