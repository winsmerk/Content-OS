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

## 填写指南

需要 Clara 人工补充的资料与填写方法见：`docs/clara_fill_in_guide.md`。


## 桌面 App MVP

第一版本地 App 启动器已放在 `app/run_app.py`。如果系统没有 `_tkinter`，会自动降级为本地浏览器版 App。运行方式：

```bash
./scripts/run_desktop_app.sh
```

App 当前支持：个人资料填写、真实素材录入、资料完整度检查、调用内容工作流生成示例输出。Tkinter 可用时打开桌面窗口；不可用时打开 `http://127.0.0.1:8765` 本地 App。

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



## 接入用户小红书账号数据

第一版采用合规的自动导入模式：用户从小红书创作中心/账号后台导出或下载自己的笔记数据到指定文件夹，系统自动扫描新增 CSV 并导入。系统不抓取、不绕过登录、不保存账号密码。

App 路径：`小红书账号`

导入后会写入：

- `profiles/xiaohongshu_account.json`
- `data/xiaohongshu_notes.json`
- `data/content_performance.json`
- `data/sources.json`

建议 CSV 至少包含：`note_id,title,published_at,views,likes,saves,comments,shares`。

表格页面导入：

本地 App 侧边栏进入 `小红书表格导入`，可以直接从 Excel、飞书表格、Numbers 或小红书后台数据表复制整块数据粘贴。系统会自动识别逗号 CSV 或制表符 TSV。

支持常见中文表头：`笔记ID`、`标题`、`发布时间`、`阅读量`、`点赞`、`收藏`、`评论`、`分享`、`评论情绪`。

自动扫描命令：

```bash
python3 scripts/auto_import_xiaohongshu.py --directory ~/Downloads --patterns 'xhs*.csv,小红书*.csv,rednote*.csv'
```

如果要强制重导入已处理文件：

```bash
python3 scripts/auto_import_xiaohongshu.py --directory ~/Downloads --force
```

## 接入真实资讯源：Google Trends

系统已接入 Google Trends Trending Now。手动更新方式：

```bash
python3 scripts/update_google_trends.py --geo US --hl en-US --limit 20
```

本地 App 中也可以进入 `生成报告`，点击 `更新 Google Trends`。采集结果会写入：

- `data/sources.json`
- `data/trend_signals.json`
- `data/trend_interpretations.json`

说明：Google Trends 没有稳定公开 API，当前采集器解析 Google Trends Trending Now 可见页面结构；如果 Google 改版或限流，脚本会明确报错，不会伪造趋势。

## 重要原则

系统只能基于已记录、可引用、可验证的素材生成内容。若 Clara 资料不完整，输出必须标记为 `needs_clara_input` 或 `insufficient_evidence`，不得补写成真实经历。
