#!/usr/bin/env python3
"""
获取 Polymarket API Key
参考: https://docs.polymarket.com/quickstart/websocket/WSS-Quickstart
"""

from dotenv import load_dotenv
import os
import sys
import traceback
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

# 加载环境变量
load_dotenv()

try:
    from py_clob_client.client import ClobClient
    from py_clob_client.constants import POLYGON
    from py_clob_client.exceptions import PolyApiException
except ImportError:
    print("错误: 请先安装 py-clob-client")
    print("运行: pip install -e py-clob-client-main/")
    sys.exit(1)


def setup_proxy():
    """
    配置代理设置
    """
    proxy_enabled = os.getenv("PROXY_ENABLED", "false").lower() == "true"
    proxy_host = os.getenv("PROXY_HOST", "127.0.0.1")
    proxy_port = os.getenv("PROXY_PORT", "7890")
    proxy_protocol = os.getenv("PROXY_PROTOCOL", "http")
    
    if proxy_enabled:
        proxy_url = f"{proxy_protocol}://{proxy_host}:{proxy_port}"
        os.environ["HTTP_PROXY"] = proxy_url
        os.environ["HTTPS_PROXY"] = proxy_url
        print(f"✅ 已配置代理: {proxy_url}")
        return True
    elif os.getenv("HTTP_PROXY") or os.getenv("HTTPS_PROXY"):
        print(f"✅ 检测到环境变量中的代理配置")
        return True
    else:
        print("ℹ️  未配置代理")
        return False


def test_network_connection(host):
    """
    测试网络连接
    """
    print("\n" + "="*60)
    print("步骤 1: 测试网络连接")
    print("="*60)
    
    # 配置代理
    setup_proxy()
    
    # 检查代理配置
    http_proxy = os.getenv("HTTP_PROXY")
    https_proxy = os.getenv("HTTPS_PROXY")
    if http_proxy or https_proxy:
        print(f"使用代理: HTTP_PROXY={http_proxy}, HTTPS_PROXY={https_proxy}")
    
    try:
        # 测试基本连接
        print(f"测试连接到: {host}")
        proxies = None
        if http_proxy or https_proxy:
            proxies = {
                "http": http_proxy,
                "https": https_proxy or http_proxy
            }
        
        response = requests.get(f"{host}/", timeout=10, proxies=proxies)
        print(f"✅ 连接成功 (状态码: {response.status_code})")
        return True
    except requests.exceptions.ProxyError as e:
        print(f"❌ 代理错误: {str(e)}")
        print("\n提示: 如果使用代理，请配置环境变量:")
        print("  export HTTP_PROXY=http://127.0.0.1:7890")
        print("  export HTTPS_PROXY=http://127.0.0.1:7890")
        print("\n或者在 .env 文件中设置:")
        print("  PROXY_ENABLED=true")
        print("  PROXY_HOST=127.0.0.1")
        print("  PROXY_PORT=7890")
        print("  PROXY_PROTOCOL=http")
        return False
    except requests.exceptions.SSLError as e:
        print(f"❌ SSL 错误: {str(e)}")
        print("\n提示: 可能是 SSL 证书问题，尝试:")
        print("  export CURL_CA_BUNDLE=")
        return False
    except requests.exceptions.Timeout:
        print("❌ 连接超时")
        print("\n提示: 检查网络连接或配置代理")
        return False
    except requests.exceptions.ConnectionError as e:
        print(f"❌ 连接失败: {str(e)}")
        print("\n提示: 检查网络连接或配置代理")
        print("如果使用代理，请确保代理服务正在运行")
        return False
    except Exception as e:
        print(f"❌ 未知错误: {str(e)}")
        return False


def validate_private_key(private_key):
    """
    验证私钥格式
    """
    print("\n" + "="*60)
    print("步骤 2: 验证私钥格式")
    print("="*60)
    
    if not private_key:
        print("❌ 私钥为空")
        return False
    
    # 移除 0x 前缀（如果有）
    key = private_key.replace("0x", "")
    
    # 检查长度（应该是 64 个十六进制字符）
    if len(key) != 64:
        print(f"❌ 私钥长度不正确: {len(key)} (应该是 64)")
        return False
    
    # 检查是否为有效的十六进制
    try:
        int(key, 16)
        print(f"✅ 私钥格式正确 (长度: {len(key)})")
        return True
    except ValueError:
        print("❌ 私钥包含无效字符（应该是十六进制）")
        return False


def get_api_key():
    """
    从私钥派生 API Key
    """
    print("="*60)
    print("Polymarket API Key 获取工具")
    print("="*60)
    
    # 从环境变量获取配置
    host = os.getenv("CLOB_API_URL", "https://clob.polymarket.com")
    private_key = os.getenv("PRIVATE_KEY") or os.getenv("PK")
    
    if not private_key:
        print("\n❌ 错误: 请设置 PRIVATE_KEY 或 PK 环境变量")
        print("\n在 .env 文件中添加:")
        print("PRIVATE_KEY=your_private_key_here")
        print("\n或者使用环境变量:")
        print("  export PRIVATE_KEY=your_private_key_here")
        sys.exit(1)
    
    # 步骤 1: 测试网络连接
    if not test_network_connection(host):
        print("\n⚠️  网络连接测试失败，但继续尝试...")
    
    # 步骤 2: 验证私钥格式
    if not validate_private_key(private_key):
        print("\n❌ 私钥验证失败，请检查私钥格式")
        sys.exit(1)
    
    # 获取代理地址（如果使用）
    proxy_address = os.getenv("POLYMARKET_PROXY_ADDRESS", "")
    
    # 获取签名类型（1=Email/Magic, 2=Browser Wallet, 默认=EOA）
    signature_type = int(os.getenv("SIGNATURE_TYPE", "0"))
    
    print("\n" + "="*60)
    print("步骤 3: 初始化 ClobClient")
    print("="*60)
    print(f"Host: {host}")
    print(f"Chain ID: {POLYGON}")
    print(f"私钥长度: {len(private_key.replace('0x', ''))}")
    
    try:
        # 根据签名类型初始化客户端
        if signature_type == 1 and proxy_address:
            # Email/Magic 账户
            print("使用 Email/Magic 账户模式")
            client = ClobClient(
                host, 
                key=private_key, 
                chain_id=POLYGON, 
                signature_type=1, 
                funder=proxy_address
            )
        elif signature_type == 2 and proxy_address:
            # Browser Wallet (Metamask, Coinbase Wallet 等)
            print("使用 Browser Wallet 模式")
            client = ClobClient(
                host, 
                key=private_key, 
                chain_id=POLYGON, 
                signature_type=2, 
                funder=proxy_address
            )
        else:
            # EOA (直接交易)
            print("使用 EOA 模式（直接交易）")
            client = ClobClient(
                host, 
                key=private_key, 
                chain_id=POLYGON
            )
        
        # 显示账户地址
        address = client.get_address()
        print(f"账户地址: {address}")
        
        print("\n" + "="*60)
        print("步骤 4: 获取 API Key")
        print("="*60)
        print("正在尝试获取 API Key...")
        print("(将先尝试创建，如果已存在则派生)")
        
        # 使用 create_or_derive_api_creds，它会先尝试创建，如果失败则派生
        try:
            api_key_creds = client.create_or_derive_api_creds()
            if api_key_creds:
                print("✅ 成功获取 API Key")
            else:
                raise Exception("获取 API Key 返回 None")
        except PolyApiException as e:
            # 如果 create_or_derive 失败，提供更详细的错误信息
            if e.status_code == 400:
                print("\n⚠️  注意: 获取 API Key 失败")
                print("这通常意味着:")
                print("1. 账户还没有创建过 API Key")
                print("2. 账户可能未在 CTFExchange 合约上授权")
                print("\n建议:")
                print("1. 访问 https://polymarket.com 并登录")
                print("2. 确保账户已完成设置和授权")
                print("3. 如果使用代理账户，确保已正确配置")
            raise e
        
        print("\n" + "="*60)
        print("✅ 成功获取 API Key!")
        print("="*60)
        print(f"API Key:    {api_key_creds.api_key}")
        print(f"Secret:     {api_key_creds.api_secret}")
        print(f"Passphrase: {api_key_creds.api_passphrase}")
        print("="*60)
        
        print("\n请将这些信息添加到 .env 文件中:")
        print("-"*60)
        print("WS_API_KEY=" + api_key_creds.api_key)
        print("WS_API_SECRET=" + api_key_creds.api_secret)
        print("WS_API_PASSPHRASE=" + api_key_creds.api_passphrase)
        print("-"*60)
        
        return api_key_creds
        
    except PolyApiException as e:
        print("\n" + "="*60)
        print("❌ PolyApiException 错误")
        print("="*60)
        print(f"状态码: {e.status_code}")
        print(f"错误消息: {e.error_msg}")
        
        if e.status_code == 401:
            print("\n可能的原因:")
            print("1. 私钥对应的账户未在 CTFExchange 合约上授权")
            print("2. 需要先在 Polymarket 网站上授权账户")
            print("3. 访问 https://polymarket.com 并完成账户设置")
        elif e.status_code == 400:
            print("\n可能的原因:")
            print("1. 账户还没有创建过 API Key（需要先创建）")
            print("2. 账户未在 CTFExchange 合约上授权")
            print("3. 请求参数不正确")
            print("\n解决方案:")
            print("1. 脚本已自动尝试创建新的 API Key")
            print("2. 如果仍然失败，请访问 https://polymarket.com 完成账户授权")
            print("3. 确保账户已在 Polymarket 上完成设置")
        elif e.status_code is None:
            print("\n可能的原因:")
            print("1. 网络连接问题（需要代理）")
            print("2. API 服务器不可访问")
            print("3. 请求超时")
        
        print("\n详细错误信息:")
        traceback.print_exc()
        sys.exit(1)
        
    except requests.exceptions.ProxyError as e:
        print("\n" + "="*60)
        print("❌ 代理错误")
        print("="*60)
        print(f"错误: {str(e)}")
        print("\n解决方案:")
        print("1. 如果使用代理，配置环境变量:")
        print("   export HTTP_PROXY=http://127.0.0.1:7890")
        print("   export HTTPS_PROXY=http://127.0.0.1:7890")
        print("2. 或者不使用代理（如果网络允许）")
        sys.exit(1)
        
    except requests.exceptions.SSLError as e:
        print("\n" + "="*60)
        print("❌ SSL 证书错误")
        print("="*60)
        print(f"错误: {str(e)}")
        print("\n解决方案:")
        print("1. 检查系统时间是否正确")
        print("2. 更新证书")
        print("3. 临时禁用 SSL 验证（不推荐）")
        sys.exit(1)
        
    except requests.exceptions.Timeout as e:
        print("\n" + "="*60)
        print("❌ 请求超时")
        print("="*60)
        print(f"错误: {str(e)}")
        print("\n解决方案:")
        print("1. 检查网络连接")
        print("2. 配置代理（如果需要）")
        print("3. 检查防火墙设置")
        sys.exit(1)
        
    except requests.exceptions.ConnectionError as e:
        print("\n" + "="*60)
        print("❌ 连接错误")
        print("="*60)
        print(f"错误: {str(e)}")
        print("\n解决方案:")
        print("1. 检查网络连接")
        print("2. 配置代理（如果需要）")
        print("3. 检查 API URL 是否正确")
        sys.exit(1)
        
    except Exception as e:
        print("\n" + "="*60)
        print("❌ 未知错误")
        print("="*60)
        print(f"错误类型: {type(e).__name__}")
        print(f"错误信息: {str(e)}")
        print("\n详细堆栈:")
        traceback.print_exc()
        
        print("\n可能的原因:")
        print("1. 私钥格式不正确")
        print("2. 私钥对应的账户未在 CTFExchange 合约上授权")
        print("3. 网络连接问题")
        print("4. API 服务器问题")
        sys.exit(1)


if __name__ == "__main__":
    get_api_key()

