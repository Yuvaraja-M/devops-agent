import os
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from src.backend.orchestrator import InterviewOrchestrator
app = FastAPI(title="Inteview Voice Agent Backend")


# Enable CORS so your frontend can communicate with the backend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # For local development
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
active_sessions = {}
class InterviewStartRequest(BaseModel):
    session_id: str
    job_description: str
    resume_text: str

@app.post("/api/start-interview", response_model=None)
async def start_interview(payload: InterviewStartRequest) -> dict:
    """
    Initializes the Gemini orchestrator with the candidate's data
    and returns the first interview question.
    """
    try:
        # Create a new orchestrator instance for this specific session
        orchestrator = InterviewOrchestrator(
            job_description=payload.job_description,
            resume_text=payload.resume_text
        )
        
        # Store it in memory using the session_id
        active_sessions[payload.session_id] = orchestrator
        
        # Trigger the first question
        first_question = orchestrator.start_interview()
        
        return {
            "status": "initialized",
            "first_question": first_question
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    """
    Initializes the Gemini orchestrator with the candidate's data
    and returns the first interview question.
    """
    try:
        # Create a new orchestrator instance for this specific session
        orchestrator = InterviewOrchestrator(
            job_description=payload.job_description,
            resume_text=payload.resume_text
        )
        
        # Store it in memory using the session_id
        active_sessions[payload.session_id] = orchestrator
        
        # Trigger the first question
        first_question = orchestrator.start_interview()
        
        return {
            "status": "initialized",
            "first_question": first_question
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
@app.websocket("/ws/interview/{session_id}")
async def interview_websocket(websocket: WebSocket, session_id: str):
    """
    Handles real-time turn-based communication during the interview.
    """
    # Accept the connection from the browser
    await websocket.accept()
    print(f"WebSocket connected for session: {session_id}")
    
    # Retrieve the established orchestrator
    orchestrator = active_sessions.get(session_id)
    if not orchestrator:
        await websocket.close(code=4000, reason="Session not initialized.")
        return

    try:
        while True:
            # Wait for the candidate's transcribed text from the frontend
            candidate_answer = await websocket.receive_text()
            print(f"Received answer from candidate: {candidate_answer}")
            
            if not candidate_answer.strip():
                continue
                
            # Use Gemini to generate the next question
            # This is synchronous but fast. We will optimize this later!
            next_question = orchestrator.answer_and_get_next_question(candidate_answer)
            
            # Stream the next question back to the browser
            await websocket.send_text(next_question)
            print(f"Sent next question: {next_question}")

    except WebSocketDisconnect:
        print(f"WebSocket disconnected for session: {session_id}")
        # Clean up memory when the user closes the page
        if session_id in active_sessions:
            del active_sessions[session_id]
