# 📊 智能销售报表系统（FastAPI + PDF）

一个基于 **FastAPI** 的自动化销售数据分析工具。上传 CSV 文件，自动生成包含关键指标和趋势图的专业 PDF 报告！

![Demo](demo.png)

## ✨ 功能亮点

- ✅ 一键上传销售数据（CSV 格式）
- ✅ 自动计算：总销售额、订单数、客单价、最畅销品类
- ✅ 生成月度趋势折线图
- ✅ 输出精美 PDF 报告（英文版，兼容所有系统）
- ✅ RESTful API 设计，支持前端集成

## 🛠️ 技术栈

- **后端**: FastAPI, Uvicorn
- **数据处理**: Pandas, NumPy
- **可视化**: Matplotlib, Seaborn
- **PDF 生成**: fpdf2

## ▶️ 快速启动

1. 克隆项目：
   ```bash
   git clone https://github.com/你的用户名/sales-report-api.git
   cd sales-report-api
   
安装依赖：
Bash
编辑
pip install -r requirements.txt
启动服务：
Bash
编辑
uvicorn main:app --reload
访问 http://127.0.0.1:8000/docs
上传 example_data/sales_test.csv 测试！
📤 API 使用
POST /upload/：上传 CSV，返回 PDF 下载链接
GET /download/{filename}：下载 PDF（注意：本地运行时文件保存在 reports/）