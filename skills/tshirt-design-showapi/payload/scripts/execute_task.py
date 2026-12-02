#!/usr/bin/env python3
"""
班服文化衫设计 - 执行任务接口（真实调用时使用）
调用方式: python scripts/execute_task.py --name "测控1班" --key-word "测量梦想，掌控未来" --style "赛博朋克" --async

根据班级名、主题关键词和风格，自动生成T恤正背面差异化图案设计（矢量感插画）
及三人实穿效果图，确保正背面风格统一且印花融合自然。

仅使用 Python 标准库，无需安装第三方依赖。
appKey 获取：通过手机验证获取，详见 skill.md 前置准备。
"""

import argparse
import json
import os
import getpass
import urllib.request
import urllib.error
import urllib.parse

# 允许的风格取值
ALLOWED_STYLES = ("简约", "动漫", "国潮", "赛博朋克")

# 工作流 flow_id
FLOW_ID = "6a72e07c3c51f2ec2101c4b3"


def execute_task(
    name: str,
    key_word: str,
    style: str = "简约",
    mode: str = "async"
) -> dict:
    """
    执行班服文化衫设计任务

    Args:
        name: 班级名/团队名，将作为核心文字元素（必填）
        key_word: 主题关键词，决定图案的核心叙事（必填）
        style: 整体风格，可选值：简约/动漫/国潮/赛博朋克，默认"简约"
        mode: 调用模式 async 或 sync，推荐 async（任务内部含多轮图像生成轮询）

    Returns:
        dict: 包含 showapi_res_body、showapi_res_code 等字段的响应，
              异步模式下 showapi_res_body 中含 task_id
    """
    # 0. 入参校验：必填项不能为空
    if not name or not name.strip():
        raise ValueError("班级名/团队名 不能为空，请传入有效的 name。")
    if not key_word or not key_word.strip():
        raise ValueError("主题关键词 不能为空，请传入有效的 key_word。")
    if style not in ALLOWED_STYLES:
        raise ValueError(f"style 仅支持 {'/'.join(ALLOWED_STYLES)}，当前传入：{style}")

    # 1. 获取凭证：优先环境变量，无则交互式输入
    # appKey 获取方式：通过手机验证获取，详见 skill.md 前置准备
    app_key = os.environ.get("SHOWAPI_APP_KEY")
    if not app_key:
        print("未检测到环境变量 SHOWAPI_APP_KEY，请输入 AppKey：")
        print("（获取方式：通过手机验证获取，详见 skill.md 前置准备）")
        app_key = getpass.getpass(prompt="AppKey: ")

    if not app_key.strip():
        raise ValueError("AppKey 不能为空，请重新运行并输入有效凭证。")

    # 2. 构建请求
    url = f"https://route.showapi.com/flow/execute/{FLOW_ID}"
    headers = {
        "Content-Type": "application/json"
    }

    # 构建请求体（与工作流入参一一对应）
    payload = {
        "name": name.strip(),
        "key_word": key_word.strip(),
        "style": style
    }

    # 3. 构建查询参数（包含 appKey）
    query_params = urllib.parse.urlencode({"appKey": app_key, "mode": mode})
    full_url = f"{url}?{query_params}"

    # 4. 发起请求
    req = urllib.request.Request(
        full_url,
        data=json.dumps(payload).encode("utf-8"),
        headers=headers,
        method="POST"
    )

    try:
        with urllib.request.urlopen(req, timeout=60) as response:
            if response.status >= 400:
                raise Exception(f"HTTP请求失败: {response.status}")

            data = json.loads(response.read().decode("utf-8"))

            # 5. 业务错误处理
            if data.get("showapi_res_code", -1) != 0:
                error_msg = data.get("showapi_res_error", "未知错误")
                raise Exception(f"API错误: {error_msg}")

            return data

    except urllib.error.HTTPError as e:
        raise Exception(f"HTTP请求失败: {e.code}, {e.reason}")
    except urllib.error.URLError as e:
        raise Exception(f"请求失败: {str(e.reason)}")
    except Exception as e:
        raise Exception(f"请求异常: {str(e)}")


def main():
    parser = argparse.ArgumentParser(description="班服文化衫设计 - 执行任务")
    parser.add_argument("--name", "-n", required=True, help="班级名/团队名，将作为核心文字元素")
    parser.add_argument("--key-word", "-k", required=True, help="主题关键词，决定图案的核心叙事")
    parser.add_argument("--style", "-s", default="简约", choices=list(ALLOWED_STYLES), help="整体风格，默认简约")
    parser.add_argument("--async", dest="mode", action="store_const", const="async", default="sync", help="使用异步模式")

    args = parser.parse_args()

    result = execute_task(
        name=args.name,
        key_word=args.key_word,
        style=args.style,
        mode=args.mode
    )

    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()