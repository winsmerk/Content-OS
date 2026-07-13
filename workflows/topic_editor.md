# 工作流：Clara 选题主编

## 输入

- `data/trend_signals.json`
- `data/user_psychology.json`
- `data/personal_materials.json`
- `data/viral_structures.json`

## 输出

- `data/topics.json`
- 每周一选题会议包

## 步骤

1. 组合趋势、心理、个人素材和爆款结构。
2. 使用 100 分模型评分。
3. 低于推荐门槛的选题只进入备选或待补充。
4. Clara 素材不足时标记 `needs_clara_input`。
5. 选题只有人工标记为 `approved` 后，才进入脚本生产。

## 禁止

- 不因为热点很大就绕开 Clara 定位。
- 不把占位素材当作 Clara 真实经历。

