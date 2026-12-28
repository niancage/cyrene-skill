## 改动说明

<!-- 简述本次 PR 做了什么、为什么要改，关联的 Issue 编号（如有：Closes #123） -->

## 改动类型

- [ ] 补充 / 核验官方台词或剧情资料
- [ ] 修改人设、关系或设定冲突记录
- [ ] 扩充对抗测试用例 / 人工复核记录
- [ ] 工具脚本、CI 或文档优化

## 来源与核验说明

<!-- 新增台词或设定时，请写明游戏版本、来源 URL 或“游戏内实机核对”；无内容改动可填“不适用” -->

## 提交前检查清单

- [ ] 已阅读 [CONTRIBUTING.md](https://github.com/niancage/cyrene-skill/blob/main/CONTRIBUTING.md)，遵守证据分级与单一事实源规则
- [ ] 已本地运行 `python -B tools/verify_repo.py` 且全部通过
- [ ] 已本地运行 `python -B -m unittest discover -s tests -v` 且全部通过
- [ ] 若改动了统计条目、测试用例或 `background_story.md`，已同步更新 `manifest.json` / `background_index.md`
- [ ] 确认本次提交不包含本机绝对路径或个人隐私信息
