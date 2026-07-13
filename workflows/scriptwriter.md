# 工作流：Clara 脚本编剧

## 输入

- `data/topics.json` 中 `status == approved` 的选题
- `data/personal_materials.json`
- `data/viral_structures.json`

## 输出

- `data/scripts.json`
- 完整脚本生产包

## 步骤

1. 校验选题是否 approved。
2. 校验是否有具体 `source_ids` 和可用 `personal_material_ids`。
3. 生成 hook、主体段落、镜头建议、CTA 和引用列表。
4. 如果 Clara 个人素材未验证，只能输出待补充问题，不写成第一人称经历。

## 禁止

- 不虚构 Clara 的故事。
- 不生成没有来源和个人素材引用的脚本。

