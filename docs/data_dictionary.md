# 数据字典

## 核心数据库

### sources.json

信息源数据库。新增运营字段：国家与语言、关注领域、更新频率、是否自动采集、过去产生过多少有效选题。

### trend_signals.json

趋势信号数据库。新增字段：

- `raw_links`
- `trend_tags`
- `emotion_keywords`
- `rising_speed`
- `lifecycle`
- `china_content_transferability`
- `clara_expression_qualification`

### trend_interpretations.json

趋势理解引擎输出。每条趋势必须回答：

- `what_happened`
- `why_now`
- `user_psychology_reflected`
- `lifecycle_judgement`
- `china_young_women_relevance`
- `clara_expression_qualification`
- `clara_possible_angle`

### user_psychology.json

用户心理库。新增长期母题、表层表达、底层渴望、焦虑风险、评论样本。

长期母题示例：

- 怕落后，但又不想卷
- 想赚钱，但厌恶功利人设
- 想变美，但厌恶容貌规训
- 想自由，又担心失去稳定
- 想出国，但缺少现实路径
- 想创业，又害怕赔钱
- 想爱别人，但不想失去自我
- 想成为特别的人，又害怕被评价
- 厌倦宏大成功，更需要具体可执行的生活改善

### personal_materials.json

Clara 个人素材库。除经历、观点、项目外，新增：失败、反转、人物、场景、金句、创业进度、身体实验、采访故事、海外观察、可公开数据、不可公开信息。

### viral_structures.json

爆款结构库。新增：前3秒原话、核心冲突、叙事结构、情绪变化、画面形式、评论区争议点、用户为什么转发、可学习机制、不应模仿的表面元素。

### topics.json

选题库。新增：内容主线、选题漏斗层级、趋势理解引用、粗暴结论、故事场景、可执行方法、长期价值、焦虑风险、同质化风险、信任风险。

### scripts.json

脚本库。approved 选题应生成完整生产包：

- 3个切口：流量版、人格版、方法版
- 5个标题
- 3个前3秒开头
- 60秒口播稿
- 90秒深度版
- 小红书图文版
- 抖音短标题
- 视频号标题
- Instagram英文版方向
- 分镜建议
- B-roll清单
- 封面文字
- 评论区互动问题
- 3条续集

### content_performance.json

内容数据复盘库。新增：内容主线、标题结构、开头类型、视频时长、搜索流量、涨粉、商业线索、评论情绪、问题诊断、是否值得续集。

## 运营入口

### intake_inbox.json

四类原始素材入口：

- 灵感收件箱
- Clara 语音日记
- 用户声音入口
- 创业日志入口

入口内容只能拆成候选素材，不能自动标记为 approved。

### content_calendar.json

发布日历与内容配比。默认周内容建议：

- 2条新人生解法
- 1条健康与美
- 1条全球人物或趋势
- 1条创业真人秀
- 1条生活Vlog
- 1条实验型新形式

## 选题 100 分评分模型

- 趋势证据强度：15
- 用户心理洞察：20
- Clara 定位匹配：20
- Clara 个人素材支撑：20
- 长期资产价值：10
- 爆款结构适配：10
- 执行可行性：5

推荐门槛：

- 总分 >= 78
- Clara 定位匹配 >= 16
- 用户心理洞察 >= 12
- Clara 个人素材支撑 >= 12
- 长期资产价值 >= 6
- 必须有 `source_ids`
- 必须有 approved 或 user_confirmed 的 `personal_material_ids`

## 强制淘汰规则

- Clara 没有真实经验，只能空谈
- 只有热点，没有长期价值
- 需要制造女性焦虑才能成立
- 与 IP 主线没有关系
- 和同类博主表达高度相似
- 只有正确观点，没有冲突或故事
- 为了流量破坏可信度
