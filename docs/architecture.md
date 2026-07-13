# Clara Content OS 架构

## 目标

Clara Content OS 用于把外部趋势、用户心理、爆款结构和 Clara 的真实个人素材进行结构化匹配，生成有 Clara 个人特色的选题、脚本和复盘。

第二版优化后，系统不再只是“生成内容”，而是持续提炼：

> 全球信号 × 用户情绪 × Clara真实人生 × 爆款表达形式

## 六层结构

1. 全球信息雷达
   - 收集全球趋势、中文用户心理、平台爆款、用户反馈和 Clara 自有素材。
   - 优先使用 RSS、官方 API、新闻邮件、Google Alerts、灵感收件箱和人工录入。

2. 趋势理解引擎
   - 每条趋势必须回答：发生了什么、为什么现在发生、反映什么心理、生命周期、和中国年轻女性的关系、Clara 是否有表达资格。
   - 输出到 `data/trend_interpretations.json`。

3. 内容宪法与规则层
   - 核心定位、四条内容主线、禁止表达清单和内容比例规则保存在 `profiles/clara_ip_base.md` 与 `config/system_rules.json`。
   - 系统只能建议修改 IP 规则，不得自动覆盖。

4. 选题漏斗层
   - 每天从原始方向进入合格选题、重点选题、马上拍摄选题。
   - 强制淘汰只有热点、没有 Clara 真实经验、制造焦虑、偏离 IP、表达同质化和破坏信任的内容。

5. 脚本生产包层
   - approved 选题一次输出流量版、人格版、方法版以及多平台生产资产。
   - 未确认 Clara 素材时只输出待补充问题，不写第一人称事实。

6. 数据复盘学习层
   - 不只看播放量，还看信任、商业线索、搜索流量、涨粉、评论情绪和是否值得系列化。
   - 复盘只能提出权重或规则建议。

## 数据流

```mermaid
flowchart LR
    Intake["灵感/语音/用户声音/创业日志"] --> Materials["Clara个人素材"]
    Sources["信息源"] --> Trends["趋势信号"]
    Trends --> Interpretations["趋势理解引擎"]
    Interpretations --> TopicEditor["Clara选题主编"]
    Psychology["用户心理"] --> TopicEditor
    Materials --> TopicEditor
    Viral["爆款结构"] --> TopicEditor
    TopicEditor --> Funnel["选题漏斗"]
    Funnel --> Topics["选题库"]
    Topics --> Scriptwriter["Clara脚本编剧"]
    Scriptwriter --> Scripts["脚本库"]
    Performance["内容表现数据"] --> Reviewer["内容数据复盘官"]
    Reviewer --> RuleProposal["IP规则修改建议"]
```

## 自动运行节奏

- 06:00-07:00 信息采集、去重、来源校验
- 07:30 生成《Clara每日趋势简报》
- 12:00 素材转化：语音、会议、创业进展拆成故事/观点/金句/冲突/可拍场景
- 20:00 内容更新：新素材与趋势重新匹配并更新选题评分
- 周日：内容战略复盘
- 周一：下周选题会议包

## 资料不足处理

当 Clara 的真实资料不完整时，系统必须：

- 保留空模板或 `needs_clara_input`
- 不生成第一人称经历细节
- 不把示例数据写成 Clara 真实经历
- 在输出中标记缺口和需要人工补充的问题
