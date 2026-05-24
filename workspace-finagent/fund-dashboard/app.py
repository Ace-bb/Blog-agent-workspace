"""
基金看板 - Flask 后端
- 基金行情数据（东方财富公开接口）
- 财经新闻（东方财富妙想 API）
"""

import os
import json
import requests
from flask import Flask, render_template, jsonify, request
from datetime import datetime, timedelta
import urllib.request

app = Flask(__name__, template_folder='templates', static_folder='static')

# 东方财富妙想 API Key（MX_APIKEY，来自官方妙想Skill）
MX_APIKEY = os.getenv("MX_APIKEY", "")

# 兼容旧环境变量
EASTMONEY_APIKEY = os.getenv("EASTMONEY_APIKEY", MX_APIKEY)

# 可自定义的基金列表
FUND_LIST = [
    {"code": "110011", "name": "易方达中小盘混合"},
    {"code": "005827", "name": "易方达蓝筹精选混合"},
    {"code": "161725", "name": "招商中证白酒指数"},
    {"code": "003834", "name": "华夏能源革新股票"},
    {"code": "007119", "name": "景顺长城绩优成长混合"},
    {"code": "006624", "name": "中庚价值领航混合"},
]


def fetch_fund_nav_history(fund_code, days=30):
    """获取基金历史净值数据（东方财富公开接口，无需 API Key）"""
    end_date = datetime.now()
    start_date = end_date - timedelta(days=days)
    result = {"code": fund_code}

    # 尝试实时估值
    try:
        url = f"https://fundgz.1234567.com.cn/js/{fund_code}.js"
        headers = {
            "Referer": "https://fund.eastmoney.com/",
            "User-Agent": "Mozilla/5.0"
        }
        resp = requests.get(url, headers=headers, timeout=5)
        if resp.status_code == 200:
            data = json.loads(resp.text.split("(")[1].split(")")[0])
            result["nav"] = data.get("gsz", "")
            result["date"] = data.get("gztime", "")
    except Exception:
        pass

    # 历史净值接口（总是会调用）
    try:
        url2 = (
            f"https://api.fund.eastmoney.com/f10/lsjz"
            f"?fundCode={fund_code}&startDate={start_date.strftime('%Y-%m-%d')}"
            f"&endDate={end_date.strftime('%Y-%m-%d')}&pageIndex=1&pageSize=100"
        )
        resp2 = requests.get(url2, headers={
            "Referer": "https://fundf10.eastmoney.com/",
            "User-Agent": "Mozilla/5.0"
        }, timeout=5)
        if resp2.status_code == 200:
            j = resp2.json()
            if j.get("Data", {}).get("LSJZList"):
                records = j["Data"]["LSJZList"]
                history = []
                for r in records:
                    history.append({
                        "date": r.get("FSRQ", ""),
                        "nav": float(r.get("DWJZ", 0)),
                        "change": float(r.get("JZZZL", 0)),
                    })
                history.reverse()  # 旧→新
                result["history"] = history
    except Exception as e:
        print(f"Error fetching history for {fund_code}: {e}")

    if "history" not in result and "nav" not in result:
        result["error"] = "获取失败"

    return result


def fetch_fund_realtime(fund_code):
    """获取基金实时估值"""
    url = f"https://fundgz.1234567.com.cn/js/{fund_code}.js"
    headers = {
        "Referer": "https://fund.eastmoney.com/",
        "User-Agent": "Mozilla/5.0"
    }
    try:
        resp = requests.get(url, headers=headers, timeout=5)
        if resp.status_code == 200:
            # 强制UTF-8解码
            raw = resp.content.decode('utf-8', errors='replace')
            # 用 rsplit 从右边切，避免名字里(QDII)/(LOF)的)误截断
            text = raw.split("(", 1)[1].rsplit(")", 1)[0]
            data = json.loads(text)
            return {
                "code": data.get("fundcode", fund_code),
                "name": data.get("name", ""),
                "nav": float(data.get("gsz", 0)),
                "change": float(data.get("gszzl", 0)),
                "date": data.get("gztime", ""),
                "prev_nav": float(data.get("dwjz", 0)),
            }
    except Exception as e:
        print(f"Error fetching realtime for {fund_code}: {e}")
    return None


def fetch_eastmoney_news(query="财经要闻", limit=15):
    """获取财经新闻（东方财富妙想搜索 mx-search API）"""
    apikey = os.getenv("MX_APIKEY", "") or os.getenv("EASTMONEY_APIKEY", "")
    if not apikey:
        return {"error": "未配置 MX_APIKEY 环境变量", "hint": "请在 .bashrc 中设置 export MX_APIKEY=xxx"}
    url = "https://mkapi2.dfcfs.com/finskillshub/api/claw/news-search"
    headers = {"Content-Type": "application/json", "apikey": apikey}
    data = {"query": query}
    try:
        resp = requests.post(url, json=data, headers=headers, timeout=15)
        if resp.status_code == 200:
            result = resp.json()
            if not result.get("success"):
                return {"error": result.get("message", "API失败")}
            # 解析妙想API返回结构: data.data.llmSearchResponse.data[]
            outer = result.get("data", {})
            inner = outer.get("data", {})
            llm_resp = inner.get("llmSearchResponse", {})
            articles = llm_resp.get("data", [])
            # 转换为前端友好格式
            news_list = []
            for a in articles[:limit]:
                news_list.append({
                    "title": a.get("title", "").split(" - ")[0],  # 去掉后缀
                    "content": a.get("content", "")[:500],
                    "date": a.get("date", ""),
                    "source": a.get("source", ""),
                    "url": a.get("jumpUrl", ""),
                    "type": a.get("informationType", ""),
                })
            return news_list
        else:
            return {"error": f"API返回 {resp.status_code}", "detail": resp.text[:200]}
    except Exception as e:
        print(f"Error fetching news: {e}")
        return {"error": f"新闻获取失败: {str(e)}"}


@app.route('/')
def index():
    """看板首页"""
    return render_template('dashboard.html', fund_list=FUND_LIST)


@app.route('/api/funds/realtime')
def api_funds_realtime():
    """获取所有基金实时估值"""
    results = []
    for fund in FUND_LIST:
        data = fetch_fund_realtime(fund["code"])
        if data:
            data["custom_name"] = fund.get("name", "")
            results.append(data)
    return jsonify(results)


@app.route('/api/funds/history')
def api_funds_history():
    """获取基金历史净值"""
    fund_code = request.args.get("code", "")
    days = int(request.args.get("days", 30))
    if not fund_code:
        return jsonify({"error": "缺少基金代码"}), 400
    return jsonify(fetch_fund_nav_history(fund_code, days))


@app.route('/api/funds/history/all')
def api_funds_history_all():
    """获取所有基金历史净值"""
    days = int(request.args.get("days", 30))
    results = []
    for fund in FUND_LIST:
        data = fetch_fund_nav_history(fund["code"], days)
        if "history" in data:
            data["name"] = fund.get("name", "")
            results.append(data)
    return jsonify(results)


@app.route('/api/news')
def api_news():
    """获取财经新闻"""
    query = request.args.get("query", "财经要闻")
    return jsonify(fetch_eastmoney_news(query))


@app.route('/api/funds/list')
def api_funds_list():
    """获取配置的基金列表"""
    return jsonify(FUND_LIST)


if __name__ == '__main__':
    port = int(os.getenv("PORT", 15060))
    print(f"\n📊 基金看板已启动: http://localhost:{port}\n")
    app.run(host='0.0.0.0', port=port, debug=False)
