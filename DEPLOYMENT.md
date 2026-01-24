# Deployment Guide for Streamlit Cloud

## Steps to Deploy

### 1. Push Your Code to GitHub
```bash
git init
git add .
git commit -m "Initial commit - PTU Student Grading System"
git branch -M main
git remote add origin <your-github-repo-url>
git push -u origin main
```

### 2. Deploy on Streamlit Cloud

1. Go to [share.streamlit.io](https://share.streamlit.io)
2. Click "New app"
3. Select your GitHub repository
4. Set the main file path to: `app.py`
5. Click "Advanced settings"

### 3. Configure Secrets

In the "Secrets" section, add:

```toml
GOOGLE_API_KEY = "your_actual_api_key_here"
```

Replace `your_actual_api_key_here` with your real Google AI API key.

### 4. Deploy

Click "Deploy" and wait for your app to start!

## Important Notes

- **DO NOT** commit your `.env` file to GitHub
- The `.gitignore` file already excludes `.env` to protect your API key
- Always use Streamlit secrets for sensitive information on cloud deployments
- For local development, continue using the `.env` file

## Troubleshooting

**App stuck on "Your app is in the oven":**
- Check the logs for errors
- Verify your API key is correctly set in secrets
- Make sure all dependencies are in `requirements.txt`

**API key not found:**
- Double-check the secret name is exactly `GOOGLE_API_KEY`
- Ensure there are no extra spaces or quotes in the secrets configuration
- Restart the app after adding secrets

## Files to Exclude from Git

The `.gitignore` already includes:
- `.env` (your local API key)
- `__pycache__/`
- `.streamlit/secrets.toml` (if you create it locally)
