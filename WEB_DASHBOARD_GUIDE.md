# Web Dashboard Guide

## 🌐 Interactive Web Interface

The Smart Agriculture project now includes a **beautiful, interactive web dashboard** that displays all your analytics in a browser.

---

## 🚀 Quick Start

### 1. Install Flask

```bash
pip install flask
```

Or update all dependencies:

```bash
pip install -r requirements.txt
```

### 2. Make Sure Data Exists

Run the pipeline first if you haven't:

```bash
# Generate data
python ingest_data.py

# Process with Spark
docker exec -it spark-master spark-submit \
  --packages org.mongodb.spark:mongo-spark-connector_2.12:10.2.0 \
  /opt/spark/scripts/pipeline.py
```

### 3. Start the Web Dashboard

```bash
python web_dashboard.py
```

### 4. Open in Browser

Navigate to: **http://localhost:5000**

---

## 📊 Dashboard Features

### Summary Cards

- **Crop Types**: Number of plant varieties monitored
- **Disease Cases**: Total unique disease occurrences
- **Anomalies**: Sensor irregularities detected
- **Active Alerts**: Alerts requiring immediate attention

### Interactive Charts

#### 1. Temperature by Plant Type

- Bar chart showing average temperature per crop
- Color-coded by temperature value
- Hover for exact values

#### 2. Humidity by Plant Type

- Bar chart with blue color scale
- Shows moisture conditions per crop
- Interactive tooltips

#### 3. Top Disease Occurrences

- Horizontal bar chart of top 10 diseases
- Sorted by frequency
- Shows plant type and disease name

#### 4. Anomaly Distribution

- Donut chart showing anomaly types
- Percentage breakdown
- Interactive hover effects

### Active Alerts Section

- Color-coded by severity (Red=High, Orange=Medium, Yellow=Low)
- Shows plant type, disease name, and field location
- Displays environmental conditions (humidity, temperature)
- Sortby severity

---

## 🎨 Design Features

- **Modern gradient background** (Purple to violet)
- **Glassmorphism effects** on cards
- **Smooth animations** on hover
- **Responsive grid layout**
- **Professional color scheme**
- **Real-time data refresh** button

---

## 🔄 Refresh Data

Click the **"🔄 Refresh Data"** button at the top to reload all statistics without refreshing the page.

---

## 📱 Responsive Design

The dashboard automatically adapts to different screen sizes:

- Desktop: Full multi-column layout
- Tablet: 2-column grid
- Mobile: Single column stack

---

## 🛠️ API Endpoints

The web dashboard exposes REST APIs you can use:

| Endpoint                     | Description               |
| ---------------------------- | ------------------------- |
| `GET /`                      | Main dashboard page       |
| `GET /api/summary`           | Summary statistics (JSON) |
| `GET /api/crop-stats`        | Crop aggregations (JSON)  |
| `GET /api/disease-frequency` | Disease data (JSON)       |
| `GET /api/anomalies`         | Anomaly reports (JSON)    |
| `GET /api/alerts`            | Active alerts (JSON)      |

### Example API Usage

```bash
# Get summary statistics
curl http://localhost:5000/api/summary

# Get crop statistics
curl http://localhost:5000/api/crop-stats
```

---

## 🎯 Use Cases

### For Presentations/Demos

1. Start web dashboard
2. Open browser in fullscreen
3. Click through different sections
4. Use refresh button to show real-time capability

### For Monitoring

- Leave dashboard open in browser
- Periodically click refresh
- Check for new alerts

### For Development

- Use API endpoints to build custom integrations
- Extend with new charts
- Add authentication if needed

---

## 🔧 Customization

### Adding New Charts

Edit `templates/dashboard.html` and add:

```javascript
async function loadNewChart() {
  const response = await fetch("/api/your-endpoint");
  const data = await response.json();

  const trace = {
    x: data.map((d) => d.xField),
    y: data.map((d) => d.yField),
    type: "bar", // or 'scatter', 'pie', etc.
  };

  Plotly.newPlot("chart-div-id", [trace], layout);
}
```

### Changing Colors

Modify CSS variables in `<style>` section:

```css
/* Main gradient */
background: linear-gradient(135deg, #YOUR_COLOR1 0%, #YOUR_COLOR2 100%);

/* Chart colors */
marker: {
  color: "#YOUR_COLOR";
}
```

---

## ⚠️ Troubleshooting

### Dashboard shows "0" for all stats

- **Cause**: MongoDB is empty
- **Solution**: Run Spark pipeline first

### Can't connect to http://localhost:5000

- **Cause**: Flask server not running
- **Solution**: Run `python web_dashboard.py`

### "Database connection failed"

- **Cause**: MongoDB container not running
- **Solution**: `docker-compose up -d`

### Charts not loading

- **Cause**: JavaScript errors (check browser console)
- **Solution**: Ensure Plotly CDN is accessible

---

## 📸 Screenshots

The dashboard includes:

- Header with gradient background
- 4 summary statistic cards
- 4 interactive Plotly charts
- Color-coded alert list
- Modern, professional design

---

## 🎓 For Your Exam

### Demonstration Script

1. **Start services**:

   ```bash
   docker-compose up -d
   ```

2. **Generate & process data**:

   ```bash
   python ingest_data.py
   # Run Spark job...
   ```

3. **Launch web dashboard**:

   ```bash
   python web_dashboard.py
   ```

4. **Open browser**: http://localhost:5000

5. **Walk through**:
   - "Here we have 4 plant types monitored"
   - "This chart shows temperature variations"
   - "These are active disease alerts requiring intervention"
   - Click refresh: "Data updates in real-time"

### Talking Points

- "We built a **modern web interface** using Flask and Plotly"
- "The dashboard pulls data from MongoDB via **REST APIs**"
- "Charts are **interactive** - hover to see exact values"
- "Alert system is **color-coded by severity** for quick triage"
- "This enables both **farmers** (alerts) and **researchers** (analytics)"

---

## 🚀 Advanced Features (Optional)

### Auto-Refresh

Add this to `<script>` in dashboard.html:

```javascript
setInterval(loadAllData, 30000); // Refresh every 30 seconds
```

### User Authentication

Install Flask-Login:

```bash
pip install flask-login
```

### Export to PDF

Install wkhtmltopdf and add export button

---

## 📚 Related Files

- `web_dashboard.py` - Flask server
- `templates/dashboard.html` - Frontend interface
- `dashboard.py` - Original matplotlib version (still works)

---

**Enjoy your beautiful interactive dashboard! 🎉**
