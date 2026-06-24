# AI求职助手部署文档（Render / Railway）

这份文档只覆盖当前 MVP-Release 所需的最小上线步骤，目标是让产品尽快可公网访问、可真实用户使用。

## 一、部署前准备

上线前请先确认：

- 本地 `pytest` 通过
- 本地 `python run.py` 能正常启动
- 至少准备好一个可用的 `DeepSeek API Key`
- 最好再准备一个 `OpenAI 兼容 API Key` 作为兜底

## 二、推荐部署方案

### 方案 A：Render

适合：

- 第一次上线 Python Web 项目
- 希望顺手带上 PostgreSQL
- 希望部署流程更直观

### 方案 B：Railway

适合：

- 想更快创建服务与数据库
- 更偏工程化管理环境变量

## 三、构建与启动命令

### Build Command

```bash
python -m pip install -r requirements.txt
```

### Start Command

```bash
gunicorn -w 2 -b 0.0.0.0:$PORT run:app
```

说明：

- `run.py` 中已经暴露了 `app`
- 线上不要用 `python run.py`
- `gunicorn` 已经加入 `requirements.txt`

## 四、Render 部署步骤

如果你希望尽量少手配，可以直接使用仓库内的 [render.yaml](C:/Users/lihaoxin/Documents/ai求职助手/render.yaml)。

1. 把项目推到 GitHub
2. 登录 Render
3. 点击 `New +` -> `Blueprint`
4. 选择你的 GitHub 仓库
5. Render 会读取 `render.yaml`
6. 首次创建时补充 `DEEPSEEK_API_KEY`，如有兜底需求再补 `OPENAI_API_KEY`
7. 等待 Web Service 与 PostgreSQL 一起创建完成
8. 部署完成后访问 Render 分配的公网域名

如果你不想用 Blueprint，也可以手动创建 `Web Service`，再按文档填写构建和启动命令。

## 五、Railway 部署步骤

1. 把项目推到 GitHub
2. 登录 Railway
3. 创建新项目并导入 GitHub 仓库
4. 添加 PostgreSQL 插件
5. 在服务中配置环境变量
6. 设置启动命令：

```bash
gunicorn -w 2 -b 0.0.0.0:$PORT run:app
```

7. 等待构建完成
8. 绑定 Railway 提供的公网域名进行验证

补充建议：

- Railway 部署时也建议保留仓库内的 [.python-version](C:/Users/lihaoxin/Documents/ai求职助手/.python-version)，让构建环境更稳定
- Railway 当前更适合在面板中直接填写环境变量，因此本项目暂不额外提供 `railway.json`

## 六、环境变量配置清单

下面这组变量是最小上线必配项：

| 变量名 | 是否必填 | 示例 | 说明 |
| --- | --- | --- | --- |
| `APP_ENV` | 是 | `production` | 必须切到生产环境 |
| `SECRET_KEY` | 是 | `your-strong-secret` | 生产环境必须自定义 |
| `DATABASE_URL` | 是 | `postgres://...` 或 `postgresql://...` | 推荐平台托管 PostgreSQL |
| `DEEPSEEK_API_KEY` | 是 | `sk-...` | 主 AI 通道 |
| `DEEPSEEK_BASE_URL` | 否 | `https://api.deepseek.com` | 默认即可 |
| `DEEPSEEK_MODEL` | 否 | `deepseek-v4-flash` | 按你的模型策略调整 |
| `OPENAI_API_KEY` | 否 | `sk-...` | 兼容回退通道 |
| `OPENAI_BASE_URL` | 否 | `https://api.openai.com/v1` | 默认即可 |
| `FREE_PLAN_DAILY_LIMIT` | 是 | `10` | 每日免费次数 |
| `QUOTA_LIMIT_ENABLED` | 是 | `true` | 生产建议开启 |
| `MAX_CONTENT_LENGTH_MB` | 是 | `10` | PDF 上传大小限制 |
| `SESSION_COOKIE_SECURE` | 是 | `true` | HTTPS 部署必须为 true |

如果你使用 Render Blueprint：

- `SECRET_KEY` 会自动生成
- `DATABASE_URL` 会自动绑定到 Render PostgreSQL
- 你只需要补充 AI 相关密钥

可选变量：

| 变量名 | 示例 | 说明 |
| --- | --- | --- |
| `UPLOAD_ROOT` | 留空 | 不填时走默认目录 |
| `MOCK_INTERVIEW_MAX_ROUNDS` | `3` | 模拟面试轮数 |
| `REDIS_URL` | `redis://...` | 预留后续扩展 |
| `ADMIN_EMAILS` | 留空 | 当前版本不依赖 |

## 七、数据库说明

### 本地开发

- `DATABASE_URL` 留空时自动回退到 SQLite

### 生产环境

- 推荐直接用 Render / Railway 的 PostgreSQL
- 如果平台给出的连接串是 `postgres://`，项目会自动转换为 SQLAlchemy 可识别的 `postgresql://`

## 八、文件上传说明

简历优化功能需要上传 PDF。

当前版本的处理方式：

- 上传文件先落到实例本地临时目录
- 解析完成后生成报告
- 不依赖长期对象存储

这意味着：

- 当前方案适合 MVP 上线
- 不适合把上传文件当成长期云存储
- 如果后续要长期保留原始简历，建议接对象存储

## 九、生产稳定性说明

当前版本已经补上的关键稳定性策略：

- 数据库连接串自动兼容 `postgres://`
- PDF 上传大小受限，超限返回友好 JSON
- 上传目录使用统一配置，不再写死
- AI 调用失败时会自动尝试下一个可用 Provider
- 如果没有可用 AI Key，会走本地兜底结果，避免页面直接崩掉

## 十、上线后第一轮验收

部署成功后，按下面顺序验收：

1. 打开首页
2. 打开健康检查接口 `/api/v1/system/health`
3. 注册一个新账号
4. 完成一次 `JD 分析`
5. 完成一次 `自我介绍生成`
6. 完成一次 `面试题生成`
7. 上传一个 PDF 简历做 `简历优化`
8. 跑完一轮 `模拟面试`
9. 打开历史报告中心，确认能查看、导出、删除
10. 故意超出免费次数，确认能看到额度提示

## 十一、常见问题排查

### 1. 启动后 500，提示数据库连接失败

原因：

- `DATABASE_URL` 错误
- 数据库实例还没创建完成

排查：

- 检查平台环境变量
- 确认 PostgreSQL 服务状态正常

### 2. 简历上传失败

原因：

- 文件不是 PDF
- 文件超过限制
- PDF 内容无法解析

排查：

- 先换一个内容清晰、体积更小的 PDF
- 检查 `MAX_CONTENT_LENGTH_MB`

### 3. AI 结果不稳定或超时

原因：

- DeepSeek 配额不足
- 网络抖动
- 模型接口偶发失败

排查：

- 补充 `OPENAI_API_KEY` 作为回退
- 查看平台日志，确认是否频繁 429 或超时

## 十二、当前版本上线边界

当前版本已经适合小规模真实用户试用，但仍有这些边界：

- 没有接支付
- 没有公网匿名分享页
- 没有对象存储
- 没有后台运营系统

这不影响 MVP 上线，但会影响后续放量。
