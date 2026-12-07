
import os
import time
import uuid
import yaml

from pathlib import Path
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from pymongo import MongoClient

from ai_agent import AIAgent


# Connects the backend to MongoDB
MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017")
mongo_client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=30000)

# Waits until MongoDB is ready
for attempt in range(30):
    try:
        mongo_client.admin.command("ping")
        print("MongoDB connection successful")
        break
    except Exception:
        if attempt == 29:
            raise
        time.sleep(1)

# Selects the database and collections
database = mongo_client["human_ai_experiment"]
participants_collection = database["participants"]
messages_collection = database["messages"]
votes_collection = database["votes"]
state_collection = database["experiment_state"]

# Creates indexes for unique participant and vote entries
participants_collection.create_index(
    [("experiment_id", 1), ("player_id", 1)],
    unique=True
)

votes_collection.create_index(
    [("experiment_id", 1), ("player_id", 1)],
    unique=True
)


# Creates the FastAPI application
app = FastAPI(title="Human-AI Experiment Platform")

# Allows the React frontend to communicate with the backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Loads the experiment configuration
CONFIG_PATH = Path(__file__).resolve().parent.parent / "config.yml"

with open(CONFIG_PATH, "r", encoding="utf-8") as file:
    config = yaml.safe_load(file)

# Selects the active experiment condition
active_condition = config["active_condition"]
condition = config["conditions"][active_condition]

# Gets the configured human participant slots
human_slots = [
    participant
    for participant in condition["participants"]
    if participant["type"] == "human"
]

# Creates the configured AI agents
ai_agents = []

for participant in condition["participants"]:
    if participant["type"] == "ai":
        personality = "analytical" if participant["id"] == "B" else "confident"

        ai_agents.append(
            AIAgent(
                player_id=f"Player {participant['id']}",
                personality=personality
            )
        )

# Loads experiment settings
round_duration = config["experiment"]["discussion_duration_seconds"]
total_rounds = config["experiment"]["total_rounds"]


# Defines an incoming chat message
class MessageRequest(BaseModel):
    player_id: str
    text: str


# Defines an incoming vote
class VoteRequest(BaseModel):
    player_id: str
    candidate: str


# Creates a new experiment ID
def create_experiment_id():
    return str(uuid.uuid4())


# Loads the latest experiment state
saved_state = state_collection.find_one(
    {"_id": active_condition}
)

# Restores the current experiment or creates a new one
if saved_state and saved_state.get("experiment_id"):
    experiment_id = saved_state["experiment_id"]
    current_round = saved_state["current_round"]
    experiment_phase = saved_state["experiment_phase"]
    round_started_at = saved_state["round_started_at"]
    voting_result = saved_state["voting_result"]
    vote_counts = saved_state["vote_counts"]
else:
    experiment_id = create_experiment_id()
    current_round = 1
    experiment_phase = "waiting"
    round_started_at = None
    voting_result = None
    vote_counts = {}


# Loads only data from the current experiment
def load_experiment_data():

    global participants, messages, votes

    participants = list(
        participants_collection.find(
            {"experiment_id": experiment_id},
            {"_id": 0, "player_id": 1}
        ).sort("created_at", 1)
    )

    messages = list(
        messages_collection.find(
            {"experiment_id": experiment_id},
            {"_id": 0, "sender": 1, "text": 1}
        ).sort("created_at", 1)
    )

    saved_votes = votes_collection.find(
        {"experiment_id": experiment_id},
        {"_id": 0, "player_id": 1, "candidate": 1}
    )

    votes = {
        vote["player_id"]: vote["candidate"]
        for vote in saved_votes
    }


# Loads the current experiment data
load_experiment_data()


# Saves the current experiment state
def save_experiment_state():

    state_collection.update_one(
        {"_id": active_condition},
        {
            "$set": {
                "experiment_id": experiment_id,
                "current_round": current_round,
                "experiment_phase": experiment_phase,
                "round_started_at": round_started_at,
                "voting_result": voting_result,
                "vote_counts": vote_counts
            }
        },
        upsert=True
    )


# Creates a completely new experiment
def reset_experiment():

    global experiment_id
    global participants, messages, votes
    global current_round, experiment_phase, round_started_at
    global voting_result, vote_counts

    # Creates a new ID and clears the in-memory data
    experiment_id = create_experiment_id()
    participants = []
    messages = []
    votes = {}

    current_round = 1
    experiment_phase = "waiting"
    round_started_at = None
    voting_result = None
    vote_counts = {}

    # Saves the new experiment state
    save_experiment_state()


# Returns all configured participant IDs
def get_all_player_ids():
    return [
        f"Player {participant['id']}"
        for participant in condition["participants"]
    ]


# Checks whether a human participant has joined
def is_human_participant(player_id):
    return any(
        participant["player_id"] == player_id
        for participant in participants
    )


# Counts the votes and determines the winner
def calculate_voting_result():

    global voting_result, experiment_phase, vote_counts

    all_players = get_all_player_ids()

    # Waits until everyone has voted
    if len(votes) < len(all_players):
        return

    # Counts votes for every candidate
    vote_counts = {
        player_id: 0
        for player_id in all_players
    }

    for candidate in votes.values():
        if candidate in vote_counts:
            vote_counts[candidate] += 1

    # Finds the candidate with the most votes
    highest_votes = max(vote_counts.values())

    winners = [
        player_id
        for player_id, count in vote_counts.items()
        if count == highest_votes
    ]

    # Uses alphabetical order to resolve a tie
    voting_result = sorted(winners)[0]

    # Ends the experiment
    experiment_phase = "finished"
    save_experiment_state()


# Generates votes for all AI participants
def cast_ai_votes():

    # Counts messages sent by each participant
    message_counts = {
        player_id: 0
        for player_id in get_all_player_ids()
    }

    for message in messages:
        sender = message["sender"]

        if sender in message_counts:
            message_counts[sender] += 1

    # Selects the participant with the most messages
    highest_count = max(message_counts.values())

    candidates = [
        player_id
        for player_id, count in message_counts.items()
        if count == highest_count
    ]

    # Uses alphabetical order to resolve a tie
    selected_candidate = sorted(candidates)[0]

    # Stores one vote for each AI participant
    for agent in ai_agents:
        if agent.player_id not in votes:
            votes_collection.insert_one({
                "experiment_id": experiment_id,
                "player_id": agent.player_id,
                "candidate": selected_candidate,
                "created_at": time.time()
            })

            votes[agent.player_id] = selected_candidate

    calculate_voting_result()


# Root endpoint
@app.get("/")
def home():
    return {
        "message": "Welcome to the Human-AI Experiment Platform"
    }


# Checks whether the backend and database are running
@app.get("/health")
def health_check():

    mongo_client.admin.command("ping")

    return {
        "status": "running",
        "database": "connected",
        "experiment_id": experiment_id
    }


# Adds a human participant
@app.post("/join")
def join_experiment():

    global round_started_at, experiment_phase

    # Starts a new experiment after the previous one is finished
    if experiment_phase == "finished":
        reset_experiment()

    # Prevents joining after the experiment has started
    if experiment_phase != "waiting":
        return {
            "message": "The experiment has already started"
        }

    # Checks whether all human slots are occupied
    if len(participants) >= len(human_slots):
        return {
            "message": "All human participant slots are filled"
        }

    # Assigns the next available human player ID
    player_id = f"Player {human_slots[len(participants)]['id']}"

    participant_data = {
        "experiment_id": experiment_id,
        "player_id": player_id,
        "created_at": time.time()
    }

    participants_collection.insert_one(participant_data)

    participants.append({
        "player_id": player_id
    })

    # Starts the experiment when all humans have joined
    if len(participants) == len(human_slots):
        experiment_phase = "discussion"
        round_started_at = time.time()

    save_experiment_state()

    return {
        "message": "Successfully joined the experiment",
        "player_id": player_id,
        "experiment_id": experiment_id
    }


# Returns the current experiment status
@app.get("/status")
def get_experiment_status():

    global current_round, experiment_phase, round_started_at

    joined_count = len(participants)
    required_humans = len(human_slots)

    experiment_started = joined_count == required_humans
    remaining_seconds = 0

    # Checks whether the discussion timer is running
    if experiment_phase == "discussion" and round_started_at is not None:

        elapsed_time = time.time() - round_started_at
        remaining_seconds = max(
            0,
            int(round_duration - elapsed_time)
        )

        # Checks whether the current round has ended
        if elapsed_time >= round_duration:

            if current_round < total_rounds:
                current_round += 1
                round_started_at = time.time()

            else:
                experiment_phase = "voting"
                round_started_at = None
                remaining_seconds = 0

                # Automatically collects the AI votes
                cast_ai_votes()

            save_experiment_state()

    return {
        "joined_participants": joined_count,
        "total_humans": required_humans,
        "total_participants": len(condition["participants"]),
        "ai_participants": len(ai_agents),
        "experiment_started": experiment_started,
        "current_round": current_round,
        "experiment_phase": experiment_phase,
        "remaining_seconds": remaining_seconds,
        "votes_submitted": len(votes),
        "voting_result": voting_result,
        "vote_counts": vote_counts
    }


# Returns all discussion messages
@app.get("/messages")
def get_messages():
    return {
        "messages": messages
    }


# Sends a message and generates AI responses
@app.post("/messages")
def send_message(message: MessageRequest):

    # Checks whether the participant has joined
    if not is_human_participant(message.player_id):
        return {
            "message": "Participant has not joined the experiment"
        }

    # Checks whether the discussion is active
    if experiment_phase != "discussion":
        return {
            "message": "The discussion is not active"
        }

    # Prevents empty messages
    if not message.text.strip():
        return {
            "message": "Message cannot be empty"
        }

    # Stores the human message in MongoDB
    human_message = {
        "experiment_id": experiment_id,
        "sender": message.player_id,
        "text": message.text,
        "created_at": time.time()
    }

    messages_collection.insert_one(human_message)

    messages.append({
        "sender": message.player_id,
        "text": message.text
    })

    # Generates and stores AI responses
    for agent in ai_agents:
        discussion_history = messages.copy()
        response = agent.generate_response(discussion_history)

        ai_message = {
            "experiment_id": experiment_id,
            "sender": agent.player_id,
            "text": response,
            "created_at": time.time()
        }

        messages_collection.insert_one(ai_message)

        messages.append({
            "sender": agent.player_id,
            "text": response
        })

    return {
        "messages": messages
    }


# Receives a participant's vote
@app.post("/vote")
def submit_vote(vote: VoteRequest):

    # Checks whether voting has started
    if experiment_phase != "voting":
        return {
            "message": "Voting is not available yet"
        }

    # Checks whether the participant has joined
    if not is_human_participant(vote.player_id):
        return {
            "message": "Participant has not joined the experiment"
        }

    # Checks whether the selected candidate exists
    if vote.candidate not in get_all_player_ids():
        return {
            "message": "Invalid candidate"
        }

    # Prevents a participant from voting twice
    if vote.player_id in votes:
        return {
            "message": "You have already voted"
        }

    # Stores the human vote in MongoDB
    votes_collection.insert_one({
        "experiment_id": experiment_id,
        "player_id": vote.player_id,
        "candidate": vote.candidate,
        "created_at": time.time()
    })

    votes[vote.player_id] = vote.candidate

    # Checks whether everyone has voted
    calculate_voting_result()

    return {
        "message": "Vote submitted successfully",
        "votes_submitted": len(votes),
        "total_participants": len(condition["participants"]),
        "voting_result": voting_result,
        "vote_counts": vote_counts
    }
