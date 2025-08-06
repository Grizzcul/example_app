# 翻译API服务

这是一个基于FastAPI的翻译服务API，它使用Dify作为翻译引擎，并使用Redis进行缓存以提高性能。

## 功能特点

- 基于FastAPI构建的高性能API服务
- 使用Dify作为翻译引擎
- Redis缓存翻译结果，提高响应速度
- 支持多种语言的翻译

## 环境要求

- Python 3.8+
- Redis
- Dify服务
- Ollama (用于Dify后端)
- Postman (用于API测试)

## 安装步骤

1. 克隆或下载本项目

2. 安装依赖
   ```bash
   # 使用uv（推荐）
   uv pip install .
   
   # 或使用pip
   pip install .
   ```

   项目依赖包括：
   - fastapi>=0.116.1
   - redis>=6.2.0
   - requests>=2.32.4
   - uvicorn[standard]>=0.35.0

## 服务配置

### 1. 启动Redis

使用Docker启动Redis服务：

```bash
# 拉取Redis镜像
docker pull redis

# 启动Redis容器
docker run --name redis-server -p 6379:6379 -d redis
```

### 2. 配置并启动Dify

1. 确保Dify服务已正确安装和配置
2. 启动Dify服务，确保它在`http://localhost`上运行
3. 创建一个应用并获取API密钥，更新`main.py`中的`DIFY_API_KEY`

### 3. 配置Ollama

1. 安装并启动Ollama服务
2. 确保Ollama已经配置为Dify的后端模型

## 启动服务

启动FastAPI服务：

```bash
uvicorn main:app --reload
也可以：
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

服务将在`http://localhost:8000`上运行。

## API使用

### 翻译接口

- **URL**: `/translate`
- **方法**: POST
- **请求体**:
  ```json
  {
    "text": "要翻译的文本",
    "target_lang": "目标语言"
  }
  ```
- **响应**:
  ```json
  {
    "translated_text": "翻译后的文本"
  }
  ```

### 使用Postman测试

1. 打开Postman
2. 创建一个新的POST请求，URL设置为`http://localhost:8000/translate`
3. 在Body选项卡中选择raw和JSON格式
4. 输入请求体，例如：
   ```json
   {
     "text": "Hello, world!",
     "target_lang": "中文"
   }
   ```
5. 发送请求并查看响应

## 缓存机制

- 翻译结果会被缓存在Redis中，缓存时间为1小时
- 缓存键由原文本和目标语言通过MD5哈希生成
- 相同的翻译请求将直接从缓存中获取结果，无需再次调用Dify API

## 错误处理

- 如果Dify服务返回错误，API将返回500错误和详细信息
- 确保Redis和Dify服务正常运行，否则API将无法正常工作

## 注意事项

- 本服务默认使用本地Docker中的Redis服务，确保Redis在`redis://localhost:6379/0`可访问
- Dify API密钥需要在`main.py`中更新为你自己的密钥
- 目前使用同步请求调用Dify API，后期可考虑使用aiohttp进行异步调用以提高性能