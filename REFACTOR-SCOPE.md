# 第一周重构范围：Tenzu 实时事件频道命名

## 1. 选定区域与仓库依据

选题为“给高风险模块补充契约测试”。目标是 `src/events/channels.py` 中的 `user_channel`、`project_channel` 和 `workspace_channel`。订阅端和发布端共用这些函数。假如两端同时把 `workspaces.AbC` 改成 `workspace.AbC`，用同一函数计算预期值的测试仍可能通过，而原有订阅使用的频道已经变了。

以下位置以 Tenzu 上游版本 `97e8d271` 对应的本地练习基线 `08e3edf` 为准。

- **仓库清单**　`docs/agent/api/repo-inventory.yaml` 第 46–49 行的 `entry_points` 列出命名、发布和订阅入口。第 18–24 行的证据 `ev:repo-inventory.1` 定位到 `src/events/channels.py` 的 `user_channel`。
- **架构组件**　`docs/agent/api/architecture.yaml` 第 60–62 行将 `component:events.channels` 映射到目标文件。第 63–66 行说明调用方向：订阅和发布模块调用频道函数，频道函数复用 `commons.utils.uuid`。

## 2. 计划修改与范围边界

**计划修改**　先用契约测试固定三个公开入口的输出，再将重复的标识转换提取为一个模块私有函数。对应模型实例取其缓存的 `b64id`，UUID 调用已有的 `encode_uuid_to_b64str`，字符串逐字符保留。三个入口继续分别拼接自己的前缀。

**保留的行为**　调用方仍可使用 `user=`、`project=`、`workspace=` 传参。资源前缀保持为 `users.`、`projects.`、`workspaces.`，系统频道保持为 `system`。本次生产代码改动限于频道命名文件；订阅权限、消息投递、数据库模型和客户端均在范围外。

## 3. 初步验证策略与通过条件

1. **建立基线。** 在练习仓库根目录用 Python 3.10+ 执行 `python coursework/run_contract.py`，保存输出。测试文件 `src/tests/events/test_channel_contract.py` 通过公开关键字调用各入口。每个资源分别测试普通串、空串、含空格和点的串、固定 UUID、带缓存标识的模型替身，再加系统频道，共 16 个断言。预期值独立于生产函数。例如，`workspace_channel(workspace=" X.y ")` 必须精确返回 `"workspaces. X.y "`。
2. **核对前后行为。** 冻结上述输入和断言。重构后重跑同一命令，逐项核对 16 个结果。前后各运行一次 `pytest -n 0 -q tests/events/`，在 src 目录验证对应版本在 Django 环境中的事件模块测试。验收时两轮均须通过，测试断言须与基线一致。
3. **检验测试能否发现错误。** 在临时副本中仅把工作区前缀改为 `workspace.`，重跑契约测试。预期恰好 5 个工作区用例失败，其余 11 个断言通过。该反例用于检验测试对协议改名的识别能力。
