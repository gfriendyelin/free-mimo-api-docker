# Free MiMo API 中文使用文档

把小米 **MiMo Studio** 包装成 **OpenAI 兼容接口**，并自带一个网页聊天面板。
不需要小米官方 API Key，只需要一个已登录 MiMo Studio 的浏览器 Cookie。

- 网页面板：`http://服务器IP:8787/`
- API 地址：`http://服务器IP:8787/v1`
- 健康检查：`http://服务器IP:8787/health`

> 说明：请求会消耗你自己的 MiMo 账号额度，本项目不绕过任何限制，请仅用于学习和个人使用。

---

## 目录

1. [功能一览](#1-功能一览)
2. [最快上手：Docker 部署](#2-最快上手docker-部署)
3. [用 GitHub 自动构建镜像](#3-用-github-自动构建镜像)
4. [不用 Docker：本地运行](#4-不用-docker本地运行)
5. [获取 Cookie](#5-获取-cookie)
6. [网页面板使用说明](#6-网页面板使用说明)
7. [API 使用说明](#7-api-使用说明)
8. [配置项大全](#8-配置项大全)
9. [常见问题](#9-常见问题)
10. [安全建议](#10-安全建议)
11. [目录结构](#11-目录结构)

---

## 1. 功能一览

| 功能 | 说明 |
|---|---|
| OpenAI 兼容接口 | `/v1/chat/completions`，支持流式和非流式 |
| Responses API | `/v1/responses`，兼容新版 OpenAI SDK |
| 模型列表 | `/v1/models`、`/v1/models/{id}` |
| 网页面板 | 聊天、流式输出、深度思考、模型切换、参数调节，无需额外安装 |
| 工具调用 | 支持 OpenAI `tools`，自动解析 MiMo 返回的工具调用 |
| 会话保持 | 一个聊天会话复用一个 MiMo 对话，多轮上下文不丢 |
| Cookie 登录 | 面板粘贴 Cookie 立即生效；桌面环境也可一键调用登录脚本 |
| 多平台镜像 | GitHub Actions 自动构建 `linux/amd64` 和 `linux/arm64` 镜像 |

---

## 2. 最快上手：Docker 部署

下面以「服务器上已经拿到镜像地址」为前提。如果还没有镜像，先看第 3 节。

### 2.1 准备一个目录

```bash
mkdir -p ~/free-mimo-api
cd ~/free-mimo-api
```

把仓库里的这两个文件放进来：

- `docker-compose.yml`
- `.env.example`（复制成 `.env`）

### 2.2 生成访问密钥

```bash
openssl rand -hex 32
```

把输出填到 `.env` 的 `API_KEY=` 后面。这个密钥用于访问 API 和网页面板，**不要留空**。

### 2.3 改镜像地址

编辑 `.env`，把 `MIMO_IMAGE` 改成你自己的镜像：

```ini
MIMO_IMAGE=ghcr.io/你的GitHub用户名/free-mimo-api:latest
```

### 2.4 准备 Cookie

**不用提前准备 `cookies.json`。** 启动后打开网页面板，点左侧「粘贴 Cookie」，把浏览器里的 Cookie 粘进去即可，推荐这种方式。

如果你更喜欢文件方式，把 `cookies.json` 放到 `./data/` 目录，容器会读取 `/app/data/cookies.json`。

### 2.5 启动

```bash
mkdir -p data
docker compose up -d
docker compose logs -f
```

看到类似下面的日志就成功了：

```
Free MiMo API  |  OpenAI-compatible agent proxy
listen   : http://0.0.0.0:8787
cookie   : loaded
```

首次启动时 `cookie` 可能显示 `MISSING`，打开面板粘贴 Cookie 后会立即变成 `loaded`，不需要重启。

浏览器打开：

```
http://服务器IP:8787/
```

### 2.6 不用 compose：一条 docker run

先创建一个可写目录，然后直接执行：

```bash
mkdir -p data
docker run -d --name free-mimo-api --restart unless-stopped -p 8787:8787 -e HOST=0.0.0.0 -e API_KEY=你的密钥 -e MIMO_COOKIE_FILE=/app/data/cookies.json -v "$PWD/data:/app/data" ghcr.io/gfriendyelin/free-mimo-api-docker:latest
```

启动后打开面板，点「粘贴 Cookie」即可；也可以把 `cookies.json` 放进 `data/` 目录。

为了方便阅读，也可以写成多行：

```bash
docker run -d \
  --name free-mimo-api \
  --restart unless-stopped \
  -p 8787:8787 \
  -e HOST=0.0.0.0 \
  -e API_KEY=你的密钥 \
  -e MIMO_COOKIE_FILE=/app/data/cookies.json \
  -v "$PWD/data:/app/data" \
  ghcr.io/gfriendyelin/free-mimo-api-docker:latest
```

Windows PowerShell 使用这个版本（注意路径写法）：

```powershell
docker run -d --name free-mimo-api --restart unless-stopped -p 8787:8787 -e HOST=0.0.0.0 -e API_KEY=你的密钥 -e MIMO_COOKIE_FILE=/app/data/cookies.json -v "${PWD}\data:/app/data" ghcr.io/gfriendyelin/free-mimo-api-docker:latest
```

查看日志、停止和删除：

```bash
docker logs -f free-mimo-api
docker stop free-mimo-api && docker rm free-mimo-api
```

升级镜像就是重新拉取后重建容器：

```bash
docker pull ghcr.io/gfriendyelin/free-mimo-api-docker:latest
docker stop free-mimo-api && docker rm free-mimo-api
# 再执行上面的 docker run
```

> 如果你 Fork 后用自己的仓库构建，把镜像地址换成 `ghcr.io/你的用户名/仓库名:latest`。
> 想改默认模型、联网搜索等，在命令里继续加 `-e MIMO_MODEL=mimo-v2.6-pro`、`-e MIMO_WEB_SEARCH=1` 即可。

### 2.7 升级（compose 方式）

```bash
docker compose pull
docker compose up -d
```

---

## 3. 用 GitHub 自动构建镜像

仓库已经内置工作流：`.github/workflows/docker-publish.yml`。
推送到 GitHub 后会自动构建并推送到 **GitHub Container Registry（GHCR）**。

### 3.1 上传代码

如果还没有仓库，先建一个空仓库，然后：

```bash
git init
git add .
git commit -m "Free MiMo API with web panel"
git branch -M main
git remote add origin https://github.com/你的用户名/free-mimo-api.git
git push -u origin main
```

### 3.2 打开 Actions 权限

进入仓库：`Settings` → `Actions` → `General` → `Workflow permissions`

选择 **Read and write permissions**，保存。

### 3.3 触发构建

以下任意一种方式都会触发：

- 推送到 `main` 或 `master`
- 推送 `v*` 标签，例如 `git tag v1.0.0 && git push origin v1.0.0`
- 手动：仓库 `Actions` → `Build and Push Docker Image` → `Run workflow`

构建完成后，镜像地址是：

```
ghcr.io/你的用户名/仓库名:latest
```

标签规则：

- 默认分支 → `latest`
- 分支 → 分支名
- `v1.2.3` → `1.2.3`、`1.2`、`latest`
- 每次提交 → `sha-xxxxxxx`

### 3.4 公开镜像（重要）

GHCR 的包默认是 **Private**。两种处理方式：

**方式 A：改成公开（推荐）**

GitHub 个人主页 → `Packages` → 找到这个包 → `Package settings` → `Change visibility` → `Public`。

**方式 B：服务器登录 GHCR**

创建一个带 `read:packages` 权限的 GitHub Token（PAT），然后：

```bash
echo 你的PAT | docker login ghcr.io -u 你的用户名 --password-stdin
```

否则 `docker compose pull` 会报 `denied`。

---

## 4. 不用 Docker：本地运行

适合 Windows / macOS 桌面，或者想用面板一键登录的场景。

```bash
pip install -r requirements.txt
playwright install chromium

python scripts/login_capture.py   # 登录一次，生成 cookies.json
cp config.example.json config.json  # Windows: copy config.example.json config.json

python -m mimo_api
```

打开 `http://127.0.0.1:8787/`。

Windows 也可以双击 `start.bat`。

> 只用 API、不做浏览器登录时，可以不装 Playwright 的 Chromium。

---

## 5. 获取 Cookie

### 方式一：面板粘贴（Docker / 无桌面推荐）

1. 在自己的电脑上打开 `https://mimo.mi.com/studio` 并登录小米账号
2. 按 `F12` → Network → 刷新页面 → 点一个 `open-apis` 请求 → Headers → Request Headers → 找到 `Cookie` → 复制冒号后面的整段值
3. 打开你的网页面板 → 点左侧「粘贴 Cookie」→ 粘贴 → 保存

保存后立即生效，不需要重启容器，也不需要挂载任何文件。Cookie 会写到容器里的 `/app/data/cookies.json`（对应宿主机 `./data/`）。

**粘贴格式（重点）**

粘贴的是 HTTP 请求头里的 `Cookie` **完整值**（最推荐），不是单独一个 token。也支持浏览器插件导出的 JSON 数组。格式如下：

```text
mimo-mi-st_serviceToken=kO-ojkPFakcOnCZCZHQ0Jq-...; userId=123456789; mimo-mi-st_slh=...; mimo-mi-st_ph=...
```

规则：

- 多个 Cookie 用 `; ` 分隔，每个都是 `name=value`
- 可以带 `Cookie:` 前缀，程序会自动去掉
- 不要加引号，不要换行
- 新域名（`mimo.mi.com`）下通常必须同时包含 `mimo-mi-st_serviceToken`、`mimo-mi-st_slh`、`mimo-mi-st_ph` 和 `userId`；`slh`、`ph` 也是登录校验的一部分，**不要删**
- 旧域名才使用 `xiaomichatbot_serviceToken` 等名称；新旧域名的 Cookie 不通用
- 最稳妥的做法：复制请求头里的**整段 Cookie**，不要只挑一个名字
- 也支持浏览器插件导出的 JSON 数组，但最稳的是直接复制请求头里的整段 Cookie

如果你只粘贴了一串 `eyJ...` 这样的 token 值，保存会报「格式不对」，因为它缺少 `name=`。

#### 手机 Via 浏览器（可选）

仓库自带脚本 `scripts/via_cookie.user.js`：

1. Via → 设置 → 高级 → 用户脚本 → 添加脚本，粘贴脚本内容并保存
2. 打开 `https://mimo.mi.com/studio` 并登录
3. 点右下角「获取 MiMo Cookie」→「复制 Cookie」
4. 回到网页面板，点「粘贴 Cookie」→ 保存

注意：如果脚本提示缺少 `mimo-mi-st_serviceToken`，说明它是 HttpOnly，Via 的页面脚本读不到。请改用桌面浏览器 DevTools → Network → 复制 Cookie 头，或使用支持 Cookie-Editor 扩展的浏览器。

### 方式二：本地脚本（需要桌面）

```bash
python scripts/login_capture.py
```

会弹出一个 Chromium 窗口：

1. 用小米账号登录 MiMo Studio
2. 脚本检测到登录成功后自动关闭
3. 生成 `cookies.json` 和 `cookies.txt`

把 `cookies.json` 放进服务器的 `./data/` 目录即可。

### 方式三：网页面板「登录 MiMo」按钮（需要桌面）

打开面板 → 点左侧「登录 MiMo」→ 弹窗显示实时日志 → 在服务器**本机**弹出的浏览器里登录。
成功后 Cookie 自动写入并立即生效，不用重启。

注意：**Docker / 无桌面环境不能用这个按钮**，因为容器里弹不出浏览器。容器部署请用方式一。

### 方式四：从浏览器导出

在已登录 MiMo Studio 的浏览器里导出 Cookie，保存为 `cookies.json`。
支持三种格式：

- 浏览器插件导出的 JSON：`[{"name": "...", "value": "..."}]`
- Netscape 格式 `cookies.txt`
- 直接粘贴的 `Cookie:` 请求头字符串

关键 Cookie（新域名 `mimo.mi.com`）：

| Cookie | 作用 |
|---|---|
| `mimo-mi-st_serviceToken` | 登录会话 token |
| `mimo-mi-st_slh` | 会话校验，必须一起复制 |
| `mimo-mi-st_ph` | 会话校验，必须一起复制 |
| `userId` | 账号 ID |

旧域名使用的是 `xiaomichatbot_serviceToken`、`xiaomichatbot_ph` 等名称；新旧域名的 Cookie 不通用。

Cookie 会过期。接口返回 `401` 时，重新登录后在面板再粘贴一次即可，不需要重启容器。

---

## 6. 网页面板使用说明

### 6.1 左侧状态卡

- 绿点 + 「Cookie 已加载」：可以正常聊天
- 红点 + 「Cookie 缺失」：需要粘贴 Cookie，或在 `data/` 里放 `cookies.json`
- 下方显示上游地址和版本号

### 6.2 模型

下拉框来自 `/v1/models`，可随时切换。常用：

- `mimo-v2.6-flash`：速度快，日常默认
- `mimo-v2.6-pro`：能力更强
- `mimo-v2.6-pro-ultraspeed-studio`：极速版，强制关闭联网搜索

### 6.3 深度思考

打开后请求里会带 `enable_thinking: true`。
回复上方的「深度思考」区域会显示模型的思考过程，生成时自动展开，完成后可手动展开查看。

### 6.4 联网搜索

三档：关闭 / 自动 / 开启。对应接口的 `web_search` 0 / 1 / 2。

### 6.5 高级参数

点开「高级参数」可以设置：

| 参数 | 范围 | 说明 |
|---|---|---|
| 温度 temperature | 0 ~ 1 | 越大越发散，越小越稳定；留空用默认 |
| Top P | 0 ~ 1 | 采样范围；留空用默认 |
| 最大输出 tokens | 正整数 | 限制单次回答长度；留空由上游决定 |
| 流式输出 | 开 / 关 | 关闭后等完整回答再显示，适合复制长文 |

### 6.6 系统提示词

对当前对话持续生效。比如：

```
你是一个简洁的中文技术助手，回答尽量给可运行的代码。
```

### 6.7 访问密钥

服务端设置了 `API_KEY` 时，在这里填一次即可，浏览器会记住。
不填会提示 `Missing Authorization header`。

### 6.8 对话操作

- 「＋ 新对话」/「清空对话」：开始新会话
- 发送中显示「停止」：中断生成
- 每条回答右下角「复制」：复制全文
- 对话保存在浏览器本地，刷新不丢
- 手机访问会自动变成抽屉式侧边栏

### 6.9 截断提示

如果上游因长度限制截断回答，消息下方会显示「回答可能被截断」。
可以在配置里开启 `MIMO_AUTO_CONTINUE=true` 让服务尝试续写。

---

## 7. API 使用说明

任何 OpenAI 兼容客户端都可以用。API Key 填 `.env` 里的 `API_KEY`。

### 7.1 端点

| 方法 | 路径 | 说明 |
|---|---|---|
| `GET` | `/` 或 `/ui` | 网页面板 |
| `GET` | `/health` | 健康检查 |
| `GET` | `/docs` | 自动生成的接口文档 |
| `GET` | `/v1/models` | 模型列表 |
| `POST` | `/v1/chat/completions` | 聊天（流式 / 非流式 / 工具） |
| `POST` | `/v1/responses` | Responses API 兼容层 |
| `POST` | `/api/login/start` | 启动登录脚本（需要 API Key） |
| `GET` | `/api/login/status` | 查询登录日志与状态（需要 API Key） |
| `POST` | `/api/cookie` | 粘贴 Cookie 并立即生效（需要 API Key） |

### 7.2 非流式

```bash
curl http://127.0.0.1:8787/v1/chat/completions \
  -H "Authorization: Bearer 你的API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "mimo-v2.6-flash",
    "messages": [{"role": "user", "content": "你好"}]
  }'
```

### 7.3 流式

```bash
curl -N http://127.0.0.1:8787/v1/chat/completions \
  -H "Authorization: Bearer 你的API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "mimo-v2.6-flash",
    "stream": true,
    "messages": [{"role": "user", "content": "数到 3"}]
  }'
```

### 7.4 工具调用

```bash
curl -N http://127.0.0.1:8787/v1/chat/completions \
  -H "Authorization: Bearer 你的API_KEY" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "mimo-v2.6-pro",
    "stream": true,
    "messages": [{"role": "user", "content": "读取 main.py"}],
    "tools": [{
      "type": "function",
      "function": {
        "name": "read_file",
        "description": "读取文件",
        "parameters": {
          "type": "object",
          "properties": {"path": {"type": "string"}},
          "required": ["path"]
        }
      }
    }]
  }'
```

返回里会出现 OpenAI 格式的 `tool_calls`，`finish_reason` 为 `tool_calls`。

### 7.5 Python SDK

```python
from openai import OpenAI

client = OpenAI(
    base_url="http://127.0.0.1:8787/v1",
    api_key="你的API_KEY",
)

response = client.chat.completions.create(
    model="mimo-v2.6-flash",
    messages=[{"role": "user", "content": "你好"}],
    stream=True,
)

for chunk in response:
    print(chunk.choices[0].delta.content or "", end="", flush=True)
```

### 7.6 客户端配置

**OpenCode**（`opencode.json`）：

```json
{
  "provider": {
    "mimo": {
      "npm": "@ai-sdk/openai-compatible",
      "name": "Free MiMo",
      "options": {
        "baseURL": "http://127.0.0.1:8787/v1",
        "apiKey": "你的API_KEY"
      },
      "models": {
        "mimo-v2.6-flash": { "name": "MiMo V2.6 Flash" },
        "mimo-v2.6-pro": { "name": "MiMo V2.6 Pro" }
      }
    }
  }
}
```

**Cline / Roo Code / Continue**：

- Provider：OpenAI Compatible
- Base URL：`http://127.0.0.1:8787/v1`
- API Key：`.env` 里的 `API_KEY`
- Model：`mimo-v2.6-flash` 或 `mimo-v2.6-pro`

### 7.7 单次请求参数

```json
{
  "model": "mimo-v2.6-pro",
  "stream": true,
  "temperature": 0.7,
  "top_p": 0.9,
  "max_tokens": 2048,
  "reasoning_effort": "none",
  "mimo": {
    "enable_thinking": false,
    "web_search": 1
  }
}
```

- `temperature` / `top_p`：0 ~ 1
- `max_tokens`：正整数，上游可能忽略
- `reasoning_effort`：`none` / `off` / `minimal` 表示跳过思考
- `mimo.enable_thinking`：覆盖本次请求的思考开关
- `mimo.web_search`：`0` / `1` / `2`，或 `disabled` / `auto` / `enabled`
- `tool_choice`：`none` 移除工具；传函数名只保留该工具

---

## 8. 配置项大全

配置优先级：**默认值 → config.json → 环境变量**。
Docker 部署建议直接用环境变量，改完 `docker compose up -d` 生效。

### 8.1 常用配置

| 环境变量 | 默认值 | 说明 |
|---|---|---|
| `HOST` | `127.0.0.1` | 监听地址，容器里用 `0.0.0.0` |
| `PORT` | `8787` | 监听端口 |
| `API_KEY` | 空 | 访问密钥；对外服务必须设置 |
| `ALLOW_UNAUTHENTICATED` | `false` | 允许无密钥访问（不建议公网使用） |
| `MIMO_COOKIE_FILE` | `cookies.json` | Cookie 文件路径；Docker 默认为 `/app/data/cookies.json` |
| `MIMO_COOKIE` | 空 | 直接给 Cookie 字符串，优先级高于文件 |
| `MIMO_MODEL` | `mimo-v2.6-flash` | 默认模型 |
| `MIMO_ENABLE_THINKING` | `true` | 默认开启深度思考 |
| `MIMO_WEB_SEARCH` | `0` | `0` 关 / `1` 自动 / `2` 开 |
| `MIMO_REACT_MODE` | `false` | `true` 强制走 `/react/chat`（v3） |
| `MIMO_REQUEST_TIMEOUT` | `300` | 上游超时秒数 |
| `MIMO_MAX_CONCURRENT_REQUESTS` | `1` | 同时请求上游的数量，MiMo 单 Cookie 建议 1 |

### 8.2 进阶配置

| 环境变量 | 默认值 | 说明 |
|---|---|---|
| `MIMO_BASE_URL` | `https://mimo.mi.com/studio` | 上游地址；旧域名仍可用时也可显式改成旧地址 |
| `MIMO_MAX_QUERY_CHARS` | `100000` | 单次内联消息上限（v3 实测 102400） |
| `MIMO_FASTCHAT_MAX_QUERY_CHARS` | `48000` | UltraSpeed 内联上限（实测 49152） |
| `MIMO_UPLOAD_CONTEXT` | `true` | 历史/工具结果上传为文本文件 |
| `MIMO_INLINE_QUERY_CHARS` | `100000` | 内联消息上限 |
| `MIMO_MAX_CONTEXT_CHARS` | `2000000` | 上下文总字符上限 |
| `MIMO_CHUNK_SIZE_CHARS` | `50000` | 上下文分片大小 |
| `MIMO_MAX_CONTEXT_FILES` | `20` | 最多上传文件数（站点允许 50） |
| `MIMO_PROGRESS_BATCHING` | `true` | 超过文件数时分批发送 |
| `MIMO_CONTEXT_FILE_NAME` | `context.txt` | 上下文文件名 |
| `MIMO_MAX_TOOL_RESULT_CHARS` | `100000` | 单个工具结果上限 |
| `MIMO_TOOL_REMINDER` | `true` | 在最后一轮追加工具提醒 |
| `MIMO_SYSTEM_AS_FILE` | `false` | 被内容审核拦截时把系统提示移入文件重试 |
| `MIMO_DEBUG_REQUESTS` | `false` | 记录请求头到 `.debug_requests.log` |
| `MIMO_RESPONSES_INSTRUCTIONS_AS_USER` | `false` | `/v1/responses` 的 instructions 并入用户消息 |
| `MIMO_CLEANUP_CONVERSATIONS` | `true` | 自动清理过期/空对话 |
| `MIMO_SESSION_CONVERSATIONS` | `true` | 一个聊天会话复用一个 MiMo 对话 |
| `MIMO_SESSION_TTL_MINUTES` | `120` | 会话空闲过期时间 |
| `MIMO_RATE_LIMIT_PER_MINUTE` | `0` | 每分钟上游请求上限，`0` 不限 |
| `MIMO_AUTO_CONTINUE` | `false` | 回答被截断时自动续写 |
| `MIMO_MAX_CONTINUATIONS` | `2` | 最多续写次数 |
| `MIMO_INCLUDE_REASONING` | `true` | 非流式响应包含 `reasoning_content` |
| `MIMO_EMIT_REASONING_STREAM` | `true` | 流式响应输出思考内容 |
| `MIMO_EMIT_REASONING_ALIAS` | `true` | 同时输出 `reasoning` 字段 |
| `MIMO_CONNECT_TIMEOUT` | `20` | 连接超时秒数 |
| `MIMO_MAX_RETRIES` | `2` | 网络错误 / 429 / 5xx 重试次数 |
| `MIMO_PROXY` | 空 | 上游 HTTP 代理 |

### 8.3 config.json

需要更细的控制时，可以复制 `config.example.json` 为 `config.json`，键名与环境变量对应（小写），例如：

```json
{
  "default_model": "mimo-v2.6-pro",
  "enable_thinking": true,
  "web_search_status": 1,
  "session_ttl_minutes": 240
}
```

Docker 里想用 `config.json`，在 `docker-compose.yml` 中取消这一行的注释：

```yaml
- ./config.json:/app/config.json:ro
```

---

## 9. 常见问题

### 9.1 面板打不开 / 连接被拒绝

- 确认容器在运行：`docker compose ps`
- 确认端口映射是 `8787:8787`
- 云服务器检查安全组 / 防火墙是否放行 8787
- 看日志：`docker compose logs -f`

### 9.2 面板显示「Cookie 缺失」或接口 401

Cookie 没有或已过期：

1. 优先用面板左侧「粘贴 Cookie」：重新登录后复制新的 Cookie 头粘进去，保存后立即生效
2. 或者本地运行 `python scripts/login_capture.py`，把新的 `cookies.json` 放进服务器的 `./data/` 目录
3. 不需要重启容器

### 9.2.1 旧域名 302 到 `mimo.mi.com/studio`

MiMo 已经把上游迁到新域名。先确认：

```bash
curl -sS -o /dev/null -w '%{http_code} %{redirect_url}\n' https://aistudio.xiaomimimo.com/open-apis/user/mi/get
```

如果返回 `302 ...mimo.mi.com/studio...`，说明必须用新域名。本项目默认已经是 `https://mimo.mi.com/studio`；如果你手动设置过 `MIMO_BASE_URL`，改成新域名。旧域名抓到的 Cookie 不能直接复用，请在新域名重新登录后粘贴。

### 9.2.2 已经复制了 `mimo-mi-st_serviceToken`，还是 401

`mimo-mi-st_*` 是新域名的 Cookie，格式没问题。先排除容器还在用旧镜像 / 旧地址：

```bash
docker compose pull
docker compose up -d
docker exec free-mimo-api env | grep MIMO_BASE_URL
```

`MIMO_BASE_URL` 应该是 `https://mimo.mi.com/studio`（没打印也可以，新版默认就是它）。如果显示 `aistudio.xiaomimimo.com`，改掉 `.env` 里的 `MIMO_BASE_URL` 再重启。

然后在服务器上用同一段 Cookie 直接验证：

```bash
curl -sS 'https://mimo.mi.com/studio/open-apis/user/mi/get' \
  -H 'Cookie: 你的完整Cookie' \
  -H 'Origin: https://mimo.mi.com' \
  -H 'Referer: https://mimo.mi.com/studio/'
```

- 返回 `{"code":0,...}`：Cookie 没问题，检查容器地址/镜像。
- 返回 `401`：Cookie 本身无效、过期或被截断，重新登录后完整复制，尤其不要漏掉 `mimo-mi-st_slh` 和 `mimo-mi-st_ph`。

### 9.3 API 返回 `Missing Authorization header`

请求头没带密钥。加上：

```
Authorization: Bearer 你的API_KEY
```

网页面板则是在左侧「访问密钥」里填写。

### 9.4 `docker compose up` 报 `API_KEY` 未设置

`.env` 里没有填 `API_KEY`。先执行 `openssl rand -hex 32` 生成一个填进去。

### 9.5 `docker compose pull` 报 `denied`

镜像是 Private，或没登录 GHCR：

- 把 GHCR 包改成 Public，或
- 服务器执行 `docker login ghcr.io`（Token 需要 `read:packages`）

### 9.6 Cookie 存在哪里

Docker 下是容器里的 `/app/data/cookies.json`，对应宿主机的 `./data/cookies.json`。
面板粘贴、登录脚本和文件导入都会写到这个位置。

### 9.7 容器里点「登录 MiMo」没反应或报错

容器没有桌面环境，弹不出浏览器。这是正常的。
请在面板里用「粘贴 Cookie」，或者在有桌面的电脑上运行 `python scripts/login_capture.py`，再把 `cookies.json` 放进服务器 `./data/`。

### 9.8 返回 429

MiMo 账号额度或频率限制。等额度恢复，或换一个账号的 Cookie。
`MIMO_RATE_LIMIT_PER_MINUTE` 可以限制自己的请求频率。

### 9.9 返回 403

账号被限制（上游 451/461），不是代理本身的问题。

### 9.10 回答为空

- 可能在「深度思考」里：点开思考区域查看
- 可能被上游内容审核拦截：换一种说法
- 可能是纯工具调用：检查返回的 `tool_calls`

### 9.11 提示「Sorry, the text you sent is too long!」

上下文超过上游限制。可以：

- 新建对话
- 调小 `MIMO_MAX_CONTEXT_CHARS`
- 减少一次发送的历史消息

### 9.12 回答被截断

消息下方会提示「回答可能被截断」。可开启 `MIMO_AUTO_CONTINUE=true` 自动续写。

### 9.13 想改端口

两处一起改：

```yaml
ports:
  - "9090:9090"
environment:
  PORT: 9090
```

### 9.14 支持图片 / 文件上传吗

暂不支持。上游本身只转发文本，客户端发来的图片和附件会被忽略。

### 9.15 会创建很多 MiMo 对话吗

默认一个聊天会话复用一个 MiMo 对话，空闲 120 分钟后自动清理。
可通过 `MIMO_SESSION_CONVERSATIONS` 和 `MIMO_SESSION_TTL_MINUTES` 调整。

---

## 10. 安全建议

- `API_KEY` 一定要设置，并且用长随机字符串
- 不要把 `cookies.json`、`.env`、`config.json` 提交到 GitHub（已在 `.gitignore` 中）
- 不要把 8787 端口直接暴露到公网而不设密钥
- 公网部署建议加一层 HTTPS 反向代理（Nginx / Caddy）
- Cookie 等同于账号登录态，泄露后请立即重新登录使其失效

---

## 11. 目录结构

```
mimo_api/              核心服务
  server.py            FastAPI 路由和 OpenAI 兼容接口
  webui.py             内置网页聊天面板（单文件 HTML）
  login_service.py     面板登录：启动脚本并热加载 Cookie
  mimo_client.py       上游请求、文件上传、协议回退
  prompt.py            提示词与上下文文件
  stream.py            SSE 事件解析、思考分离、去重
  tool_service.py      工具提示词与工具调用解析
  content_handler.py   OpenAI 消息 → 上游 query
  config.py            配置加载
  session_store.py     会话复用
  sse.py               SSE 解析器
scripts/               登录、体检等脚本
tests/                 pytest 测试
.github/workflows/     GitHub Actions 自动构建镜像
Dockerfile             镜像构建文件
docker-compose.yml     一键部署
config.example.json    配置示例
.env.example           环境变量示例
```

---

## 许可证

MIT
