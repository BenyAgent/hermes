"""
天团视觉 MCP Server v1.0 — 硅基流动 Vision API
Stdio JSON-RPC MCP 协议，直接接入 CodeBuddy
工具: analyze_image (describe/ocr/ui-review/chart-data)
"""
import sys
import os
import json
import base64
import io
from pathlib import Path

# 读取 API Key
API_KEY = os.environ.get("SILICONFLOW_API_KEY", "")
if not API_KEY:
    try:
        mj = Path(os.path.expanduser("~/.codebuddy/models.json"))
        if mj.exists():
            models = json.loads(mj.read_text(encoding="utf-8"))
            for m in models.get("models", []):
                if "deepseek" in m.get("id", "").lower():
                    API_KEY = m.get("apiKey", "")
                    if API_KEY:
                        break
    except Exception:
        pass

try:
    from openai import OpenAI
    client = OpenAI(api_key=API_KEY, base_url="https://api.siliconflow.cn/v1")
    VISION_MODEL = "Qwen/Qwen2.5-VL-72B-Instruct"
    HAS_OPENAI = True
except ImportError:
    HAS_OPENAI = False
    VISION_MODEL = "N/A"

PROMPTS = {
    "describe": "请详细描述这张图片。包括: 主体内容、背景/环境、颜色风格、可见文字、关键元素、整体构图。用中文回答。",
    "ocr": "请逐字提取这张图片中的所有文字，保持原有结构和格式(标题、列表、列等)。如果没有文字就说没有。用中文回答。",
    "ui-review": "你是一位UI/UX设计审查专家。分析这张界面截图。提供: (1)优点——哪里做得好 (2)问题——可用性或设计缺陷 (3)具体可操作的改进建议。用中文回答，结构化输出。",
    "chart-data": "提取这张图表中的所有数据。列出: 图表标题、坐标轴标签、所有数据点/系列及数值、趋势摘要。用中文回答。",
    "general": "请分析这张图片。描述你看到的所有内容，包括文字、图形、布局等。用中文回答。",
}

def encode_image(path: str) -> str:
    p = Path(path)
    if not p.exists():
        return None
    ext = p.suffix.lower().replace(".", "")
    mime_map = {"jpg": "jpeg", "jpeg": "jpeg", "png": "png", "gif": "gif", "webp": "webp", "bmp": "bmp"}
    mime = mime_map.get(ext, "jpeg")
    data = base64.b64encode(p.read_bytes()).decode()
    return f"data:image/{mime};base64,{data}"

def handle_request(request: dict) -> dict:
    """处理单个 MCP JSON-RPC 请求"""
    method = request.get("method", "")
    req_id = request.get("id", 0)
    
    if method == "initialize":
        return {
            "jsonrpc": "2.0", "id": req_id,
            "result": {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "tiantuan-vision", "version": "1.0.0"}
            }
        }
    
    elif method == "tools/list":
        return {
            "jsonrpc": "2.0", "id": req_id,
            "result": {"tools": [{
                "name": "analyze_image",
                "description": "分析图片内容。支持: describe(描述)/ocr(提取文字)/ui-review(UI审查)/chart-data(图表数据)/general(通用)",
                "inputSchema": {
                    "type": "object",
                    "properties": {
                        "image_path": {"type": "string", "description": "图片文件的绝对路径"},
                        "mode": {
                            "type": "string",
                            "enum": ["describe", "ocr", "ui-review", "chart-data", "general"],
                            "description": "分析模式",
                            "default": "describe"
                        }
                    },
                    "required": ["image_path"]
                }
            }]}
        }
    
    elif method == "tools/call":
        tool_name = request.get("params", {}).get("name", "")
        args = request.get("params", {}).get("arguments", {})
        
        if tool_name != "analyze_image":
            return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"未知工具: {tool_name}"}}
        
        image_path = args.get("image_path", "")
        mode = args.get("mode", "describe")
        
        if not HAS_OPENAI:
            return {
                "jsonrpc": "2.0", "id": req_id,
                "result": {"content": [{"type": "text", "text": "错误: 未安装 openai 包。请执行: pip install openai"}]}
            }
        
        if not API_KEY:
            return {
                "jsonrpc": "2.0", "id": req_id,
                "result": {"content": [{"type": "text", "text": "错误: SILICONFLOW_API_KEY 未设置"}]}
            }
        
        b64 = encode_image(image_path)
        if b64 is None:
            return {
                "jsonrpc": "2.0", "id": req_id,
                "result": {"content": [{"type": "text", "text": f"错误: 图片文件不存在: {image_path}"}]}
            }
        
        prompt = PROMPTS.get(mode, PROMPTS["describe"])
        
        try:
            response = client.chat.completions.create(
                model=VISION_MODEL,
                messages=[{
                    "role": "user",
                    "content": [
                        {"type": "image_url", "image_url": {"url": b64}},
                        {"type": "text", "text": prompt},
                    ]
                }],
                max_tokens=2048,
            )
            result_text = response.choices[0].message.content
            return {
                "jsonrpc": "2.0", "id": req_id,
                "result": {"content": [{"type": "text", "text": result_text}]}
            }
        except Exception as e:
            return {
                "jsonrpc": "2.0", "id": req_id,
                "result": {"content": [{"type": "text", "text": f"分析失败: {str(e)}"}]}
            }
    
    elif method == "notifications/initialized":
        return None  # 无需响应
    
    else:
        return {"jsonrpc": "2.0", "id": req_id, "error": {"code": -32601, "message": f"未知方法: {method}"}}

def main():
    """MCP Stdio 主循环"""
    if not HAS_OPENAI:
        sys.stderr.write("[vision-mcp] 警告: openai 未安装, pip install openai\n")
    
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            request = json.loads(line)
            response = handle_request(request)
            if response is not None:
                sys.stdout.write(json.dumps(response, ensure_ascii=False) + "\n")
                sys.stdout.flush()
        except json.JSONDecodeError:
            continue
        except Exception as e:
            err = {"jsonrpc": "2.0", "id": 0, "error": {"code": -32603, "message": str(e)}}
            sys.stdout.write(json.dumps(err, ensure_ascii=False) + "\n")
            sys.stdout.flush()

if __name__ == "__main__":
    main()
