import os
from google import genai
from google.genai import types
from dotenv import load_dotenv

load_dotenv()

class InterviewOrchestrator:
    def __init__(self, job_description: str, resume_text: str):
        # Initialize the new Google GenAI client
        # It automatically picks up GEMINI_API_KEY from your .env
        self.client = genai.Client()
        self.model = "gemini-2.5-flash"
        
        self.job_description = job_description
        self.resume_text = resume_text
        
        # Initialize the chat session with a strong system instruction
        self.chat = self.client.chats.create(
            model=self.model,
            config=types.GenerateContentConfig(
                system_instruction=self._get_system_instruction(),
                temperature=0.7,
            )
        )

    def _get_system_instruction(self) -> str:
        return f"""
        You are an expert technical interviewer conducting a live voice interview.
        
        JOB DESCRIPTION:
        {self.job_description}
        
        CANDIDATE RESUME:
        {self.resume_text}
        
        YOUR ROLE:
        1. Conduct a realistic, interactive interview based on the JD and Resume.
        2. Ask ONE clear, concise question at a time.
        3. Keep your responses short and conversational (1-3 sentences max) because your text will be read aloud via Text-to-Speech.
        4. Do not output markdown lists, bullet points, or special characters like asterisks (**). Use clean, conversational plain text.
        5. Start immediately by welcoming the candidate and asking the first question.
        """

    def start_interview(self) -> str:
        """Starts the interview and returns the first question."""
        # Sending an initial ping to trigger the system prompt response
        response = self.chat.send_message("Hello, I am ready for the interview.")
        return response.text

    def answer_and_get_next_question(self, candidate_answer: str) -> str:
        """Processes the candidate's voice answer and returns the next question."""
        response = self.chat.send_message(candidate_answer)
        return response.text