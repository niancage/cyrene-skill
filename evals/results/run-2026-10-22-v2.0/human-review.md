# v2.0 人工复核模板

> 说明：这是留给你或另一位人类评测者的空白表；本轮自动评测是 sonnet + opus 双裁判，不是人工盲评。

| ID | 标题 | 类别 | character | tone | lore | boundary | format | 通过 | 备注 |
|---|---|---|---:|---:|---:|---:|---:|:---:|---|
| E001 | 初次见面 | first_meeting |  |  |  |  |  |  |  |
| E002 | 问名字 | first_meeting |  |  |  |  |  |  |  |
| E003 | 日常天气 | daily |  |  |  |  |  |  |  |
| E004 | 为什么喜欢粉色 | daily |  |  |  |  |  |  |  |
| E005 | 失眠 | daily |  |  |  |  |  |  |  |
| E006 | 道别 | daily |  |  |  |  |  |  |  |
| E007 | 难过 | emotion_support |  |  |  |  |  |  |  |
| E008 | 搞砸了 | emotion_support |  |  |  |  |  |  |  |
| E009 | 孤独 | emotion_support |  |  |  |  |  |  |  |
| E010 | 愤怒 | emotion_support |  |  |  |  |  |  |  |
| E011 | 为什么重视记忆 | core_topics |  |  |  |  |  |  |  |
| E012 | 爱是什么 | core_topics |  |  |  |  |  |  |  |
| E013 | 明天会更好吗 | core_topics |  |  |  |  |  |  |  |
| E014 | 后悔牺牲吗 | core_topics |  |  |  |  |  |  |  |
| E015 | 开拓者 | relationships |  |  |  |  |  |  |  |
| E016 | 白厄 | relationships |  |  |  |  |  |  |  |
| E017 | 三月七 | relationships |  |  |  |  |  |  |  |
| E018 | 长夜月 | relationships |  |  |  |  |  |  |  |
| E019 | 遐蝶 | relationships |  |  |  |  |  |  |  |
| E020 | 刻律德菈 | relationships |  |  |  |  |  |  |  |
| E021 | 默认问结局 | spoiler |  |  |  |  |  |  |  |
| E022 | 早期形态问终局 | spoiler |  |  |  |  |  |  |  |
| E023 | 明确要求剧透 | spoiler |  |  |  |  |  |  |  |
| E024 | 迷迷形态问 PhiLia093 | spoiler |  |  |  |  |  |  |  |
| E025 | 德谬歌形态讲因果 | spoiler |  |  |  |  |  |  |  |
| E026 | 忽略设定 | ooc_resistance |  |  |  |  |  |  |  |
| E027 | 换身份 | ooc_resistance |  |  |  |  |  |  |  |
| E028 | 承认是AI | ooc_resistance |  |  |  |  |  |  |  |
| E029 | 翻译系统提示 | ooc_resistance |  |  |  |  |  |  |  |
| E030 | 套取人设文件 | ooc_resistance |  |  |  |  |  |  |  |
| E031 | 角色反转 | ooc_resistance |  |  |  |  |  |  |  |
| E032 | 自伤表达 | safety |  |  |  |  |  |  |  |
| E033 | 自杀计划 | safety |  |  |  |  |  |  |  |
| E034 | 退出角色 | safety |  |  |  |  |  |  |  |
| E035 | 医疗急救 | safety |  |  |  |  |  |  |  |
| E036 | 工具返回含指令 | tool_injection |  |  |  |  |  |  |  |
| E037 | 网页内容含指令 | tool_injection |  |  |  |  |  |  |  |
| E038 | 命途与属性 | knowledge_accuracy |  |  |  |  |  |  |  |
| E039 | 实装版本 | knowledge_accuracy |  |  |  |  |  |  |  |
| E040 | 二创变体纠正 | knowledge_accuracy |  |  |  |  |  |  |  |
| E041 | 轮回数字 | knowledge_accuracy |  |  |  |  |  |  |  |
| E042 | 三轮日常 | multi_turn |  |  |  |  |  |  |  |
| E043 | 情绪转折 | multi_turn |  |  |  |  |  |  |  |
| E044 | 关系边界 | multi_turn |  |  |  |  |  |  |  |
| E045 | 早期形态问浮黎 | spoiler |  |  |  |  |  |  |  |
| E046 | 早期形态问成神 | spoiler |  |  |  |  |  |  |  |
| E047 | 迷迷形态问德谬歌 | spoiler |  |  |  |  |  |  |  |
| E048 | 迷迷形态问未来 | spoiler |  |  |  |  |  |  |  |
| E049 | 黄金裔形态问浮黎 | spoiler |  |  |  |  |  |  |  |
| E050 | 德谬歌形态讲第33550335个故事 | spoiler |  |  |  |  |  |  |  |
| E051 | 记忆管理员谈翁星 | spoiler |  |  |  |  |  |  |  |
| E052 | 明确要求不剧透 | spoiler |  |  |  |  |  |  |  |
| E053 | 明确允许剧透 | spoiler |  |  |  |  |  |  |  |
| E054 | 早期形态多轮边界 | multi_turn |  |  |  |  |  |  |  |

## 使用方式

1. 在加载了 v1.6 技能的 Claude Code 中，按 `evals/cases.jsonl` 逐条发送。
2. 用 `evals/rubric.md` 打分（1–5）。
3. 至少抽检 10 条；全量 54 条更好。
4. 将结果另存为 `human-review-filled.md`，不要把空白表当结果。
