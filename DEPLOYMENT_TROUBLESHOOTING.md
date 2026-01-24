# Additional Deployment Notes

## Logo Files

Make sure these logo files are committed to your repository:
- `photo_6025872608902974669_y-removebg-preview.png`
- `photo_6025872608902974670_y-removebg-preview.png`

These files should be in the root directory of your project.

## Common Deployment Issues

### Issue: App stuck at "Your app is in the oven"

**Solution 1: Check Secrets**
- Go to your app settings on Streamlit Cloud
- Click on "Secrets" in the left sidebar
- Add your API key:
```toml
GOOGLE_API_KEY = "your_actual_api_key_here"
```
- Save and the app will automatically restart

**Solution 2: Check Logs**
- Click on "Manage app" in the bottom right
- View the logs to see specific error messages
- Common errors:
  - Missing dependencies → Check `requirements.txt`
  - Import errors → Make sure all files are committed
  - API key errors → Verify secrets configuration

**Solution 3: Force Reboot**
- In app settings, click "Reboot app"
- This forces a fresh start

### Issue: Module not found errors

Make sure all Python files are committed:
- `app.py`
- `grading_agent.py`
- `excel_processor.py`
- `requirements.txt`

### Issue: Images not showing

Make sure logo files are committed and in the root directory.

## Testing Locally Before Deployment

Run this command to test if your app starts correctly:
```bash
streamlit run app.py
```

If it works locally, it should work on Streamlit Cloud (with proper secrets configured).

## Streamlit Cloud Limits

- Free tier has resource limits
- If processing many students, it might be slow
- Consider upgrading for production use
