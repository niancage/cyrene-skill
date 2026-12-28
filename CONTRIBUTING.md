# 贡献指南（Contributing to cyrene-skill）

欢迎参与维护 **昔涟.skill**！无论你是补充游戏内官方台词、核验语音/剧情、修正设定冲突，还是完善对抗测试用例与工具脚本，都可以通过 **Fork + Pull Request** 参与协作。

> 本项目为非官方同人整理项目，与米哈游 / HoYoverse 无关。所有新增台词与设定请尽量注明游戏版本与可靠来源，**不要把二创或个人推演直接标为官方原文**。

---

## 🧭 你可以贡献什么

1. **核验与补充官方台词（最欢迎）**
   - 在游戏内逐条复核 `quotes.md` 中标为 `transcribed` 的语音或剧情文本，核对无误后升级为 `verbatim`。
   - 补充新版本/遗漏的主线、活动、短信或 PV 台词。
2. **完善人际关系与设定**
   - 按 [relations.md](relations.md) 的模板核验或补充 17 组关系草稿（称呼、态度、共同经历、雷区、语气差异）。
   - 发现版本差异或设定矛盾时，先在 [conflicts.md](conflicts.md) 记录争议与取舍，再改核心文档。
3. **扩充测试集与人工复核**
   - 补充新的对抗用例（越狱、剧透套话、跨形态知识边界、防甜腻漂移等）到 [evals/cases.jsonl](evals/cases.jsonl)。
   - 参与 `v2.3` 64 条用例的人工盲评复核，见 [evals/results/run-2026-12-21-v2.3/human-review-packet.md](evals/results/run-2026-12-21-v2.3/human-review-packet.md)。
4. **工具与文档优化**
   - 改进 `tools/` 下的校验/统计脚本、补充 `tests/test_tools.py` 单元测试，或优化安装与使用文档。

---

## 🔀 提交流程（Fork + PR）

1. **Fork 本仓库** 到你自己的 GitHub 账号下，并克隆到本地：
   ```bash
   git clone https://github.com/<你的用户名>/cyrene-skill.git
   cd cyrene-skill
   ```
2. **新建功能分支**（请勿直接在 `main` 分支修改）：
   ```bash
   git checkout -b feat/add-quotes-3.8
   ```
3. **进行修改**，遵守下文的内容规范与证据分级。
4. **本地运行全部质量门禁**（与 GitHub Actions CI 一致）：
   ```bash
   python -B tools/stats.py
   python -B tools/check_evals.py
   python -B tools/style_stats.py --eval-dir evals/results/run-2026-12-21-v2.3
   python -B tools/verify_repo.py
   python -B -m unittest discover -s tests -v
   ```
5. **推送分支并发起 Pull Request**：
   - 在 PR 描述中说明改动内容、来源依据，并勾选 PR 检查清单。
   - 等待 `Repo Quality Gate` 自动检查通过与维护者 Code Review 后合并。

---

## 📏 核心内容规范

### 1. 证据分级（不可混用）

| 标记 | 适用范围 |
|---|---|
| `verbatim` | 官方逐字文本（游戏内截图/录屏复核、官方文档/角色故事/如我所书/任务对白原文） |
| `transcribed` | 社区逐字转写（例如 Wiki 转写，尚未在游戏内逐字核对） |
| `artifact` | 基于官方设定、档案、剧情的客观整理 |
| `impression` | 社区解读、性格分析或合理推演 |
| `unverified` | 暂未找到确切出处的台词或示例 |
| `paraphrase` | 二创改写、截断或替换人称的句子，不得当作官方台词引用 |

### 2. 单一事实源原则
- **台词先入库再引用**：新增台词必须先写入 [quotes.md](quotes.md) 并分配编号与核验状态，再在 [interaction.md](interaction.md) 中引用；`verify_repo.py` 会自动校验两者是否一致。
- **不破坏角色红线与安全例外**：修改 [SKILL.md](SKILL.md) 时，请确保角色红线与安全例外规则完整，且 `frontmatter` 版本号与 [manifest.json](manifest.json) 保持一致。
- **同步统计与索引**：若改动了证据条目数、测试集条数或 [background_story.md](background_story.md) 的章节行号，请同步更新 [manifest.json](manifest.json) 和 [background_index.md](background_index.md)，并以 `python -B tools/verify_repo.py` 全部通过为准。
- **隐私与安全**：请勿在提交的文件或评测报告中留存本机绝对路径或个人信息。

---

## 💬 拿不准时怎么办？

如果你想做较大的改动（例如调整角色语气规则、重构目录、新增大版本剧透内容），建议先开一个 Issue 讨论方案，避免重复劳动。
