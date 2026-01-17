# 🚀 How to Host This for Free

Since this is a Python (FastAPI/Uvicorn) application, you can host it for free on **Render** or **Railway**.

## Option 1: Render (Best for Beginners)
Render has a generous free tier for web services.

1.  **Push your code to GitHub** (We just did this!).
2.  Go to [dashboard.render.com](https://dashboard.render.com/).
3.  Click **New +** -> **Web Service**.
4.  Connect your GitHub account and select this repository (`event-platform-mvp`).
5.  **Configure the settings**:
    *   **Name**: `event-platform` (or anything you like)
    *   **Region**: Closest to you (e.g., Singapore, Frankfurt)
    *   **Branch**: `main`
    *   **Runtime**: `Python 3`
    *   **Build Command**: `pip install -r requirements.txt`
    *   **Start Command**: `uvicorn gateway.main:app --host 0.0.0.0 --port $PORT`
6.  Click **Create Web Service**.

Render will build your app. Once done, it will give you a URL like `https://event-platform.onrender.com`.

---

## Option 2: Railway (Faster)
1.  Go to [railway.app](https://railway.app/).
2.  Click **Start a New Project** -> **Deploy from GitHub repo**.
3.  Select your repo.
4.  Railway automatically detects the `Procfile` we added and deploys it instantly.
5.  Go to **Settings** -> **Public Networking** -> **Generate Domain** to get a public URL.

## 📝 Note on "Free Tier" (Sleeping)
On free tiers, your app might "sleep" (turn off) after 15 minutes of inactivity. When you open the link again, it might take 30-50 seconds to wake up. This is normal for free hosting!
