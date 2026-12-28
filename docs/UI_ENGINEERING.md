# ReMemorial UI 工程文档

审计时间：2026-10-04～2026-10-05。项目版本：0.0.0；运行环境：Windows / Ren'Py 8.5.3.26051504。

现行项目：E:\RenpyProject\ReMemorial。本次以当前源码、重新运行的交互测试和截图为依据；旧目录 C:\Users\19512\Documents\ReMemorial 未参与修改。本次交付为界面审计与优化方案，未改动游戏界面、数值规则或正式剧情。

## 1. 当前判断与使用方式

项目已经形成四种有理由并存的界面语言：叙事笔记本与场景 HUD、医疗纸档案、黑曜石卡牌与骰桌、手机数字界面。主要问题是同一类操作的状态表达和信息密度不一致。优先解决卡牌读不清、看不出是否选中、结算后看不出改变了哪颗骰子，再深化材质与动效。

成长／惩罚卡的“选卡→选目标→应用”在测试流程中已成立；它尚未成为正式剧情中的完整成长结算入口。病历技能／法术页、手机多数应用、背包使用效果和迷雾卡显示仍处于占位或未接通状态。不能将“有 screen 定义”当作“正式玩法已完成”。

《苏丹的游戏》适合作为卡牌信息层级、桌面操作区和物件叙事的研究对象。建议深化 ReMemorial 已有的实体卡与骰桌，而让医疗档案、笔记本、手机保持各自的阅读方式。第 7 节为研究所得的设计建议，尚未代表用户已批准一套新皮肤。

本文中的证据分为：

| 标记 | 含义 |
|---|---|
| 源码确认 | 已追踪 screen、调用者和数据写入点；不等于所有输入设备均实测 |
| 运行确认 | 本次原生测试实际执行并通过有关断言 |
| 截图确认 | 本次重新截取、查看的静态状态；不能据此推断所有动画和操作 |
| 建议 | 后续可实施方向，未写入当前游戏 |
| 待验证 | 当前测试未到达、未覆盖或外部原型未实际交互验证 |

完整 screen 清单、截图入口与测试结果见文末。各专题旧文档作为背景资料，当前源码与本次证据优先。

## 2. 全部界面与完成状态

### 2.1 玩家界面

| 界面族 | 当前内容／入口 | 核心交互 | 当前状态与工程位置 |
|---|---|---|---|
| 主菜单 | 开始、读取、设置、关于、帮助、退出；当前还公开 UI 测试与测试流程入口 | Start / ShowMenu / Quit | 已实现；[screens.rpy](../game/screens.rpy) |
| 对话与普通选项 | 姓名、正文、照片占位、继续按钮；普通剧情 choice | 点击／确认推进；选项 Return 交给剧情 | 正式使用；[screens.rpy](../game/screens.rpy) |
| 对话快捷页签 | 历史、隐藏界面、自动、快进、设置 | 功能状态切换；固定点击区与移动纸签 | 正式使用；同文件 quick_menu |
| 顶部状态 HUD | 日期、故事时间、Mood、精力、生命；魔力位置保留 | 悬停／点击查看提示 | 正式使用，依剧情解锁；[rm_hud_flat.rpy](../game/ui/rm_hud_flat.rpy) |
| HUD 功能导航 | 药盒、手机、背包、骰组、人物 | Show 对应面板；按解锁标记或持有手机控制显示 | 正式使用；人物与骰组共用 character_panel |
| 左侧任务摘要 | 主线、至多两项支线、全部任务 | 全部任务打开详情；无数据时不虚构任务 | 已实现，内容由剧情提供 |
| 右侧状态纸条 | 病程／治疗、当前状态、伤病、生活／特质 | 悬停详情、展开／收起；单条点击不执行状态操作 | 已实现；本次状态专项未完整通过，见第 9 节 |
| HUD 全部详情 | 任务与其他摘要详情 | 滚动、关闭 | 已实现；rm_hud_details |
| 人物病历：概览 | 立绘、属性雷达、Mood／精力、前三项状态纸条 | 雷达进入属性；状态进入对应详情 | 正式入口可达；[rm_case.rpy](../game/ui/rm_case.rpy) |
| 人物病历：属性 | 五种属性的数值、来源与规则说明 | 点击属性切换右侧说明 | 已实现；名称与检定页存在差异 |
| 人物病历：状态 | 全部／当前拥有／已解锁／未解锁；每页八项 | 选择、翻页、滚动详情 | 已实现；状态图鉴保存与回滚已有测试 |
| 人物病历：技能／法术 | 两个独立页签 | 切换后显示暂无内容 | 占位，不能列为已完成技能系统 |
| 骰组：陈列 | 属性、排序、附魔过滤；每页六张骰子卡 | 单击选择，再点同卡展开；也可点右侧展开按钮 | 已实现；[rm_dice_collection.rpy](../game/ui/rm_dice_collection.rpy) |
| 骰组：展开骰面 | D4～D20、实际骰面、概率、附魔、分布 | 点击骰面；长骰面列表滚轮／方向键／Home／End；收起 | 已实现；D20 显示九面窗口 |
| 骰组：成长 | 五种属性的成长进度及待结算数量 | 只读查看 | 已实现；不在此页直接应用成长奖励 |
| 检定：选择骰组 | 思考文本、目标、概率、精力、可用池与已选桌面 | 选／移除骰子，切过滤，规则详情，确认或取消 | 正式剧情已有调用；[screens_attribute_checks.rpy](../game/screens_attribute_checks.rpy) |
| 检定：奖励骰分配 | 净优势产生的额外投掷选择 | 逐次点选，满足数量后开始 | 已实现；缺少直接撤回／编辑上一次选择的按钮 |
| 检定：投掷 | 实时骰桌、预先确认的结果表现 | 点击／空格／拖动发射，落定后进入结果 | 已实现；物理表现不重新决定逻辑结果 |
| 检定：结果与明细 | 总值、结果等级、目标；各骰投掷和公式 | 空白处／确认键继续；明细与返回结果 | 已实现；支持菜单／保存后的结果恢复 |
| 成长／惩罚：三选一 | 十三类成长与七类惩罚共用卡面 | 单击选中，再确认；按类型进入目标选择 | 测试流程已接通；[rm_dice_rewards.rpy](../game/ui/rm_dice_rewards.rpy) |
| 成长／惩罚：目标骰子 | 合法候选、分页、效果侧栏 | 选骰，确认；可返回选卡 | 已实现，与陈列共用骰子视觉组件 |
| 成长／惩罚：目标骰面 | 合法骰面与改变预览 | 选面、滚动、确认；可返回选骰 | 已实现；滚动不会替玩家自动选择 |
| 背包：列表与详情 | 全部／药物／食物／重要物品；六列物品格 | 选物品、滚动、切分类；标记已看 | 正式入口可达；[screens_inventory.rpy](../game/screens_inventory.rpy) |
| 背包：查看图片 | 大图、平移、缩放／复位 | 点击图片进入；滚轮或按钮缩放；返回 | 已实现；无图片时不开放查看 |
| 背包：使用 | 有 use_verb 的物品显示使用按钮 | 当前按钮不可用 | 使用效果未定义；不能承诺消耗物品 |
| 药盒 | 八槽旋转药盒、库存、服用、重复服用确认 | 旋转、选择、服用、关闭／完成 | 手动正式入口已接通；每日早晚节奏在测试行动使用；[rm_pillbox.rpy](../game/ui/rm_pillbox.rpy) |
| 手机：主页 | 九个应用入口、状态栏 | 打开应用、收起 | 正式剧情与手动入口已接通；[screens_phone.rpy](../game/screens_phone.rpy) |
| 手机：短信列表／聊天 | Ami、医生、妈妈、医院；记录与未读 | 返回、滚动；读到底改变已读；故事新消息按既定节奏进入 | 短信界面已实现；有内容不等于四条联系人剧情均已编写 |
| 手机：剧情回复 | 手机背景上的选择覆盖层 | 点选作者给出的回复，淡出后回到剧情 | 已实现；回复阶段锁定导航与 Esc；[screens_phone_reply.rpy](../game/screens_phone_reply.rpy) |
| 手机：计算器 | 数字、运算、清除、显示 | 普通计算器操作 | 已实现；其余电话／天气／日历／便签／录音／时钟／相册为占位 |
| 存档／读档 | 页码、槽位、截图、时间、自动／快速页 | 保存、载入、覆盖确认、删除 | Ren'Py 通用菜单已实现，仍偏默认蓝色视觉 |
| 设置 | 显示、音量、文字速度、自动速度、过渡及滤镜选项 | 按原设置动作更新 preferences | 已实现；与自定义纸质界面视觉不一致 |
| 历史 | 已发生对白 | 滚动与返回 | 已实现；HUD 测试覆盖入口 |
| 帮助 | 键盘、鼠标、手柄说明 | 切页、返回 | 已实现；说明存在不代表完整手柄体验已验收 |
| 关于／确认／通知／快进提示 | 引擎常规辅助界面 | 确认／取消、短时通知 | 已实现；较低优化优先级 |
| 生命归零界面 | 最高层死亡提示、读取／主菜单 | 禁止普通继续；Esc 进入读取 | 已实现；本次主要 UI 套件未专项重跑，源码确认 |
| 居中故事遮罩 | 居中作者文本、叙事转场 | 随调用者推进 | 正式剧情使用；[story_transitions.rpy](../game/story/story_transitions.rpy) |
| NVL／气泡／input | 引擎保留的多段叙事、气泡和输入壳 | 按各通用 screen 定义处理 | 已定义；未将其视为当前主叙事模式 |

### 2.2 开场系统界面

开场由 [0-1-0.rpy](../game/story/0-1-0.rpy) 编排，画面和控件位于 [screens_opening_system.rpy](../game/screens_opening_system.rpy)。桌面、窗口框和各 body 多为组合组件，不应分别理解为独立菜单入口。

| 阶段 | 当前画面／动作 | 提交或推进条件 |
|---|---|---|
| 提示与点击开始 | 第一提示、tap to start | 按当前作者流程推进；第二提示 screen 有定义，但主开场未调用 |
| 水滴、闪光、记忆覆盖 | 等待、水滴、闪光、记忆图像 | 定时／转场由剧情控制 |
| 医疗系统桌面 | 桌面、窗口框、示波波形、加载 | 作为叙事设备界面，不与普通 HUD 同时占据操作区 |
| 记录、通知、验证、倒计时 | 指定窗口内容与效果 | 由开场调用顺序推进 |
| 同意书 | 预览、可滚动正文、确认 | 滚至底部后解锁下一步；不会仅因显示文件而视为同意 |
| 身份资料 | 姓名、日期、身份预览、三项可分配属性 | 体质／意志固定；用完分配点后才能签名完成 |
| 签名 | 按住约 1.5 秒的进度反馈 | 松开或离开取消；正式初始化由签名后的剧情执行 |

签名的源码是鼠标按住／释放机制，尚未确认完整的纯键盘等价操作。开场 CRT 与色差滤镜应作为场景表达，避免覆盖需要长时间阅读的正文；已有设置项保留。

### 2.3 工程工具、旧实现与外部原型

| 界面 | 用途 | 与正式玩法的界限 |
|---|---|---|
| rm_test_console | 调整数值、检查系统状态 | 开发工具，测试赋值不能当作剧情获得内容 |
| rm_test_schedule_select／测试行动 | 行动、早晚药物与成长结算回归 | 测试玩法入口；正式行动推进仍需作者确定 |
| rm_ui_test_skin 系列 | 历史对话／HUD 原型预览 | 旧测试皮肤，不是当前正式对话框 |
| rm_legacy_character_panel | 旧人物表 | 未发现现行人物入口调用；后续清理单独评估 |
| rm_ui_layout_editor | 网格、安全区、位置／尺寸等调节、JSON 导出 | 工具导出并不自动取代各 screen 固定布局；输出位于 game/debug_output |
| rm_raised_rails_qa 等测试 screen | 骰桌材质、D4、纹理对齐验证 | 只用于现有测试 |
| 烹饪实验室 | 浏览器三栏：食材→锅→预览／结果 | [standalone_cooking](../standalone_cooking/README.md)，共享 cooking_core；食材无限取用，不代表正式库存或经济 |
| 游戏内烹饪适配层 | 调用烹饪规则 | 尚未形成正式 Ren'Py 烹饪界面与剧情入口 |
| CRT／色差控制 screen | 场景效果 | 不是玩家可独立导航的界面 |

烹饪实验室在开始烹饪时建立独立锅实例，并将结果保存到 .sessions.json；刷新查看同一锅，清空后开新锅。食物效果、技能树、WetGoopTarget 和部分配方数值待策划。本次对外部原型为源码审查，未完成浏览器交互验收。

## 3. 交互逻辑与写入边界

### 3.1 主入口和覆盖关系

~~~mermaid
flowchart TD
  S[正式剧情] --> H[已解锁 HUD]
  H --> C[人物病历]
  H --> D[骰组：同一人物面板的骰组页]
  H --> I[背包]
  H --> P[药盒]
  H --> M[手机]
  S --> K[作者指定的属性检定]
  K --> R[检定结果]
  R --> S
  T[测试行动] --> G[待结算成长或惩罚]
  G --> S2[测试流程继续]
~~~

普通面板打开后隐藏场景 HUD，避免在模态界面下误点导航。遮罩和 zorder 分别处理视觉及输入关系：背包／药盒约 200，人物 205，手机 210，奖励 215～217，手机回复 220，检定 230～232，死亡 2000。数值只是现状，后续新增面板沿用现有层级即可，无需为此引入新管理框架。

### 3.2 检定链

~~~mermaid
flowchart TD
  A[剧情传入属性、目标与约束] --> B[可用骰池与组合预览]
  B --> C{确认组合}
  C -->|取消确认| B
  C -->|确认| D[调用者执行检定并记录结果]
  D --> E[实时骰桌表现已确认的骰面]
  E --> F[结果]
  F --> G[只读明细]
  G --> F
  F --> H[作者的成功或失败分支]
  B -->|取消整个检定| X[返回取消标记给作者]
~~~

选择页仅更新本次 selected_die_ids。预览使用复制的 RNG 状态计算概率与成本，不能因悬停、切页或反复看预览消耗正式随机序列。实际参与骰组会包括规则强制联动项；已选桌面中联动骰子不可当作普通自主选择移除。

达到最少数量、所需属性等约束且预览无阻止原因后，打开确认摘要。最终确认返回 ID 给调用者，随后扣成本、执行随机结果；投掷动画属于结果表现。拖动发射改变视觉运动，不改变成功率或重掷结果。额外奖励骰选择由调用链按净优势进入，当前逐次选定后没有直接撤回按钮。

正式剧情 1-1-3 已调用灵巧检定。结果的成功／失败分支由剧情编写；剧情中的后续数值 TODO 不能因为结果 UI 可用而认定已实现。

### 3.3 成长／惩罚链

~~~mermaid
flowchart TD
  A[存在待结算数量] --> B[生成并保留本次候选卡]
  B --> C[选择一张卡]
  C --> D{需要指定骰子}
  D -->|否| H[确认应用]
  D -->|是| E[合法候选骰池]
  E --> F{需要指定骰面}
  F -->|否| H
  F -->|是| G[合法骰面和效果预览]
  G --> H
  G -->|返回| E
  E -->|返回| C
  H --> I[调用者应用一次并消耗一份待结算]
  I --> J[结算提示／继续下一份]
~~~

选卡、选骰和选面 screen 返回身份信息；不会直接修改骰子。返回上一步保留候选卡，避免重新抽取。最终调用 rm_test_apply_pending_card 后才执行规则，成功应用才消耗一份待结算。随机目标在应用时决定，选面预览不应伪装成已知道随机结果。

当前正式入口缺口：rm_test_resolve_pending_cards 的调用集中在 9-9-9-test-flow。骰组“成长”页仅展示进度与数量。后续需要作者明确正式结算时机、允许中断的位置及未结算数量如何提醒；不能在本次视觉优化中擅自加剧情或强制弹窗。

### 3.4 Esc、返回与取消矩阵

| 场景 | 当前 Esc／game_menu 行为 | 是否撤销实际数值 |
|---|---|---|
| 人物病历普通页 | 关闭人物面板 | 只读，无数值撤销 |
| 骰面展开 | 先收起到陈列；再关闭外层面板 | 无 |
| 背包大图 | 先退出大图；列表层关闭背包 | 已看标记不因关闭撤销；回滚仍由 Ren'Py 管理 |
| 药盒重复确认 | 先取消确认；非忙碌状态可完成／关闭 | 未确认不服用；已服药按正常存档／回滚机制 |
| 手机聊天／应用 | 返回上层，主页再收起 | 已读进度会保留 |
| 手机剧情回复 | NullAction，导航锁定 | 点作者回复选项后提交；不能用 Esc 代选 |
| 检定确认／规则详情 | 关闭内层弹窗 | 未最终确认不投掷 |
| 检定选择主层 | 打开游戏菜单；取消检定须点“取消” | 未执行前无检定成本 |
| 检定结果 | 可进入游戏菜单；明细有返回结果按钮 | 查看结果不重新掷骰 |
| 奖励三选一 | 有选择先清除；无选择进入游戏菜单 | 无应用 |
| 奖励选骰／选面 | 有选择先清除；允许返回时回上一步 | 候选卡保留，无重新抽取 |
| HUD 详情 | 关闭详情 | 无 |
| 死亡界面 | 进入读取 | 无普通继续路径 |

这些行为不适合强行统一成“Esc 永远关闭所有窗口”。建议统一的是可见返回文案、焦点反馈和内层优先原则，同时保留必须由作者处理的流程边界。

### 3.5 其他明确的数据行为

| 操作 | 当前写入 | 工程含义 |
|---|---|---|
| 病历读取状态 | 从角色副本生成摘要；正常交互时保存解锁图鉴 | screen 预测不应改变角色规则 |
| 背包打开／切分类 | 自动选择该分类第一项并记为已看 | 红点可能在玩家未主动点击前消失，属于待改语义 |
| 药盒服用 | 核心规则检查库存／条件并执行，动画期间禁重复输入 | 不能用动画结束作为重新扣药的触发 |
| 剧情获得药盒 | 1-1-2 同时加入容器并增加三种药物库存 | 背包 inventory 与 medicine_counts 是两套用途不同的数据 |
| 手机滚动到底 | 更新已读记录 | 浏览 UI 有已读写入，不能笼统称为完全只读 |
| 手机只读背景 | 显示已存记录 | 不应自行新增消息或提交回复 |
| 游戏菜单／读取 | 由 Ren'Py 保存及恢复 | 结果骰面已有快照，骰子之后升级不会改变旧结果画面 |

## 4. 卡牌 UI 专项清点

### 4.1 七类对象

| 对象 | 当前载体 | 信息与操作 | 重点问题 |
|---|---|---|---|
| 骰组陈列卡 | 360×510 容器；批准的黑曜石卡底 | 属性、序号、骰型、实体骰子、抽样骰面；选中／展开 | 首卡被默认展示并高亮，但实际 selected 尚为空 |
| 检定骰子卡 | 288×402，紧凑选骰池 | 属性序号、实体骰、骰面摘要、可用／封印／已满／已选／联动、边际变化 | 同尺寸塞入过多规则信息；720p 辅助文字约 10px |
| 成长奖励卡 | 600×900，最多三张 | 效果名、完整说明、目标方式；选择后下一步 | 主效果缺少独立强调；悬停与选中共用同一外框 |
| 退化惩罚卡 | 与奖励同一组件 | 负面效果、随机／指定方式 | 无独立类型识别；可使用文字类别与色调区分，不新造图标 |
| 奖励目标骰子卡／骰面 | 共用陈列视觉与展开结构 | 合法候选、具体变化预览、最终确认 | 目标操作与普通查看语境应更明显；非法骰面理由当前较概括 |
| 状态纸条／病历状态条目 | HUD 小纸条、概览纸条、状态列表 | 当前计数、解锁状态、说明；查看与导航 | 相同状态在三个位置的字号、截断和可点击语义不同 |
| 背包物品格 | 209×205 格子，六列 | 图片、数量、未读点；右侧显示名称和描述 | 格内没有物品名；无图物品看起来接近空格 |

“状态纸条”和“物品格”属于卡片式信息对象，但不是成长卡。旧 UI 测试皮肤中类似卡片的样式是历史原型，应单独记录，不作为当前卡牌组件标准。迷雾规则代码已存在，当前 pending 卡流程没有接入迷雾显示／解析链，不能列为第八套已完成的卡面。

### 4.2 全部二十类结算卡

下表记录当前目标选择方式，描述数值从核心卡数据读取。UI 不能自行把随机目标改成指定目标，或改变面值上限。

| 类别 | 类型 ID | 显示名 | 玩家还要选择 |
|---|---|---|---|
| 成长 | add_new_die | 新增骰子 | 无；骰型与面值总量已在卡数据中确定 |
| 成长 | upgrade_random_die_type | 随机提升骰型 | 无 |
| 成长 | upgrade_chosen_die_type | 指定提升骰型 | 骰子 |
| 成长 | replace_random_face_random_die | 随机骰子替换随机面值 | 无 |
| 成长 | replace_random_face_chosen_die | 指定骰子替换随机面值 | 骰子 |
| 成长 | replace_chosen_face_chosen_die | 指定骰子替换指定面值 | 骰子、骰面 |
| 成长 | increase_random_face_random_die | 随机骰子提升随机面值 | 无 |
| 成长 | increase_random_face_chosen_die | 指定骰子提升随机面值 | 骰子 |
| 成长 | increase_chosen_face | 提升指定面值 | 骰子、骰面 |
| 成长 | add_light_enchant | 添加轻盈 | 无 |
| 成长 | add_swift_enchant | 添加轻捷 | 无 |
| 成长 | clear_negative_enchant | 清除负面附魔 | 骰子 |
| 成长 | convert_negative_enchant | 转化负面附魔 | 骰子 |
| 惩罚 | seal_die | 封印骰子 | 无 |
| 惩罚 | shackle_die | 枷锁骰子 | 无 |
| 惩罚 | add_heavy_enchant | 添加沉重 | 无 |
| 惩罚 | add_sluggish_enchant | 添加迟滞 | 无 |
| 惩罚 | downgrade_die_type | 降低骰型 | 无 |
| 惩罚 | decrease_random_face | 降低随机面值 | 无 |
| 惩罚 | decrease_chosen_face | 降低指定面值 | 骰子、骰面 |

来源：[rm_core.py](../game/systems/rm_core.py) 的 CARD_TYPE_LABELS、候选生成和 apply 函数；[rm_test_schedules.rpy](../game/systems/rm_test_schedules.rpy) 的 UI 适配。

已确认的规则约束包括体质／意志固定骰型、指定目标必须来自合法池、增加面值不能越过允许上限、清除／转化负面附魔只提供符合条件的骰子。重复面值以实际 face index 为选择身份，不可仅拿显示数字当主键。D20 等长面列表滚动不改变未提交的选择。替换面值的预览使用规则算出的实际目标值，例如卡写 9 而 D6 限制为 6 时，应显示实际替换值，不承诺 9。

### 4.3 当前尺寸与阅读成本

全局设计画布为 2560×1440。正常等比缩放下，1920×1080 为 0.75 倍，1280×720 为 0.5 倍。下表为源码字号／容器尺寸的换算，不是字形实际墨迹高度。

| 项目 | 设计值 | 1080p 等效 | 720p 等效 |
|---|---:|---:|---:|
| 陈列卡容器 | 360×510 | 270×382.5 | 180×255 |
| 陈列卡属性字 | 49 | 36.75 | 24.5 |
| 陈列卡序号 | 25 | 18.75 | 12.5 |
| 检定卡容器 | 288×402 | 216×301.5 | 144×201 |
| 检定卡主要标签 | 26 | 19.5 | 13 |
| 检定卡说明／状态字 | 20 | 15 | 10 |
| 奖励卡容器 | 600×900 | 450×675 | 300×450 |
| 奖励卡效果名／正文 | 43／40 | 32.25／30 | 21.5／20 |
| 奖励卡目标方式 | 27 | 20.25 | 13.5 |
| HUD 状态名／计数 | 26／18 | 19.5／13.5 | 13／9 |
| 对话正文／姓名 | 43／51 | 32.25／38.25 | 21.5／25.5 |

当前奖励卡主体足够大；问题主要是长名称缺少显式标题栏宽度策略、正文与主要数值同权重，以及大片留白没有承担目标预览。检定卡需要真正的紧凑布局，不能仅把大卡整体缩小。

建议下一轮以 720p 下“决定操作必读的信息达到约 14～16px 等效字号”为排版目标，把完整骰面分布、概率差值解释等移到稳定的右侧详情。该数值是本项目拟议目标，需通过实际游戏阅读确认，不是声称已有某项合规认证。

### 4.4 建议的状态语义

| 状态 | 当前不足 | 后续建议 |
|---|---|---|
| 普通 | 卡底金线本身很强 | 保留材质，把装饰对比降到数字与标题之后 |
| 悬停／键盘焦点 | 与持久选择过近 | 轻微抬起或明度变化，焦点轮廓清楚 |
| 已选 | 奖励仍用相同 focus 外框；位移只有设计 14px | 持久边缘处理＋文字“已选”；移开鼠标后仍明确 |
| 联动 | 字很小，容易误作自主选中 | 在已选桌面明确“规则联动”，保持不可单独移除 |
| 不可用 | 存在封印／已满／属性不符等文字但拥挤 | 选中不依赖颜色；每种禁用原因有可读说明 |
| 正在确认 | 多个流程的按钮文案不同 | 用“下一步：选择骰子／选择骰面”说明去向；最终才“确认应用” |
| 已应用 | 结算提示多为“已应用” | 显示实际骰子、面值／骰型／附魔的前后变化 |

状态必须与后端身份和提交时机一致。仅修改边框不能解决“默认看起来选中但第一次点击才选择”的逻辑错觉。

## 5. 当前问题与可执行优化

本轮没有证据证明卡牌主流程存在普遍无法操作的 P0。下面按影响排序；P1 为下一轮应优先处理，P2 为随后完善，P3 为低频或工具收尾。验证失败单独记录，不用漂亮截图覆盖它们。

| 编号／优先级 | 具体触发与影响 | 证据／最小改法 | 完成标准 |
|---|---|---|---|
| C01 / P1 | 720p 检定池：状态、面值摘要和边际变化约 10px，影响选骰判断 | check-selected 截图；减少卡内字段，把完整规则移到现有详情区 | 无需放大屏幕即可读清属性、骰型、选择／禁用原因；长面值不溢出 |
| C02 / P1 | 奖励卡悬停与选中共用 card-focus，移开鼠标后容易混淆 | rm_dice_rewards.rpy 选中／hover_foreground；分离两种表现 | 鼠标移开、键盘移焦后，持久选择仍可辨，未选卡不会像已选 |
| C03 / P1 | 骰组初开：首卡高亮、详情显示首卡，但 dice_selected 为空；“再次点击展开”与首次点击感受不符 | rm_dice_content 使用 selected 或 visible[0]；明确默认选择或将预览与选择区分 | 高亮、详情、点击次数和提示一致；翻页／过滤后同样一致 |
| C04 / P1 | 随机卡应用后只收到效果名／已应用，不知道影响了哪颗骰子 | 测试结算调用链；应用结果返回实际 ID 与变化，UI 用普通结果结构显示 | 每类卡都能核对实际目标及变化；返回／读档不重新应用 |
| C05 / P1 | 背包未知／无图物品，格子只剩数量，看似空位 | unknown 截图；在格内增加短名称或文字占位，真实空格不显示物品标记 | 无图物品、数量一件、真实空槽可清楚区分 |
| C06 / P1 | 病历写敏捷／智力，检定写灵巧／智识，骰组也写智力 | rm_case.LABELS、rm_dice_view、ATTRIBUTE_LABELS | 采用核心／作者确认名称；同一属性在全部页面一致，数值规则不变 |
| C07 / P1 | 旁白对话框照片占位仍写“旁白”，与已取消旁白分类的规则冲突 | say 的 who 为空分支 | 无说话者正文不再出现分类字样；有角色保留角色姓名 |
| C08 / P2 | 奖励正文全为同权重段落，随机／指定方式藏在小脚注 | reward-options 截图；提炼主要效果、数值与目标方式 | 一眼分清获得什么、改多少、由谁选目标；完整规则仍可读 |
| C09 / P2 | 奖励骰逐次分配后没有直接回退修改 | attribute_check_choose_bonus_dice | 在最终开始前可撤回上一项或返回组合，成本与 RNG 未提前变化 |
| C10 / P2 | 成长页显示待结算，但正式剧情没有结算路径 | 仅测试剧情调用 resolver | 作者确定结算节点后接正式入口；提醒与继续逻辑一致，不夹入测试旁白 |
| C11 / P2 | 打开背包自动把第一项记为已看；红点缺少明确语义 | inventory on show／选择适配 | 作者确认已看定义；标记只在对应条件变化，保存／回滚一致 |
| C12 / P2 | 背包“药物”可能为空，但药盒有库存；容器“药盒”不能直接进入药盒面板 | 两套数据、1-1-2 获得调用 | 清楚说明库存位置，或容器详情提供“打开药盒”入口；不重复存药物数据 |
| C13 / P2 | 使用按钮不可用，原因仅在 alt，普通玩家可能不知道为什么 | inventory_use sensitive False | 详情中可见“使用效果尚未定义”或作者认可的未开放说明 |
| C14 / P2 | 状态摘要展开后仍可能有剩余，HUD 纸条点击又不进入完整病历 | rm_status_hud 和病历状态页 | 展开说明清楚；有稳定“查看全部状态”路径，保留 ID 定位 |
| C15 / P2 | 开场签名依赖鼠标按住；键盘完整路径未确认 | opening_identity_document | 能按作者认可方式用键盘完成；松开／取消不误提交 |
| C16 / P3 | 系统菜单仍使用默认青蓝选中，与纸质界面割裂 | preferences／save 截图、gui.rpy | 统一基础文字、底色、选中与按钮处理，保留引擎原动作 |
| C17 / P3 | 旧皮肤、占位手机应用和开发入口容易被误当成正式内容 | 主菜单和页面清单 | 发布前按作者范围隐藏工具入口，明确未开放内容；本轮不删旧功能 |
| C18 / P3 | 部分历史自绘控件符号缺少当前图标策略所需的来源／批准记录 | RMCaseMark、RMInventoryMark；现有 HUD SOURCES 有历史授权记录 | 后续逐项查明来源／历史授权，必要时用已许可原版图标或文字；新风格先看实际候选再批准 |

旧 docs/implementation/dice-rewards-20260928/penalty-options.png 曾显示的越界不作为当前缺陷：本轮 720p／1080p／1440p 惩罚卡截图已重新生成，检查样本中的三卡与底部动作完整。极长标题、所有二十类型组合的视觉穷举尚未完成，不能由样本推断任意未来文本均适配。

## 6. 现有视觉基础与复用边界

| 载体 | 当前基础色／字体 | 建议维持的角色 |
|---|---|---|
| 场景 HUD／笔记本 | 象牙纸 #f3eee3、深墨 #292923；汇文明朝对白字体 | 带人物感的叙事记录，场景仍是主体 |
| 医疗档案 | 纸 #eee9dd、墨 #22241f、规则线 #858477、红 #b7624d | 大字标题、清楚栏目、有限印记，适合查阅状态 |
| 骰组／奖励 | 纸 #f0ede4、墨 #11191d、金 #b69452；Almendra 拉丁数字／名称 | 实体卡与骰子的陈列、选择和结算 |
| 背包 | 纸 #f7f5ee、墨 #111c20、灰 #777970、金 #b38e50 | 物品阅读与查看；不能靠未完成插画承担全部识别 |
| 手机 | SourceHanSansLite、设备壳、聊天气泡 | 数字设备的原生感，阅读消息优先 |
| 通用菜单 | 当前青蓝 accent #0099cc | 可逐步接到纸墨语言，保持熟悉的系统导航 |

全局 UI 为思源宋体半粗与思源黑体回退，字体来源记录在 game/fonts/source/FONT_SOURCES.md。手机无衬线是合理的设备差异，不需要为了统一把所有文字改成宋体。

批准过的骰底与现有资产优先复用。共用 rm_dice_card_visual 可维持陈列与奖励目标的同一对象身份；检定紧凑卡应使用适合选骰的排版。先提取重复字号、卡间距、状态颜色等小量样式即可，不需要一个把病历、背包、手机和全部卡牌都包进去的万能组件。

HUD 原版图标及许可记录见 [SOURCES.md](../game/gui/hud_flat/SOURCES.md)。当前来源文档也记录了历史用户授权的个别资产；不把它们误报为本轮新添加。后续若需要新图标，先核实原始商业许可、展示实际候选并取得用户批准。本次没有生成、重画或引入图标。

## 7. 《苏丹的游戏》风格研究与转译

### 7.1 研究依据与限度

实际查看了 Steam 官方展示的治理家业、地图、宅邸事件三张截图，并阅读开发者接受 IGN JP 访谈的中文转载。官方截图中的桌面、卡片和阅读栏是直接视觉证据；悬停手感、拖拽规则、动画时长、完整可访问性没有经过游玩验证，不作确定断言。[官方 Steam 页面](https://store.steampowered.com/app/3117820/?l=schinese)

访谈中的开发者解释了壁画／雕塑感、稳定黑线和刻意克制的运动，也谈到地图／卡牌与部分动态对象采用不同表现方式。对本项目有用的是“不同载体承担不同叙事层次”，而不是给所有窗口增加同样的装饰。[IGN JP 开发者访谈中文转载](https://www.taptap.cn/moment/809350638671497907)

以下转译是结合官方截图与 ReMemorial 当前界面的设计分析，不宣称已获得对方素材的复用许可。

### 7.2 从视觉结构学什么

| 观察维度 | 官方截图中可直接看到的特征 | 适合 ReMemorial 的做法 | 应避免的误用 |
|---|---|---|---|
| 持续桌面 | 地图／事件画面中，手牌与资源区持续承担同一位置的角色 | 检定保留明确的待选区、已选桌面、结果区；转阶段时保持物件关系 | 单纯换厚金框，却仍让每步成为无关联全屏菜单 |
| 卡牌身份 | 卡片图像、边缘、顶部名称和颜色类别共同帮助扫描 | 属性／骰型／序号位置稳定；实体骰与卡片身份保持连续 | 依赖尚未绘制的插画，或给相同效果随机换风格 |
| 操作区与说明区 | 事件右侧有独立阅读面板，中间放资源与操作关系 | 让骰子卡负责识别与选择；详细规则在现有右侧区阅读 | 在 144×201 的检定卡内塞完整概率解释 |
| 装饰层次 | 大场景与外框装饰较重，正文区域更平稳 | 把磨损与金线留在边缘；中心数字、状态和句子干净 | 金色网络线与小文字同样醒目 |
| 色彩分工 | 地图的红、黑金边、不同类别的卡色形成层级 | 纸质病历、黑曜石卡、手机各有材料；增长／惩罚用文字与有限色调区分 | 将中东宫廷纹样直接贴到现代医疗档案 |
| 物件叙事 | 卡、盒、地图、卷帘使操作像处理桌面对象 | 成长卡可以从“决定”进入“放到目标骰上”的语义，随后展示变化 | 增加拖拽后强迫所有操作必须用拖拽 |
| 克制的动态 | 截图无法证明时序；访谈强调运动选择与表现层级 | 只在选中、展开、应用等状态变化时动；优先复用已有骰桌表现 | 给每张静态卡持续漂浮、呼吸、发光，干扰读字 |

### 7.3 推荐的卡牌信息顺序

卡牌应先回答“是什么”，再回答“做什么”，最后回答“怎么选目标”。拟议奖励卡内容顺序：

1. 顶部：文字类别“成长”或“惩罚”、效果名称。
2. 中央：一个主要动作与数值，例如“选定骰面 +2”，保持可读文字；完整限制另段说明。
3. 下部：明确“随机骰子／指定骰子／指定骰面”，作为操作要求。
4. 选中后：页面动作说明下一步去哪里；无需目标的卡明确将立即应用。
5. 应用后：保留选中对象识别，显示“旧值 → 新值”或附魔改变，再允许继续。

陈列卡负责看收藏，检定卡负责比较组合，奖励卡负责选择后果。三者可以共用材料、边缘、字体与状态词，但不必拥有完全相同字段与比例。

### 7.4 对应现有交互的最小深化

| 当前步骤 | 可先实现的深化 | 保留的技术／规则 |
|---|---|---|
| 浏览骰组 | 默认选择语义统一；右侧详情更明确指向当前卡 | 当前分页、过滤、dice ID |
| 选检定骰子 | 点选进入已有桌面，选中标记持久；边际变化移到详情 | 当前概率预览、联动、数量限制 |
| 展开骰面 | 保留卡片作为骰子的底座与来处，少量过渡连接两种状态 | 当前 D20 窗口及键盘滚动 |
| 选奖励 | 主要数值突出；指明还要选骰／选面 | 当前候选生成与目标合法性 |
| 应用奖励 | 让对象发生一次可见变化；配一个简短结算回执 | 当前一次应用、待结算扣减、保存／回滚 |
| 减少动态 | 过渡关闭时仍可立即操作、读取结果 | 已有 preferences.transitions 路径继续保留 |

拖拽可以作为后续可选的直接操作，不是这轮的前提。点击、键盘和明确按钮应继续可用。研究素材只作为观察来源，不复制对方卡面、图标、角色或装饰进入游戏。

## 8. 实施顺序与验收方向

| 顺序 | 工作包 | 主要修改范围 | 具体验收 |
|---|---|---|---|
| 第一轮：先能读与判断 | C01～C03、C05～C07 | 检定卡、奖励状态、骰组默认选择、无图物品、名称与旁白占位 | 三种分辨率真实运行；鼠标移开仍看清选择；所有同属性名称一致 |
| 第二轮：让操作闭环 | C04、C08、C09、C11～C14 | 结算回执、主要效果层级、奖励骰编辑、背包已看／药盒入口、状态详情 | 指定与随机卡均能核对改变；返回不重抽；成本与待结算只扣一次 |
| 第三轮：深化物件表现 | 卡边、纸纹、选择过渡、应用过渡；C15～C16 | 优先现有卡牌与骰桌；随后系统菜单和签名可访问性 | 动效服务状态变化，关闭过渡后仍可完整操作；正文清楚 |
| 作者流程确定后 | C10 与未完成内容 | 正式成长节点、技能／法术、食物／使用规则、手机内容 | 先有作者内容与规则，再接正式入口；测试数据不进入正式故事 |
| 发布整理 | C17～C18 与旧工具 | 开发入口、旧实现、图标来源 | 依据实际发布范围整理；不擅自删现有安全或回滚机制 |

每轮使用现有测试与实际截图、交互复验。不要为了文档增加哈希、冻结合同、视觉基线、审批门或新的状态管理框架。需要补测试时，只补具体变更触发的回归场景，例如默认卡点击次数、随机奖励回执对应实际 ID、长标题和无图物品识别。

正式剧情接通是内容与流程决定，不能通过仅调整卡面来完成。当前审计没有替作者确定结算节点或填补剧情。

## 9. 本次验证与已知缺口

本次执行了现有 Python 测试、开场源码测试、Ren'Py lint 和十组原生 UI 回归。截图重定向到 E: 任务临时目录，再将工程证据复制到本文同级附件；未覆盖旧截图作为比较基线。

原生 SDK 在输出最终测试摘要后未自行退出，由任务脚本结束它自己启动的进程。因此部分采集记录的 process_exit 为 1；测试判断以完整 rpytest 最终摘要为依据，不能将这个采集结束码等同于断言失败。

背包首次及重试均在 1440p browse 的 after testcase 中失败：先恢复 5 秒超时，再运行 MainMenu，清理步骤超时。已运行的 103 项断言通过、五个案例通过，最后一个 edges 未执行。三种分辨率的主页面截图有生成，1440p 未执行部分仍未验证。没有修改测试来伪造通过。

状态 HUD 三个分辨率均停在断言 status_more_treatment。当前截图中治疗组六项可完整显示，当前状态／伤病／生活组出现省略，且全局“展开 +11”存在；测试对指定治疗组必须溢出的前提与当前布局不符。后续展开、快速切换、减少动态、长名等步骤未继续执行。本轮将其记为失败及测试假设待同步；不凭源码把后半段算作运行通过。

纯 Python 首次运行使用的系统解释器缺少 NumPy，导致两项导入错误；改用已有捆绑运行环境后 302 项通过。未安装新依赖。开场现有测试 105 项通过。Lint 正常结束，保留 images.rpy 中既有 im.Scale 弃用提示。

原生十组的精确结果、断言数量和日志链接由下方结果表列出。检定、奖励、骰组、病历、背包、HUD 大部分用例按 720p／1080p／1440p 参数执行；手机专项固定 1080p，药盒为功能案例加三尺寸截图，不能概括成所有套件三分辨率全覆盖。

本次未宣称完成：全部二十类卡的视觉穷举、纯键盘／手柄／触屏完整路径、正式成长剧情验收、全部开场阶段的实时动画审查、死亡专项运行、外部烹饪浏览器交互。它们不是文档缺失，而是明确的验证边界。

## 10. 维护入口

| 专题 | 原有资料 |
|---|---|
| 骰子与卡牌 | [骰组交接](handoffs/2026-09-21-dice-renpy.md)、[成长奖励记录](implementation/dice-rewards-20260928/README.md)、[检定与成长 UI](implementation/check-dice-growth-ui.md) |
| 检定交互与表现 | [选骰交互](implementation/check-selection-ux.md)、[结果显示](implementation/auto-check-result.md)、[实时骰桌](implementation/realtime-dice-interface.md) |
| 状态与存档 | [状态 HUD](implementation/status-hud.md)、[数值保存与回滚](implementation/numeric-save-rollback-status.md)、[生命系统](implementation/health-status.md) |
| 背包 | [背包交接](handoffs/2026-09-22-inventory-renpy.md)、[功能范围](superpowers/specs/2026-09-22-inventory-ui-functions.md) |
| 开场 | [开场设计](superpowers/specs/2026-06-19-opening-sequence-design.md)、[工作记录](handoffs/2026-06-20-opening-ui-work-report.md) |
| 图标／字体／烹饪 | [HUD 来源](../game/gui/hud_flat/SOURCES.md)、[字体来源](../game/fonts/source/FONT_SOURCES.md)、[烹饪实验室](../standalone_cooking/README.md) |

后续改变 screen、入口、提交时机或完成状态时，在本文对应表格更新；实际参数、规则与作者文本仍分别由源码和原有策划资料负责。本文是总览与工程交接入口，不建立第二套运行数据。

<!-- GENERATED_AUDIT_APPENDIX -->

## 11. 本次运行结果表

| 套件 | 案例通过／失败／未运行 | 断言通过／总数 | 最终摘要 | 日志 |
|---|---:|---:|---|---|
| dice_reward_ui | 9／0／0 | 96／96 | PASSED | [日志](ui-audit-20261005/logs/dice_reward_ui.log) |
| check_growth_ui | 12／0／0 | 108／108 | PASSED | [日志](ui-audit-20261005/logs/check_growth_ui.log) |
| dice_collection | 6／0／0 | 123／123 | PASSED | [日志](ui-audit-20261005/logs/dice_collection.log) |
| case_ui | 9／0／0 | 108／108 | PASSED | [日志](ui-audit-20261005/logs/case_ui.log) |
| inventory_ui | 5／0／1 | 103／103 | FAILED | [日志](ui-audit-20261005/logs/inventory_ui.log) |
| status_hud | 0／3／0 | 51／54 | FAILED | [日志](ui-audit-20261005/logs/status_hud.log) |
| hud_flat | 6／0／0 | 156／156 | PASSED | [日志](ui-audit-20261005/logs/hud_flat.log) |
| pillbox | 4／0／0 | 51／51 | PASSED | [日志](ui-audit-20261005/logs/pillbox.log) |
| phone | 10／0／0 | 123／123 | PASSED | [日志](ui-audit-20261005/logs/phone.log) |
| dice_roll | 30／0／0 | 180／180 | PASSED | [日志](ui-audit-20261005/logs/dice_roll.log) |

十组首轮合计：91 个案例通过，3 个案例失败，1 个所选案例未运行；1099/1102 项断言通过。8 组最终摘要 PASSED，2 组 FAILED。各日志中全项目 132 个案例的 skipped 数不计入本轮所选范围。

背包重试维持相同清理超时，见[重试日志](ui-audit-20261005/logs/inventory_ui-retry.log)。另有 [302 项 Python 测试](ui-audit-20261005/logs/python-tests-bundled.log)、[105 项开场测试](ui-audit-20261005/logs/opening-tests.log)和 [lint 报告](ui-audit-20261005/logs/lint.log)。

## 12. 当前截图与卡牌证据

本次生成 287 张运行截图；本文附件保留 57 张代表性原图，未经裁切、重画或加注。全量临时输出位于 E:\ChatGPT\Temp\rememorial-ui-audit-20261004\screens。

### 12.1 核心卡牌样本

720p 检定选中：可直接看到紧凑卡内辅助字的阅读负担。

![720p 检定卡](ui-audit-20261005/images/check_growth_ui/1280x720/check-selected.png)

720p 奖励三选一：正文能读，但主要效果与目标要求的层级可进一步强化。

![720p 奖励卡](ui-audit-20261005/images/dice_reward_ui/1280x720/reward-options.png)

当前惩罚卡 1440p：本次样本没有复现旧图中的底部越界。

![1440p 惩罚卡](ui-audit-20261005/images/dice_reward_ui/2560x1440/penalty-options.png)

720p 骰组陈列：与检定卡相比可读性较好；默认首卡高亮的操作语义需要校正。

![720p 骰组](ui-audit-20261005/images/dice_collection/1280x720/collection.png)

1080p D20 展开：实体骰、底座卡与骰面窗口已经具有可保留的物件关系。

![D20 展开](ui-audit-20261005/images/dice_collection/1920x1080/d20.png)

720p 无图物品：有物品的格子与空格的区别主要剩下数量。

![无图物品](ui-audit-20261005/images/inventory_ui/1280x720/unknown.png)

### 12.2 截图索引

| 界面族 | 分辨率目录 | 状态／原图 |
|---|---|---|
| dice_reward_ui | 1280x720 | [reward-options](ui-audit-20261005/images/dice_reward_ui/1280x720/reward-options.png) |
| dice_reward_ui | 1280x720 | [penalty-options](ui-audit-20261005/images/dice_reward_ui/1280x720/penalty-options.png) |
| dice_reward_ui | 1280x720 | [reward-cabinet](ui-audit-20261005/images/dice_reward_ui/1280x720/reward-cabinet.png) |
| dice_reward_ui | 1280x720 | [reward-face](ui-audit-20261005/images/dice_reward_ui/1280x720/reward-face.png) |
| dice_reward_ui | 1280x720 | [reward-d20-face](ui-audit-20261005/images/dice_reward_ui/1280x720/reward-d20-face.png) |
| check_growth_ui | 1280x720 | [check-selected](ui-audit-20261005/images/check_growth_ui/1280x720/check-selected.png) |
| dice_collection | 1280x720 | [collection](ui-audit-20261005/images/dice_collection/1280x720/collection.png) |
| dice_reward_ui | 1920x1080 | [reward-options](ui-audit-20261005/images/dice_reward_ui/1920x1080/reward-options.png) |
| dice_reward_ui | 1920x1080 | [penalty-options](ui-audit-20261005/images/dice_reward_ui/1920x1080/penalty-options.png) |
| dice_reward_ui | 1920x1080 | [reward-cabinet](ui-audit-20261005/images/dice_reward_ui/1920x1080/reward-cabinet.png) |
| dice_reward_ui | 1920x1080 | [reward-face](ui-audit-20261005/images/dice_reward_ui/1920x1080/reward-face.png) |
| dice_reward_ui | 1920x1080 | [reward-d20-face](ui-audit-20261005/images/dice_reward_ui/1920x1080/reward-d20-face.png) |
| check_growth_ui | 1920x1080 | [check-selected](ui-audit-20261005/images/check_growth_ui/1920x1080/check-selected.png) |
| dice_collection | 1920x1080 | [collection](ui-audit-20261005/images/dice_collection/1920x1080/collection.png) |
| dice_reward_ui | 2560x1440 | [reward-options](ui-audit-20261005/images/dice_reward_ui/2560x1440/reward-options.png) |
| dice_reward_ui | 2560x1440 | [penalty-options](ui-audit-20261005/images/dice_reward_ui/2560x1440/penalty-options.png) |
| dice_reward_ui | 2560x1440 | [reward-cabinet](ui-audit-20261005/images/dice_reward_ui/2560x1440/reward-cabinet.png) |
| dice_reward_ui | 2560x1440 | [reward-face](ui-audit-20261005/images/dice_reward_ui/2560x1440/reward-face.png) |
| dice_reward_ui | 2560x1440 | [reward-d20-face](ui-audit-20261005/images/dice_reward_ui/2560x1440/reward-d20-face.png) |
| check_growth_ui | 2560x1440 | [check-selected](ui-audit-20261005/images/check_growth_ui/2560x1440/check-selected.png) |
| dice_collection | 2560x1440 | [collection](ui-audit-20261005/images/dice_collection/2560x1440/collection.png) |
| check_growth_ui | 1920x1080 | [check-confirm](ui-audit-20261005/images/check_growth_ui/1920x1080/check-confirm.png) |
| check_growth_ui | 1920x1080 | [check-roll](ui-audit-20261005/images/check_growth_ui/1920x1080/check-roll.png) |
| check_growth_ui | 1920x1080 | [check-result](ui-audit-20261005/images/check_growth_ui/1920x1080/check-result.png) |
| check_growth_ui | 1920x1080 | [check-result-details](ui-audit-20261005/images/check_growth_ui/1920x1080/check-result-details.png) |
| check_growth_ui | 1920x1080 | [check-long-faces](ui-audit-20261005/images/check_growth_ui/1920x1080/check-long-faces.png) |
| check_growth_ui | 1920x1080 | [check-unavailable](ui-audit-20261005/images/check_growth_ui/1920x1080/check-unavailable.png) |
| dice_collection | 1920x1080 | [d4-repeated](ui-audit-20261005/images/dice_collection/1920x1080/d4-repeated.png) |
| dice_collection | 1920x1080 | [d20](ui-audit-20261005/images/dice_collection/1920x1080/d20.png) |
| dice_collection | 1920x1080 | [growth](ui-audit-20261005/images/dice_collection/1920x1080/growth.png) |
| dice_collection | 1920x1080 | [motion-entry-settled](ui-audit-20261005/images/dice_collection/1920x1080/motion-entry-settled.png) |
| case_ui | 1920x1080 | [overview](ui-audit-20261005/images/case_ui/1920x1080/overview.png) |
| case_ui | 1920x1080 | [attributes](ui-audit-20261005/images/case_ui/1920x1080/attributes.png) |
| case_ui | 1920x1080 | [status-dense](ui-audit-20261005/images/case_ui/1920x1080/status-dense.png) |
| case_ui | 1920x1080 | [skills](ui-audit-20261005/images/case_ui/1920x1080/skills.png) |
| inventory_ui | 1280x720 | [overview](ui-audit-20261005/images/inventory_ui/1280x720/overview.png) |
| inventory_ui | 1280x720 | [unknown](ui-audit-20261005/images/inventory_ui/1280x720/unknown.png) |
| inventory_ui | 1280x720 | [inspect](ui-audit-20261005/images/inventory_ui/1280x720/inspect.png) |
| inventory_ui | 1280x720 | [overflow](ui-audit-20261005/images/inventory_ui/1280x720/overflow.png) |
| hud_flat | 1920x1080 | [day](ui-audit-20261005/images/hud_flat/1920x1080/day.png) |
| hud_flat | 1920x1080 | [narration](ui-audit-20261005/images/hud_flat/1920x1080/narration.png) |
| hud_flat | 1920x1080 | [save](ui-audit-20261005/images/hud_flat/1920x1080/save.png) |
| hud_flat | 1920x1080 | [preferences](ui-audit-20261005/images/hud_flat/1920x1080/preferences.png) |
| hud_flat | 1920x1080 | [history](ui-audit-20261005/images/hud_flat/1920x1080/history.png) |
| hud_flat | 1920x1080 | [opening-desktop](ui-audit-20261005/images/hud_flat/1920x1080/opening-desktop.png) |
| hud_flat | 1920x1080 | [opening-consent-top](ui-audit-20261005/images/hud_flat/1920x1080/opening-consent-top.png) |
| hud_flat | 1920x1080 | [opening-consent-bottom](ui-audit-20261005/images/hud_flat/1920x1080/opening-consent-bottom.png) |
| phone | 功能案例；具体尺寸见用例 | [home](ui-audit-20261005/images/phone/other/home.png) |
| phone | 功能案例；具体尺寸见用例 | [chat](ui-audit-20261005/images/phone/other/chat.png) |
| phone | 功能案例；具体尺寸见用例 | [choices](ui-audit-20261005/images/phone/other/choices.png) |
| phone | 功能案例；具体尺寸见用例 | [reply](ui-audit-20261005/images/phone/other/reply.png) |
| phone | 功能案例；具体尺寸见用例 | [calculator](ui-audit-20261005/images/phone/other/calculator.png) |
| pillbox | 1280x720 | [1280x720](ui-audit-20261005/images/pillbox/1280x720/1280x720.png) |
| pillbox | 2560x1440 | [2560x1440](ui-audit-20261005/images/pillbox/2560x1440/2560x1440.png) |
| pillbox | 功能案例；具体尺寸见用例 | [repeat](ui-audit-20261005/images/pillbox/other/repeat.png) |
| status_hud | 1280x720 | [collapsed](ui-audit-20261005/images/status_hud/1280x720/collapsed.png) |
| status_hud | 2560x1440 | [collapsed](ui-audit-20261005/images/status_hud/2560x1440/collapsed.png) |

## 13. 全量 screen 定义登记

源码扫描登记 120 个 screen，分布于 22 个 .rpy 文件。名称和行号来自本次当前源码；组件、效果、工具和旧实现都保留在清单中。Ren'Py lint 同样报告 120 个 screen。外部烹饪 HTML 页面已在第 2 节单列，不计入 Ren'Py 数量。

| 源文件 | 行号 | screen |
|---|---:|---|
| [game/crt_effect.rpy](../game/crt_effect.rpy) | 71 | crt_effect |
| [game/hue_separation_effect.rpy](../game/hue_separation_effect.rpy) | 231 | hue_separation_glitch_controller |
| [game/screens.rpy](../game/screens.rpy) | 121 | say |
| [game/screens.rpy](../game/screens.rpy) | 240 | input |
| [game/screens.rpy](../game/screens.rpy) | 272 | choice |
| [game/screens.rpy](../game/screens.rpy) | 302 | quick_menu |
| [game/screens.rpy](../game/screens.rpy) | 343 | modal_dim_background |
| [game/screens.rpy](../game/screens.rpy) | 346 | rm_allow_game_menu |
| [game/screens.rpy](../game/screens.rpy) | 390 | navigation |
| [game/screens.rpy](../game/screens.rpy) | 454 | main_menu |
| [game/screens.rpy](../game/screens.rpy) | 517 | game_menu |
| [game/screens.rpy](../game/screens.rpy) | 647 | about |
| [game/screens.rpy](../game/screens.rpy) | 685 | save |
| [game/screens.rpy](../game/screens.rpy) | 692 | load |
| [game/screens.rpy](../game/screens.rpy) | 699 | file_slots |
| [game/screens.rpy](../game/screens.rpy) | 828 | preferences |
| [game/screens.rpy](../game/screens.rpy) | 1003 | history |
| [game/screens.rpy](../game/screens.rpy) | 1093 | help |
| [game/screens.rpy](../game/screens.rpy) | 1122 | keyboard_help |
| [game/screens.rpy](../game/screens.rpy) | 1173 | mouse_help |
| [game/screens.rpy](../game/screens.rpy) | 1196 | gamepad_help |
| [game/screens.rpy](../game/screens.rpy) | 1260 | confirm |
| [game/screens.rpy](../game/screens.rpy) | 1322 | skip_indicator |
| [game/screens.rpy](../game/screens.rpy) | 1376 | notify |
| [game/screens.rpy](../game/screens.rpy) | 1415 | nvl |
| [game/screens.rpy](../game/screens.rpy) | 1447 | nvl_dialogue |
| [game/screens.rpy](../game/screens.rpy) | 1534 | bubble |
| [game/screens_attribute_checks.rpy](../game/screens_attribute_checks.rpy) | 94 | attribute_dice_select |
| [game/screens_attribute_checks.rpy](../game/screens_attribute_checks.rpy) | 312 | attribute_check_choose_bonus_dice |
| [game/screens_attribute_checks.rpy](../game/screens_attribute_checks.rpy) | 364 | attribute_check_roll_animation |
| [game/screens_attribute_checks.rpy](../game/screens_attribute_checks.rpy) | 379 | rm_check_roll_scene |
| [game/screens_attribute_checks.rpy](../game/screens_attribute_checks.rpy) | 412 | attribute_check_result |
| [game/screens_attribute_checks.rpy](../game/screens_attribute_checks.rpy) | 464 | rm_check_result_details |
| [game/screens_inventory.rpy](../game/screens_inventory.rpy) | 57 | inventory_panel |
| [game/screens_opening_system.rpy](../game/screens_opening_system.rpy) | 72 | opening_system_desktop |
| [game/screens_opening_system.rpy](../game/screens_opening_system.rpy) | 141 | opening_window_frame |
| [game/screens_opening_system.rpy](../game/screens_opening_system.rpy) | 206 | opening_scope_wave_segment |
| [game/screens_opening_system.rpy](../game/screens_opening_system.rpy) | 222 | opening_oscilloscope |
| [game/screens_opening_system.rpy](../game/screens_opening_system.rpy) | 442 | opening_disclaimer_one |
| [game/screens_opening_system.rpy](../game/screens_opening_system.rpy) | 474 | opening_disclaimer_two |
| [game/screens_opening_system.rpy](../game/screens_opening_system.rpy) | 503 | opening_tap_to_start |
| [game/screens_opening_system.rpy](../game/screens_opening_system.rpy) | 518 | opening_water_wait |
| [game/screens_opening_system.rpy](../game/screens_opening_system.rpy) | 530 | opening_water_drop |
| [game/screens_opening_system.rpy](../game/screens_opening_system.rpy) | 547 | opening_flash_once |
| [game/screens_opening_system.rpy](../game/screens_opening_system.rpy) | 552 | opening_memory_overlay |
| [game/screens_opening_system.rpy](../game/screens_opening_system.rpy) | 567 | opening_loading_body |
| [game/screens_opening_system.rpy](../game/screens_opening_system.rpy) | 604 | opening_records_body |
| [game/screens_opening_system.rpy](../game/screens_opening_system.rpy) | 650 | opening_notice_body |
| [game/screens_opening_system.rpy](../game/screens_opening_system.rpy) | 673 | opening_verification_body |
| [game/screens_opening_system.rpy](../game/screens_opening_system.rpy) | 703 | opening_countdown |
| [game/screens_opening_system.rpy](../game/screens_opening_system.rpy) | 716 | opening_consent_body |
| [game/screens_opening_system.rpy](../game/screens_opening_system.rpy) | 753 | opening_consent_document |
| [game/screens_opening_system.rpy](../game/screens_opening_system.rpy) | 823 | opening_identity_preview_body |
| [game/screens_opening_system.rpy](../game/screens_opening_system.rpy) | 874 | opening_name_insert |
| [game/screens_opening_system.rpy](../game/screens_opening_system.rpy) | 895 | opening_date_insert |
| [game/screens_opening_system.rpy](../game/screens_opening_system.rpy) | 924 | opening_stat_row |
| [game/screens_opening_system.rpy](../game/screens_opening_system.rpy) | 951 | opening_identity_body |
| [game/screens_opening_system.rpy](../game/screens_opening_system.rpy) | 1033 | opening_identity_document |
| [game/screens_phone.rpy](../game/screens_phone.rpy) | 38 | phone_panel |
| [game/screens_phone.rpy](../game/screens_phone.rpy) | 75 | phone_panel_background |
| [game/screens_phone.rpy](../game/screens_phone.rpy) | 81 | phone_shell |
| [game/screens_phone.rpy](../game/screens_phone.rpy) | 107 | phone_status_bar |
| [game/screens_phone.rpy](../game/screens_phone.rpy) | 111 | phone_page |
| [game/screens_phone.rpy](../game/screens_phone.rpy) | 124 | phone_header |
| [game/screens_phone.rpy](../game/screens_phone.rpy) | 146 | phone_avatar |
| [game/screens_phone.rpy](../game/screens_phone.rpy) | 158 | phone_home |
| [game/screens_phone.rpy](../game/screens_phone.rpy) | 191 | phone_messages |
| [game/screens_phone.rpy](../game/screens_phone.rpy) | 225 | phone_chat |
| [game/screens_phone.rpy](../game/screens_phone.rpy) | 292 | phone_bubble |
| [game/screens_phone.rpy](../game/screens_phone.rpy) | 297 | phone_calculator |
| [game/screens_phone.rpy](../game/screens_phone.rpy) | 332 | phone_placeholder |
| [game/screens_phone.rpy](../game/screens_phone.rpy) | 337 | phone_story_resume |
| [game/screens_phone_reply.rpy](../game/screens_phone_reply.rpy) | 35 | story_phone_reply_overlay |
| [game/screens_story_hud.rpy](../game/screens_story_hud.rpy) | 78 | top_status |
| [game/screens_story_hud.rpy](../game/screens_story_hud.rpy) | 83 | story_hud_buttons |
| [game/screens_story_hud.rpy](../game/screens_story_hud.rpy) | 88 | rm_test_console |
| [game/screens_story_hud.rpy](../game/screens_story_hud.rpy) | 196 | character_panel |
| [game/screens_story_hud.rpy](../game/screens_story_hud.rpy) | 225 | rm_legacy_character_panel |
| [game/screens_story_hud.rpy](../game/screens_story_hud.rpy) | 353 | rm_test_status_overlay |
| [game/screens_ui_test_skin.rpy](../game/screens_ui_test_skin.rpy) | 18 | rm_ui_test_close_button |
| [game/screens_ui_test_skin.rpy](../game/screens_ui_test_skin.rpy) | 26 | rm_ui_test_skin_hud_surface |
| [game/screens_ui_test_skin.rpy](../game/screens_ui_test_skin.rpy) | 81 | rm_ui_test_skin_hud |
| [game/screens_ui_test_skin.rpy](../game/screens_ui_test_skin.rpy) | 88 | rm_ui_test_dialogue_preview |
| [game/screens_ui_test_skin.rpy](../game/screens_ui_test_skin.rpy) | 140 | rm_ui_test_hud_preview |
| [game/story/story_transitions.rpy](../game/story/story_transitions.rpy) | 30 | story_centered_mask |
| [game/systems/rm_health.rpy](../game/systems/rm_health.rpy) | 22 | rm_health_death |
| [game/systems/rm_test_schedules.rpy](../game/systems/rm_test_schedules.rpy) | 564 | rm_test_schedule_select |
| [game/tests/check_layout.rpy](../game/tests/check_layout.rpy) | 1 | rm_raised_rails_qa |
| [game/tests/dice_roll.rpy](../game/tests/dice_roll.rpy) | 2 | rm_realtime_atlas_qa |
| [game/tests/dice_roll.rpy](../game/tests/dice_roll.rpy) | 13 | rm_d4_corner_qa |
| [game/ui/rm_case.rpy](../game/ui/rm_case.rpy) | 91 | rm_case_content |
| [game/ui/rm_case.rpy](../game/ui/rm_case.rpy) | 138 | rm_case_overview |
| [game/ui/rm_case.rpy](../game/ui/rm_case.rpy) | 200 | rm_case_attributes |
| [game/ui/rm_case.rpy](../game/ui/rm_case.rpy) | 238 | rm_case_statuses |
| [game/ui/rm_dice_collection.rpy](../game/ui/rm_dice_collection.rpy) | 230 | rm_dice_card_visual |
| [game/ui/rm_dice_collection.rpy](../game/ui/rm_dice_collection.rpy) | 243 | rm_dice_content |
| [game/ui/rm_dice_collection.rpy](../game/ui/rm_dice_collection.rpy) | 335 | rm_dice_distribution |
| [game/ui/rm_dice_collection.rpy](../game/ui/rm_dice_collection.rpy) | 354 | rm_dice_detail |
| [game/ui/rm_dice_collection.rpy](../game/ui/rm_dice_collection.rpy) | 387 | rm_dice_expanded |
| [game/ui/rm_dice_collection.rpy](../game/ui/rm_dice_collection.rpy) | 439 | rm_dice_growth |
| [game/ui/rm_dice_rewards.rpy](../game/ui/rm_dice_rewards.rpy) | 12 | rm_test_pending_card_choice |
| [game/ui/rm_dice_rewards.rpy](../game/ui/rm_dice_rewards.rpy) | 66 | rm_reward_sidebar |
| [game/ui/rm_dice_rewards.rpy](../game/ui/rm_dice_rewards.rpy) | 95 | rm_test_pending_die_choice |
| [game/ui/rm_dice_rewards.rpy](../game/ui/rm_dice_rewards.rpy) | 137 | rm_test_pending_face_choice |
| [game/ui/rm_hud_flat.rpy](../game/ui/rm_hud_flat.rpy) | 77 | rm_flat_status |
| [game/ui/rm_hud_flat.rpy](../game/ui/rm_hud_flat.rpy) | 139 | rm_hud_clock |
| [game/ui/rm_hud_flat.rpy](../game/ui/rm_hud_flat.rpy) | 160 | rm_flat_navigation |
| [game/ui/rm_hud_flat.rpy](../game/ui/rm_hud_flat.rpy) | 179 | rm_hud_nav_item |
| [game/ui/rm_hud_flat.rpy](../game/ui/rm_hud_flat.rpy) | 195 | rm_flat_sides |
| [game/ui/rm_hud_flat.rpy](../game/ui/rm_hud_flat.rpy) | 216 | rm_hud_details |
| [game/ui/rm_pillbox.rpy](../game/ui/rm_pillbox.rpy) | 64 | medicine_panel |
| [game/ui/rm_pillbox.rpy](../game/ui/rm_pillbox.rpy) | 184 | rm_pillbox_tray |
| [game/ui/rm_status_hud.rpy](../game/ui/rm_status_hud.rpy) | 56 | rm_status_hud |
| [game/ui/rm_status_hud.rpy](../game/ui/rm_status_hud.rpy) | 104 | rm_status_group |
| [game/ui/rm_status_hud.rpy](../game/ui/rm_status_hud.rpy) | 129 | rm_status_slip |
| [game/ui/rm_ui_layout_editor.rpy](../game/ui/rm_ui_layout_editor.rpy) | 166 | rm_ui_layout_draw_grid |
| [game/ui/rm_ui_layout_editor.rpy](../game/ui/rm_ui_layout_editor.rpy) | 182 | rm_ui_layout_draw_safe_frame |
| [game/ui/rm_ui_layout_editor.rpy](../game/ui/rm_ui_layout_editor.rpy) | 205 | rm_ui_layout_draw_center_lines |
| [game/ui/rm_ui_layout_editor.rpy](../game/ui/rm_ui_layout_editor.rpy) | 218 | rm_ui_layout_element_border |
| [game/ui/rm_ui_layout_editor.rpy](../game/ui/rm_ui_layout_editor.rpy) | 242 | rm_ui_layout_editor |

## 14. 外部研究来源

| 来源 | 用途与说明 |
|---|---|
| [《苏丹的游戏》Steam 官方页](https://store.steampowered.com/app/3117820/?l=schinese) | 官方展示截图；仅用于风格研究 |
| [IGN JP 开发者访谈中文转载](https://www.taptap.cn/moment/809350638671497907) | 开发者关于画风与动态表现的第一手访谈，阅读日 2026-10-04 |
| [官方截图](https://shared.st.dl.eccdnx.com/store_item_assets/steam/apps/3117820/228fefb37cfb551777bcdd5bf93d38c49cf53331/ss_228fefb37cfb551777bcdd5bf93d38c49cf53331.1920x1080.jpg?t=1788765286) | 官方原图链接；不作为本项目可复用美术资产 |
| [官方截图](https://shared.st.dl.eccdnx.com/store_item_assets/steam/apps/3117820/ab766bd5807b604c9828c380bf5bdd5ab487f2df/ss_ab766bd5807b604c9828c380bf5bdd5ab487f2df.1920x1080.jpg?t=1788765286) | 官方原图链接；不作为本项目可复用美术资产 |
| [官方截图](https://shared.st.dl.eccdnx.com/store_item_assets/steam/apps/3117820/56848ed29917b24703bf21a0d39a3fcefa1f6de0/ss_56848ed29917b24703bf21a0d39a3fcefa1f6de0.1920x1080.jpg?t=1788765286) | 官方原图链接；不作为本项目可复用美术资产 |
