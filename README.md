Krikbuzz Live 🏏

A Real-Time Cricket Match Centre

Krikbuzz Live is a mobile-first cricket platform that provides simulated live cricket updates, ball-by-ball information, fan interaction, predictions, and match assistance.

🚀 Features

- Live Scoreboard: Displays runs, wickets, overs, and run rate.
- Ball-by-Ball Updates: Receives match updates through WebSockets.
- User Authentication: Supports user registration and login.
- Match Predictions: Allows fans to predict the match winner.
- Leaderboard: Displays prediction leaderboard information.
- Fan Chat: Allows users to send and view match-related messages.
- Match Commentary: Generates commentary based on match events.
- Ask the Match: Answers questions using available match information.
- Responsive Design: Supports desktop and mobile screens.

🛠️ Technologies Used

- Python
- FastAPI
- SQLAlchemy
- SQLite
- HTML
- CSS
- JavaScript
- WebSockets
- JWT Authentication

🏗️ Project Structure

KrikbuzzLive/
│
├── app.py
├── ai_service.py
├── ask_api.py
├── auth.py
├── chat_api.py
├── commentary_api.py
├── database.py
├── match_api.py
├── match_models.py
├── models.py
├── moderation.py
├── predictions_api.py
├── simulator.py
├── requirements.txt
│
├── static/
│   ├── css/
│   └── js/
│
└── templates/
    └── index.html

⚙️ Installation and Setup

1. Clone the repository

git clone https://github.com/apriya2007-tech/KrikbuzzLive.git

2. Open the project folder

cd KrikbuzzLive

3. Create a virtual environment

python -m venv venv

4. Activate the virtual environment

Windows PowerShell:

.\venv\Scripts\Activate.ps1

5. Install dependencies

pip install -r requirements.txt

6. Run the application

python -m uvicorn app:app --reload --host 0.0.0.0 --port 8000

7. Open in your browser

http://127.0.0.1:8000

API documentation:

http://127.0.0.1:8000/docs

🏏 Demo Match

The application includes a simulated India vs Australia demo match. Match events are generated automatically and broadcast to connected clients through WebSockets.

Note: The current demo uses simulated cricket data, not an official live cricket data feed.

🤖 Match Assistant and Commentary

The current implementation uses rule-based fallback responses based on available match information and ball events. External LLM integration is a planned improvement.

🔐 Security

- Passwords are stored as hashes.
- JWT is used for authentication.
- Environment secrets should be stored in ".env".
- Private environment files and local databases should not be committed to GitHub.

🎯 Project Objective

The objective of Krikbuzz Live is to provide an interactive cricket experience by combining real-time communication, match information, predictions, and fan engagement in one platform.

👩‍💻 Developer

Developed as a full-stack hackathon project.

GitHub: https://github.com/apriya2007-tech/KrikbuzzLive

📌 Future Enhancements

- External LLM integration for intelligent commentary and match questions.
- Improved prediction scoring.
- Integration with an authorized live cricket data provider.