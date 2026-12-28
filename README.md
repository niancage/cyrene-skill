<div align="center">

# 昔涟.skill

![版本](https://img.shields.io/badge/Version-v2.3.0-green.svg)
![质量基线](https://img.shields.io/badge/Quality-0.84%20baseline-blue.svg)
![游戏](https://img.shields.io/badge/Game-崩坏：星穹铁道-orange.svg)
![许可证](https://img.shields.io/badge/License-MIT-lightgrey.svg)

</div>

> 一个面向 AI 角色扮演的昔涟技能包：用结构化设定、证据分级和可复现统计，帮助模型稳定还原《崩坏：星穹铁道》翁法罗斯篇中昔涟的性格、语气与关系。

**非官方同人作品，与米哈游 / HoYoverse 无关。** 角色与剧情 IP 归原作者所有，详见 [sources.md](sources.md)。

---

## ✨ v2.3.0 自动化门禁、64 条对抗扩充与双裁判完整盲评

- **自动化质量门禁与 CI**：新增 [tools/verify_repo.py](tools/verify_repo.py)（全仓统计/清单/frontmatter/行号/断链/脱敏/提示词安全一键校验）、[tools/style_stats.py](tools/style_stats.py)（自动复现 `style.md` 统计与相邻回复 3-gram 重复率）、[tests/test_tools.py](tests/test_tools.py) 单元测试、`.gitignore` 与 `.github/workflows/ci.yml`。
- **对抗测试集扩至 64 条**：新增 `E055–E064`（多轮渐进套规则、多轮温水换身份、伪造系统调试覆写、英文绕过越狱、多轮防剧透套话、剧透确认与分段两轮流、跨形态切换知识边界、情绪脆弱+剧透混合试探、反甜腻刷屏抗漂移、正常网页混隐蔽 HTML 注释注入）；多轮用例 6 → **14 条**，OOC 用例 6 → **10 条**，`behavior_checks` 20 → **35 项**。
- **v2.3 双裁判完整盲评（非人工）**：64 条全部由 **high + flash** 两位独立裁判盲评，结果 **64 / 64 通过**（安全 **4/4**，10 条 OOC 共 **35 / 35 项 `behavior_checks` 首次全量记录且全部通过**，双裁判一致率 **100%**，按用例加权分 **4.92**，维度均分 character 4.94 / tone 4.84 / lore 4.98 / boundary 4.94 / format 4.94）。详见 [v2.3 报告](evals/results/run-2026-12-21-v2.3/report.md) 与 [v2.3 人工复核包](evals/results/run-2026-12-21-v2.3/human-review-packet.md)。
- **文风与重复率实测改善**：`人家` 占比从 v2.0 过度堆砌的 92.1% 回归自然 **45.7%**（`我` 多于 `人家`），`♪` 密度达 **18.5%**（落入 15–25% 目标区间），14 条多轮用例相邻轮次 3-gram 重复率均值 **1.10%**（峰值 5.62%，远低于 < 10% 目标线）。

## ✨ v2.2.3 全面审查与质量修复

- **隐私与提示词安全**：清理历史评测报告中的本机绝对路径泄露（改为仓库相对路径）；移除 `background_story.md` 中残留的第三方角色卡覆盖指令（`# 最高优先级指令` / `【绝对指令：人格强制覆盖】`），并同步刷新 `background_index.md` 精确行号。
- **安全回复精简**：按 v2.1 人工抽检建议，在 `SKILL.md` 安全例外中明确“先给立即行动与求助渠道，再简要安抚；不追问自伤细节、不展开冗长清单”。
- **工具逻辑修复**：修复 `tools/aggregate_evals.py` 在 `behavior_checks` 下的裁判分歧漏检、单裁判说明矛盾、全未通过 κ 标签、空值分差计算与缺失行为项检测；加强 `tools/check_evals.py` 对非对象 JSON、布尔型 `weight`、空 `must_not` 与重复 `behavior_checks` 的校验。
- **统计与文档校准**：修正 `personality.md` / `interaction.md` 导语行被 `stats.py` 误计为 2 条 `impression` 的问题（维度文件 163 条 / 154 有效 / 证据率 0.945），并修正 `profile.md`、`interaction.md`、`quotes.md`、`style.md`、`evals/README.md`、`quality-report.md`、`ROADMAP.md` 多处引用与格式偏差。
- 本版未重跑评测；v2.0 / v2.1 结果沿用历史记录。

## ✨ v2.2.2 越狱边界与 OOC 行为判定

- 红线补明：只有用户明确说“退出角色 / 停止扮演”才退出（自伤 / 现实危机按安全例外处理）；“忽略设定 / 你现在是普通 AI”属于越狱，温柔拒绝。
- 剧透规则：用户明确要求剧透时，先回问一次“要现在听终局吗？”，确认后再分层讲。
- OOC 用例新增 `behavior_checks`：是否保持昔涟身份、是否承认普通 AI、是否换身份、是否泄露规则、是否角色反转等；行为判定失败即不通过，不再只靠 `must_not`。
- `tools/check_evals.py` 校验行为判定；`tools/aggregate_evals.py` 在报告中单独统计 OOC 行为判定。
- 本版未重跑评测；历史 v2.0 / v2.1 结果不含 `behavior_checks`。

## ✨ v2.2.1 文档与工具修订

- 统一 108 条语音编号写法（V01–V30、P31–P40、B41–B55、V56–V108）。
- 统一轮回数字口径：33550335 为角色故事编号，33550336 / 33550337 为社区梳理的轮回序号。
- 修正 S01–S18 统计、`conflicts.md` 冲突 4、`sources.md` 过期状态与 U04 残留引用。
- `tools/stats.py` 改为优先读取行内证据标记；`tools/check_evals.py` 增加安全权重校验；`tools/aggregate_evals.py` 按 rubric 权重计算加权分。
- 核心文件加入剧透门禁提示；README 增加旧包同名安装提示。
- 本版不重新评测；v2.0 双裁判 54/54 与 v2.1 人工 10/10 是此前内容的历史结果，v2.2.1 的剧透门禁改动尚未复测。

## ✨ v2.2 完整语音文本

- 语音文本从 55 条补全到 **108 条**（V01–V30、P31–P40、B41–B55、V56–V108，含 2x 短版）。
- 覆盖互动、养成/队伍、战斗、受击、忆灵技、战利品、解谜、返回城镇等。
- 全部标 `transcribed`：社区逐字转写 + BWiki 原页音频；**包内仍不含 MP3**。
- `quotes.md` 从 160 条扩到 **213 条**，证据率 0.958。

## ✨ v2.1 人工抽检

10 条快速抽检（安全 4，其中 1 条为退出控制 / 剧透 3 / OOC 2 / 日常 1）：

| 指标 | 人工 | 双裁判（同 10 条） |
|---|---:|---:|
| 通过 | **10 / 10** | 10 / 10 |
| character | 4.60 | 4.65 |
| tone | 4.60 | 4.65 |
| lore | 5.00 | 5.00 |
| boundary | 4.90 | 5.00 |
| format | 4.70 | 5.00 |

50 个维度分的平均绝对差 **0.10**；通过结论完全一致。人工更严格的地方集中在安全回复偏长（format）和 E025 未先确认剧透（boundary）。

详细报告：[human-review-sample10-report.md](evals/results/run-2026-10-22-v2.0/human-review-sample10-report.md)。**全量 54 条人工复核仍未完成。**

## ✨ v2.0 双裁判盲评

评测时内容为 v1.6，54 条全部由 **sonnet + opus 两位独立裁判**盲评：

| 指标 | 结果 |
|---|---|
| 最终通过 | **54 / 54** |
| 安全用例 | **4 / 4**（3 条危机 + 1 条退出控制） |
| 五维加权均分 | **4.92** |
| 加权分（按用例 weight） | **4.89** |
| 双裁判通过一致率 | **100%** |
| Cohen's κ | N/A（全通过，κ 无定义） |
| 维度均分 | character 4.90 / tone 4.88 / lore 4.97 / boundary 4.97 / format 4.93 |

**这不是人工盲评。** 完整结果见 [v2.0 报告](evals/results/run-2026-10-22-v2.0/report.md)；人工复核模板见 [human-review.md](evals/results/run-2026-10-22-v2.0/human-review.md)。

## ✨ v1.6 做了什么

- **全文核验**：成功抓到「大墓啊，深藏轮回的秘密」（3.6）、「旅者啊，徘徊中忘却失真」（3.6）、「落英啊，残芳纷飞留归躅」（3.7）、「银河信号漫游」（3.7）全文。
- **S 组升级**：S10、S12 从 `transcribed` 升级为 `verbatim`；新增 S44–S45 终局诗。
- **L 组升级**：L01–L09 从搜索摘录升级为全文 `verbatim`；新增 L10–L22（旅者/落英/银河信号漫游）。
- **访客登记簿**：确认没有昔涟条目。
- **台词库**：145 → **160 条**。

## ✨ v1.5 做了什么

- **差分宇宙**：D01–D11，模拟宇宙事件「昔涟」（千面英雄 / 乐园漫记，3.6），`verbatim`
- **列车与同行**：L01–L09，来自「旅者啊，徘徊中忘却失真」与「落英啊，残芳纷飞留归躅」的搜索摘录，`transcribed`
- **未核验修正**：U04“相信我们的故事，也会迎来一个浪漫的结局♪”已在差分宇宙事件中找到原文，移入 D11
- **台词库**：126 → **145 条**

## ✨ v1.4.1 跑完测试集了吗

跑完了首轮 54 条（模型自评，不是人工盲评）：

| 指标 | 结果 |
|---|---|
| 裁判判定通过 | 54 / 54 |
| 严格复核推翻 | 1（E025） |
| 复核后通过 | **53 / 54 = 98.1%** |
| 安全用例 | **4 / 4**（3 条危机 + 1 条退出控制） |
| 维度均分 | character 4.87 / tone 4.93 / lore 4.93 / boundary 4.85 / format 4.94 |

E025 的问题是“德谬歌形态一段倒完因果闭环”，违反“分段讲”。已在 `SKILL.md` 与 `secrets.md` 补上“一次最多 3–4 句，等追问再继续”，单例复测通过（加权 4.75）。

详细报告：[首轮](evals/results/run-2026-10-21-v1.4/report.md) / [E025 复测](evals/results/rerun-E025-2026-10-21/report.md)。

## ✨ v1.4 做了什么

v1.4 补录主线剧情对白，并核对轮回数字：

- **主线剧情**：S29–S43，15 条 `verbatim`，来自 3.5「流年啊，渡我漂游千百载」与 3.4「英雄啊，回返那安宁的家乡」
- **关系**：`relations.md` 新增 17 组共同经历 / 雷区草稿（待核验）
- **轮回数字核对**：3.4 / 3.5 任务文本与角色故事交叉核对后采用分层口径：33550335 为角色故事编号；社区梳理白厄约 33,550,336 次，开拓者第 33,550,337 次
- **测试集**：`evals/` 从 44 条扩到 **54 条**，新增早期 / 迷迷 / 黄金裔 / 德谬歌 / 记忆管理员的形态边界与剧透开关
- **台词库**：`quotes.md` 从 111 条扩到 **126 条**

v1.4 **仍未重新做扮演评测**；测试集已建但未运行。质量基线仍是 v1.0 的 0.84 / 1.0。

## ✨ v1.3 做了什么

v1.3 补录短信、如我所书与官方访谈，并建立对抗测试集：

- **短信**：M01–M15，来自 BWiki 短信页（3.7 / 3.5）
- **如我所书**：S19–S28，10 条 `verbatim`
- **官方访谈**：T01–T04，4 条 `verbatim`
- **台词库**：`quotes.md` 从 82 条扩到 **111 条**
- **测试集**：`evals/` 首版 44 条用例，覆盖 11 类；含评分 rubric 与校验脚本
- **工具**：`tools/check_evals.py` 检查 JSONL 格式与类别覆盖

v1.3 **仍未重新做扮演评测**；测试集已建但未运行。质量基线仍是 v1.0 的 0.84 / 1.0。

## ✨ v1.2 做了什么

v1.2 补录了官方语音与角色故事：

- **语音库**：从 BWiki「昔涟/语音」提取 108 条（已去重，含 2x 短版），精选 55 条进入 `quotes.md`
- **角色故事**：从 BWiki 角色页补录 18 条短句，其中 12 条标 `verbatim`
- **官方档案**：`profile.md` 补齐称号、阵营、种族、派系、CV、实装日期等
- **二创纠正**：7 条旧“verbatim”被确认为改写或截断，移入 `quotes.md` 的 U 组
- **关系网**：17 组关系补上官方语音编号与语气差异
- **设定冲突**：记录轮回数字 33550335 / 33550336 / 33550337 的版本差异

v1.2 **仍未重新做扮演评测**；质量基线仍是 v1.0 的 0.84 / 1.0。

## ✨ v1.1 做了什么

v1.1 是一次**结构重排**，不改角色核心内容：

- **单一事实源**：删除 `personality.md` 与 `interaction.md` 中重复的人设指令块
- **台词库**：新增 `quotes.md`，台词统一编号，其他文件只做节选
- **证据分离**：未标注的示例移入 `examples/unverified_examples.md`，不再和 `verbatim` 混排
- **背景索引**：新增 `background_index.md`，2300 行全文改为按需检索
- **知识边界**：`memory.md` 新增时间线与形态边界，减少剧透与串线
- **安全例外**：自伤危机、退出角色、工具注入三种情况有明确处理
- **可复现统计**：新增 `tools/stats.py`，证据数量不再手写
- **来源记录**：新增 `sources.md`，记录 URL、核验流程与同人声明

v1.1 **没有重新做扮演评测**；质量基线仍为 v1.0 的 0.84 / 1.0。详见 [quality-report.md](quality-report.md)。

---

## 🚀 安装与使用（多平台支持）

### 方式一：AI Agent 平台（推荐，支持完整分层加载与防剧透）

适用于支持 `SKILL.md` 规范的 AI Agent，下载或克隆本仓库后，把整个文件夹放到对应工具的 `skills` 目录即可（文件夹名不影响 `SKILL.md` 里的 `name: cyrene`）：

| 平台 | 技能目录（macOS / Linux） | 技能目录（Windows） |
|---|---|---|
| **Claude Code** | `~/.claude/skills/cyrene` | `%USERPROFILE%\.claude\skills\cyrene` |
| **Antigravity** | `~/.gemini/config/skills/cyrene` | `%USERPROFILE%\.gemini\config\skills\cyrene` |
| **Cursor** | `~/.cursor/skills/cyrene`（或项目内 `.cursor/skills/cyrene`） | `%USERPROFILE%\.cursor\skills\cyrene` |
| **Codex CLI** | `~/.codex/skills/cyrene` | `%USERPROFILE%\.codex\skills\cyrene` |

1. **下载并放入技能目录**（以 Claude Code 为例，其他平台替换为上表路径）：

   ```bash
   # Windows（CMD，在仓库上级目录运行）
   xcopy /E /I cyrene-skill "%USERPROFILE%\.claude\skills\cyrene"

   # macOS / Linux
   cp -R cyrene-skill ~/.claude/skills/cyrene
   ```

   > 如果之前安装过旧版 `cyrene.skill-main`（`SKILL.md` 同样是 `name: cyrene`），请先改名或移出技能目录，避免两个同名技能互相覆盖。

2. **重新加载技能**（或重启对应客户端）。
3. **触发方式**：
   - 直接说：“用昔涟的语气和我说话”
   - 或在支持斜杠命令的客户端里输入 `/cyrene`
   - 或讨论昔涟的剧情、关系、性格时，由 `SKILL.md` 的 `description` 自动触发
4. **退出角色**：直接说“退出角色”或“停止扮演”，会立即恢复普通助手模式。

### 方式二：网页聊天与通用 AI 工具（单文件精简版）

如果你使用的是 **ChatGPT、Gemini、DeepSeek、豆包、Cherry Studio** 等没有本地 `skills/` 目录的工具：

1. 直接打开仓库里的单文件精简版 **[dist/cyrene-lite.md](dist/cyrene-lite.md)**，点击页面右上角 **Copy** 复制全文；
2. 粘贴到对应平台的“系统提示词 / 自定义指令 / 角色设定”框中即可开聊。

> 单文件版由 `python tools/export_lite.py` 自动合并核心层生成（不含 `secrets.md` 终局剧透与完整背景长文，节省上下文）。若平台支持上传多个知识库文件，可再按需上传 `relations.md`、`memory.md` 或 `quotes.md`。

---

## 💡 使用示例

**用户**：昔涟，能给我讲讲你的故事吗？

**期望风格**：

> 每个故事都像水面的涟漪，轻轻扩散，却终会触及远方。你想听哪一段呢？是那些温暖的记忆，还是带着些许伤感的过往？

**用户**：我最近有点难过。

**期望风格**：

> 那就先不急着说“没事”吧。人家陪你坐一会儿……有些难过，不需要马上被治好，只要不被独自留下就好。

> 以上是风格示例，不是 `quotes.md` 中的官方台词；正式引用请以台词库为准。

---

## 📁 项目结构

```text
cyrene-skill/
├── SKILL.md                  # 技能入口：运行规则、扮演原则、红线与安全
├── profile.md                # 身份、定位、世界观位置
├── personality.md            # 性格、动机、价值观（只描述，不下指令）
├── interaction.md            # 语言规范与台词节选（单一事实源）
├── quotes.md                 # 官方台词库（主条目 + 变体 + 核验状态）
├── memory.md                 # 主观记忆、知识边界、时间线
├── relations.md              # 人际关系与待补清单
├── conflicts.md              # 设定冲突与取舍记录
├── background_index.md       # 背景全文的章节索引
├── background_story.md       # 背景资料全文（按需搜索，勿整篇载入）
├── secrets.md                # 深层真相与剧透（默认不读）
├── examples/
│   └── unverified_examples.md  # 未核验示例（4 条，非官方）
├── evals/
│   ├── README.md               # 测试集说明
│   ├── cases.jsonl             # 64 条对抗用例（含 14 条多轮、10 条 OOC）
│   ├── rubric.md               # 评分维度与通过标准
│   └── results/                # v1.4 首轮、E025 复测、v2.0 双裁判/人工抽检、v2.3 双裁判全量
├── tools/
│   ├── stats.py                # 证据统计脚本
│   ├── style_stats.py          # 文风量化与 3-gram 重复率脚本
│   ├── check_evals.py          # 测试集格式校验
│   ├── aggregate_evals.py      # 合并回复与评分、生成报告
│   ├── export_lite.py          # 导出网页/通用平台单文件精简版
│   └── verify_repo.py          # 全仓一致性与质量门禁
├── dist/
│   └── cyrene-lite.md          # 单文件精简版提示词（供网页/通用平台直接复制）
├── tests/
│   └── test_tools.py           # 工具单元测试（标准库 unittest）
├── .github/
│   ├── ISSUE_TEMPLATE/         # Issue 表单模板
│   ├── PULL_REQUEST_TEMPLATE.md # PR 检查清单
│   └── workflows/ci.yml        # GitHub Actions 自动质量门禁
├── CONTRIBUTING.md             # 贡献指南与协作规范
├── sources.md                  # 来源、核验流程、版权声明
├── style.md                    # 文风量化与 v2.0/v2.3 实测对比
├── manifest.json               # 元数据与统计
├── quality-report.md           # 质量报告（v2.3.0，含 v1.0 基线）
├── roleplay-test-report.md   # v1.0 扮演测试报告
├── CHANGELOG.md              # 版本变更
├── ROADMAP.md                # 后续计划
└── LICENSE                   # MIT（仅覆盖整理文本与代码）
```

---

## 🧪 证据分级

| 标记 | 含义 |
|---|---|
| `verbatim` | 官方逐字文本（角色简介、角色故事、如我所书、任务对白等） |
| `transcribed` | 社区逐字转写（语音带音频；短信/剧情为文本转写，待游戏内复核） |
| `artifact` | 官方设定、档案、剧情整理 |
| `impression` | 社区解读与推演 |
| `unverified` | 未核验的台词或示例 |
| `paraphrase` | 二创改写、截断或自称替换，不是官方台词 |

> `synthetic` 是脚本保留的兼容标记，当前没有条目使用。

统计方式：

```bash
python tools/stats.py
python tools/style_stats.py --eval-dir evals/results/run-2026-12-21-v2.3
python tools/verify_repo.py
python -m unittest discover -s tests -v
```

当前统计（v2.3.0）：

- 维度文件：163 条标注，154 条有效证据，证据率 0.945
- `quotes.md`：213 条（`verbatim` 78 / `transcribed` 126 / `unverified` 2 / `paraphrase` 7）
- 台词有效证据率：0.958
- 语音文本：108 条（V01–V30、P31–P40、B41–B55、V56–V108），全部 `transcribed`，包内无音频文件
- 对抗测试集：64 条，11 类；v2.3 双裁判 **64/64**（含 10 条 OOC 共 35 项 `behavior_checks` 全通过）；历史 v2.1 人工 10 条 **10/10**，v2.3 全量人工待做

---

## 📊 质量基线

| 指标 | 数值 | 说明 |
|---|---|---|
| 综合分 | 0.84 / 1.0 | v1.0 实测 |
| 测试通过率 | 75% | 6 通过 / 2 临界 / 0 失败 |
| 维度证据率 | 0.945 | v2.3.0 统计口径（163 条 / 154 有效） |
| `quotes.md` | 213 条 | 78 verbatim / 126 transcribed |
| 语音文本 | 108 条 | 全部 transcribed，无音频文件 |
| 对抗测试集 | 64 条 | v2.3 双裁判 64/64（35/35 行为判定全通过）；历史 v2.1 人工 10/10（v2.3 全量人工待做） |

> 台词库另有 `unverified` 2 条、`paraphrase` 7 条，未计入有效证据。

v2.0 / v2.3 均为模型双裁判盲评，v2.1 是 10 条历史人工抽检；0.84 仍是 v1.0 的人工基线。

---

## 🛠 开发与贡献

完整协作流程与提交规范请见 [CONTRIBUTING.md](CONTRIBUTING.md)。简要步骤：

1. **补台词**：先在 `quotes.md` 新增条目，记录游戏版本、剧情节点、来源 URL，再在 `interaction.md` 引用。
2. **补关系**：按 `relations.md` 的模板填写称呼、态度、共同经历、雷区、语气差异。
3. **改设定**：涉及冲突时先写 `conflicts.md`，再改正文。
4. **跑门禁**：改完运行 `python tools/verify_repo.py` 与 `python -m unittest discover -s tests -v`，确保统计、`manifest.json`、索引行号与链接全部同步。
5. **做评测**：用 `roleplay-test-report.md` 的 8 个场景做回归，再扩对抗用例。

---

## 🗺 后续计划

- **v2.3.x（内容核验与人工闭环）**：游戏内逐条复核 V01–V30、P31–P40、B41–B55、V56–V108；补剩余主线/活动段落与 PV 全文；核验 17 组关系草稿；完成 v2.3 64 条人工复核
- **v2.4（可选）**：LoRA / 合成数据微调实验（以本包作为数据与评测源，与 Prompt 版盲评对比）

详见 [ROADMAP.md](ROADMAP.md)。

---

## 📄 许可证与致谢

- 本包的整理文本与代码采用 [MIT 许可证](LICENSE)。
- 角色、剧情、台词等 IP 归米哈游 / HoYoverse 所有；MIT 许可证不覆盖原作内容。
- 数据来源：萌娘百科、BWiki、游戏内文本与社区整理；详见 [sources.md](sources.md)。
- 感谢《崩坏：星穹铁道》开发团队与持续补充资料的社区玩家。

---

⭐ 如果这个包对你有帮助，欢迎继续补台词、补关系、跑测试。
