# Tenzu 频道契约验证

本次只提取频道标识转换。上游版本为 `97e8d271`。第一周的本地归档基线 `08e3edf` 只用于原始实验，课程分支从对应的真实上游提交起步。迁移时统一了新增文件的换行符，保留了测试输入和断言。

## 从基线到重构

1. `86886a9` 记录订阅、发布、编码的依赖方向。原始问题 `issue:events.duplicate-selection` 出现在这版的 design-issues.yaml。
2. `606e0db` 细化契约，冻结测试，先对原实现运行。规则修订见 [rules.diff](evidence/rules.diff)。
3. `7555aef` 提取私有函数。它只选择标识值，三个公开函数仍分别选择模型类型和频道前缀。回滚时可单独 revert 此提交，保留测试。
4. 审查旧版测试中计算订阅地址的方式。旧版 test_manager.py 位于默认忽略的集成测试目录，引用了当前版本未提供的 events.pubsub，故只作静态证据。新增投递脚本使用当前 EventsManager 和内存层。

## 复跑

在仓库根目录用 Python 3.10 或以上版本执行。若要复核基线，可在另一个工作树中检出 `606e0db` 运行第一条命令。

```sh
python -B coursework/run_contract.py
python -B coursework/check_mutation.py
python -B coursework/validate_artifacts.py /path/to/workflow-schemas
```

前两项只需标准库，替身隔离模型导入，使用真实频道及 UUID 编码函数。第二条命令会在临时目录演示错误，内部测试应报 5 个失败，外层脚本识别后返回 0。第三条使用 PyYAML 6.0.2 和 jsonschema 4.17.3，参数指向 pi-agent-codebase-workflows 的 skills/_shared/references/schemas。提交包提供本次使用的模式文件。

在项目已配置的 Django 测试环境中，从 src 目录执行以下命令，重构前后均运行事件测试。投递脚本在审查阶段加入。下列重定向语法适用于 Bash。

```sh
pytest -n 0 -q tests/events/
python manage.py shell --settings=tests.settings_test < ../coursework/check_delivery.py
python manage.py compilemessages --verbosity 0
pytest -n 2 -q
```

## 审查记录

按课程允许的提示词模板方式执行。依据本地 pi-agent-codebase-workflows 的 refactor-design、risk-fix 和 validate-structured-docs 模板，结合源码、脚本与 JSON Schema 核对，未声称有 Pi 会话回执。

- **设计**　规则 `rule:events.encoding` 要求复用编码器。保留模型类型、公开关键字、完整前缀和原字符串。权限与消息投递继续由调用方处理。
- **风险**　`risk:events.rename` 会让动态订阅双方同步改名。固定订阅地址和独立预期值可揭示这一点。只在临时副本或内存中改错，未修改锁定规则。
- **验证**　[核对摘要](evidence/integrity.txt) 记录两个版本的共同文件摘要，公开签名、导入和常量按语法树比较。11 份 YAML 的模式与风险引用由脚本核验，另核对证据符号定义。制品仅描述频道命名路径。未覆盖真实 Redis 跨进程投递或浏览器连接。
- **环境**　首次事件测试遇到数据库主机名解析错误，恢复测试依赖后复跑。默认套件首次因邮件翻译资源未编译失败，重新编译并复跑，详见 [回归摘要](evidence/regression.log)。未改邮件代码和测试。
