# 🚀 START HERE - Quick Instructions

## Step 1: Activate Your Environment

**IMPORTANT:** You MUST activate your conda environment first!

```bash
conda activate fastapi_dinger
```

## Step 2: Start the Server

```bash
./start.sh
```

OR manually:

```bash
python run.py
```

## Step 3: Test the API

Open your browser and go to:
- **Health Check:** http://localhost:8000/api/v1/health
- **API Docs:** http://localhost:8000/docs

Or use curl:
```bash
curl http://localhost:8000/api/v1/health
```

Expected response when working:
```json
{
  "status": "healthy",
  "model_loaded": true,
  "model_path": "nrcDetect.pt",
  "version": "1.0.0"
}
```

## Common Errors

### ❌ ModuleNotFoundError: No module named 'ultralytics'
**Problem:** You're in the wrong environment (probably `base`)

**Solution:**
```bash
conda activate fastapi_dinger
```

### ❌ Model shows "unhealthy" or "model_loaded": false
**Problem:** PyTorch 2.6+ compatibility issue

**Solution:** Already fixed with the torch.load patch in the code.
If still having issues, check the server logs for specific errors.

### ❌ Port 8000 already in use
**Solution:**
```bash
# Kill the process
lsof -ti:8000 | xargs kill -9

# Then restart
./start.sh
```

## Test with Image

```bash
curl -X POST http://localhost:8000/api/v1/detect \
  -F "file=@/path/to/your/image.jpg" \
  -F "confidence_threshold=0.5"
```

## Stop the Server

Press `Ctrl+C` in the terminal where the server is running.

---

**Need more help?** Check TROUBLESHOOTING.md or SUMMARY.md
