# 用 GitHub Actions 构建并发布 Docker 镜像

本文只讲 GitHub → 镜像 → 部署这条链路。完整使用说明见
[README.zh-CN.md](README.zh-CN.md)。

## 1. 工作流已经内置

文件：`.github/workflows/docker-publish.yml`

触发方式：

- 推送到 `main` / `master` → 构建并发布 `latest`
- 推送 `v*` 标签 → 发布版本号标签，例如 `v1.0.0` → `1.0.0`、`1.0`、`latest`
- 手动运行：Actions → `Build and Push Docker Image` → `Run workflow`

构建平台：`linux/amd64` 和 `linux/arm64`（普通电脑、NAS 都能用）。
Pull Request 只构建不推送，用于检查 Dockerfile 是否正常。

## 2. 第一次使用的设置

1. 把整个项目推送到 GitHub。
2. 仓库 `Settings` → `Actions` → `General` → `Workflow permissions`，
   选择 **Read and write permissions**。
3. 推一次代码，或手动运行工作流。
4. 构建完成后，镜像地址是：

   ```
   ghcr.io/你的用户名/仓库名:latest
   ```

   仓库名建议全小写；工作流会自动把大写转成小写，避免 GHCR 报错。

## 3. 镜像默认是 Private

到 GitHub 个人主页 → `Packages` → 找到这个包 → `Package settings`
→ `Change visibility` → **Public**。

如果希望保持 Private，就在要部署的服务器上登录 GHCR：

```bash
echo 你的GitHubToken | docker login ghcr.io -u 你的用户名 --password-stdin
```

Token 需要 `read:packages` 权限。

## 4. 部署

在服务器建一个目录，放入：

- `docker-compose.yml`
- `.env`（从 `.env.example` 复制）

Cookie 不用提前准备：启动后在网页面板点「粘贴 Cookie」即可。也可以把 `cookies.json` 放进 `./data/`。

粘贴格式是完整的 Cookie 请求头，例如：

```text
mimo-mi-st_serviceToken=kO-ojk...; userId=123456789; mimo-mi-st_slh=...; mimo-mi-st_ph=...
```

多个 Cookie 用 `; ` 分隔，不要只粘贴 token 的值。

编辑 `.env`：

```ini
API_KEY=用 openssl rand -hex 32 生成的随机串
MIMO_IMAGE=ghcr.io/你的用户名/仓库名:latest
```

启动：

```bash
mkdir -p data
docker compose up -d
docker compose logs -f
```

访问：

- 网页面板：`http://服务器IP:8787/`
- API：`http://服务器IP:8787/v1`

### 不想用 compose：一条 docker run

先建一个可写目录，然后执行：

```bash
mkdir -p data
docker run -d --name free-mimo-api --restart unless-stopped -p 8787:8787 -e HOST=0.0.0.0 -e API_KEY=你的密钥 -e MIMO_COOKIE_FILE=/app/data/cookies.json -v "$PWD/data:/app/data" ghcr.io/gfriendyelin/free-mimo-api-docker:latest
```

启动后打开面板粘贴 Cookie；也可以把 `cookies.json` 放进 `data/`。

查看日志：

```bash
docker logs -f free-mimo-api
```

## 5. 更新

compose 方式：

```bash
docker compose pull
docker compose up -d
```

docker run 方式：

```bash
docker pull ghcr.io/gfriendyelin/free-mimo-api-docker:latest
docker stop free-mimo-api && docker rm free-mimo-api
# 再执行上面的 docker run
```

## 6. 注意

- 镜像里不包含浏览器，容器内的「登录 MiMo」按钮无法使用；请在面板里「粘贴 Cookie」，
  或在本机登录后把 `cookies.json` 放进 `./data/`。
- `API_KEY` 不要留空；它是面板和 API 的唯一访问边界。
- Cookie 是账号登录凭据，不要提交到仓库，也不要打进镜像。
- Cookie 文件在容器里的默认位置是 `/app/data/cookies.json`，对应宿主机 `./data/cookies.json`。
- 如果服务器访问旧域名返回 302，属于正常迁移；本项目默认已使用 `https://mimo.mi.com/studio`。
