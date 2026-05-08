"""Random tips shown at CLI session start to help users discover features."""

import random


# ---------------------------------------------------------------------------
# Tip corpus — one-liners covering slash commands, CLI flags, config,
# keybindings, tools, gateway, skills, profiles, and workflow tricks.
# ---------------------------------------------------------------------------

TIPS = [
    # --- Slash Commands ---
    "/background <prompt> (别名 /bg 或 /btw) 在后台运行任务，当前会话保持空闲。",
    "/branch 分叉当前会话，让你可以在不丢失进度的情况下探索不同方向。",
    "/compress 当对话内容过长时手动压缩上下文。",
    "/rollback 列出文件系统检查点 — 将代理修改的文件恢复到之前的状态。",
    "/rollback diff 2 预览检查点 2 后的更改而不恢复任何内容。",
    "/rollback 2 src/file.py 从特定检查点恢复单个文件。",
    "/title \"我的项目\" 为会话命名 — 稍后使用 /resume 或 hermes -c 恢复。",
    "/resume 从之前命名的会话断点继续。",
    "/queue <prompt> 将消息排队等待下一轮，不中断当前任务。",
    "/undo 删除对话中最后一次用户/助手交互。",
    "/retry 重新发送最后一条消息 — 当代理的回答不太理想时很有用。",
    "/verbose 循环工具进度显示：关闭 → 仅新 → 全部 → 详细。",
    "/reasoning high 增加模型的思考深度。/reasoning show 显示推理过程。",
    "/fast 切换优先处理模式以获得更快的 API 响应（取决于提供商）。",
    "/yolo 在会话剩余时间内跳过所有危险命令确认提示。",
    "/model 让你在会话中切换模型 — 试试 /model sonnet 或 /model gpt-5。",
    "/model --global 永久更改你的默认模型。",
    "/personality pirate 设置有趣的角色 — 14种内置选项从可爱到莎士比亚风格。",
    "/skin 更改 CLI 主题 — 试试 ares、mono、slate、poseidon 或 charizard。",
    "/statusbar 切换状态条，显示模型、令牌、上下文填充百分比、费用和时长。",
    "/tools disable browser 在当前会话中暂时移除浏览器工具。",
    "/browser connect 通过 CDP 将浏览器工具连接到你运行的 Chrome 实例。",
    "/plugins 列出已安装的插件及其状态。",
    "/cron 管理计划任务 — 设置重复提示并发送到任意平台。",
    "/reload-mcp 热重载 MCP 服务器配置，无需重启。",
    "/usage 显示令牌使用情况、费用明细和会话时长。",
    "/insights 显示最近 30 天的使用分析。",
    "/paste 检查剪贴板中的图片并附加到下一条消息。",
    "/profile 显示哪个配置文件处于活动状态及其主目录。",
    "/config 一览显示你当前的配置。",
    "/stop 终止代理生成的所有正在运行的后台进程。",

    # --- @ Context References ---
    "@file:path/to/file.py injects file contents directly into your message.",
    "@file:main.py:10-50 injects only lines 10-50 of a file.",
    "@folder:src/ injects a directory tree listing.",
    "@diff injects your unstaged git changes into the message.",
    "@staged injects your staged git changes (git diff --staged).",
    "@git:5 injects the last 5 commits with full patches.",
    "@url:https://example.com fetches and injects a web page's content.",
    "输入 @ 触发文件系统路径补全 — 交互式导航到任何文件。",
    "Combine multiple references: \"Review @file:main.py and @file:test.py for consistency.\"",

    # --- Keybindings ---
    "Alt+Enter (或 Ctrl+J) 插入换行符，用于多行输入。",
    "Ctrl+C 中断代理。2秒内双击强制退出。",
    "Ctrl+Z 将 Hermes 挂起到后台 — 在 shell 中运行 fg 恢复。",
    "Tab 接受自动建议或自动补全斜杠命令。",
    "代理工作时输入新消息可以中断并重定向任务。",
    "Alt+V 将剪贴板中的图片粘贴到对话中。",
    "粘贴 5+ 行时自动保存到文件并插入紧凑引用。",

    # --- CLI Flags ---
    "hermes -c resumes your most recent CLI session. hermes -c \"project name\" resumes by title.",
    "hermes -w 创建一个隔离的 git 工作树 — 完美适用于并行代理工作流。",
    "hermes -w -q \"Fix issue #42\" combines worktree isolation with a one-shot query.",
    "hermes chat -t web,terminal 仅启用特定工具集以进行专注的会话。",
    "hermes chat -s github-pr-workflow 在启动时预加载技能。",
    "hermes chat -q \"query\" runs a single non-interactive query and exits.",
    "hermes chat --max-turns 200 覆盖每轮默认的 90 次迭代限制。",
    "hermes chat --checkpoints 在每个破坏性文件更改之前启用文件系统快照。",
    "hermes --yolo 绕过整个会话的所有危险命令批准提示。",
    "hermes chat --source telegram 标记会话以便在 hermes sessions 列表中过滤。",
    "hermes -p work chat 在特定配置文件下运行，而不更改你的默认配置。",

    # --- CLI Subcommands ---
    "hermes doctor --fix 诊断并自动修复配置和依赖问题。",
    "hermes dump 输出紧凑的设置摘要 — 非常适合错误报告。",
    "hermes config set KEY VALUE 将密钥自动路由到 .env，其他所有内容路由到 config.yaml。",
    "hermes config edit 在你的默认编辑器中打开 config.yaml。",
    "hermes config check 扫描缺失或过时的配置选项。",
    "hermes sessions browse 打开带有搜索功能的交互式会话选择器。",
    "hermes sessions stats 显示按平台和数据库大小统计的会话数。",
    "hermes sessions prune --older-than 30 清理旧会话。",
    "hermes skills search react --source skills-sh 搜索 skills.sh 公共目录。",
    "hermes skills check 扫描已安装的中心技能以获取上游更新。",
    "hermes skills tap add myorg/skills-repo 添加自定义 GitHub 技能源。",
    "hermes skills snapshot export setup.json 导出你的技能配置以进行备份或共享。",
    "hermes mcp add github --command npx 从命令行添加 MCP 服务器。",
    "hermes mcp serve 将 Hermes 本身作为其他代理的 MCP 服务器运行。",
    "hermes auth add 允许你添加多个 API 密钥以用于凭据池轮换。",
    "hermes completion bash >> ~/.bashrc 为所有命令和配置文件启用 Tab 补全。",
    "hermes logs -f 实时跟踪 agent.log。--level WARNING --since 1h 过滤输出。",
    "hermes backup 创建整个 Hermes 主目录的 zip 备份。",
    "hermes profile create coder 创建一个隔离的配置文件，成为其自己的命令。",
    "hermes profile create work --clone 将你当前的配置和密钥复制到新配置文件。",
    "hermes update 自动将新的捆绑技能同步到所有配置文件。",
    "hermes gateway install 将 Hermes 设置为系统服务（systemd/launchd）。",
    "hermes memory setup 允许你配置外部内存提供程序（Honcho、Mem0 等）。",
    "hermes webhook subscribe 创建带有 HMAC 验证的事件驱动 webhook 路由。",
    "省钱：hermes tools 禁用未使用的工具，hermes skills config 精简技能。",
    "/reasoning low or /reasoning minimal cuts thinking depth below the default (medium) — faster, cheaper responses.",
    "hermes models 将视觉、压缩和辅助任务路由到更便宜的模型 — 在不降级你的主要聊天模型的情况下减少 85%+ 的后台令牌成本。",

    # --- Configuration ---
    "在 config.yaml 中设置 display.bell_on_complete: true，在长任务完成时听到提示音。",
    "设置 display.streaming: true 可以在模型生成时实时看到 token 出现。",
    "设置 display.show_reasoning: true 查看模型的思维链推理过程。",
    "设置 display.compact: true 减少输出中的空白，获得更密集的信息。",
    "设置 display.busy_input_mode: queue 来排队消息而不是中断代理，或设置为 steer 通过 /steer 在运行中注入。",
    "设置 display.resume_display: minimal 在恢复会话时跳过完整对话回顾。",
    "设置 compression.threshold: 0.50 控制自动压缩触发时机（默认：上下文的 50%）。",
    "设置 agent.max_turns: 200 让代理每轮可以执行更多工具调用步骤。",
    "设置 file_read_max_chars: 200000 增加每次 read_file 调用的最大内容量。",
    "设置 approvals.mode: smart 让 LLM 自动批准安全命令，自动拒绝危险命令。",
    "在 config.yaml 中设置 fallback_model 以便自动故障转移到备用提供商。",
    "设置 privacy.redact_pii: true 在发送给 LLM 前对用户 ID 和电话号码进行哈希处理。",
    "设置 browser.record_sessions: true 自动将会话录制为 WebM 视频。",
    "在 config.yaml 中设置 worktree: true 以始终创建 git 工作树（与 hermes -w 相同）。",
    "设置 security.website_blocklist.enabled: true 阻止 web 工具访问特定域名。",
    "设置 cron.wrap_response: false 发送原始代理输出，不包含定时任务页眉/页脚。",
    "HERMES_TIMEZONE 使用任意 IANA 时区字符串覆盖服务器时区。",
    "环境变量替换在 config.yaml 中有效：使用 ${VAR_NAME} 语法。",
    "config.yaml 中的快速命令可以零 token 用量即时运行 shell 命令。",
    "可以在 config.yaml 的 agent.personalities 下定义自定义角色。",
    "provider_routing 控制 OpenRouter 提供商的排序、白名单和黑名单。",

    # --- Tools & Capabilities ---
    "execute_code 运行以编程方式调用 Hermes 工具的 Python 脚本 — 结果不存入对话上下文。",
    "delegate_task 默认最多生成 3 个并发子代理（delegation.max_concurrent_children），具有独立上下文用于并行工作。",
    "web_extract 可处理 PDF 网址 — 传入任意 PDF 链接会自动转换为 markdown。",
    "search_files 基于 ripgrep 实现，比 grep 更快 — 用它代替终端 grep。",
    "patch 使用 9 种模糊匹配策略，轻微的空白差异不会破坏编辑。",
    "patch 支持 V4A 格式，用于在单次调用中批量编辑多文件。",
    "read_file 在找不到文件时会建议相似的文件名。",
    "read_file 自动去重 — 重新读取未更改的文件返回轻量级存根。",
    "browser_vision 截取屏幕截图并用 AI 分析 — 适用于验证码和视觉内容。",
    "browser_console 可以在页面上下文中评估 JavaScript 表达式。",
    "image_generate 使用 FLUX 2 Pro 创建图片并自动 2 倍放大。",
    "text_to_speech 将文本转换为音频 — 在 Telegram 中作为语音气泡播放。",
    "send_message 可以从会话中发送到任何已连接的消息平台。",
    "todo 工具帮助代理在会话期间跟踪复杂的多步骤任务。",
    "session_search 对所有过去对话执行全文搜索。",
    "代理自动将偏好、更正和环境事实保存到记忆中。",
    "mixture_of_agents 通过 4 个前沿 LLM 协同处理困难问题。",
    "终端命令支持后台模式及完成通知，适用于长时间运行的任务。",
    "终端后台进程支持监视模式，可以在特定输出行发出警报。",
    "终端工具支持 6 种后端：本地、Docker、SSH、Modal、Daytona 和 Singularity。",

    # --- Profiles ---
    "每个配置文件都有自己的配置、API 密钥、记忆、会话、技能和定时任务。",
    "Profile names become shell commands — 'hermes profile create coder' creates the 'coder' command.",
    "hermes profile export coder -o backup.tar.gz 创建一个可移植的配置文件归档。",
    "如果两个配置文件意外共享一个机器人令牌，第二个网关会被阻止并显示清晰的错误。",

    # --- Sessions ---
    "会话在第一次交换后自动生成描述性标题 — 无需手动命名。",
    "Session titles support lineage: \"my project\" → \"my project #2\" → \"my project #3\".",
    "退出时，Hermes 会打印带有会话 ID 和统计信息的恢复命令。",
    "hermes sessions export backup.jsonl 导出所有会话以进行备份或分析。",
    "hermes -r SESSION_ID 通过其 ID 恢复任何特定的过去会话。",

    # --- Memory ---
    "记忆是一个冻结的快照 — 更改只会在下一个会话开始时出现在系统提示中。",
    "记忆条目会自动扫描提示注入和数据泄露模式。",
    "代理有两个记忆存储：个人笔记（~2200 字符）和用户配置文件（~1375 字符）。",
    "Corrections you give the agent (\"no, do it this way\") are often auto-saved to memory.",

    # --- Skills ---
    "超过 80 个捆绑技能，涵盖 github、创意、mlops、生产力、研究等。",
    "每个已安装的技能都会自动成为斜杠命令 — 输入 / 即可查看全部。",
    "hermes skills install official/security/1password 从仓库安装可选技能。",
    "技能可以限制到特定的操作系统平台 — 有些只在 macOS 或 Linux 上加载。",
    "config.yaml 中的 skills.external_dirs 允许你从自定义目录加载技能。",
    "代理可以使用 skill_manage 创建自己的技能作为程序记忆。",
    "plan 技能将 markdown 计划保存在活动工作区的 .hermes/plans/ 下。",

    # --- Cron & Scheduling ---
    "定时任务可以附加技能： hermes cron add --skill blogwatcher \"检查新帖子\"。",
    "定时任务支持多种推送目标：Telegram、Discord、Slack、邮件、短信等 12+ 平台。",
    "如果定时任务响应以 [SILENT] 开头，将不会发送通知 — 适用于仅监控的任务。",
    "定时任务支持相对延迟（30m）、时间间隔（every 2h）、cron 表达式和 ISO 时间戳。",
    "定时任务在完全独立的会话中运行 — 提示必须是自包含的。",

    # --- Voice ---
    "如果安装了 faster-whisper，语音模式可以在零 API 密钥的情况下工作（免费本地语音转文本）。",
    "可用五个 TTS 提供程序：Edge TTS（免费）、ElevenLabs、OpenAI、NeuTTS（免费本地）、MiniMax。",
    "/voice on enables voice mode in the CLI. Ctrl+B toggles push-to-talk recording.",
    "Streaming TTS plays sentences as they generate — you don't wait for the full response.",
    "Telegram、Discord、WhatsApp 和 Slack 上的语音消息会自动转录。",

    # --- Gateway & Messaging ---
    "Hermes 在 21 个消息平台上运行：Telegram、Discord、Slack、WhatsApp、Signal、Matrix、IRC、Microsoft Teams、电子邮件等。",
    "hermes gateway install 将其设置为开机启动的系统服务。",
    "钉钉使用流模式 — 不需要 webhook 或公共 URL。",
    "BlueBubbles 通过本地 macOS 服务器将 iMessage 带到 Hermes。",
    "Webhook 路由支持 HMAC 验证、速率限制和事件过滤。",
    "API 服务器暴露与 Open WebUI 和 LibreChat 兼容的 OpenAI 兼容端点。",
    "Discord 语音频道模式：机器人加入 VC，转录语音并回复。",
    "group_sessions_per_user: true 为群聊中的每个人提供自己的会话。",
    "/sethome marks a chat as the home channel for cron job deliveries.",
    "网关支持基于不活动的超时 — 活动代理可以无限期运行。",

    # --- Security ---
    "危险命令批准有 4 个级别：一次、会话、始终（永久白名单）、拒绝。",
    "智能批准模式使用 LLM 自动批准安全命令并标记危险命令。",
    "SSRF 保护阻止专用网络、回环、链路本地和云元数据地址。",
    "Tirith 预执行扫描检测同形 URL 欺骗和管道到解释器模式。",
    "MCP 子进程接收过滤后的环境 — 只有安全的系统变量才能通过。",
    "上下文文件（.hermes.md、AGENTS.md）在加载前会进行安全扫描以检测提示注入。",
    "config.yaml 中的 command_allowlist 永久批准特定的 shell 命令模式。",

    # --- Context & Compression ---
    "上下文在达到阈值时自动压缩 — 记忆被刷新，历史被摘要。",
    "随着上下文填满，状态栏会变成黄色，然后是橙色，最后是红色。",
    "SOUL.md at ~/.hermes/SOUL.md is the agent's primary identity — customize it to shape behavior.",
    "Hermes 从 .hermes.md、AGENTS.md、CLAUDE.md 或 .cursorrules（第一个匹配项）加载项目上下文。",
    "随着代理导航到文件夹中，子目录 AGENTS.md 文件会被逐步发现。",
    "上下文文件限制为 20,000 个字符，采用智能的头部/尾部截断。",

    # --- Browser ---
    "五个浏览器提供程序：本地 Chromium、Browserbase、Browser Use、Camofox 和 Firecrawl。",
    "Camofox 是一个反检测浏览器 — 带有 C++ 指纹欺骗的 Firefox 分支。",
    "browser_navigate 自动返回页面快照 — 之后不需要调用 browser_snapshot。",
    "带有 annotate=true 的 browser_vision 在交互式元素上叠加编号标签。",

    # --- MCP ---
    "MCP 服务器在 config.yaml 中配置 — 支持 stdio 和 HTTP 传输。",
    "每服务器工具过滤：tools.include 白名单和 tools.exclude 黑名单特定工具。",
    "MCP 服务器在运行时自动生成工具集 — hermes tools 可以按平台切换它们。",
    "MCP OAuth 支持：auth: oauth 启用带有 PKCE 的基于浏览器的授权。",

    # --- Checkpoints & Rollback ---
    "当没有文件被修改时，检查点的开销为零 — 默认启用。",
    "回滚前的快照会自动保存，这样你就可以撤销撤销操作。",
    "/rollback also undoes the conversation turn, so the agent doesn't remember rolled-back changes.",
    "检查点使用 ~/.hermes/checkpoints/ 中的影子仓库 — 你的项目的 .git 永远不会被触及。",

    # --- Batch & Data ---
    "batch_runner.py 并行处理数百个提示，用于训练数据生成。",
    "hermes chat -Q 启用静默模式用于程序化使用 — 隐藏 banner 和 spinner。",
    "轨迹保存（--save-trajectories）捕获完整的工具使用轨迹用于模型训练。",

    # --- Plugins ---
    "三种插件类型：通用（工具/钩子）、内存提供程序和上下文引擎。",
    "hermes plugins install owner/repo 直接从 GitHub 安装插件。",
    "8 个外部内存提供程序可用：Honcho、OpenViking、Mem0、Hindsight 等。",
    "插件钩子包括 pre/post_tool_call、pre/post_llm_call 和 transform_terminal_output 用于输出规范化。",

    # --- Miscellaneous ---
    "提示缓存（Anthropic）通过重用缓存的系统提示前缀降低成本。",
    "代理在后台线程中自动生成会话标题 — 零延迟影响。",
    "智能模型路由可以自动将简单查询路由到更便宜的模型。",
    "斜杠命令支持前缀匹配：/h 解析为 /help，/mod 解析为 /model。",
    "将文件路径拖入终端会自动附加图片或将其作为上下文发送。",
    "仓库根目录中的 .worktreeinclude 列出要复制到工作树的 gitignore 文件。",
    "hermes acp 将 Hermes 作为 ACP 服务器运行，用于 VS Code、Zed 和 JetBrains 集成。",
    "自定义提供程序：在 config.yaml 的 custom_providers 下保存命名端点。",
    "HERMES_EPHEMERAL_SYSTEM_PROMPT 注入一个从不保存到历史记录的系统提示。",
    "credential_pool_strategies 支持 fill_first、round_robin、least_used 和 random 轮换。",
    "hermes login 支持 Nous 和 OpenAI Codex 提供商的 OAuth 认证。",
    "API 服务器同时支持 Chat Completions 和 Responses API，带有服务器端状态。",
    "config 中的 tool_preview_length: 0 在 spinner 活动流中显示完整文件路径。",
    "hermes status --deep 对所有组件运行更深入的诊断检查。",

    # --- Hidden Gems & Power-User Tricks ---
    "定时任务可以附加 Python 脚本（--script），其标准输出作为上下文注入到提示中。",
    "定时脚本位于 ~/.hermes/scripts/，在代理之前运行 — 完美用于数据收集管道。",
    "config.yaml 中的 prefill_messages_file 将少样本示例注入到每个 API 调用中，从不保存到历史记录。",
    "SOUL.md 完全替代代理的默认身份 — 重写它来定制你自己的 Hermes。",
    "SOUL.md 在首次运行时自动播种默认人格。编辑 ~/.hermes/SOUL.md 进行自定义。",
    "/compress <聚焦主题> 将 60-70% 的摘要预算分配给你的主题，并积极修剪其余内容。",
    "在第二次及以后的压缩中，压缩器会更新之前的摘要而不是从头开始。",
    "在网关会话重置之前，Hermes 会在后台自动将重要事实刷新到内存中。",
    "config.yaml 中的 network.force_ipv4: true 修复了 IPv6 损坏服务器上的挂起 — 猴子补丁 socket。",
    "终端工具注释常见的退出代码：grep 返回 1 = '未找到匹配项（不是错误）'。",
    "失败的前台终端命令使用指数退避（2s、4s、8s）自动重试最多 3 次。",
    "裸 sudo 命令会自动重写以从 .env 管道 SUDO_PASSWORD — 无需交互式提示。",
    "execute_code 有内置助手：json_parse() 用于宽容解析、shell_quote() 和带退避的 retry()。",
    "execute_code 的 7 个沙盒工具（web_search、terminal、read/write/search/patch）使用 RPC — 从不进入上下文。",
    "3 次以上读取同一文件区域会触发警告。4 次以上时会被硬阻止以防止循环。",
    "write_file 和 patch 检测文件自上次读取以来是否被外部修改，并警告陈旧性。",
    "V4A 补丁格式支持添加文件、删除文件和移动文件指令 — 不仅仅是更新。",
    "MCP 服务器可以通过采样回送 LLM 完成 — 代理成为服务器的工具。",
    "MCP 服务器发送 notifications/tools/list_changed 来触发自动工具重新注册，无需重启。",
    "带有 acp_command: 'claude' 的 delegate_task 可以从任何平台生成 Claude Code 作为子代理。",
    "委托有一个心跳线程 — 子活动传播到父级，防止网关超时。",
    "当提供程序返回 HTTP 402（需要付款）时，辅助客户端自动回退到下一个。",
    "agent.tool_use_enforcement 引导那些描述操作而不是调用工具的模型 — 对 GPT/Codex 自动启用。",
    "agent.restart_drain_timeout（默认 60 秒）让运行中的代理在网关重启生效前完成。",
    "agent.api_max_retries（默认 3）控制代理在错误浮出之前重试失败 API 调用的次数 — 降低它以实现快速回退。",
    "网关每个会话缓存 AIAgent 实例 — 销毁此缓存会破坏 Anthropic 提示缓存。",
    "任何网站都可以通过 /.well-known/skills/index.json 暴露技能 — 技能中心会自动发现它们。",
    "技能审计日志位于 ~/.hermes/skills/.hub/audit.log，跟踪每个安装和删除操作。",
    "陈旧的 git 工作树会自动清理：24-72 小时且未推送提交的会在启动时修剪。",
    "每个配置文件在 HERMES_HOME/home/ 获得自己的子进程 HOME — 隔离的 git、ssh、npm、gh 配置。",
    "HERMES_HOME_MODE 环境变量（八进制，例如 0701）为 Web 服务器遍历设置自定义目录权限。",
    "容器模式：在 HERMES_HOME 中放置 .container-mode，主机 CLI 自动执行到容器中。",
    "Ctrl+C 有 5 个优先级：取消录制 → 取消提示 → 取消选择器 → 中断代理 → 退出。",
    "代理运行期间的每次中断都会记录到 ~/.hermes/interrupt_debug.log，带有时间戳。",
    "BROWSER_CDP_URL 将浏览器工具连接到任何运行的 Chrome — 接受 WebSocket、HTTP 或 host:port。",
    "BROWSERBASE_ADVANCED_STEALTH=true 启用高级反检测，使用自定义 Chromium（Scale 计划）。",
    "CLI 在宽度小于 80 列的终端中自动切换到紧凑模式。",
    "快速命令支持两种类型：exec（直接运行 shell 命令）和 alias（重定向到另一个命令）。",
    "按任务委托模型：config 中的 delegation.model 和 delegation.provider 将子代理路由到更便宜的模型。",
    "delegation.reasoning_effort 独立控制子代理的思考深度。",
    "config.yaml 中的 display.platforms 允许按平台覆盖显示：{telegram: {tool_progress: all}}。",
    "config 中的 human_delay.mode 模拟人类打字速度 — 可配置 min_ms/max_ms 范围。",
    "配置版本迁移在加载时自动运行 — 新的配置键无需手动干预即可出现。",
    "GPT 和 Codex 模型获得关于工具规范和强制工具使用的特殊系统提示指导。",
    "Gemini 模型获得关于绝对路径、并行工具调用和非交互命令的定制指令。",
    "config.yaml 中的 context.engine 可以设置为插件名称，以使用替代的上下文管理策略。",
    "超过 8000 令牌的浏览器页面在返回给代理之前由辅助 LLM 自动摘要。",
    "压缩器做一个廉价的预传递：超过 200 个字符的工具输出在 LLM 运行之前被替换为占位符。",
    "当压缩失败时，进一步尝试会暂停 10 分钟，以避免 API 轰炸。",
    "长危险命令（>70 个字符）在批准提示中获得「查看」选项以先查看全文。",
    "音频级别可视化在语音录制期间根据麦克风 RMS 级别显示 ▁▂▃▄▅▆▇ 条。",
    "配置文件名不能与现有 PATH 二进制文件冲突 — 'hermes profile create ls' 会被拒绝。",
    "hermes profile create backup --clone-all 复制所有内容（配置、密钥、SOUL.md、记忆、技能、会话）。",
    "语音录制键可通过 config.yaml 中的 voice.record_key 配置 — 不仅是 Ctrl+B。",
    ".cursorrules 和 .cursor/rules/*.mdc 文件会自动检测并作为项目上下文加载。",
    "上下文文件支持 10 多种提示注入模式 — 不可见 Unicode、「忽略指令」、泄露尝试。",
    "GPT-5 和 Codex 在消息格式中使用「developer」角色而不是「system」。",
    "按任务辅助覆盖：config.yaml 中的 auxiliary.vision.provider、auxiliary.compression.model 等。",
    "辅助客户端将「main」视为提供程序别名 — 解析为你的实际主提供程序 + 模型。",
    "hermes claw migrate --dry-run 预览 OpenClaw 迁移而不写入任何内容。",
    "带有引号或转义空格的文件路径会自动处理 — 无需手动清理。",
    "斜杠命令永远不会触发大粘贴折叠 — 带有大参数的 /command 可以正常工作。",
    "在中断模式下，在代理执行期间键入的斜杠命令会绕过中断逻辑并立即运行。",
    "HERMES_DEV=1 绕过本地开发的容器模式检测。",
    "每个 MCP 服务器获得自己的工具集（mcp-servername），可通过 hermes tools 独立切换。",
    "配置中的 MCP ${ENV_VAR} 占位符在服务器生成时解析 — 包括来自 ~/.hermes/.env 的变量。",
    "来自可信仓库（NousResearch）的技能获得「trusted」安全级别；社区技能获得额外扫描。",
    "技能隔离区 ~/.hermes/skills/.hub/quarantine/ 保存待安全审查的技能。",

    # --- Advanced Slash Commands ---
    '/steer <prompt> 在下一个工具调用后注入一个提示 — 在任务中途引导方向而不中断。',
    '/goal <text> 设置一个持续的 Ralph 循环目标 — Hermes 自动一轮接一轮继续，直到判断完成。',
    '/snapshot create [label] 保存 Hermes 配置的完整状态快照；/snapshot restore <id> 稍后恢复。',
    '/copy [N] 将最后一个助手响应复制到剪贴板，或使用数字复制倒数第 N 个。',
    '/redraw 强制完整 UI 重绘，修复 tmux 调整大小或鼠标选择伪影后的终端漂移。',
    '/agents（别名 /tasks）显示当前会话中的活动代理和正在运行的后台任务。',
    '/footer 在最终回复上切换网关页脚，显示模型、工具计数和轮次计时。',
    '/busy queue|steer|interrupt 控制当 Hermes 工作时按 Enter 键的行为。',
    '/topic 在 Telegram 私信中启用用户管理的多会话主题模式 — /topic <id> 内联恢复过去的会话。',
    '/approve session|always 运行一个挂起的危险命令，使用你选择的信任范围；/deny 拒绝它。',
    '/restart 在清空活动运行后优雅地重启网关，然后在备份时 ping 请求者。',
    '/kanban boards switch <slug> 从聊天内部更改活动的多项目看板。',
    '/reload 将 ~/.hermes/.env 重新加载到运行会话中 — 无需重启即可获取新的 API 密钥。',

    # --- Cron (no-agent & scripts) ---
    '带有 no_agent=True 的 cronjob 按计划运行脚本并直接发送其标准输出 — 零令牌，零 LLM。',
    '空的 cron 脚本标准输出意味着静默滴答 — 不传递任何内容，完美适用于阈值看门狗。',
    'HERMES_CRON_MAX_PARALLEL（默认 4）限制每次滴答运行多少个 cron 任务，因此突发不会耗尽你的密钥。',

    # --- Gateway Hooks ---
    '网关钩子位于 ~/.hermes/hooks/<name>/ 下，带有 HOOK.yaml + handler.py — 处理程序必须命名为 `handle`。',
    '钩子事件包括 gateway:startup、session:start、agent:step 和 command:* 通配符订阅。',
    '放置一个 ~/.hermes/BOOT.md 清单，gateway:startup 钩子会在每次启动时将其作为一次性代理运行。',

    # --- Curator ---
    'hermes curator run --dry-run 预览策展人将存档或合并的内容，而不改变任何内容。',
    'hermes curator pin <skill> 硬隔离一个技能，防止自动归档和代理的 skill_manage 工具。',
    'hermes curator rollback 从预运行快照恢复技能 — 备份位于 skills/.curator_backups/ 下。',

    # --- Credential Pools & Routing ---
    'hermes auth reset <provider> 清除凭据池上的所有冷却和耗尽标志。',
    'credential_pool_strategies.<provider>: round_robin 均匀循环密钥，而不是默认的 fill_first。',
    '每个工具的 use_gateway: true 通过你的 Nous 订阅路由 web、image、tts 或 browser — 无需额外密钥。',
    'provider_routing.data_collection: deny 在 OpenRouter 上排除存储数据的提供程序。',
    'provider_routing.require_parameters: true 仅路由到支持请求中每个参数的提供程序。',

    # --- TUI & Dashboard ---
    'HERMES_TUI_RESUME=1 在启动时自动重新附加到最近的 TUI 会话 — 在 SSH 断开后很方便。',
    'HERMES_TUI_THEME=light|dark|<hex> 在未设置 COLORFGBG 的终端上强制 TUI 主题。',
    'TUI 中的 Ctrl+G 或 Ctrl+X Ctrl+E 在 $EDITOR 中打开输入缓冲区以进行长多行提示。',
    'TUI 内联渲染 LaTeX — $E=mc^2$ 变成 Unicode 数学而不是原始 TeX。',
    'hermes dashboard 在 127.0.0.1:9119 启动本地 Web UI — 零数据离开本地主机。',
    'hermes dashboard --tui 通过 xterm.js 和 WebSocket PTY 在你的浏览器中嵌入完整的 Hermes TUI。',
    '在 ~/.hermes/dashboard-themes/ 中放置一个带有两种调色板颜色的 YAML 来重新设计整个仪表板。',
    '仪表板插件是即插即用的：manifest.json + JS 包在 ~/.hermes/dashboard-plugins/ 中 — 无需 npm 构建。',
    '仪表板主题中的 layoutVariant: cockpit 添加一个 260px 的左导轨，插件可以通过侧栏槽填充。',

    # --- Env Vars & Config Gates ---
    "display.tool_progress_command: true 在消息平台上暴露 /verbose；默认情况下它只适用于 CLI。",
    'HERMES_BACKGROUND_NOTIFICATIONS=result 仅在后台任务完成时 ping（而不是 all/error/off）。',
    'HERMES_WRITE_SAFE_ROOT 限制 write_file 和 patch 只能写入某个目录前缀；外部写入需要批准。',
    'HERMES_IGNORE_RULES 跳过 AGENTS.md、SOUL.md、.cursorrules、记忆和预加载技能的自动注入。',
    'HERMES_ACCEPT_HOOKS 自动批准 config.yaml 中声明的未见过的 shell 钩子，而无需 TTY 提示。',
    'auxiliary.goal_judge.model 将 /goal 判断器路由到一个便宜的快速模型，使循环成本接近零。',
    '检查点跳过超过 50,000 个文件的目录，以避免在大型 monorepo 上进行缓慢的 git 操作。',

    # --- TTS ---
    'tts.provider: piper 在 CPU 上运行 44 种语言的本地 TTS — 语音自动下载到 ~/.hermes/cache/piper-voices/。',
    'tts.providers.<name>.type: command 连接任何带有 {input_path} 和 {output_path} 占位符的 CLI TTS 引擎。',

    # --- API Server & Proxy ---
    'API_SERVER_ENABLED=true 在网关旁边运行一个与 OpenAI 兼容的端点，用于 Open WebUI 和 LibreChat。',
    'GATEWAY_PROXY_URL 运行分离设置：本地平台 I/O，代理工作委托给远程 API 服务器。',

    # --- Platform-specific ---
    'MATRIX_DEVICE_ID 固定稳定的 E2EE 设备 ID — 没有它，密钥每次启动都会轮换，历史解密会中断。',
    'TELEGRAM_WEBHOOK_SECRET 在设置 TELEGRAM_WEBHOOK_URL 时是必需的 — 使用 openssl rand -hex 32 生成。',

    # --- Batch ---
    "batch_runner.py --resume 通过文本内容匹配完成的提示，因此数据集重新排序不会重新运行已完成的工作。",

    # --- Less-Known Slash Commands ---
    '/new 在原地启动新会话（别名 /reset）— 新会话 ID，干净的历史，CLI 保持打开。',
    '/clear 清除终端屏幕并启动新会话 — 一个快捷键用于视觉重置。',
    '/history 在不离开 CLI 的情况下内联打印当前对话 — 对于快速重新阅读很有用。',
    '/save 将当前对话写入磁盘而不结束会话。',
    '/status 一目了然地显示会话信息：ID、标题、模型、令牌使用情况和已用时间。',
    '/image <path> 为你的下一个提示附加本地图像文件，无需粘贴或拖放。',
    '/platforms 直接从聊天内部显示网关和消息平台连接状态。',
    '/commands 分页显示完整的斜杠命令 + 已安装技能列表 — 在没有 Tab 补全的平台上很有用。',
    '/toolsets 列出每个可用的工具集，以便你知道 -t/--toolsets 接受什么。',
    '/gquota 显示 Google Gemini Code Assist 配额使用情况，在该提供程序处于活动状态时带有进度条。',
    '/voice tts 切换纯 TTS 模式 — 代理大声回复，但你仍然可以键入提示。',
    '/reload-skills 重新扫描 ~/.hermes/skills/，使即插即用技能无需重启会话即可出现。',
    '/indicator kaomoji|emoji|unicode|ascii 选择在代理运行期间显示的 TUI 忙碌指示器样式。',
    '/debug 上传支持包（系统信息 + 日志）并返回可共享的链接 — 也可以在聊天中使用。',

    # --- CLI Subcommands & Flags ---
    'hermes -z "<prompt>" 是最纯粹的一次性：标准输出上的最终答案，没有其他内容 — 非常适合在脚本中管道传输。',
    'hermes chat --pass-session-id 将会话 ID 注入到系统提示中，以便代理可以自我引用它。',
    'hermes chat --image path/to/pic.png 将本地图像附加到单个 -q 查询，无需单独的上传步骤。',
    'hermes chat --ignore-user-config 跳过 ~/.hermes/config.yaml — 可重现的错误报告和 CI 运行。',
    "hermes chat --source tool 标记程序化聊天，以便它们不会使 hermes sessions 列表混乱。",
    'hermes dump --show-keys 包含经过编辑的 API 密钥指纹，用于更深入的支持调试。',
    'hermes sessions rename <ID> "new title" 重命名任何过去的会话；hermes sessions delete <ID> 删除一个。',
    'hermes import 恢复由 sessions export 或 profile export 生成的会话导出或配置文件归档。',
    'hermes fallback 交互式管理 fallback_model 链 — 无需手动编辑 config.yaml。',
    'hermes pairing 轮换 DM 配对令牌 — 轮换后第一个发消息的人可以访问机器人。',
    'hermes setup 在一个交互式流程中引导首次用户完成提供程序、密钥和平台连接。',
    'hermes status --deep 对每个组件运行完整的健康扫描；普通 hermes status 是快速视图。',

    # --- Agent Behavior Env Vars ---
    'HERMES_AGENT_TIMEOUT=0 禁用正在运行的代理的网关不活动终止 — 用于长时间研究运行。',
    'HERMES_ENABLE_PROJECT_PLUGINS=1 从 ./.hermes/plugins/ 自动加载仓库本地插件 — 设计上受信任门控。',
    "HERMES_DISABLE_FILE_STATE_GUARD=1 关闭 patch 和 write_file 上的「自你读取以来文件已更改」保护。",
    'HERMES_ALLOW_PRIVATE_URLS=true 让 web 工具访问 localhost 和私有网络 — 在网关模式下默认关闭。',
    'HERMES_OPTIONAL_SKILLS=name1,name2 在每个配置文件首次运行时自动安装额外的可选目录技能。',
    'HERMES_BUNDLED_SKILLS 指向自定义的捆绑技能树 — 由 Homebrew 和 Nix 打包使用。',
    'HERMES_DUMP_REQUEST_STDOUT=1 将每个 API 请求负载转储到标准输出而不是日志文件。',
    'HERMES_OAUTH_TRACE=1 记录经过编辑的 OAuth 令牌交换和刷新尝试以调试提供程序认证。',
    'HERMES_STREAM_RETRIES（默认 3）控制在瞬时网络错误上的流中重新连接尝试。',

    # --- Gateway Behavior Env Vars ---
    'HERMES_GATEWAY_BUSY_ACK_ENABLED=false 在用户向忙碌的代理发消息时消音 ⚡/⏳/⏩ 确认消息。',
    'HERMES_AGENT_NOTIFY_INTERVAL（默认 180 秒）设置网关在长轮次上 ping 进度的频率。',
    'HERMES_RESTART_DRAIN_TIMEOUT（默认 900 秒）限制 /restart 在强制终止之前等待正在运行的任务的时间。',
    'HERMES_CHECKPOINT_TIMEOUT（默认 30 秒）限制文件系统检查点创建 — 在大型 monorepo 上提高它。',

    # --- Auxiliary Tasks & Image Generation ---
    'config.yaml 中的 image_gen.model 选择 FAL 模型：flux-2/klein、gpt-image-2、nano-banana-pro 等。',
    'image_gen.provider 通过插件（OpenAI Images、Codex、FAL）路由图像生成而不是默认值。',
    'AUXILIARY_VISION_BASE_URL + AUXILIARY_VISION_API_KEY 将视觉分析指向任何与 OpenAI 兼容的端点。',
    'auxiliary.session_search.max_concurrency 限制并行摘要的匹配会话数量（默认 3）。',
    'auxiliary.session_search.extra_body 在摘要调用上转发提供程序特定的 OpenAI 兼容字段。',

    # --- Security ---
    'security.tirith_fail_open: false 使 Hermes 在 tirith 扫描器本身出错时阻止命令。',
    'TIRITH_FAIL_OPEN 环境变量覆盖 tirith_fail_open 配置 — 无需编辑 config.yaml 的快速切换。',

    # --- Sessions & Source Tags ---
    '--source tool chats are excluded from hermes sessions list by default — set --source explicitly to see them.',
    '会话 ID 带有时间戳前缀（20250305_091523_abcd），因此排序在 ls 和 jq 中自然工作。',

    # --- Misc ---
    'API_SERVER_MODEL_NAME 在 /v1/models 上自定义模型名称 — 对于多配置文件 Open WebUI 设置至关重要。',
    '仪表板插件从 /dashboard-plugins/<name>/ 提供 — 将文件放入 ~/.hermes/dashboard-plugins/。',
]


def get_random_tip(exclude_recent: int = 0) -> str:
    """Return a random tip string.

    Args:
        exclude_recent: not used currently; reserved for future
            deduplication across sessions.
    """
    return random.choice(TIPS)


