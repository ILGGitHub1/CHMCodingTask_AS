# AI Usage Log

## 1. AI Tool

- **Tool:** ChatGPT
- **Model:** GPT-6
- **Provider:** OpenAI
- **Usage:** Development assistance through the ChatGPT web interface

No other AI development tools were used.

## 2. Purpose of AI Assistance

ChatGPT was used as a development assistant during the implementation of the Human-AI Group Decision Experiment.

The assistance included:

- Planning the application architecture.
- Supporting the implementation of the React frontend.
- Supporting the implementation of the Python FastAPI backend.
- Explaining and debugging Python and JavaScript code.
- Setting up MongoDB and database persistence.
- Implementing experiment IDs to separate individual experiment runs.
- Configuring Docker and Docker Compose.
- Creating project documentation.

## 3. Prompts and Tasks

The following prompts and tasks were used during development. The descriptions summarize the requests made during the development process.

| Area | Prompt / Task |
|---|---|
| Project planning | Help me understand the assessment requirements and plan a simple implementation within four hours. |
| Architecture | Help me structure a project using React, Python FastAPI and MongoDB. |
| Frontend | Help me implement the user interface for the group decision experiment. |
| Backend | Help me implement the experiment logic, participant management, discussion rounds and voting system. |
| AI agents | Help me implement AI participants with different personalities and rule-based responses. |
| Configuration | Help me implement three experiment conditions using a YAML configuration file. |
| Database | Help me connect MongoDB and persist participants, messages and votes. |
| Experiment IDs | Help me separate individual experiment runs using unique experiment IDs. |
| Docker | Help me configure Dockerfiles and Docker Compose to start the application locally. |
| Debugging | Explain errors and help me test and fix the application step by step. |
| Documentation | Help me write the README and document the implementation decisions and limitations. |

## 4. Human Review and Contribution

AI-generated suggestions and code were reviewed, tested and integrated during development.

The application was run locally using Docker Compose. The three experiment conditions, discussion process, voting system and MongoDB persistence were tested.

Technical decisions and implementation details were reviewed and adjusted throughout the development process.

## 5. AI Used Inside the Application

The AI participants inside the application do not use ChatGPT or an external language model.

Their behavior is implemented using a rule-based Python class (`AIAgent`). Responses are generated based on predefined keywords and participant personalities.

AI voting is also rule-based and uses message counts to select a candidate.

This is separate from the use of ChatGPT as a development assistant.