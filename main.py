from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import FileResponse
import pandas as pd
import os
import uuid
from pathlib import Path

# 导入核心模块
from core.data_cleaner import clean_sales_data
from core.analyzer import analyze_data
from core.reporter import generate_chart, generate_pdf_report

app = FastAPI(title="销售智能报表系统", description="上传销售数据 CSV/Excel，自动生成分析报告 PDF")

# 确保输出目录存在
os.makedirs("uploads", exist_ok=True)
os.makedirs("reports", exist_ok=True)


@app.get("/")
async def root():
    return {
        "message": "欢迎使用销售智能报表系统！",
        "instructions": "请访问 /docs 查看 API 文档并上传文件。"
    }


@app.post("/upload/", summary="上传销售数据文件")
async def upload_file(file: UploadFile = File(...)):
    """
    上传一个 CSV 或 Excel 文件，系统将自动生成分析报告 PDF。
    支持字段：order_date, product, category, quantity, sales_amount
    """
    # 1. 验证文件类型
    if not file.filename.endswith(('.csv', '.xlsx', '.xls')):
        raise HTTPException(
            status_code=400,
            detail="❌ 仅支持 .csv、.xlsx 或 .xls 格式的文件！"
        )

    # 2. 生成唯一文件名，避免冲突
    file_id = str(uuid.uuid4())
    safe_filename = f"{file_id}_{file.filename}"
    upload_path = os.path.join("uploads", safe_filename)

    # 3. 保存上传的文件
    try:
        with open(upload_path, "wb") as f:
            content = await file.read()
            f.write(content)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"❌ 文件保存失败: {str(e)}")

    # 4. 读取数据
    try:
        if file.filename.endswith('.csv'):
            df = pd.read_csv(upload_path, encoding='utf-8')
        else:
            df = pd.read_excel(upload_path)
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"❌ 文件解析失败，请检查格式: {str(e)}")

    # 5. 数据清洗与分析
    try:
        df_clean = clean_sales_data(df)
        if df_clean.empty:
            raise HTTPException(status_code=400, detail="❌ 清洗后无有效数据，请检查内容。")
        metrics = analyze_data(df_clean)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"❌ 数据分析失败: {str(e)}")

    # 6. 生成图表
    chart_path = os.path.join("reports", f"{file_id}_chart.png")
    try:
        generate_chart(metrics["monthly_trend"], chart_path)
    except Exception as e:
        # 图表失败不中断，继续生成 PDF
        print(f"⚠️ 图表生成失败: {e}")
        chart_path = None

    # 7. 生成 PDF 报告
    pdf_filename = f"{file_id}_report.pdf"
    pdf_path = os.path.join("reports", pdf_filename)
    try:
        generate_pdf_report(metrics, chart_path, pdf_path)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"❌ PDF 生成失败: {str(e)}")

    # 8. 返回下载链接
    download_url = f"/download/{pdf_filename}"
    return {
        "status": "success",
        "message": "✅ 报表生成成功！",
        "download_url": download_url,
        "metrics_preview": {
            "total_sales": metrics["total_sales"],
            "total_orders": metrics["total_orders"],
            "top_category": metrics["top_category"]
        }
    }


@app.get("/download/{filename}", summary="下载生成的 PDF 报告")
async def download_report(filename: str):
    """通过文件名下载 PDF 报告"""
    if not filename.endswith('.pdf'):
        raise HTTPException(status_code=400, detail="❌ 仅支持下载 PDF 文件")

    file_path = os.path.join("reports", filename)
    if not os.path.exists(file_path):
        raise HTTPException(status_code=404, detail="❌ 报告不存在或已过期")

    return FileResponse(
        path=file_path,
        media_type='application/pdf',
        filename=filename
    )