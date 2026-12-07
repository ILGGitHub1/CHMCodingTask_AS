# Human-AI Group Decision Experiment

## Overview

This project is a lightweight web application that simulates a group decision-making experiment with three participants.

The participants discuss who should become the Decision Maker for a fictional follow-up experiment. After two discussion rounds, each participant votes for one candidate. The application then displays the final voting results and the selected Decision Maker.

The experiment is designed so that participants cannot distinguish between human and AI participants based on their displayed identities.

## Features

- Three participants: Player A, Player B and Player C
- Waiting room for human participants
- Two discussion rounds with a configurable duration
- Real-time discussion using periodic polling
- Individual voting after each discussion round
- Automatic AI participation
- Final voting results displayed to all participants
- MongoDB database for persistent storage
- Unique experiment IDs for separate experiment runs
- YAML configuration to switch between experiment conditions
- Docker-based setup

## Technology Stack

| Component | Technology |
|---|---|
| Frontend | React |
| Backend | Python, FastAPI |
| Database | MongoDB |
| Configuration | YAML |
| Containerization | Docker, Docker Compose |

## Requirements

- Docker Desktop
- Git (optional, for cloning the repository)

## How to Run

1. Clone the repository:

   ```bash
   git clone <YOUR_GITHUB_REPOSITORY_URL>
   ```

2. Open the project directory:

   ```bash
   cd CHM-Experiment-Platform
   ```

3. Start the application:

   ```bash
   docker compose up --build
   ```

4. Open the application in your browser:

   - Frontend: http://localhost:5173
   - Backend API: http://localhost:8000
   - API documentation: http://localhost:8000/docs

To stop the application, press `Ctrl + C` in the terminal.

## Experiment Configuration

The active experiment condition is defined in `config.yml`.

Three conditions are available:

| Condition | Player A | Player B | Player C |
|---|---|---|---|
| `three_humans` | Human | Human | Human |
| `two_humans_one_ai` | Human | Human | AI |
| `one_human_two_ai` | Human | AI | AI |

To change the condition, edit the `active_condition` value in `config.yml`.

For example:

```yaml
active_condition: one_human_two_ai
```

After changing the configuration, restart the application:

```bash
docker compose down
docker compose up --build
```

The experiment duration and number of rounds can also be adjusted in the configuration file.

## Database

MongoDB stores participant information, discussion messages, votes and experiment state.

Each experiment run receives a unique experiment ID. This separates new experiment runs from previously stored data.

A Docker volume named `mongo_data` is used to persist database data between container restarts.

## Project Structure

```text
CHM-Experiment-Platform/
│
├── frontend/
│   ├── src/
│   ├── package.json
│   └── Dockerfile
│
├── backend/
│   ├── main.py
│   ├── ai_agent.py
│   ├── requirements.txt
│   └── Dockerfile
│
├── config.yml
├── docker-compose.yml
└── README.md
```

## Design Decisions and Trade-offs

The implementation focuses on keeping the application lightweight and understandable within the limited development time.

- **Polling instead of WebSockets:** The frontend periodically requests updates from the backend. This keeps the real-time communication relatively simple.
- **YAML configuration:** Experiment conditions can be changed without modifying application code.
- **Docker Compose:** The frontend, backend and database can be started together with one command.
- **MongoDB:** Experiment data is stored persistently and separated using unique experiment IDs.
- **Simplified experiment management:** The application is designed for one active experiment at a time rather than multiple independent simultaneous experiments.

## AI Agent Implementation

The AI participants use a rule-based system implemented in Python.

Each AI agent has a personality that influences its responses:

- **Analytical:** Focuses on comparing arguments and considering different perspectives.
- **Confident:** Emphasizes clear decisions, leadership and confidence.

The agents check the latest discussion message for predefined keywords, such as "leadership", "experience" and "communication". Based on the detected keyword and their personality, they generate predefined responses.

AI voting is also rule-based. The system counts the messages sent by each participant and selects the participant with the highest message count. In case of a tie, alphabetical order determines the selected candidate. Each AI agent submits a vote for this candidate.

The final result is calculated after all three participants have voted. The participant with the most votes becomes the selected Decision Maker. Ties are resolved alphabetically.

This approach avoids external AI API dependencies and keeps the prototype simple and easy to run locally.

## Limitations

This implementation is a prototype developed within a limited time frame.

- AI responses are rule-based and do not use a large language model.
- AI responses only consider the latest discussion message.
- AI voting is based on message activity rather than a semantic evaluation of the discussion.
- The application does not include user authentication.
- Only one active experiment is supported at a time.

## AI Usage

AI assistance was used during development for implementation support, debugging, explanations and documentation.

See `AI_USAGE_LOG.md` for details about the prompts and AI tools used.