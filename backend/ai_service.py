"""
DataSip 2.0 - AI Service
Integration with Google Gemini AI for content generation and chat responses
"""

import os
import json
import asyncio
from typing import Dict, List, Optional, Any
from datetime import datetime

# Try to import Google Gemini - graceful fallback if not available
try:
    import google.generativeai as genai
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False
    genai = None

from backend.config import settings

class AIService:
    """
    Service for integrating with AI models for content generation and chat
    """
    
    def __init__(self):
        self.is_configured = False
        
        if GEMINI_AVAILABLE and settings.GEMINI_API_KEY:
            try:
                genai.configure(api_key=settings.GEMINI_API_KEY)
                self.model = genai.GenerativeModel('gemini-pro')
                self.is_configured = True
                print("✅ Gemini AI configured successfully")
            except Exception as e:
                print(f"⚠️ Gemini AI configuration failed: {e}")
                self.is_configured = False
        else:
            print("⚠️ Gemini AI not available - using fallback responses")
            self.is_configured = False
    
    async def process_chat_message(self, message: str, context: Optional[Dict] = None) -> Dict:
        """
        Process a chat message and return an appropriate response
        This is the main method your frontend will use
        """
        try:
            # Determine the type of response based on message content
            response_type = self._classify_message_intent(message)
            
            if response_type == "assessment":
                return await self._handle_assessment_request(message, context)
            elif response_type == "learning_path":
                return await self._handle_learning_path_request(message, context)
            elif response_type == "content_generation":
                return await self._handle_content_request(message, context)
            else:
                return await self._handle_general_chat(message, context)
                
        except Exception as e:
            return self._fallback_response(f"I encountered an error: {str(e)}")
    
    def _classify_message_intent(self, message: str) -> str:
        """Classify user message intent"""
        message_lower = message.lower()
        
        assessment_keywords = ["test", "assess", "evaluate", "quiz", "skill", "level", "check knowledge"]
        learning_keywords = ["learn", "path", "course", "study", "guide", "roadmap"]
        content_keywords = ["explain", "teach", "what is", "how to", "tutorial", "lesson"]
        
        if any(keyword in message_lower for keyword in assessment_keywords):
            return "assessment"
        elif any(keyword in message_lower for keyword in learning_keywords):
            return "learning_path"
        elif any(keyword in message_lower for keyword in content_keywords):
            return "content_generation"
        else:
            return "general_chat"
    
    async def _handle_assessment_request(self, message: str, context: Optional[Dict]) -> Dict:
        """Handle assessment-related requests"""
        subjects = self._extract_subjects_from_message(message)
        subject = subjects[0] if subjects else "general programming"
        
        responses = [
            f"I'd love to assess your {subject} skills! Let me create a quick assessment for you.",
            f"Great idea! I'll prepare some {subject} questions to evaluate your current level.",
            f"Perfect! An assessment will help me understand your {subject} knowledge better."
        ]
        
        suggestions = [
            f"Start {subject} assessment",
            "Choose difficulty level",
            "See sample questions"
        ]
        
        return {
            "message": self._get_random_response(responses),
            "type": "assessment",
            "suggestions": suggestions,
            "data": {"subject": subject}
        }
    
    async def _handle_learning_path_request(self, message: str, context: Optional[Dict]) -> Dict:
        """Handle learning path requests"""
        subjects = self._extract_subjects_from_message(message)
        subject = subjects[0] if subjects else "programming"
        
        responses = [
            f"I'll create a personalized {subject} learning path just for you! This will be structured and efficient.",
            f"Excellent! Let me design a {subject} roadmap that fits your goals and pace.",
            f"Perfect choice! I'll build a step-by-step {subject} learning journey for you."
        ]
        
        suggestions = [
            f"Create {subject} roadmap",
            "Set learning goals",
            "Choose time commitment"
        ]
        
        return {
            "message": self._get_random_response(responses),
            "type": "learning_path", 
            "suggestions": suggestions,
            "data": {"subject": subject}
        }
    
    async def _handle_content_request(self, message: str, context: Optional[Dict]) -> Dict:
        """Handle content generation requests"""
        if self.is_configured:
            return await self._generate_ai_content(message, context)
        else:
            return await self._generate_fallback_content(message, context)
    
    async def _generate_ai_content(self, message: str, context: Optional[Dict]) -> Dict:
        """Generate content using Gemini AI"""
        try:
            # Create a prompt for educational content
            prompt = f"""
            As an expert educator, provide a clear, engaging explanation for: {message}
            
            Please:
            - Use simple, accessible language
            - Break down complex concepts
            - Include practical examples
            - Keep it concise but comprehensive
            - Make it engaging and memorable
            """
            
            response = self.model.generate_content(prompt)
            
            if response.text:
                suggestions = [
                    "Ask follow-up question",
                    "Get more examples",
                    "Take a quiz on this topic"
                ]
                
                return {
                    "message": response.text,
                    "type": "educational_content",
                    "suggestions": suggestions
                }
            else:
                return self._fallback_response("Let me help you with that topic!")
                
        except Exception as e:
            return self._fallback_response(f"I'd be happy to explain that topic to you!")
    
    async def _generate_fallback_content(self, message: str, context: Optional[Dict]) -> Dict:
        """Generate fallback content when AI is not available"""
        topic = self._extract_topic_from_message(message)
        
        responses = [
            f"That's a great question about {topic}! Let me break this down into simple, digestible concepts for you. 📚",
            f"Excellent topic choice! I'll explain {topic} in a way that's easy to understand and remember. ✨",
            f"Perfect! {topic} is an important concept. Let me create a mini-lesson just for you. 🎯"
        ]
        
        suggestions = [
            f"Learn more about {topic}",
            "Get practical examples",
            "Take a quick quiz"
        ]
        
        return {
            "message": self._get_random_response(responses),
            "type": "educational_content",
            "suggestions": suggestions,
            "data": {"topic": topic}
        }
    
    async def _handle_general_chat(self, message: str, context: Optional[Dict]) -> Dict:
        """Handle general chat messages"""
        greeting_keywords = ["hello", "hi", "hey", "good morning", "good afternoon", "good evening"]
        help_keywords = ["help", "what can you do", "how does this work", "features"]
        
        message_lower = message.lower()
        
        if any(keyword in message_lower for keyword in greeting_keywords):
            responses = [
                "Hello! I'm DataSip, your AI learning companion. I'm here to help you learn any topic in bite-sized, digestible pieces. What would you like to explore today? 🚀",
                "Hi there! Welcome to DataSip! I can help you learn complex topics through personalized micro-lessons. What subject interests you? ✨",
                "Hey! Great to see you! I'm DataSip, and I love turning complex topics into simple, engaging lessons. What would you like to master today? 💡"
            ]
        elif any(keyword in message_lower for keyword in help_keywords):
            responses = [
                "I can help you with several things: 📚 Create personalized assessments, 🗺️ Design learning paths, 📖 Generate educational content, and 🎯 Track your progress. What interests you most?",
                "Here's what I can do for you: ✅ Assess your current skill level, 📈 Create step-by-step learning plans, 💡 Explain complex topics simply, and 🏆 Help you achieve your learning goals!",
                "I'm your AI learning assistant! I can: 🧠 Test your knowledge, 📋 Plan your learning journey, 📚 Create custom content, and 📊 Track your progress. How can I help you learn today?"
            ]
        else:
            responses = [
                "That's interesting! I'd love to help you learn more about that topic. Would you like me to create a lesson, assessment, or learning path? 🤔",
                "Great question! I can turn that into a focused learning experience. What would you prefer - a quick explanation, practice questions, or a study plan? 💭",
                "I'm excited to help you explore that! Would you like me to break it down into bite-sized lessons or create an interactive learning experience? 🎓"
            ]
        
        suggestions = [
            "Start an assessment",
            "Create learning path", 
            "Get topic explanation",
            "Show popular subjects"
        ]
        
        return {
            "message": self._get_random_response(responses),
            "type": "general",
            "suggestions": suggestions
        }
    
    def _extract_subjects_from_message(self, message: str) -> List[str]:
        """Extract subject names from message"""
        subjects = []
        message_lower = message.lower()
        
        subject_keywords = {
            "python": ["python", "py"],
            "javascript": ["javascript", "js"],
            "machine learning": ["machine learning", "ml", "ai"],
            "data science": ["data science", "data analysis", "statistics"],
            "web development": ["web development", "html", "css", "react"],
            "programming": ["programming", "coding", "development"]
        }
        
        for subject, keywords in subject_keywords.items():
            if any(keyword in message_lower for keyword in keywords):
                subjects.append(subject)
        
        return subjects or ["programming"]
    
    def _extract_topic_from_message(self, message: str) -> str:
        """Extract main topic from message"""
        # Simple topic extraction - in real implementation would be more sophisticated
        words = message.lower().split()
        
        # Look for key educational terms
        for word in words:
            if len(word) > 3 and word not in ["what", "how", "explain", "tell", "about", "the", "and", "or"]:
                return word.replace("?", "").replace(".", "")
        
        return "this topic"
    
    def _get_random_response(self, responses: List[str]) -> str:
        """Get a random response from list"""
        import random
        return random.choice(responses)
    
    def _fallback_response(self, message: str = "") -> Dict:
        """Generate fallback response when AI is unavailable"""
        fallback_messages = [
            "I'm here to help you learn! What topic would you like to explore today? 📚",
            "Great to chat with you! I can create lessons, assessments, and learning paths. What interests you? ✨",
            "Hello! I'm DataSip, your learning companion. Ready to turn any topic into bite-sized knowledge? 🚀"
        ]
        
        return {
            "message": message or self._get_random_response(fallback_messages),
            "type": "general",
            "suggestions": ["Start learning", "Take assessment", "Browse topics"]
        }
    
    def is_available(self) -> bool:
        """Check if AI service is available"""
        return self.is_configured
    
    async def generate_educational_content(
        self,
        topic: str,
        difficulty: str = "beginner",
        content_type: str = "article",
        duration_minutes: int = 5
    ) -> Dict:
        """Generate structured educational content"""
        if self.is_configured:
            try:
                prompt = f"""
                Create educational content about {topic} for {difficulty} level learners.
                Content type: {content_type}
                Target duration: {duration_minutes} minutes
                
                Please structure the content as:
                1. Clear, engaging title
                2. Brief introduction
                3. Main content in digestible sections  
                4. Key takeaways
                5. Suggested next steps
                
                Make it practical and engaging.
                """
                
                response = self.model.generate_content(prompt)
                
                return {
                    "title": f"Learn {topic}",
                    "content": response.text if response.text else "Content generated successfully",
                    "content_type": content_type,
                    "difficulty_level": difficulty,
                    "estimated_duration": duration_minutes,
                    "topic": topic,
                    "generated_by": "gemini-pro"
                }
                
            except Exception as e:
                return self._generate_fallback_educational_content(topic, difficulty, content_type)
        else:
            return self._generate_fallback_educational_content(topic, difficulty, content_type)
    
    def _generate_fallback_educational_content(self, topic: str, difficulty: str, content_type: str) -> Dict:
        """Generate fallback educational content"""
        return {
            "title": f"Introduction to {topic}",
            "content": f"This is a {difficulty} level {content_type} about {topic}. In a full implementation, this would contain comprehensive educational content generated by AI.",
            "content_type": content_type,
            "difficulty_level": difficulty,
            "estimated_duration": 5,
            "topic": topic,
            "generated_by": "fallback"
        }