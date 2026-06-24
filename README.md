# AI求职助手

AI求职助手是一个面向大学生、应届毕业生、实习生的求职准备 Web SaaS。  
当前版本已经完成 MVP 功能闭环，目标不是学习 Demo，而是尽快上线为真实用户提供服务。

## 当前版本包含什么

- `岗位 JD 分析`
  - 输入岗位描述
  - 输出核心技能、面试重点、学习路线、技能优先级
- `自我介绍生成`
  - 输入专业、学历、项目经历、目标岗位
  - 输出 30 秒、1 分钟、3 分钟版本
- `面试题生成`
  - 输入岗位名称和可选 JD
  - 输出高频题、标准答案方向、面试官追问
- `简历优化`
  - 上传 PDF 简历
  - 输出评分、问题分析、优化建议、项目描述改写
- `模拟面试`
  - 文本多轮对话
  - 输出专业能力、表达能力、综合建议
- `历史报告中心`
  - 支持回看、搜索、筛选、分页、删除
  - 支持导出 `TXT / PDF`
  - 支持复制结果、分享结果、继续使用
- `每日免费额度限制`
  - 支持按天限制免费调用次数

## MVP-Release 定位

当前最小可上线版本聚焦三件事：

1. 用户能正常完成核心求职准备流程
2. 产品可部署到公网并稳定运行
3. 结果可保存、导出、复制和分享

当前明确不做：

- 用户管理后台
- 调用统计后台
- 复杂权限系统
- 企业级监控系统
- Nginx / 备份 / 高级 DevOps 增强

## 技术栈

- 前端：`HTML + CSS + JavaScript`
- 后端：`Python + Flask`
- 数据库：`SQLite（本地默认） / PostgreSQL（生产推荐）`
- AI：`DeepSeek 优先 + OpenAI 兼容回退`
- PDF：`pypdf + reportlab`

## 项目结构

```text
ai-job-assistant/
├─ app/
│  ├─ config/          # 环境配置
│  ├─ controllers/     # 页面与 API 控制器
│  ├─ models/          # 数据模型
│  ├─ repositories/    # 数据访问层
│  ├─ schemas/         # 请求校验
│  ├─ services/        # 业务服务层
│  ├─ static/          # CSS / JS / 图片
│  ├─ templates/       # Jinja 模板
│  ├─ tasks/           # 预留异步任务
│  └─ utils/           # 通用工具
├─ docs/               # 产品、部署、上线文档
├─ storage/            # 本地数据库与上传文件
├─ tests/              # 自动化测试
├─ .env.example        # 环境变量示例
├─ requirements.txt    # Python 依赖
└─ run.py              # 启动入口
```

## 本地启动

### 1. 创建虚拟环境

```powershell
python -m venv .venv
```

### 2. 激活虚拟环境

```powershell
.venv\Scripts\Activate.ps1
```

### 3. 安装依赖

```powershell
python -m pip install -r requirements.txt
```

### 4. 复制环境变量

```powershell
Copy-Item .env.example .env
```

### 5. 启动项目

```powershell
python run.py
```

### 6. 打开页面

- 首页：[http://127.0.0.1:5000/](http://127.0.0.1:5000/)
- 健康检查：[http://127.0.0.1:5000/api/v1/system/health](http://127.0.0.1:5000/api/v1/system/health)

## 关键环境变量说明

| 变量名 | 说明 | 本地建议 | 生产建议 |
| --- | --- | --- | --- |
| `APP_ENV` | 运行环境 | `development` | `production` |
| `SECRET_KEY` | Flask 会话密钥 | 自定义 | 必须更换强密钥 |
| `DATABASE_URL` | 数据库连接串 | 可留空回退 SQLite | 使用 PostgreSQL |
| `DEEPSEEK_API_KEY` | DeepSeek Key | 配置后可用真实 AI | 必填 |
| `OPENAI_API_KEY` | OpenAI 兼容回退 Key | 可选 | 建议配置作为兜底 |
| `MAX_CONTENT_LENGTH_MB` | 上传文件大小限制 | `10` | `10` 或更高 |
| `UPLOAD_ROOT` | 上传目录 | 留空即可 | 留空或平台指定目录 |
| `QUOTA_LIMIT_ENABLED` | 免费额度限制 | `false` 或 `true` | `true` |
| `FREE_PLAN_DAILY_LIMIT` | 每日免费次数 | `10` | 按运营策略设置 |
| `SESSION_COOKIE_SECURE` | 仅 HTTPS 发送 Cookie | `false` | `true` |

## 生产部署建议

优先推荐：

- `Render`
- `Railway`

原因：

- 自带 Python Web 部署能力
- 易接入 PostgreSQL
- 适合早期 SaaS MVP 快速上线

详细步骤请看：

- [部署文档](C:/Users/lihaoxin/Documents/ai求职助手/docs/deploy-render-railway.md)
- [文档目录说明](C:/Users/lihaoxin/Documents/ai求职助手/docs/README.md)
- [Render Blueprint 配置](C:/Users/lihaoxin/Documents/ai求职助手/render.yaml)
- [GitHub 发布与 Render 实操](C:/Users/lihaoxin/Documents/ai求职助手/docs/publish-github-and-render.md)

## 生产启动命令

```bash
gunicorn -w 2 -b 0.0.0.0:$PORT run:app
```

说明：

- 本地开发继续使用 `python run.py`
- Render / Railway 部署时使用 `gunicorn`
- 仓库已提供 [.python-version](C:/Users/lihaoxin/Documents/ai求职助手/.python-version) 固定生产 Python 版本，便于平台构建一致

## 自动化测试

### 运行测试

```powershell
pytest
```

### 额外建议的本地检查

```powershell
python -m compileall app tests run.py
```

## 上线前验收清单

- 首页可正常打开
- 健康检查返回 `code=0`
- 注册 / 登录可正常使用
- 5 个核心功能都能完成一次完整调用
- 历史报告可查看、删除、导出
- `TXT / PDF` 导出正常
- 复制结果 / 分享结果按钮可用
- 超大 PDF 上传会返回友好错误
- DeepSeek 不可用时，OpenAI 兼容接口可以自动兜底
- 免费额度超限后会返回清晰提示

## 当前已知上线边界

- 简历文件目前使用本地临时磁盘保存，只适合“上传后即时解析”
- 模拟面试 V1 为文本版，不含语音
- 支付网关尚未接入，当前只保留套餐与额度模型
- 没有后台运营系统，运营动作依赖数据库与基础日志

## 下一阶段建议

如果当前版本成功上线并有真实用户开始使用，下一阶段建议优先做：

1. 支付接入
2. 公网分享页优化
3. 简历优化结果进一步结构化
4. 模拟面试话术更贴近真实面试官风格
