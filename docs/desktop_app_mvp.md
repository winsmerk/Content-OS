# Clara Content OS 桌面 App MVP 方案

## 产品定位

这是一个可安装到电脑上的本地内容管理 App。用户进入后先填写个人资料、内容定位、真实经历和表达边界，系统再基于这些资料管理趋势、素材、选题、脚本和复盘。

第一版重点不是做复杂网页前端，而是把 Clara Content OS 的核心流程产品化：

> 个人资料 → 内容宪法 → 素材库 → 选题漏斗 → 脚本生产包 → 数据复盘

## 为什么先做本地 App

- 用户资料、创业数据、个人故事都比较私密，适合先本地保存。
- 不依赖账号系统和云数据库，降低第一版复杂度。
- 继续沿用现有 Markdown 与 JSON 数据结构，未来方便接飞书、多维表格或云同步。

## 第一版交互流程

1. 欢迎页
   - 显示系统名称和当前资料状态。
   - 提醒用户：系统不会虚构经历，必须先填写真实素材。

2. 个人资料填写
   - 名称/昵称
   - 一句话定位
   - 我是谁
   - 我不是谁
   - 目标用户
   - 内容主线确认
   - 禁止表达清单

3. 真实素材填写
   - 真实经历
   - 长期观点
   - 创业项目
   - 生活/健康实验
   - 全球观察
   - 语言风格原话

4. 内容管理首页
   - 查看资料完整度
   - 查看每日趋势简报
   - 查看周选题会议包
   - 查看脚本生产包
   - 查看复盘报告

5. 审批机制
   - 未确认素材：`needs_clara_input`
   - 可用素材：`approved` 或 `user_confirmed`
   - 只有 approved 选题才能生成完整脚本包。

## 本地数据保存

第一版继续使用项目内 JSON 文件：

- `profiles/user_profile.json`：App 用户基础资料
- `profiles/clara_ip_base.md`：内容宪法 Markdown
- `data/personal_materials.json`：个人素材库
- `data/topics.json`：选题库
- `data/scripts.json`：脚本库
- `data/content_performance.json`：内容数据

## 后续可安装包路线

第一阶段：Tkinter 本地 App，可直接运行。

```bash
python3 app/desktop_app.py
```

第二阶段：用 PyInstaller 打包为 macOS `.app` 或 Windows `.exe`。

第三阶段：如果需要更精致体验，再迁移到 Electron 或 Tauri。
