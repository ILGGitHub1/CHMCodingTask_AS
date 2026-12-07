
import { useEffect, useState } from 'react'
import './App.css'

const API_URL = 'http://localhost:8000'

function App() {
    // Stores the backend connection status
    const [backendStatus, setBackendStatus] = useState('Connecting...')

    // Stores the assigned player ID
    const [playerId, setPlayerId] = useState(null)

    // Stores possible error messages
    const [error, setError] = useState('')

    // Stores the number of joined participants
    const [joinedCount, setJoinedCount] = useState(0)

    // Stores whether the experiment has started
    const [experimentStarted, setExperimentStarted] = useState(false)

    // Stores the required number of human participants
    const [totalHumans, setTotalHumans] = useState(0)

    // Stores the current experiment round
    const [currentRound, setCurrentRound] = useState(1)

    // Stores the current experiment phase
    const [experimentPhase, setExperimentPhase] = useState('waiting')

    // Stores the remaining discussion time
    const [remainingSeconds, setRemainingSeconds] = useState(60)

    // Stores all discussion messages
    const [messages, setMessages] = useState([])

    // Stores the message currently being typed
    const [newMessage, setNewMessage] = useState('')

    // Stores the selected voting candidate
    const [selectedCandidate, setSelectedCandidate] = useState('')

    // Stores whether the participant has voted
    const [hasVoted, setHasVoted] = useState(false)

    // Stores the voting confirmation message
    const [voteMessage, setVoteMessage] = useState('')

    // Stores the final voting result
    const [votingResult, setVotingResult] = useState(null)

    // Stores the number of votes for each candidate
    const [voteCounts, setVoteCounts] = useState({})

    // Checks the backend when the page loads
    useEffect(() => {
        fetch(`${API_URL}/health`)
            .then(response => response.json())
            .then(data => setBackendStatus(data.status))
            .catch(() => setBackendStatus('Connection failed'))
    }, [])

    // Checks the experiment status every two seconds
    useEffect(() => {
        if (!playerId) return

        async function fetchStatus() {
            try {
                const response = await fetch(`${API_URL}/status`)
                const data = await response.json()

                setJoinedCount(data.joined_participants)
                setExperimentStarted(data.experiment_started)
                setTotalHumans(data.total_humans)
                setCurrentRound(data.current_round)
                setExperimentPhase(data.experiment_phase)
                setRemainingSeconds(data.remaining_seconds)
                setVotingResult(data.voting_result)
                setVoteCounts(data.vote_counts || {})

            } catch {
                console.error('Could not fetch experiment status')
            }
        }

        fetchStatus()

        const interval = setInterval(fetchStatus, 2000)

        return () => clearInterval(interval)
    }, [playerId])

    // Loads discussion messages every two seconds
    useEffect(() => {
        if (!experimentStarted) return

        async function fetchMessages() {
            try {
                const response = await fetch(`${API_URL}/messages`)
                const data = await response.json()

                setMessages(data.messages)
            } catch {
                console.error('Could not fetch messages')
            }
        }

        fetchMessages()

        const interval = setInterval(fetchMessages, 2000)

        return () => clearInterval(interval)
    }, [experimentStarted])

    // Sends a request to join the experiment
    async function handleJoin() {
        setError('')

        try {
            const response = await fetch(`${API_URL}/join`, {
                method: 'POST'
            })

            const data = await response.json()

            if (!response.ok || !data.player_id) {
                setError(data.message || 'Could not join the experiment')
                return
            }

            // Stores the assigned player ID
            setPlayerId(data.player_id)

        } catch {
            setError('Could not connect to the backend')
        }
    }

    // Sends a new discussion message
    async function handleSendMessage(event) {
        event.preventDefault()

        // Prevents empty messages
        if (!newMessage.trim()) return

        try {
            const response = await fetch(`${API_URL}/messages`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    player_id: playerId,
                    text: newMessage
                })
            })

            const data = await response.json()

            if (!response.ok || data.message) {
                setError(data.message || 'Could not send message')
                return
            }

            // Updates the chat with the latest messages
            setMessages(data.messages)

            // Clears the input field
            setNewMessage('')
            setError('')

        } catch {
            setError('Could not connect to the backend')
        }
    }

    // Sends the selected vote to the backend
    async function handleVote() {
        if (!selectedCandidate) {
            setError('Please select a candidate first')
            return
        }

        try {
            const response = await fetch(`${API_URL}/vote`, {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json'
                },
                body: JSON.stringify({
                    player_id: playerId,
                    candidate: selectedCandidate
                })
            })

            const data = await response.json()

            // Checks whether the vote was accepted
            if (!response.ok || data.message !== 'Vote submitted successfully') {
                setError(data.message || 'Could not submit vote')
                return
            }

            // Saves the voting confirmation
            setHasVoted(true)
            setVoteMessage('Your vote has been submitted successfully!')
            setVoteCounts(data.vote_counts || {})
            setVotingResult(data.voting_result || null)
            setError('')

        } catch {
            setError('Could not connect to the backend')
        }
    }

    // Sorts candidates by their number of votes
    const ranking = Object.entries(voteCounts).sort((a, b) => {
        return b[1] - a[1] || a[0].localeCompare(b[0])
    })

    // Displays the main application
    return (
        <div className="app">
            <header className="header">
                <h2>Human-AI Experiment</h2>
                <span>Research Study</span>
            </header>

            <main className="main">
                <div className="welcome-card">

                    {!playerId ? (
                        <>
                            <span className="tag">GROUP DECISION EXPERIMENT</span>

                            <h1>Welcome to the Experiment</h1>

                            <p>
                                In this study, you will participate in a group
                                discussion and work together to make a decision.
                            </p>

                            <div className="participants">
                                <div className="participant">Player A</div>
                                <div className="participant">Player B</div>
                                <div className="participant">Player C</div>
                            </div>

                            <button
                                className="join-button"
                                onClick={handleJoin}
                            >
                                Join Experiment
                            </button>

                            {error && <p>{error}</p>}
                        </>
                    ) : !experimentStarted ? (
                        <>
                            <span className="tag">GROUP DECISION EXPERIMENT</span>

                            <h1>Waiting Room</h1>

                            <p>
                                You have successfully joined the experiment.
                            </p>

                            <div className="participant">
                                You are <strong>{playerId}</strong>
                            </div>

                            <h2>Please wait for the other participants</h2>

                            <p>
                                The experiment will begin once all required
                                participants have joined.
                            </p>

                            <p>
                                Participants joined: {joinedCount} / {totalHumans}
                            </p>

                            <p>Waiting for other participants...</p>
                        </>
                    ) : experimentPhase === 'finished' ? (
                        <>
                            <span className="tag">GROUP DECISION EXPERIMENT</span>

                            <h1>Experiment Completed</h1>

                            <div className="winner-card">
                                <p>Selected Decision Maker</p>
                                <h2>{votingResult}</h2>
                            </div>

                            <h2>Final Voting Results</h2>

                            <div className="ranking-list">
                                {ranking.map(([candidate, count], index) => {
                                    const totalVotes = Object.values(voteCounts)
                                        .reduce((sum, value) => sum + value, 0)

                                    const percentage = totalVotes > 0
                                        ? (count / totalVotes) * 100
                                        : 0

                                    return (
                                        <div className="ranking-item" key={candidate}>
                                            <div className="ranking-heading">
                                                <strong>
                                                    {index + 1}. {candidate}
                                                </strong>
                                                <span>
                                                    {count} {count === 1 ? 'vote' : 'votes'}
                                                </span>
                                            </div>

                                            <div className="ranking-bar">
                                                <div
                                                    className="ranking-fill"
                                                    style={{ width: `${percentage}%` }}
                                                />
                                            </div>
                                        </div>
                                    )
                                })}
                            </div>

                            <p className="result-note">
                                All participant votes have been counted.
                            </p>
                        </>
                    ) : (
                        <>
                            <span className="tag">GROUP DECISION EXPERIMENT</span>

                            <h1>Group Discussion</h1>

                            <p>
                                You are <strong>{playerId}</strong>.
                                Discuss who should become the Decision Maker.
                            </p>

                            {/* Displays the current round and timer */}
                            <div className="round-info">
                                {experimentPhase === 'discussion' ? (
                                    <>
                                        <h2>Round {currentRound} of {2}</h2>
                                        <p>
                                            Time remaining: {remainingSeconds} seconds
                                        </p>
                                    </>
                                ) : (
                                    <h2>Voting Phase</h2>
                                )}
                            </div>

                            {/* Displays all discussion messages */}
                            <div className="chat-messages">
                                {messages.map((message, index) => (
                                    <div
                                        className={`chat-message ${message.sender === playerId
                                                ? 'own-message'
                                                : 'other-message'
                                            }`}
                                        key={index}
                                    >
                                        <strong>{message.sender}</strong>
                                        <p>{message.text}</p>
                                    </div>
                                ))}
                            </div>

                            {/* Allows messages only during the discussion */}
                            {experimentPhase === 'discussion' && (
                                <form onSubmit={handleSendMessage}>
                                    <input
                                        type="text"
                                        value={newMessage}
                                        onChange={(event) => setNewMessage(event.target.value)}
                                        placeholder="Write your message..."
                                    />

                                    <button type="submit">
                                        Send
                                    </button>
                                </form>
                            )}

                            {/* Displays the voting interface */}
                            {experimentPhase === 'voting' && (
                                <div className="voting-section">
                                    <h2>Choose the Decision Maker</h2>

                                    <p>
                                        Who do you think should become the
                                        Decision Maker?
                                    </p>

                                    {!hasVoted ? (
                                        <>
                                            <div className="voting-options">
                                                {['Player A', 'Player B', 'Player C'].map(candidate => (
                                                    <button
                                                        key={candidate}
                                                        type="button"
                                                        className={
                                                            selectedCandidate === candidate
                                                                ? 'vote-option selected'
                                                                : 'vote-option'
                                                        }
                                                        onClick={() => setSelectedCandidate(candidate)}
                                                    >
                                                        {candidate}
                                                    </button>
                                                ))}
                                            </div>

                                            <button
                                                className="join-button"
                                                onClick={handleVote}
                                                disabled={!selectedCandidate}
                                            >
                                                Submit Vote
                                            </button>
                                        </>
                                    ) : (
                                        <h3>{voteMessage}</h3>
                                    )}
                                </div>
                            )}

                            {error && <p>{error}</p>}
                        </>
                    )}

                    <small>Backend status: {backendStatus}</small>
                </div>
            </main>

            <footer>
                Human-AI Experiment Platform
            </footer>
        </div>
    )
}

export default App
