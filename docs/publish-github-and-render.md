# GitHub 发布与 Render 上线实操

这份文档按“当前电脑没有 `gh` 命令”的现实情况来写，默认你使用网页方式完成 GitHub 和 Render 发布。

## 一、先确认本地状态

当前项目已经具备这些条件：

- 自动化测试通过
- 已有 `.gitignore`
- 已有 `render.yaml`
- 已有部署文档

所以现在重点不是继续开发，而是把代码安全地推上远程仓库。

## 二、GitHub 发布步骤

### 1. 在 GitHub 网页创建新仓库

建议仓库名：

- `ai-job-assistant`
- 或 `ai-job-assistant-web`

创建时建议：

- 选择 `Private` 或 `Public` 都可以
- 不要勾选自动添加 `README`、`.gitignore`、License

原因：

- 本地项目已经有完整文件
- 这样最不容易产生首次推送冲突

### 2. 复制新仓库地址

示例：

```bash
https://github.com/你的用户名/ai-job-assistant.git
```

### 3. 在本地绑定远程仓库

在项目根目录执行：

```powershell
git remote add origin https://github.com/你的用户名/ai-job-assistant.git
```

### 4. 确认远程绑定成功

```powershell
git remote -v
```

你应该能看到 `origin`。

### 5. 提交代码

```powershell
git add .
git commit -m "feat: prepare MVP release for deployment"
```

### 6. 推送到 GitHub

如果你的默认分支叫 `main`：

```powershell
git branch -M main
git push -u origin main
```

如果 Git 让你登录：

- 直接按 Git Credential Manager 提示登录
- 或在浏览器授权 GitHub

## 三、推送前最后检查

推送前建议执行：

```powershell
git status --short
```

你需要确认：

- 没有 `.env`
- 没有 `storage/app.db`
- 没有 `storage/uploads` 里的真实 PDF
- 没有 `tmp` 临时导出文件

## 四、Render 上线步骤

### 方案：使用 Blueprint

项目已经包含：

- [render.yaml](C:/Users/lihaoxin/Documents/ai求职助手/render.yaml)

所以你在 Render 里直接走 Blueprint 即可。

### 1. 登录 Render

打开：

- [Render 控制台](https://render.com/)

### 2. 创建 Blueprint

步骤：

1. 点击 `New +`
2. 选择 `Blueprint`
3. 连接 GitHub
4. 选择刚才推送的仓库

### 3. Render 自动读取配置

Render 会读取仓库里的 `render.yaml`，自动创建：

- 一个 Web Service
- 一个 PostgreSQL 数据库

### 4. 在 Render 补充环境变量

至少补：

- `DEEPSEEK_API_KEY`

建议再补：

- `OPENAI_API_KEY`

这样当 DeepSeek 偶发失败时，系统还能走兼容回退。

### 5. 等待部署完成

部署完成后，Render 会给你一个公网域名，例如：

```text
https://ai-job-assistant.onrender.com
```

## 五、上线后立即验收

部署成功后，按顺序检查：

1. 打开首页
2. 打开 `/api/v1/system/health`
3. 注册新账号
4. 执行一次 JD 分析
5. 执行一次自我介绍生成
6. 执行一次面试题生成
7. 上传 PDF 简历做简历优化
8. 跑一轮模拟面试
9. 检查历史报告导出、复制、分享

## 六、如果推送时报错

### 1. `remote origin already exists`

说明你之前已经配过远程仓库。

先查看：

```powershell
git remote -v
```

如果地址不对，改成：

```powershell
git remote set-url origin https://github.com/你的用户名/ai-job-assistant.git
```

### 2. `failed to push`

常见原因：

- 没登录 GitHub
- 远程仓库默认分支冲突
- GitHub 仓库里已有初始化文件

优先排查：

- GitHub 仓库是否为空
- 本地是否执行了 `git branch -M main`

### 3. Render 构建失败

优先检查：

- 环境变量是否填了 `DEEPSEEK_API_KEY`
- 数据库是否成功创建
- Build / Start Command 是否被改动

## 七、当前最短发布路径

如果你现在就要上线，最短动作只有这几步：

1. GitHub 网页创建空仓库
2. 本地执行 `git remote add origin ...`
3. 执行 `git add .`
4. 执行 `git commit -m "feat: prepare MVP release for deployment"`
5. 执行 `git push -u origin main`
6. 去 Render 选 Blueprint
7. 填 `DEEPSEEK_API_KEY`
8. 等部署完成并验收
