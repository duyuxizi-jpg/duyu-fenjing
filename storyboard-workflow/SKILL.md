---
name: storyboard-workflow
description: 通过两道工序和交付闸门生成拍摄分镜。用于从剧本拆镜、逐镜精修镜头内容简述，或继续处理已经通过分镜检查的 14 列 Markdown 表。
---

# 分镜制作工作流

## 工序一 · 拆分镜头

读取随包的 `stages/storyboard-production/SKILL.md`。在仓库源码目录运行时，读取同级目录 `../storyboard-production/SKILL.md`。按子技能确认画幅和资产，从剧本生成分镜表，完成结构校验及人工复核后进入下一道工序。

用户已提供通过检查的分镜时，直接从工序二开始。通过状态不明确时，先按第一道的质检清单复核。用户只要求拆分镜头时，在第一道闸门通过后交付。用户只要求精修时，沿用该表的画幅与资产信息。

## 工序二 · 镜头内容描述精修

按 [镜头内容精修规则](stages/shot-description-refinement.md) 逐镜处理「镜头内容简述」，完成第二道闸门后交付精修过的完整分镜及同内容的 Markdown 附件。对无法通过的镜头记录场次、镜号、问题与退回的工序。经第一道调整后，用新通过的分镜作基线，再复核相关切点。

[查看十镜对照](examples/shutter-refinement.md)。
