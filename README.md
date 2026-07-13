# Clara Content OS

Clara Content OS 是一个无复杂前端的内容生产系统，用于把全球信号、中国年轻女性用户情绪、Clara 真实人生素材和爆款表达形式连接起来，形成选题、脚本、发布和复盘闭环。

第二版优化重点：

- 将 Clara IP 模板升级为“内容宪法”
- 增加趋势理解引擎
- 将选题评分升级为选题漏斗
- 将脚本生成升级为多平台生产包
- 增加灵感收件箱、语音日记、用户声音和创业日志入口
- 复盘不只看播放量，也看信任、商业线索和长期 IP 资产

## 目录

```text
config/                 系统规则与自动化配置
data/                   核心数据库与运营入口
docs/                   架构、数据字典、治理说明
examples/               自动化示例输出
profiles/               Clara IP 内容宪法与基础资料模板
src/clara_content_os/   核心 Python 逻辑
tests/                  单元测试
workflows/              五个角色工作流 SOP
```

## 快速验证

```bash
python3 -m unittest discover -s tests
```

## 生成本地示例输出

```bash
PYTHONPATH=src python3 -m clara_content_os.automation
```

该命令会在 `examples/` 下生成：

- `daily_trend_brief.output.json`
- `weekly_topic_meeting_pack.output.json`
- `script_packs.output.json`
- `weekly_performance_review.output.json`

如果没有 `approved` 选题和已确认 Clara 个人素材，脚本包会保持为空或阻塞状态，这是为了避免虚构 Clara 的经历。

## 重要原则

系统只能基于已记录、可引用、可验证的素材生成内容。若 Clara 资料不完整，输出必须标记为 `needs_clara_input` 或 `insufficient_evidence`，不得补写成真实经历。
