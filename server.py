"""
7531哲学融合助手 - 主服务文件
端口: 8003
创建时间: 2026-03-31
"""
import os
import json
import logging
import time
from datetime import datetime
from fastapi import FastAPI, Request, HTTPException
from fastapi.responses import HTMLResponse, JSONResponse, FileResponse
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
import uvicorn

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
        
        # 处理环境变量替换
        if '${DEEPSEEK_API_KEY}' in str(config):
            api_key = os.getenv('DEEPSEEK_API_KEY')
            if api_key:
                # 深度替换所有出现的 ${DEEPSEEK_API_KEY}
                config_str = json.dumps(config)
                config_str = config_str.replace('${DEEPSEEK_API_KEY}', api_key)
                config = json.loads(config_str)
        
        logger.info(f"配置文件加载成功: {config['project']['name']}")
        return config
    except Exception as e:
        logger.error(f"配置文件加载失败: {e}")
        # 返回默认配置
        return {
            "project": {
                "name": "7531哲学融合助手",
                "version": "1.0.0",
                "port": 8004,
                "description": "道家佛家儒家融合哲学研究助手"
            },
            "api": {
                "deepseek_api_key": "",
                "model": "deepseek-chat",
                "temperature": 0.7
            }
        }

config = load_config()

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

def calculate_fengshui_score(data):
    """计算风水评分"""
    score = 50  # 基础分
    
    # 分析方位
    direction = data.get('direction', '')
    if direction in ['南', '东南']:
        score += 20
    elif direction in ['东', '西南']:
        score += 10
    elif direction in ['北', '西北']:
        score -= 10
    
    # 分析环境
    environment = data.get('environment', {})
    if environment.get('has_water', False):
        score += 15
    if environment.get('has_mountain', False):
        score += 10
    if environment.get('noise_level', 0) > 70:
        score -= 20
    
    # 分析室内布局
    layout = data.get('layout', {})
    if layout.get('door_window_alignment', False):
        score -= 15
    if layout.get('bed_facing_door', False):
        score -= 10
    if layout.get('kitchen_toilet_proximity', False):
        score -= 20
    
    return max(0, min(100, score))

def get_fengshui_suggestions(data):
    """获取风水建议"""
    score = calculate_fengshui_score(data)
    
    if score >= 80:
        return [
            "风水极佳，保持现状",
            "定期清洁，保持能量流动",
            "可适当增加绿植增强生气"
        ]
    elif score >= 60:
        return [
            "风水良好，有改进空间",
            "调整家具位置优化气流",
            "增加照明提升阳气"
        ]
    elif score >= 40:
        return [
            "风水一般，建议调整",
            "避免大门直对窗户",
            "调整床位方向",
            "增加屏风或帘子化解冲煞"
        ]
    else:
        return [
            "风水较差，急需调整",
            "请专业风水师实地勘察",
            "考虑调整房屋用途",
            "增加风水摆件化解不利"
        ]

# ==================== API端点 ====================
@app.get("/", response_class=HTMLResponse)
async def root():
    """首页"""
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
                max-width: 800px;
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
            }}
            .endpoint-card h3 {{
                margin-top: 0;
                color: #667eea;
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
            
            <h3>系统状态</h3>
            <ul>
                <li>服务状态: <strong style="color: green;">正常运行</strong></li>
                <li>启动时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</li>
                <li>API密钥: {'已配置' if config['api']['deepseek_api_key'] else '未配置'}</li>
            </ul>
            
            <h3>可用API端点</h3>
            <div class="endpoints">
                <div class="endpoint-card">
                    <h3>健康检查</h3>
                    <p>检查服务健康状况</p>
                    <code>GET /health</code>
                </div>
                <div class="endpoint-card">
                    <h3>系统状态</h3>
                    <p>获取系统详细状态</p>
                    <code>GET /status</code>
                </div>
                <div class="endpoint-card">
                    <h3>易经卦象</h3>
                    <p>获取指定卦象信息</p>
                    <code>GET /api/v1/yijing/{{卦号}}</code>
                </div>
                <div class="endpoint-card">
                    <h3>风水分析</h3>
                    <p>分析风水布局</p>
                    <code>POST /api/v1/fengshui/analyze</code>
                </div>
            </div>
            
            <h3>功能特色</h3>
            <ul>
                <li>易经64卦解读与占卜</li>
                <li>风水布局分析与建议</li>
                <li>中医养生指导</li>
                <li>儒释道三家哲学融合</li>
                <li>天文地理人文综合分析</li>
            </ul>
        </div>
        
        <footer>
            <p>© 2026 {config['project']['name']} - 基于FastAPI构建</p>
            <p>访问 <a href="/docs">API文档</a> 查看完整接口</p>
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
        "uptime": "正在运行"
    }

@app.get("/status")
async def get_status():
    """获取系统状态"""
    return {
        "project": config['project']['name'],
        "version": config['project']['version'],
        "port": config['project']['port'],
        "description": config['project']['description'],
        "features": config['features'],
        "api_status": {
            "configured": bool(config['api']['deepseek_api_key']),
            "model": config['api']['model'],
            "temperature": config['api']['temperature']
        },
        "system": {
            "python_version": os.sys.version,
            "platform": os.sys.platform,
            "current_time": datetime.now().isoformat()
        }
    }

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

@app.post("/api/v1/fengshui/analyze")
async def analyze_fengshui(request: Request):
    """风水分析"""
    try:
        data = await request.json()
        
        score = calculate_fengshui_score(data)
        suggestions = get_fengshui_suggestions(data)
        
        # 风险等级评估
        if score >= 80:
            risk_level = "低风险"
        elif score >= 60:
            risk_level = "较低风险"
        elif score >= 40:
            risk_level = "中等风险"
        else:
            risk_level = "高风险"
        
        return {
            "fengshui_score": score,
            "risk_level": risk_level,
            "suggestions": suggestions,
            "detailed_analysis": {
                "orientation_analysis": f"方位 {data.get('direction', '未知')} 分析完成",
                "environment_analysis": "环境因素已考虑",
                "layout_analysis": "室内布局已评估"
            },
            "recommended_actions": [
                "保持房屋整洁通风",
                "定期调整家具位置",
                "根据季节调整装饰"
            ]
        }
    except Exception as e:
        logger.error(f"风水分析失败: {e}")
        raise HTTPException(status_code=500, detail=f"分析失败: {str(e)}")

@app.get("/api/v1/philosophy/discuss")
async def discuss_philosophy(topic: str = "生命的意义"):
    """哲学讨论"""
    topics = {
        "生命的意义": "生命的意义在于体验、成长和贡献。道家讲顺应自然，佛家讲觉悟解脱，儒家讲修身齐家治国平天下。",
        "幸福之道": "幸福来自内心平和、人际关系和谐、有意义的工作。知足常乐，随遇而安。",
        "人际关系": "儒家强调仁爱忠恕，道家强调自然无为，佛家强调慈悲智慧。",
        "工作与生活": "工作要有意义，生活要有品质。张弛有度，平衡发展。"
    }
    
    answer = topics.get(topic, "这个问题值得深入思考。建议结合儒释道三家智慧，找到适合自己的答案。")
    
    return {
        "topic": topic,
        "answer": answer,
        "perspectives": {
            "daoism": "道家视角：顺应自然，无为而治",
            "buddhism": "佛家视角：缘起性空，慈悲智慧", 
            "confucianism": "儒家视角：仁义礼智信，修齐治平"
        }
    }

# ==================== 应用事件 ====================
@app.on_event("startup")
async def startup_event():
    """应用启动事件"""
    logger.info("=" * 60)
    logger.info(f"启动 {config['project']['name']}")
    logger.info(f"版本: {config['project']['version']}")
    logger.info(f"端口: {config['project']['port']}")
    logger.info(f"描述: {config['project']['description']}")
    logger.info("=" * 60)
    
    # 检查API密钥
    if not config['api']['deepseek_api_key']:
        logger.warning("DeepSeek API密钥未配置，部分功能可能受限")
    else:
        logger.info("DeepSeek API密钥已配置")

@app.on_event("shutdown")
async def shutdown_event():
    """应用关闭事件"""
    logger.info(f"{config['project']['name']} 正在关闭...")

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