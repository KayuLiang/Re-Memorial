# 烹饪核心数据

- `data/ingredients.json`：旧版食材、类别、degree 与 flavor load 基线。
- `data/recipes.json`：基础菜谱的 `required`、`limit`、`anti`、`Technique`、`R`、`Target`、`Budget`、优先级及覆盖配置。运行时依次合并 `master_overlay.json`、`final_effects.json`、`approved_content.json` 和 `food_text.json`，当前共 150 道料理。
- `data/config.json`：规格、品质、XP、Flavor Matrix，以及明确待补的配置接口。
- `data/master_overlay.json`：由 `tools/import_food_masters.py` 从最新 Excel 和审核文案 Word 生成。13 种熟蔬菜/菌菇、番茄酱、辣椒酱和两档果酱在此覆盖旧基线；旧版未列项继续保留。

`required` 和 `limit` 使用通用条件，如 `米饭`、`water_degree==0`、`fruit>=1`、`oneof(鱼肉|鲜虾)` 与 `atleast3(鲜虾|蛋|meat|vegetable)`。运行时代码不按菜名分支。

单一原始蔬菜/蘑菇兜底仍占一条菜谱记录；其 `display_variants` 按原料映射到“熟茄子”等具体名称，`intermediate_output` 标识可收入下一锅的加工食材。熟制品不计入 `raw_produce_types` 或 `raw_vegetable_or_mushroom_types`，但保留 `vegetable_degree` 与已有信号供其他菜谱使用。番茄与辣椒走酱料加工。

`assemble()`、`cook()` 与 `quick_cook()` 都会在存在加工产物时返回 `produced_item`。宿主可据此将面包、熟制蔬菜或酱料收入库存，普通料理仍以结果自身结算。

修改 `R`、`Technique` 或规格后，可用 `formula_target`、`formula_budget` 重算该行的 `Target`、`Budget`。不要改动核心公式来调整单道菜。未定值保持 `null`，由调用方呈现 `configuration_pending`。

主工程的 `game/systems/rm_cooking.rpy` 管理库存、当前锅、精力、熟练度与食用结算。测试主菜单选“开始测试”，在三餐选择“自己做饭”。测试角色使用有限试玩库存和等级 0，正式采购与初始等级待定。界面见 `game/ui/rm_kitchen.rpy` 和 `game/ui/rm_cookbook.rpy`。
