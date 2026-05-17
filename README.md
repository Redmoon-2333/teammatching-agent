# TeamMatching Agent

TeamMatching 平台的 Python 智能助手服务（MVP）：自然语言项目搜索、智能匹配解释、用户画像解读。

## 架构

客户端 → Nginx → Python Agent (`:8000`) → Java 后端 (`:8080`)

## 本地启动

```bash
cp .env.example .env  # 填入 LLM_API_KEY 与 TEAMMATCHING_BASE_URL
pip install -e ".[dev]"
python -m uvicorn app.main:app --reload --port 8000
```

健康检查：`curl http://localhost:8000/agent/health`

## 调试

```bash
TOKEN=$(curl -s -X POST http://localhost:8080/auth/login \
  -H "Content-Type: application/json" \
  -d '{"account":"...","password":"..."}' | jq -r '.data.token')

curl -s -X POST http://localhost:8000/agent/chat \
  -H "Authorization: Bearer $TOKEN" \
  -H "Content-Type: application/json" \
  -d '{"message":"找 AI 相关的大创项目"}' | jq .
```

## 测试

```bash
pytest -v
```

## Docker

```bash
docker build -t teammatching-agent:latest .
docker run --rm -p 8000:8000 --env-file .env teammatching-agent:latest
```

## 部署

见 TeamMatching_Backend 仓库 `deploy/` 下的 `nginx.agent.conf.example` 与 `docker-compose.agent-extension.yml.example`。
