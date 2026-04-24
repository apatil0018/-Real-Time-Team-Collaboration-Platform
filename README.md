# ⚡ SyncSphere — Real-Time Team Collaboration Platform

A Slack + Notion inspired collaboration platform built with Django, Channels (WebSockets), HTML/CSS/JS.

---

## 🚀 Features

| Feature | Details |
|---|---|
| **Real-time Chat** | WebSocket-powered per-channel messaging |
| **Typing Indicators** | Live "X is typing…" in each channel |
| **Kanban Tasks** | 4-column board (To Do → In Progress → Review → Done) |
| **Workspaces** | Multi-workspace support with member roles |
| **Channels** | Create unlimited channels per workspace |
| **Notifications** | System via WebSocket push |
| **Auth** | Register / login / logout with coloured avatars |

---

## 🛠 Quick Start

```bash
# 1. Create virtualenv
python -m venv venv
source venv/bin/activate     # Windows: venv\Scripts\activate

# 2. Install dependencies
pip install -r requirements.txt

# 3. Apply migrations
python manage.py migrate

# 4. Create superuser
python manage.py createsuperuser

# 5. Run with Daphne (supports WebSockets)
daphne -p 8000 config.asgi:application
```

> ⚠️ **Important**: Use `daphne` (not `runserver`) to enable WebSocket support.  
> If you just want HTTP-only (no real-time), `python manage.py runserver` works for everything except WebSockets.
daphne -b 127.0.0.1 -p 8000 config.asgi:application

Visit → **http://localhost:8000**  
Admin  → **http://localhost:8000/admin**

---

## 📁 Project Structure

```
syncsphere/
├── config/
│   ├── settings.py        # Django + Channels config
│   ├── urls.py            # Root URL routing
│   └── asgi.py            # ASGI + WebSocket routing
├── apps/
│   ├── core/              # Users, Workspaces, Auth views
│   ├── chat/              # Channels, Messages, WS consumer
│   ├── tasks/             # Kanban tasks API
│   └── notifications/     # Notification model + WS consumer
├── static/
│   ├── css/
│   │   ├── auth.css       # Login / register pages
│   │   ├── app.css        # Dashboard + shared components
│   │   └── workspace.css  # 3-panel workspace UI
│   └── js/
│       ├── app.js         # Dashboard modals
│       └── workspace.js   # WS chat, kanban, channel switching
├── templates/
│   └── core/
│       ├── login.html
│       ├── register.html
│       ├── dashboard.html
│       └── workspace.html
└── requirements.txt
```

---

## 🎨 Design

- **Font**: Plus Jakarta Sans + JetBrains Mono
- **Theme**: Deep dark (`#080c14`) with indigo (`#6366f1`) and pink (`#ec4899`) accents
- **Layout**: 3-panel workspace (channels sidebar | chat | tasks panel)
- **Animations**: Orb glows, card slide-ins, smooth modal transitions

---

## 🌐 Scaling to Production

For production, replace the in-memory channel layer with Redis:

```bash
pip install channels-redis
```

```python
# settings.py
CHANNEL_LAYERS = {
    'default': {
        'BACKEND': 'channels_redis.core.RedisChannelLayer',
        'CONFIG': {'hosts': [('127.0.0.1', 6379)]},
    }
}
```

Then deploy with:
- **Daphne** or **Uvicorn** as the ASGI server
- **nginx** as a reverse proxy
- **Redis** for the channel layer
- **PostgreSQL** instead of SQLite
