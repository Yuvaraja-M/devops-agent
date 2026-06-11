import asyncio
import httpx
import websockets

async def test_interview_flow():
    session_id = "test_user_123"
    backend_url = "http://127.0.0.1:8000"
    ws_url = f"ws://127.0.0.1:8000/ws/interview/{session_id}"

    # Mock Data for testing
    payload = {
        "session_id": session_id,
        "job_description": "Looking for a DevOps Engineer experienced in AWS, Docker, and CI/CD pipelines.",
        "resume_text": "DevOps enthusiast with 2 years of experience managing Docker containers and AWS EC2 instances."
    }

    print("Step 1: Initializing interview via HTTP POST...")
    async with httpx.AsyncClient() as client:
        response = await client.post(f"{backend_url}/api/start-interview", json=payload)
        
    if response.status_code == 200:
        data = response.json()
        print(f"\n[Gemini's First Question]:\n{data['first_question']}\n")
    else:
        print(f"Failed to initialize: {response.text}")
        return

    print("Step 2: Connecting to WebSocket pipeline...")
    async with websockets.connect(ws_url) as websocket:
        # Mocking your spoken answer turned into text
        mock_answer = "I have extensive experience setting up GitHub Actions for CI/CD and hosting apps on AWS ECS."
        print(f"\n[Sending Mock Candidate Answer]:\n{mock_answer}")
        
        await websocket.send(mock_answer)
        
        # Wait for Gemini's follow-up question
        next_question = await websocket.recv()
        print(f"\n[Gemini's Follow-up Question]:\n{next_question}\n")
        
    print("Test Complete! Backend is functioning perfectly.")

if __name__ == "__main__":
    asyncio.run(test_interview_flow())