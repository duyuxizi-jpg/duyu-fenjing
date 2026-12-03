# 分镜技能包

`storyboard-production/` 是可独立放置的 Agent Skill 目录，目录名与 `SKILL.md` 的 `name` 一致。

## 安装或放置

- 支持 Agent Skills 目录的工具可读取整个 `storyboard-production/`，保留内部层级。按目标工具的约定把它放入技能搜索路径，例如项目的 `.agents/skills/storyboard-production/` 或 Claude Code 的 `.claude/skills/storyboard-production/`。
- 支持上传包的平台可使用仓库根目录的 `storyboard-production.skill`。若上传入口要求 ZIP 扩展名，将下载的副本改名为 `storyboard-production.zip`。归档内第一层目录为 `storyboard-production/`。

## 快速开始

附上剧本或文案，发送「用 storyboard-production 把这份稿件拆成拍摄用 Markdown 分镜表，按场计时并给出场末和集末统计」。首次回复将先确认画幅以及人物图、场景图等资产状态。也可随原稿直接写明，例如「9:16，已有场景图，无人物图」，并附已有资产。画幅确认且无资产时直接拆镜。新建或修订分镜时，交付回复还附一份与完整成稿一致的 UTF-8 `storyboard.md`，包含所有场次、汇总及必要备注。分镜表固定 14 列，包含每镜焦段和按需填写的光线。

在仓库根目录验收三组示例：

```bash
python3 storyboard-production/scripts/validate.py storyboard-production/examples/output.md \
  --scenes 第1集第1场,第1集第2场 --scenes 第1集第1场 --scenes 第1集第1场
```

退出码为0表示结构校验通过，1表示发现格式或数据错误，2表示参数或读取错误。脚本仅需 Python 3.9 及其标准库。

## 文件说明

| 位置 | 用途 |
| --- | --- |
| `SKILL.md` | 技能入口、工作流、质量门禁 |
| `references/` | 业务需求、字段规范、画幅与资产锚定、拆镜前连续性要求 |
| `templates/` | 主表和三类项目差异规则 |
| `checklists/` | 交付前质检 |
| `prompts/` | 系统约束、拆分、复核和修订提示 |
| `examples/` | 短剧整集、广告片段和短视频片段的配对输入输出 |
| `scripts/` | Markdown 分镜结构校验 |

## 替换业务规则

1. 修改 `references/requirements.md` 的业务要求和 `templates/type-rules.md` 的项目差异。先确定规则的适用项目和例外。
2. 如果涉及字段名称、枚举、汇总格式或可机械核验的阈值，同步更新 `references/field-spec.md`、主模板、质检清单与 `scripts/validate.py`。
3. 更新演示变化的输入输出，运行示例校验，再重新打包根目录的 `.skill` 文件。核对归档内容与源码目录一致。
