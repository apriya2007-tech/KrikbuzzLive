Krikbuzz Live – System Architecture

1. Project Overview

Krikbuzz Live is a mobile-first cricket match platform developed using Python, FastAPI, SQLite, HTML, CSS, and JavaScript.

The application provides simulated live cricket updates, ball-by-ball information, user authentication, match predictions, leaderboard information, fan chat, match commentary, and Ask the Match functionality.

2. System Architecture

The application follows a client-server architecture.

             USER
               |
               v
       FRONTEND (Browser)
       HTML + CSS + JavaScript
               |
               v
          FASTAPI BACKEND
               |
       +-------+--------+
       |       |        |
       v       v        v
   AUTH API  MATCH API  CHAT API
       |       |        |
       v       v        v
   PREDICTIONS  ASK API  COMMENTARY API
       |       |        |
       +-------+--------+
               |
               v
          SQLITE DATABASE
               ^
               |
        MATCH SIMULATOR
               |
               v
         WEBSOCKET HUB
               |
               v
        LIVE FRONTEND UPDATES

3. Frontend Layer

The frontend is developed using:

- HTML for application structure.
- CSS for styling and responsive design.
- JavaScript for application interactions.

The frontend displays the scoreboard, ball-by-ball updates, authentication forms, predictions, leaderboard, fan chat, commentary, and match assistant.

4. Backend Layer

FastAPI handles application requests and provides REST API endpoints.

Main backend modules:

File| Responsibility
"app.py"| Main application and route registration
"auth.py"| User registration, login, and JWT authentication
"match_api.py"| Match information and scoreboard APIs
"predictions_api.py"| Match prediction APIs
"chat_api.py"| Fan chat functionality
"ask_api.py"| Match question-answer endpoint
"commentary_api.py"| Match commentary endpoint
"ai_service.py"| Rule-based assistant and commentary functions
"moderation.py"| Basic chat message moderation
"simulator.py"| Generates simulated cricket events

5. Database Layer

SQLite is used for persistent local application storage, with SQLAlchemy as the ORM.

The database stores application information such as:

- User accounts.
- Match information.
- Ball-by-ball events.
- Match predictions.
- Fan chat messages.

6. Real-Time Communication

WebSockets provide real-time communication between the backend and frontend.

The match simulator generates a ball event approximately every three seconds.

The backend broadcasts ball and scoreboard updates to connected clients through the WebSocket connection.

This allows the scoreboard and ball-by-ball feed to update without manually refreshing the page.

7. Authentication and Security

- User passwords are stored using password hashing.
- JWT tokens are used for authenticated API requests.
- Protected endpoints verify user authentication.
- Environment variables are used for private configuration.
- ".env" and local database files are excluded from Git tracking.

8. Match Assistant and Commentary

The Ask the Match endpoint retrieves available match information and generates a response using the current rule-based fallback implementation.

The commentary endpoint uses the latest ball event to generate basic cricket commentary.

The current implementation does not yet use an external LLM provider.

9. Application Workflow

1. The user opens Krikbuzz Live in a browser.
2. The frontend connects to the FastAPI backend.
3. The simulator generates cricket events.
4. The backend stores match events in SQLite.
5. WebSockets broadcast live updates.
6. The frontend updates the scoreboard and ball feed.
7. Users can log in, submit predictions, and participate in fan chat.
8. Users can request match information and commentary.

10. Future Improvements

- External LLM integration for intelligent commentary and match questions.
- Integration with an authorized live cricket data provider.
- Improved prediction scoring and leaderboard logic.
- Enhanced moderation and deployment infrastructure.

11. Technology Stack

Frontend: HTML, CSS, JavaScript

Backend: Python, FastAPI

Database: SQLite, SQLAlchemy

Real-Time Communication: WebSockets

Authentication: JWT and password hashing

Version Control: Git and GitHub