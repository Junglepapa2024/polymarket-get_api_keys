# 获取 Polymarket API Key 指南

根据 [Polymarket WebSocket 快速入门文档](https://docs.polymarket.com/quickstart/websocket/WSS-Quickstart)，本指南说明如何获取 API Key。

## 快速开始

### 1. 安装依赖

```bash
# 进入 py-clob-client 目录
cd py-clob-client-main

# 安装依赖
pip install -r requirements.txt

# 安装 py-clob-client
pip install -e .
```

### 2. 配置环境变量

创建 `.env` 文件：

```env
CLOB_API_URL=https://clob.polymarket.com
PRIVATE_KEY=your_private_key_here
```

**获取私钥：**
- 如果使用邮箱登录：从 https://reveal.magic.link/polymarket 导出
- 如果使用 Web3 钱包：从钱包应用（Metamask、Coinbase Wallet 等）导出

### 3. 运行脚本获取 API Key

```bash
python get_api_key.py
```

## 不同账户类型的配置

### 方式 1: EOA（直接交易）

最简单的方式，不需要代理地址：

```env
PRIVATE_KEY=your_private_key_here
SIGNATURE_TYPE=0
# 或者不设置 SIGNATURE_TYPE（默认为 0）
```

### 方式 2: Email/Magic 账户

如果使用邮箱登录：

```env
PRIVATE_KEY=your_private_key_here
POLYMARKET_PROXY_ADDRESS=your_proxy_address
SIGNATURE_TYPE=1
```

### 方式 3: Browser Wallet

如果使用 Metamask、Coinbase Wallet 等：

```env
PRIVATE_KEY=your_private_key_here
POLYMARKET_PROXY_ADDRESS=your_proxy_address
SIGNATURE_TYPE=2
```

## 输出示例

运行脚本后，您会看到类似输出：

```
正在初始化 ClobClient...
Host: https://clob.polymarket.com
Chain ID: 137
使用 EOA 模式（直接交易）

正在派生 API Key...

============================================================
API Key 信息:
============================================================
API Key:    abc123...
Secret:     xyz789...
Passphrase: def456...
============================================================

请将这些信息添加到 .env 文件中:
------------------------------------------------------------
WS_API_KEY=abc123...
WS_API_SECRET=xyz789...
WS_API_PASSPHRASE=def456...
------------------------------------------------------------
```

## 使用 API Key

获取 API Key 后，可以：

1. **用于 WebSocket User 通道认证**
   ```python
   auth = {
       "apiKey": api_key,
       "secret": secret,
       "passphrase": passphrase
   }
   ```

2. **添加到环境变量**
   ```env
   WS_API_KEY=your_api_key
   WS_API_SECRET=your_secret
   WS_API_PASSPHRASE=your_passphrase
   ```

## 注意事项

1. **账户授权**：私钥对应的账户必须在 CTFExchange 合约上授权
2. **私钥安全**：永远不要将私钥提交到版本控制系统
3. **API Key 安全**：API Key 也应该妥善保管
4. **网络连接**：确保网络连接正常，或配置代理

## 常见问题

### Q: 提示 "账户未授权"

**A:** 需要先在 Polymarket 上授权账户。访问 Polymarket 网站并完成授权流程。

### Q: 提示 "私钥格式不正确"

**A:** 确保私钥格式正确：
- 应该是一个 64 字符的十六进制字符串
- 可以带或不带 `0x` 前缀

### Q: 网络连接失败

**A:** 
1. 检查网络连接
2. 如果使用代理，配置 `PROXY_ENABLED=true` 和相关设置

## 参考文档

- [WebSocket 快速入门](https://docs.polymarket.com/quickstart/websocket/WSS-Quickstart)
- [WebSocket 概述](https://docs.polymarket.com/developers/CLOB/websocket/wss-overview)
- [WebSocket 认证](https://docs.polymarket.com/developers/CLOB/websocket/wss-auth)

