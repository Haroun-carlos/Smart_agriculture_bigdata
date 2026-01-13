# 🚀 QUICK START - Get Your Dashboard Working!

## Current Status

Your dashboard is showing "-" because there's NO DATA yet. You need to run through the 3 steps!

---

## ✅ Step-by-Step Instructions

### Step 1: Start Docker 🐳

**On the dashboard, click the red button "Start Docker"**

Wait 10-15 seconds. You should see the badges change from red to green:

- ✓ MongoDB (green)
- ✓ Spark Master (green)
- ✓ Spark Worker (green)

**If Docker won't start:**

1. Open Docker Desktop application
2. Make sure it's running
3. Go back to browser and click "Start Docker" again

---

### Step 2: Generate Data 📊

**Click the blue button "1. Generate Data"**

- Button will say "Generating..."
- Status message will say "Generating sensor data..."
- Wait 5-10 seconds
- You'll see "✅ Data generated successfully!"

**This creates 300 sensor readings in JSON files**

---

### Step 3: Run Spark Analytics ⚡

**Click the green button "2. Run Spark Analytics"**

- Button will say "Processing (wait 30-60s)..."
- Status says "Running Spark analytics..."
- **IMPORTANT: Wait 30-60 seconds!** This is the longest step
- You'll see "✅ Spark processing completed successfully!"

**This processes all data and stores stats in MongoDB**

---

### Step 4: Refresh Dashboard 🔄

**Click the white button "3. Refresh Dashboard"**

- All charts will update
- Numbers will appear in the stat cards
- Disease alerts will show
- **NOW YOU'LL SEE ALL YOUR STATISTICS!**

---

## Expected Results

After Step 4, you should see:

- **Crop Types**: 4
- **Disease Cases**: ~10-20
- **Anomalies**: ~15-30
- **Active Alerts**: ~2-5

Plus these charts:

- Temperature by Plant Type (bar chart)
- Humidity by Plant Type (bar chart)
- Top Disease Occurrences (horizontal bars)
- Anomaly Distribution (donut chart)
- Active Disease Alerts (colored list)

---

## ⚠️ Troubleshooting

### Problem: "Start Docker" button doesn't work

**Solution**: Open Docker Desktop manually first

### Problem: Badges stay red

**Solution**:

```bash
# In a terminal:
cd C:\Users\harounn\AgriBigDataProject
docker-compose up -d
```

Then wait 15 seconds and refresh browser

### Problem: "Generate Data" fails

**Solution**: Check if `data_lake/raw/` folder exists. If not, data generation may have failed. Look at the error message in the status bar.

### Problem: "Run Spark" times out or fails

**Solution**:

1. Make sure Docker is running
2. Make sure you generated data first
3. Wait the full 60 seconds - Spark is slow!

### Problem: Still showing "-" after everything

**Solution**: Click "3. Refresh Dashboard" again, or press F5 in your browser

---

## 🎯 Quick Demo (2 minutes)

```
1. Open http://localhost:5000
   ↓
2. Click "Start Docker" → wait for green badges
   ↓
3. Click "1. Generate Data" → wait for ✅
   ↓
4. Click "2. Run Spark Analytics" → wait 60 seconds for ✅
   ↓
5. Click "3. Refresh Dashboard" → SEE YOUR STATS!
```

---

## 📸 What Success Looks Like

After following all steps, your dashboard should show:

- Docker badges: ALL GREEN
- Stat cards: NUMBERS, not "-"
- Charts: FULL OF DATA
- Status: "✅ Spark processing completed successfully!"
- Alerts: LIST OF DISEASES (if any detected)

---

## 💡 Pro Tips

- Keep the browser tab open while Spark is running
- Don't click buttons multiple times - wait for each to complete
- Status message tells you exactly what's happening
- If something fails, the error message will show
- You can run theprocess multiple times - it will regenerate data

---

## Need Help?

If you're still stuck:

1. Check that Docker Desktop is running
2. Refresh your browser (F5)
3. Look at the status message - it tells you what went wrong
4. Make sure you waited the full 60 seconds for Spark

---

**Ready to try? Go ahead and click those buttons! 🚀**
