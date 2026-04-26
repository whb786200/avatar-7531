"""
7531哲学融合助手 - 增强版主服务文件
端口: 8003
创建时间: 2026-03-31
支持多模型切换：MiniMax/DeepSeek等
"""

import os
import json
import logging
import time
import sys
if sys.platform == "win32":
    import io
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", line_buffering=True)
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", line_buffering=True)
from datetime import datetime
from typing import Dict, List, Optional
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
import uvicorn
from contextlib import asynccontextmanager
from im_integration.manager import IMManager

# 添加模型管理器路径
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'model_manager'))
try:
    from model_manager import get_model_manager, chat_completion, list_models, switch_model
    MODEL_MANAGER_AVAILABLE = True
except ImportError:
    MODEL_MANAGER_AVAILABLE = False
    print("警告：模型管理器未找到，将使用简化模式")

# ==================== 配置日志 ====================
def setup_logging():
    """配置日志系统"""
    log_dir = "logs"
    os.makedirs(log_dir, exist_ok=True)
    
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.FileHandler(f'{log_dir}/server.log', encoding='utf-8'),
            logging.StreamHandler()
        ]
    )
    return logging.getLogger(__name__)

logger = setup_logging()

# ==================== 读取配置 ====================
def load_config():
    """读取配置文件"""
    try:
        with open('data/config.json', 'r', encoding='utf-8') as f:
            config = json.load(f)
        
        logger.info(f"配置文件加载成功: {config['project']['name']}")
        return config
    except Exception as e:
        logger.error(f"配置文件加载失败: {e}")
        # 返回默认配置
        return {
            "project": {
                "name": "7531哲学融合助手",
                "version": "1.0.0",
                "port": 8003,
                "description": "道家佛家儒家融合哲学研究助手"
            },
            "api": {
                "provider": "minimax",
                "api_key": "sk-cp-PXQmb1JKnHZMvKf7oTSlPUoHfohYbAxifFFzQsvyGVpVIZ9hyvg75cQjdGWNxkJavsfbN0Wzky-KOrIN_tdtjEUIPCgJadGl_KZiM1zIBuqQsT7_Gx7JWLY",
                "model": "MiniMax-M2.7-highspeed",
                "base_url": "https://api.minimaxi.com/v1",
                "temperature": 0.8,
                "max_tokens": 4096
            }
        }

config = load_config()

# ==================== 初始化模型管理器 ====================
if MODEL_MANAGER_AVAILABLE:
    try:
        model_manager = get_model_manager()
        logger.info("模型管理器初始化成功")
    except Exception as e:
        logger.error(f"模型管理器初始化失败: {e}")
        MODEL_MANAGER_AVAILABLE = False
else:
    logger.warning("使用简化模式，模型管理器不可用")

# ==================== AI辅助函数 ====================
async def ask_ai_philosophy(question: str, context: str = "") -> Dict:
    """向AI询问哲学问题"""
    if not MODEL_MANAGER_AVAILABLE:
        return {
            "answer": "抱歉，AI服务暂时不可用。请稍后再试。",
            "source": "本地知识库"
        }
    
    try:
        messages = [
            {"role": "system", "content": """你是一位精通儒释道三家哲学的智慧导师。请以中国传统文化为基础，融合易经、风水、中医等知识，给出深入浅出的回答。

回答要求：
1. 从道家、佛家、儒家三个角度分别阐述
2. 引用经典典籍（道德经、金刚经、论语等）
3. 结合现代生活实际应用
4. 语言亲切自然，避免过于学术化
5. 给出具体的实践建议

请用中文回答，保持温暖、智慧的语调。"""},
            {"role": "user", "content": f"问题：{question}\n\n上下文：{context}"}
        ]
        
        response = chat_completion(
            messages,
            model_id="minimax_m2_7_highspeed",
            temperature=0.8,
            max_tokens=2048
        )
        
        return {
            "answer": response['content'],
            "source": "AI哲学导师",
            "model": response['model'],
            "tokens_used": response['usage']['total_tokens']
        }
        
    except Exception as e:
        logger.error(f"AI查询失败: {e}")
        return {
            "answer": f"思考这个问题时遇到了一些困难：{str(e)}。建议您静心思考，或者换个时间再来探讨。",
            "source": "本地知识库",
            "error": str(e)
        }

async def ai_yijing_divination(question: str, method: str = "六爻") -> Dict:
    """AI辅助易经占卜"""
    if not MODEL_MANAGER_AVAILABLE:
        return {
            "gua": "无法进行AI占卜，请手动指定卦号",
            "advice": "建议静心思考，顺其自然"
        }
    
    try:
        messages = [
            {"role": "system", "content": """你是一位精通易经的占卜师。请根据用户的问题，模拟易经占卜的过程，给出卦象解释和建议。

占卜流程：
1. 分析问题的核心矛盾
2. 推荐合适的卦象（1-64卦）
3. 解释卦辞和爻辞
4. 给出具体的行动建议
5. 提醒占卜的局限性

请用温暖、智慧的语气回答，避免绝对化的断言。"""},
            {"role": "user", "content": f"占卜问题：{question}\n\n占卜方法：{method}\n\n请为我进行一次易经占卜。"}
        ]
        
        response = chat_completion(messages, temperature=0.7, max_tokens=1024)
        
        return {
            "divination_method": method,
            "question": question,
            "interpretation": response['content'],
            "source": "AI占卜师",
            "note": "易经占卜仅供参考，真正的智慧来自内心的觉察。"
        }
        
    except Exception as e:
        logger.error(f"AI占卜失败: {e}")
        return {
            "divination_method": method,
            "question": question,
            "interpretation": "占卜过程中遇到了一些阻碍，建议您静心片刻后重新尝试。",
            "note": "时机未到，请耐心等待。"
        }

async def ai_fengshui_analysis(data: Dict) -> Dict:
    """AI辅助风水分析"""
    if not MODEL_MANAGER_AVAILABLE:
        return {
            "analysis": "AI分析功能暂不可用",
            "suggestions": ["保持房屋整洁", "注意通风采光"]
        }
    
    try:
        # 将风水数据转换为文本描述
        description = f"""
房屋信息：
- 方位：{data.get('direction', '未知')}
- 户型：{data.get('layout_type', '未知')}
- 面积：{data.get('area', '未知')}平方米
- 楼层：{data.get('floor', '未知')}

特殊要求：{data.get('special_requirements', '无')}
"""
        
        messages = [
            {"role": "system", "content": """你是一位资深风水师，精通传统风水理论和现代环境科学。

请根据提供的房屋信息，进行风水分析：
1. 分析方位吉凶（八卦方位与五行）
2. 评估室内布局（门窗、卧室、厨房、卫生间）
3. 考虑外部环境（道路、建筑、山水）
4. 给出具体的调整建议
5. 推荐合适的化解方法

请结合传统智慧和现代生活实际，给出实用建议。"""},
            {"role": "user", "content": f"请为以下房屋进行风水分析：\n\n{description}"}
        ]
        
        response = chat_completion(messages, temperature=0.6, max_tokens=1536)
        
        return {
            "ai_analysis": response['content'],
            "data_provided": data,
            "source": "AI风水师",
            "disclaimer": "风水分析仅供参考，真正的幸福来自内心的平和。"
        }
        
    except Exception as e:
        logger.error(f"AI风水分析失败: {e}")
        return {
            "analysis": "风水分析遇到技术问题",
            "suggestions": ["保持房屋整洁通风", "根据感觉调整布局"],
            "error": str(e)
        }

# ==================== 创建FastAPI应用 ====================
app = FastAPI(
    title=config['project']['name'],
    description=config['project']['description'],
    version=config['project']['version'],
    docs_url="/docs",
    redoc_url="/redoc"
)

# 配置CORS
origins = config.get('security', {}).get('allowed_origins', ["*"])
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 挂载静态文件
static_dir = "static"
os.makedirs(static_dir, exist_ok=True)
app.mount("/static", StaticFiles(directory=static_dir), name="static")

# ==================== 工具函数 ====================
def get_gua_name(gua_number):
    """获取卦名"""
    gua_names = {
        1: "乾为天", 2: "坤为地", 3: "水雷屯", 4: "山水蒙",
        5: "水天需", 6: "天水讼", 7: "地水师", 8: "水地比",
        9: "风天小畜", 10: "天泽履", 11: "地天泰", 12: "天地否",
        13: "天火同人", 14: "火天大有", 15: "地山谦", 16: "雷地豫",
        17: "泽雷随", 18: "山风蛊", 19: "地泽临", 20: "风地观",
        21: "火雷噬嗑", 22: "山火贲", 23: "山地剥", 24: "地雷复",
        25: "天雷无妄", 26: "山天大畜", 27: "山雷颐", 28: "泽风大过",
        29: "坎为水", 30: "离为火", 31: "泽山咸", 32: "雷风恒",
        33: "天山遁", 34: "雷天大壮", 35: "火地晋", 36: "地火明夷",
        37: "风火家人", 38: "火泽睽", 39: "水山蹇", 40: "雷水解",
        41: "山泽损", 42: "风雷益", 43: "泽天夬", 44: "天风姤",
        45: "泽地萃", 46: "地风升", 47: "泽水困", 48: "水风井",
        49: "泽火革", 50: "火风鼎", 51: "震为雷", 52: "艮为山",
        53: "风山渐", 54: "雷泽归妹", 55: "雷火丰", 56: "火山旅",
        57: "巽为风", 58: "兑为泽", 59: "风水涣", 60: "水泽节",
        61: "风泽中孚", 62: "雷山小过", 63: "水火既济", 64: "火水未济"
    }
    return gua_names.get(gua_number, "未知卦")

def get_gua_interpretation(gua_number):
    """获取卦象解释"""
    interpretations = {
        1: "乾卦象征天，代表刚健、创造、进取。表示事业顺利，但需保持谦虚。",
        2: "坤卦象征地，代表柔顺、包容、承载。表示需要耐心和坚持。",
        11: "泰卦象征通达顺利，天地交泰。表示事情正在向好的方向发展。",
        12: "否卦象征闭塞不通，天地不交。表示需要等待时机，不可急躁。",
        63: "既济卦象征完成成功，水火相济。表示事情基本完成，但需谨慎收尾。",
        64: "未济卦象征未完成，火水未济。表示事情尚未完成，需要继续努力。"
    }
    return interpretations.get(gua_number, "此卦象的解释需要结合具体情境分析。")

# ==================== API端点 ====================
@app.get("/", response_class=HTMLResponse)
async def root():
    """首页 - 返回静态 index.html"""
    index_file = os.path.join(static_dir, "index.html")
    if os.path.exists(index_file):
        return FileResponse(index_file)
    # fallback: 原内嵌 HTML
    ai_status = "已启用" if MODEL_MANAGER_AVAILABLE else "未启用"
    html_content = f"""
    <!DOCTYPE html>
    <html lang="zh-CN">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>{config['project']['name']}</title>
        <style>
            body {{
                font-family: 'Microsoft YaHei', sans-serif;
                max-width: 900px;
                margin: 0 auto;
                padding: 20px;
                background-color: #f5f5f5;
                color: #333;
            }}
            header {{
                text-align: center;
                padding: 20px 0;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                border-radius: 10px;
                margin-bottom: 30px;
            }}
            h1 {{
                margin: 0;
                font-size: 2.5em;
            }}
            .subtitle {{
                font-size: 1.2em;
                opacity: 0.9;
            }}
            .container {{
                background: white;
                padding: 30px;
                border-radius: 10px;
                box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            }}
            .status-badge {{
                display: inline-block;
                padding: 5px 15px;
                border-radius: 20px;
                font-weight: bold;
                margin-left: 10px;
            }}
            .status-active {{
                background: #10b981;
                color: white;
            }}
            .status-inactive {{
                background: #ef4444;
                color: white;
            }}
            .endpoints {{
                display: grid;
                grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
                gap: 20px;
                margin-top: 30px;
            }}
            .endpoint-card {{
                background: #f8f9fa;
                padding: 20px;
                border-radius: 8px;
                border-left: 4px solid #667eea;
                transition: transform 0.2s;
            }}
            .endpoint-card:hover {{
                transform: translateY(-5px);
                box-shadow: 0 5px 15px rgba(0,0,0,0.1);
            }}
            .endpoint-card h3 {{
                margin-top: 0;
                color: #667eea;
            }}
            .ai-feature {{
                background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%);
                border-color: #f5576c;
            }}
            .ai-feature h3 {{
                color: #f5576c;
            }}
            code {{
                background: #e9ecef;
                padding: 2px 6px;
                border-radius: 4px;
                font-family: monospace;
            }}
            footer {{
                text-align: center;
                margin-top: 40px;
                padding-top: 20px;
                border-top: 1px solid #ddd;
                color: #666;
            }}
            .model-info {{
                background: #e8f4fd;
                padding: 15px;
                border-radius: 8px;
                margin: 20px 0;
            }}
        </style>
    </head>
    <body>
        <header>
            <h1>{config['project']['name']}</h1>
            <div class="subtitle">版本 {config['project']['version']} - 端口 {config['project']['port']}</div>
        </header>
        
        <div class="container">
            <h2>欢迎使用哲学融合助手</h2>
            <p>{config['project']['description']}</p>
            
            <div class="model-info">
                <h3>🤖 AI模型状态</h3>
                <p>当前模型: <strong>{config['api']['model']}</strong></p>
                <p>模型提供商: <strong>{config['api']['provider']}</strong></p>
                <p>AI功能状态: 
                    <span class="status-badge {'status-active' if MODEL_MANAGER_AVAILABLE else 'status-inactive'}">
                        {ai_status}
                    </span>
                </p>
                {'<p>🎯 支持多模型切换：MiniMax高速版/标准版、DeepSeek等</p>' if MODEL_MANAGER_AVAILABLE else ''}
            </div>
            
            <h3>系统状态</h3>
            <ul>
                <li>服务状态: <strong style="color: green;">正常运行</strong></li>
                <li>启动时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</li>
                <li>API配置: {'✅ 已配置' if config['api']['api_key'] else '❌ 未配置'}</li>
                <li>AI引擎: {'✅ 已启用' if MODEL_MANAGER_AVAILABLE else '❌ 未启用'}</li>
            </ul>
            
            <h3>📚 可用API端点</h3>
            <div class="endpoints">
                <div class="endpoint-card">
                    <h3>📊 系统状态</h3>
                    <p>获取系统详细状态和模型信息</p>
                    <code>GET /api/v1/status</code>
                </div>
                
                <div class="endpoint-card ai-feature">
                    <h3>🧠 AI哲学问答</h3>
                    <p>向AI哲学导师提问</p>
                    <code>POST /api/v1/ai/philosophy/ask</code>
                </div>
                
                <div class="endpoint-card">
                    <h3>📜 易经卦象</h3>
                    <p>获取指定卦象信息</p>
                    <code>GET /api/v1/yijing/{{卦号}}</code>
                </div>
                
                <div class="endpoint-card ai-feature">
                    <h3>🔮 AI易经占卜</h3>
                    <p>AI辅助易经占卜</p>
                    <code>POST /api/v1/ai/yijing/divination</code>
                </div>
                
                <div class="endpoint-card">
                    <h3>🏠 风水分析</h3>
                    <p>传统风水分析</p>
                    <code>POST /api/v1/fengshui/analyze</code>
                </div>
                
                <div class="endpoint-card ai-feature">
                    <h3>🌿 AI风水分析</h3>
                    <p>AI深度风水分析</p>
                    <code>POST /api/v1/ai/fengshui/analyze</code>
                </div>
                
                <div class="endpoint-card">
                    <h3>🔄 模型管理</h3>
                    <p>查看和切换AI模型</p>
                    <code>GET /api/v1/models</code>
                </div>
            </div>
            
            <h3>✨ 功能特色</h3>
            <ul>
                <li>🤖 <strong>AI增强哲学讨论</strong> - 基于MiniMax大模型的智能对话</li>
                <li>🔮 <strong>AI易经占卜</strong> - 智能卦象解读与建议</li>
                <li>🏠 <strong>AI风水分析</strong> - 深度环境能量评估</li>
                <li>🔄 <strong>多模型切换</strong> - 支持MiniMax/DeepSeek等模型</li>
                <li>📊 <strong>智能成本优化</strong> - 根据任务自动选择最优模型</li>
                <li>🎯 <strong>任务特定优化</strong> - 不同任务使用不同模型参数</li>
            </ul>
        </div>
        
        <footer>
            <p>© 2026 {config['project']['name']} - 基于FastAPI构建 | 模型：{config['api']['model']}</p>
            <p>访问 <a href="/docs">API文档</a> 查看完整接口 | <a href="/api/v1/models">查看可用模型</a></p>
        </footer>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content)

@app.get("/health")
async def health_check():
    """健康检查端点"""
    return {
        "status": "healthy",
        "timestamp": time.time(),
        "service": config['project']['name'],
        "version": config['project']['version'],
        "model_status": "active" if MODEL_MANAGER_AVAILABLE else "inactive",
        "current_model": config['api']['model'] if MODEL_MANAGER_AVAILABLE else "none"
    }

@app.get("/api/v1/status")
async def get_status():
    """获取系统状态"""
    if MODEL_MANAGER_AVAILABLE:
        try:
            models = list_models()
            current_model = model_manager.active_model if hasattr(model_manager, 'active_model') else config['api']['model']
        except:
            models = []
            current_model = config['api']['model']
    else:
        models = []
        current_model = config['api']['model']
    
    return {
        "project": config['project']['name'],
        "version": config['project']['version'],
        "port": config['project']['port'],
        "description": config['project']['description'],
        "api_config": {
            "provider": config['api']['provider'],
            "model": config['api']['model'],
            "base_url": config['api']['base_url'],
            "temperature": config['api']['temperature'],
            "max_tokens": config['api']['max_tokens']
        },
        "ai_capabilities": {
            "model_manager_available": MODEL_MANAGER_AVAILABLE,
            "current_model": current_model,
            "available_models": len(models),
            "features": ["哲学问答", "易经占卜", "风水分析"] if MODEL_MANAGER_AVAILABLE else []
        },
        "system": {
            "python_version": sys.version,
            "platform": sys.platform,
            "current_time": datetime.now().isoformat(),
            "working_directory": os.getcwd()
        }
    }

@app.get("/im/status")
async def im_status():
    """获取IM集成状态"""
    if not hasattr(app.state, 'im_manager'):
        return JSONResponse({"detail": "IM管理器未初始化"}, status_code=503)
    return app.state.im_manager.get_status()

# ==================== 传统API端点 ====================
@app.get("/api/v1/yijing/{gua_number}")
async def get_yijing_gua(gua_number: int):
    """获取易经卦象"""
    if 1 <= gua_number <= 64:
        return {
            "gua_number": gua_number,
            "gua_name": get_gua_name(gua_number),
            "interpretation": get_gua_interpretation(gua_number),
            "advice": "建议：静心思考，顺应自然，等待时机。",
            "character": {
                "上卦": get_gua_name(gua_number)[0],
                "下卦": get_gua_name(gua_number)[2] if len(get_gua_name(gua_number)) > 2 else "",
                "五行": "需结合具体卦象分析",
                "方位": "需结合具体卦象分析"
            }
        }
    raise HTTPException(status_code=400, detail="卦号必须在1-64之间")

# ==================== AI增强API端点 ====================
@app.post("/api/v1/ai/philosophy/ask")
async def ai_philosophy_ask(request: Request):
    """AI哲学问答"""
    try:
        data = await request.json()
        question = data.get('question', '')
        context = data.get('context', '')
        
        if not question:
            raise HTTPException(status_code=400, detail="问题不能为空")
        
        result = await ask_ai_philosophy(question, context)
        
        return {
            "success": True,
            "question": question,
            "answer": result['answer'],
            "source": result['source'],
            "model_used": result.get('model', config['api']['model']),
            "tokens_used": result.get('tokens_used', 0),
            "timestamp": datetime.now().isoformat()
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"哲学问答失败: {e}")
        raise HTTPException(status_code=500, detail=f"思考失败: {str(e)}")

@app.post("/api/v1/ai/yijing/divination")
async def ai_yijing_divination_endpoint(request: Request):
    """AI易经占卜"""
    try:
        data = await request.json()
        question = data.get('question', '')
        method = data.get('method', '六爻')
        
        if not question:
            raise HTTPException(status_code=400, detail="占卜问题不能为空")
        
        result = await ai_yijing_divination(question, method)
        
        return {
            "success": True,
            "divination": result,
            "timestamp": datetime.now().isoformat(),
            "note": "易经占卜仅供参考，真正的智慧来自实践与体验。"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"AI占卜失败: {e}")
        raise HTTPException(status_code=500, detail=f"占卜失败: {str(e)}")

@app.post("/api/v1/ai/fengshui/analyze")
async def ai_fengshui_analyze_endpoint(request: Request):
    """AI风水分析"""
    try:
        data = await request.json()
        
        if not data:
            raise HTTPException(status_code=400, detail="风水数据不能为空")
        
        result = await ai_fengshui_analysis(data)
        
        return {
            "success": True,
            "analysis": result,
            "timestamp": datetime.now().isoformat(),
            "disclaimer": "风水分析融合传统智慧与现代科学，仅供参考。"
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"AI风水分析失败: {e}")
        raise HTTPException(status_code=500, detail=f"风水分析失败: {str(e)}")

# ==================== 模型管理API ====================
@app.get("/api/v1/models")
async def get_available_models():
    """获取可用模型列表"""
    if not MODEL_MANAGER_AVAILABLE:
        raise HTTPException(status_code=503, detail="模型管理器不可用")
    
    try:
        models = list_models()
        return {
            "success": True,
            "models": models,
            "current_model": model_manager.active_model,
            "total_models": len(models),
            "model_manager": "active"
        }
    except Exception as e:
        logger.error(f"获取模型列表失败: {e}")
        raise HTTPException(status_code=500, detail=f"获取模型失败: {str(e)}")

@app.post("/api/v1/models/switch")
async def switch_ai_model(request: Request):
    """切换AI模型"""
    if not MODEL_MANAGER_AVAILABLE:
        raise HTTPException(status_code=503, detail="模型管理器不可用")
    
    try:
        data = await request.json()
        model_id = data.get('model_id', '')
        
        if not model_id:
            raise HTTPException(status_code=400, detail="模型ID不能为空")
        
        success = switch_model(model_id)
        
        if success:
            return {
                "success": True,
                "message": f"已切换到模型: {model_id}",
                "new_model": model_id,
                "previous_model": model_manager.active_model
            }
        else:
            raise HTTPException(status_code=400, detail=f"切换模型失败: {model_id}")
            
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"切换模型失败: {e}")
        raise HTTPException(status_code=500, detail=f"切换失败: {str(e)}")

# ==================== 应用事件 ====================
def lark_chat_handler(messages, app_state):
    """处理飞书聊天消息（流式）"""
    from core.chat_engine import chat_stream
    return chat_stream(messages, app_state)

class _NullMCPManager:
    """空 MCP 管理器 stub，避免 chat_engine 报 AttributeError"""
    def get_openai_tools(self): return []
    def resolve_mcp_tool(self, name): return None
    async def call_tool(self, *args, **kwargs): return "MCP未配置"

@app.on_event("startup")
async def startup_event():
    """应用启动事件"""
    logger.info("=" * 60)
    logger.info(f"启动 {config['project']['name']}")
    logger.info(f"版本: {config['project']['version']}")
    logger.info(f"端口: {config['project']['port']}")
    logger.info(f"描述: {config['project']['description']}")
    logger.info(f"AI模型: {config['api']['model']}")
    logger.info(f"模型管理器: {'已启用' if MODEL_MANAGER_AVAILABLE else '未启用'}")
    logger.info("=" * 60)

    # 初始化 skill_manager
    from core.skill_manager import SkillManager
    from pathlib import Path
    skills_dir = Path(__file__).parent / "skills"
    app.state.skill_manager = SkillManager(skills_dir)
    logger.info(f"技能管理器已初始化，技能目录: {skills_dir}")

    # 初始化 mcp_manager（空 stub）
    app.state.mcp_manager = _NullMCPManager()

    # 初始化飞书集成
    app.state.im_manager = IMManager()
    app.state.im_manager.setup_chat_handler(lambda msgs: lark_chat_handler(msgs, app.state))
    await app.state.im_manager.load_from_config()

    if MODEL_MANAGER_AVAILABLE:
        logger.info(f"当前活跃模型: {model_manager.active_model}")
        available_models = list_models()
        logger.info(f"可用模型数量: {len(available_models)}")
    else:
        logger.warning("模型管理器未启用，AI功能将受限")

@app.on_event("shutdown")
async def shutdown_event():
    """应用关闭事件"""
    logger.info(f"{config['project']['name']} 正在关闭...")
    if hasattr(app.state, 'im_manager'):
        await app.state.im_manager.cleanup()

# ==================== 主程序 ====================
if __name__ == "__main__":
    port = config['project']['port']
    logger.info(f"启动服务，监听端口: {port}")
    
    uvicorn.run(
        app,
        host="0.0.0.0",
        port=port,
        log_level="info",
        access_log=True
    )