# Task Group: paseo-test 文件名拼写与创建文件

scope: 请求的文件名不存在时查找可能的拼写变体并验证写入。
applies_to: cwd=/Users/lichaopeng/paseo-test; reuse_rule=查找方法可复用，文件内容及存在状态需重新核实。

## Task 1: 读取文本文件并创建 greeting note，完成

### rollout_summary_files

- rollout_summaries/2026-12-11T06-27-01-gbJx-read_text_and_create_hello_md.md (cwd=/Users/lichaopeng/paseo-test, rollout_path=/Users/lichaopeng/.codex/sessions/2026/12/11/rollout-2026-12-11T14-27-01-01a263c8-9e0b-77d0-9242-a8da5af22e23.jsonl, updated_at=2026-12-13T06:21:21+00:00, thread_id=01a263c8-9e0b-77d0-9242-a8da5af22e23)

### keywords

- paseo-test, redme.txt, readme.txt, hello.md, filename typo, rg

## Reusable knowledge

- 请求的 redme.txt 不存在时，`rg --files --hidden -g '!.git' | rg -i 'readme|redme'` 找到 readme.txt；读取后创建 hello.md 并回读验证。 [Task 1]

## Failures and how to do differently

- `cat redme.txt` 返回 `No such file or directory`；先搜索可能的拼写或大小写变体，并说明实际使用的文件名。 [Task 1]


# Task Group: 大众点评差评推送钉钉门店经理试点

scope: 基于授权导出数据筛选差评，按门店匹配经理并通过钉钉通知；试点原型及未完成的集成。
applies_to: cwd=/Users/lichaopeng/Documents/Codex/2026-10-29/1; reuse_rule=可复用试点流程；商户授权、接口适用性、代码和交付状态须重新核实。

## Task 1: 实现大众点评差评推送钉钉试点，部分完成

### rollout_summary_files

- rollout_summaries/2026-10-29T05-33-16-Eefn-dianping_review_alerts_dingtalk_prototype.md (cwd=/Users/lichaopeng/Documents/Codex/2026-10-29/1, rollout_path=/Users/lichaopeng/.codex/sessions/2026/10/29/rollout-2026-10-29T13-33-16-01a18625-f2e2-7723-b18f-0585d22feb91.jsonl, updated_at=2026-12-01T04:05:56+00:00, thread_id=01a18625-f2e2-7723-b18f-0585d22feb91, partial)

### keywords

- 大众点评, 差评, 钉钉, DingTalk, 店长, review_alerts.py, baseline, SQLite, dry-run, CSV

## User preferences

- 用户确定方案后说“PLEASE IMPLEMENT THIS PLAN” -> 从方案推进到实际实现，区分可运行原型与需要授权和真实接入的生产系统。该次选定统一商户登录、1–10家门店、钉钉个人通知，属于本次试点范围。 [Task 1]

## Reusable knowledge

- 原型读取授权 CSV，建立历史基线，筛选1–2星，按门店映射钉钉用户并用 SQLite 去重；CLI 为 baseline、run、status，run 支持 --dry-run。代码位于任务目录 outputs/review-alerts/，使用 Python 标准库。编译和虚构数据冒烟测试通过：基线两条，新2星进入对应经理的 dry-run，4星被排除。 [Task 1]
- 差评 CSV 字段 store_id,review_id,store_name,score,content,published_at,url；门店映射字段 store_id,store_name,manager_name,dingtalk_user_id。钉钉凭据由环境变量提供，不存进 CSV、代码或聊天。 [Task 1]
- 建立基线前核对各门店历史导出完整性；程序仅检查每个配置门店出现在 CSV 中，不能证明历史完整。美团公开评价能力描述不证明适用于大众点评餐饮堂食；先核实产品范围、商家授权、字段及规则。 [Task 1]

## Failures and how to do differently

- 原型没有自动采集、每小时调度、采集失败管理员告警或钉钉结果轮询；不能称已上线或已用真实商户数据验证。钉钉 task ID 仅表示接收发送任务，不能证明员工收到；网络不确定或中断的 sending 记录需人工核对，避免盲目重试造成重复。 [Task 1]
- 曾因 sqlite3.connect() 接收 Path 失败，转换为 str(DB) 后冒烟测试通过；环境差异下先复现再判断。 [Task 1]


# Task Group: 账单地址表单示例

scope: 账单地址表单示例。
applies_to: cwd=/Users/lichaopeng/Documents/Codex/2026-11-23/bang; reuse_rule=复核当前项目、资料和状态。

## Task 1: 账单地址表单示例

### rollout_summary_files

- rollout_summaries/2026-11-23T02-26-03-qsbO-billing_address_form_example.md (cwd=/Users/lichaopeng/Documents/Codex/2026-11-23/bang, rollout_path=/Users/lichaopeng/.codex/sessions/2026/11/23/rollout-2026-11-23T10-26-03-01a20639-88fc-7ce2-b005-845431b277fc.jsonl, updated_at=2026-11-23T11:53:33+00:00, thread_id=01a20639-88fc-7ce2-b005-845431b277fc)

### keywords

- billing address, 账单地址, 举个例子

## User preferences

- 用户追问“举个例子”：表单说明可附逐字段虚构示例，提醒替换为真实信息。 [Task 1]

## Reusable knowledge

- 账单地址应与发卡行登记信息一致，无需在聊天提供卡号、有效期或安全码。 [Task 1]


# Task Group: receipt-platform 供货单样式

scope: 供货单字段、日期推断与异常提示口径。 [ad-hoc note]
applies_to: cwd=/Users/lichaopeng/Documents/Codex/2026-09-12/pi/receipt-platform; reuse_rule=以项目口径文件及当前用户要求为准。 [ad-hoc note]

## Task 1: 供货单样式与字段口径

### rollout_summary_files

- 无对应 rollout；来源 extensions/ad_hoc/notes/2026-10-23-delivery-note-format.md。 [ad-hoc note]

### keywords

- receipt-platform, 供货单, 入库方名称, 入库仓库名称, 年份推断待确认, receipt_no, delivery-note-format.md

## User preferences

- 用户明确要求记住供货单样式；避免泛化的“关键字段缺失”，只提示具体影响入库的缺失或低置信度。 [Task 1] [ad-hoc note]

## Reusable knowledge

- 表头入库方名称是门店，明细入库仓库名称是逐行仓库；出库方名称是供应商，出库方类型为供货商。短日期按上传时间推断最近年份，保存完整日期并标注“年份推断待确认”，不得称年份来自原图。 [Task 1] [ad-hoc note]
- receipt_no 缺失不算异常；规格可空，不提示整列为空。品项编号优先取图片，缺失再查映射表。项目口径文件：/Users/lichaopeng/Documents/Codex/2026-09-12/pi/receipt-platform/docs/delivery-note-format.md。 [Task 1] [ad-hoc note]


# Task Group: vps-kit 与 Claude 截图方案比较

scope: vps-kit 与 Claude 截图方案比较。
applies_to: cwd=/Users/lichaopeng/Documents/Codex/2026-11-20/zhe; reuse_rule=复核当前项目、资料和状态。

## Task 1: vps-kit 与 Claude 截图方案比较

### rollout_summary_files

- rollout_summaries/2026-11-20T11-22-38-Or71-vps_kit_claude_screenshot_analysis.md (cwd=/Users/lichaopeng/Documents/Codex/2026-11-20/zhe, rollout_path=/Users/lichaopeng/.codex/sessions/2026/11/20/rollout-2026-11-20T19-22-38-01a1f8b1-b552-7790-9ccc-54791254cccf.jsonl, updated_at=2026-11-20T11:26:39+00:00, thread_id=01a1f8b1-b552-7790-9ccc-54791254cccf)

### keywords

- vps-kit, Claude, screenshot, github_fetch_file, Hysteria2, AmneziaWG, split routing

## User preferences

- 用户给出项目链接并说“做好了”：先检查已有项目实现，再建议步骤；区分附件指令与用户请求。 [Task 1]

## Reusable knowledge

- 当时 AllenLi666/vps-kit README 描述 Hysteria2、AmneziaWG、逐设备配置和分流，未描述图形桌面；README 不证明服务器已部署或设备已连接。 [Task 1]

## Failures and how to do differently

- GitHub web-open 报 Cache miss 时 github_fetch_file 成功读取 README。代理出口或 Apple ID 地区不证明服务资格，重新核实当前官方地区规则。 [Task 1]


# Task Group: 菜品视频知识库与标准 Excel

scope: 菜品视频知识库与标准 Excel。
applies_to: cwd=/Users/lichaopeng/Documents/Codex/2026-11-20/wo-x; reuse_rule=复核当前项目、资料和状态。

## Task 1: 菜品视频知识库与标准 Excel

### rollout_summary_files

- rollout_summaries/2026-11-20T03-11-29-V061-dish_video_knowledge_base_and_standards.md (cwd=/Users/lichaopeng/Documents/Codex/2026-11-20/wo-x, rollout_path=/Users/lichaopeng/.codex/sessions/2026/11/20/rollout-2026-11-20T11-11-29-01a1f6f0-0b40-7203-84af-8558b63de78d.jsonl, updated_at=2026-11-20T08:11:48+00:00, thread_id=01a1f6f0-0b40-7203-84af-8558b63de78d)

### keywords

- video-to-dish-standard, 咖喱鸡, 差评, 菜品标准, 业务核对, ffprobe, ffmpeg

## User preferences

- 用户说“帮我生成咖喱鸡的知识库，我来让业务核对是否符合真实场景”，并希望给店长或厨师可行建议：交付业务核对稿，标注未确认项，差评原因作为假设并映射排查动作。 [Task 1]

## Reusable knowledge

- 按时间顺序核查画面、字幕及可用音频，建立视频与菜品映射并记录时间点；分开批次半成品与单份成菜，未知重量、时间、温度或熟度标待确认，不擅自折算批次量。默认每菜一表、三列纵向结构。用户指定 video-to-dish-standard 时先读取执行。 [Task 1]

## Failures and how to do differently

- 每4秒抽帧仅供盘点，不能代替逐段核查；此前十视频表成功导出但音频未转写、数字未逐条核实，属于部分完成的业务核对稿。回看字幕数字单位和步骤，不用常识补造。 [Task 1]


# Task Group: ChatGPT Pets 小流明 Birdie 创建与标识更新

scope: 创建并选中高尔夫主题宠物，随后更新精灵图。
applies_to: cwd=/Users/lichaopeng/Documents/Codex/2026-10-21/pets-plugin-work-pets-openai-curated-2; reuse_rule=工作流可参考，工具契约、运行时路径和状态须重新核实。

## Task 1: 创建并选择 Lumen golf pet，更新动画标识

### rollout_summary_files

- rollout_summaries/2026-10-21T12-27-27-sX9m-create_and_rebrand_lumen_golf_birdie_pet.md (cwd=/Users/lichaopeng/Documents/Codex/2026-10-21/pets-plugin-work-pets-openai-curated-2, rollout_path=/Users/lichaopeng/.codex/sessions/2026/10/21/rollout-2026-10-21T20-27-27-01a15e6e-43d3-7e01-8a2b-6d0431bb8ed0.jsonl, updated_at=2026-11-19T12:31:51+00:00, thread_id=01a15e6e-43d3-7e01-8a2b-6d0431bb8ed0)

### keywords

- create-pet, ChatGPT Pets, 小流明 Birdie, Lumen, golf, sprite sheet v2, prepare_pet_run.py, validate_pet_spritesheet, list_pets

## User preferences

- 用户要求 “based on what you know about me with golf” -> 被明确邀请使用已有背景时，主动结合已知信息个性化，无需让用户重复品牌背景。 [Task 1]

## Reusable knowledge

- 小流明 Birdie 曾创建、选中并更新至 Lumen 标识；稳定 ID 为 pet_6ad8b57828e88191b26606f4db04572f。更新既有宠物使用 pets_prepare_pet_upload、pets_update_pet，并通过 list_pets 核对同一 ID 和激活状态。标识修改是助手后续行为，不应视为新的用户偏好。 [Task 1]
- 最终 v2 PNG 1536×2288，通过 atlas 和 Pets MCP preflight；质量检查无错误，但中间方向及 247.5->270 连续性异常保留了经审阅警告。文件与 QA 见 outputs/birdie-lumen-logo-spritesheet.png、work/birdie-logo/qa/。 [Task 1]

## Failures and how to do differently

- 系统 python3 报 future feature annotations is not defined；使用捆绑运行时 /Users/lichaopeng/.cache/codex-runtimes/codex-primary-runtime/dependencies/python/bin/python3 后成功。路径和版本应重新核实。 [Task 1]
- work/ 文件 preflight 上传失败；将同一已验证文件复制到 outputs/ 再验证成功。先排除传输问题，不要因此重复创建宠物。 [Task 1]


# Task Group: macOS 三份 DOCX 转 PDF 未完成

scope: 批量 Word 转 PDF 的工具可用性和未完成状态。
applies_to: cwd=/Users/lichaopeng/Documents/Codex/2026-11-17/ban; reuse_rule=历史环境检查，当前软件和转换接口需重新检测。

## Task 1: 三份漕河泾社区 DOCX 分别转 PDF

### rollout_summary_files

- rollout_summaries/2026-11-17T06-34-37-Vz2I-docx_to_pdf_conversion_unavailable.md (cwd=/Users/lichaopeng/Documents/Codex/2026-11-17/ban, rollout_path=/Users/lichaopeng/.codex/sessions/2026/11/17/rollout-2026-11-17T14-34-37-01a1e836-f395-7d73-80fb-0187b2ba140c.jsonl, updated_at=2026-11-17T06:37:03+00:00, thread_id=01a1e836-f395-7d73-80fb-0187b2ba140c, no PDFs generated)

### keywords

- DOCX, PDF, LibreOffice, soffice, Pages, textutil, cupsfilter, 无滤镜可从text/html转换成application/pdf, 漕河泾

## Failures and how to do differently

- 当时 soffice 不存在，Pages 自动化失败，textutil 生成 HTML 后 cupsfilter 缺少 HTML→PDF 滤镜；没有成功生成 PDF。先检测可用办公软件或转换接口，完成后核验每个输出文件；不要将失败尝试当成已交付。 [Task 1]
