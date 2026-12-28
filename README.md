# AnonSphere - Secure Anonymous Group Communication Platform

[![CI](https://github.com/harshith1432/AnonSphere/actions/workflows/ci.yml/badge.svg)](https://github.com/harshith1432/AnonSphere/actions/workflows/ci.yml) [![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE) ![Python](https://img.shields.io/badge/python-3.12-blue.svg)

AnonSphere is a production-ready, full-stack web application designed for secure, anonymous group communication. It allows users to create public or private rooms where they can chat freely without revealing their true identities. Anonymity is preserved using randomly generated, ephemeral aliases (e.g., `Ghost_1234` or `Shadow_5678`) assigned uniquely per room.

## 🚀 Key Features

### 🔐 Authentication & Identity
*   **Secure User Accounts**: Registration requires Full Name, Username, Email, Phone, Organization, and Role. Passwords are securely hashed using `bcrypt`.
*   **JWT Security**: Robust API protection using JSON Web Tokens (JWT) for secure session handling.
*   **True Anonymity**: Real identities are never exposed in chats. Users receive unique, randomly generated aliases upon joining any group.

### 💬 Real-Time Communication
*   **Live Messaging**: Instant message delivery powered by **Flask-SocketIO** (WebSockets) with fallback polling.
*   **Room-Based Architecture**: Messages are rigorously isolated to their specific 8-character code rooms.
*   **Persistent History**: Seamlessly loads past room messages upon entering, merged with live WebSocket events.
*   **Status Indicators**: Live "Inside: [Alias]" indicators in the chat header.

### 🛡️ Moderation & Management
*   **Creator Controls**: Group creators can permanently delete groups they founded, automatically clearing all associated data (messages, polls) via database cascading.
*   **Message Redaction**: Users can instantly delete their own messages by **double-tapping** them in the chat.
*   **Leave Freely**: A simple "Exit Group" button completely removes a user's presence and alias from a local group.
*   **Toxicity Filtering**: Automatic backend content filtering prevents the transmission of flagged abusive words.

### 📊 Community Tools
*   **Live Polling**: Form interactive polls directly inside chat rooms for members to cast anonymous votes.
*   **Message Reactions**: Express agreement or disagreement using Upvote (▲) and Downvote (▼) features on individual messages.
*   **Trending Groups**: A dashboard widget surfaces the newest popular public groups for quick "One-Click Join" access.

### 🎨 Premium UI/UX
*   **Modern Aesthetics**: Built with plain HTML, vanilla CSS (`index.css`), and JavaScript, featuring a striking dark neon theme, glassmorphism elements, and smooth micro-animations.
*   **Live Counters**: Instantly updating member count statistics on individual group cards.
*   **Clipboard Utilities**: A 1-click room code copy feature directly on the dashboard.

## 🛠️ Technology Stack

*   **Backend framework**: Python 3.x, Flask
*   **Real-time engine**: Flask-SocketIO
*   **Database**: PostgreSQL
*   **ORM**: Flask-SQLAlchemy, Flask-Migrate
*   **Security & Auth**: Flask-JWT-Extended, Flask-Cors, Flask-Limiter, bcrypt
*   **Frontend**: HTML5, Vanilla CSS3 (Custom Design System), Vanilla JS

## 📁 Project Structure

```text
AnonSphere/
├── backend/
│   ├── routes/          # RESTful API Endpoints (auth, groups, main)
│   ├── sockets/         # WebSocket event handlers (chat.py)
│   ├── utils/           # Helper functions (filters.py)
│   ├── app.py           # Flask app factory
│   ├── config.py        # Environment configurations
│   ├── extensions.py    # Flask extensions (SocketIO, Limiter) init
│   └── models.py        # SQLAlchemy Database Schemas
├── frontend/
│   ├── static/
│   │   └── css/         # Vanilla CSS & Design Tokens (index.css)
│   └── templates/       # HTML Pages (dashboard, chat, login, etc)
├── migrations/          # Alembic database migrations
├── .env                 # Environment variables (DB URI, JWT Key)
├── init_db.py           # Script to initialize/reset the database
├── requirements.txt     # Python dependencies
└── run.py               # Main application entry point
```

## ⚙️ Installation & Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd AnonSphere
   ```

2. **Set up a Virtual Environment**
   ```bash
   python -m venv venv
   # On Windows:
   venv\Scripts\activate
   # On macOS/Linux:
   source venv/bin/activate
   ```

3. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure Environment Variables**
   Create a `.env` file in the root directory and add the following:
   ```env
   FLASK_APP=run.py
   FLASK_ENV=development
   SECRET_KEY=your_super_secret_key_here
   JWT_SECRET_KEY=your_jwt_secret_key_here
   DATABASE_URL=postgresql://user:password@localhost:5432/anonsphere_db
   ```
   *(Ensure you have PostgreSQL installed and the target database created)*

5. **Initialize the Database**
   ```bash
   python init_db.py
   ```

6. **Run the Application**
   ```bash
   python run.py
   ```
   The server will start at `http://127.0.0.1:5000`.

## 📜 API Reference (Core)

*   `POST /api/auth/signup`: Register a new user.
*   `POST /api/auth/login`: Authenticate and receive a JWT.
*   `POST /api/groups/create`: Create a new room and generate an 8-digit code.
*   `POST /api/groups/join`: Join a room using an 8-digit code.
*   `GET /api/groups/<id>/messages`: Fetch structured chat history for a room.
*   `DELETE /api/groups/message/delete/<id>`: Delete a sent message.
*   `DELETE /api/groups/delete/<id>`: Delete an owned group.

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## 📝 License

This project is licensed under the MIT License.
