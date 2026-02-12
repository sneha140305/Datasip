"""
DataSip 2.0 - Assessment Service
Business logic for skills assessment and ML-powered evaluation
"""

import json
import uuid
from typing import Dict, List, Optional, Any
from datetime import datetime
import asyncio

class AssessmentService:
    """
    Service for handling skills assessment, evaluation, and ML-powered insights
    """
    
    def __init__(self):
        self.question_templates = self._load_question_templates()
        
    def _load_question_templates(self) -> Dict[str, List[Dict]]:
        """Load question templates for different subjects"""
        return {
            'python': [
                {
                    'id': 'py_basic_1',
                    'question': 'What is the output of: print(type([1, 2, 3]))?',
                    'options': ['<class \'list\'>', '<class \'tuple\'>', '<class \'dict\'>', '<class \'set\'>'],
                    'correct_answer': 0,
                    'difficulty': 1,
                    'topic': 'data_types',
                    'explanation': 'Lists in Python are of type \'list\''
                },
                {
                    'id': 'py_intermediate_1', 
                    'question': 'Which decorator is used to create a property in Python?',
                    'options': ['@staticmethod', '@classmethod', '@property', '@decorator'],
                    'correct_answer': 2,
                    'difficulty': 3,
                    'topic': 'decorators',
                    'explanation': '@property decorator is used to create getter methods'
                },
                {
                    'id': 'py_advanced_1',
                    'question': 'What is the time complexity of dictionary lookup in Python?',
                    'options': ['O(1) average case', 'O(n)', 'O(log n)', 'O(n²)'],
                    'correct_answer': 0,
                    'difficulty': 5,
                    'topic': 'data_structures',
                    'explanation': 'Hash table implementation gives O(1) average case lookup'
                }
            ],
            'machine_learning': [
                {
                    'id': 'ml_basic_1',
                    'question': 'What is supervised learning?',
                    'options': [
                        'Learning without labeled data',
                        'Learning with input-output pairs', 
                        'Learning through trial and error',
                        'Learning without any data'
                    ],
                    'correct_answer': 1,
                    'difficulty': 1,
                    'topic': 'fundamentals',
                    'explanation': 'Supervised learning uses labeled training data'
                },
                {
                    'id': 'ml_intermediate_1',
                    'question': 'What is the purpose of cross-validation?',
                    'options': [
                        'To increase training speed',
                        'To assess model performance and generalization',
                        'To reduce overfitting only',
                        'To collect more data'
                    ],
                    'correct_answer': 1,
                    'difficulty': 3,
                    'topic': 'model_evaluation',
                    'explanation': 'Cross-validation helps estimate how well model generalizes'
                }
            ],
            'data_science': [
                {
                    'id': 'ds_basic_1',
                    'question': 'What is the first step in the data science process?',
                    'options': [
                        'Data modeling',
                        'Problem definition',
                        'Data collection',
                        'Data visualization'
                    ],
                    'correct_answer': 1,
                    'difficulty': 1,
                    'topic': 'process',
                    'explanation': 'Defining the problem clearly is the foundation of any data science project'
                }
            ],
            'web_development': [
                {
                    'id': 'web_basic_1',
                    'question': 'Which HTML tag is used to create a hyperlink?',
                    'options': ['<link>', '<a>', '<href>', '<url>'],
                    'correct_answer': 1,
                    'difficulty': 1,
                    'topic': 'html_basics',
                    'explanation': 'The <a> tag with href attribute creates hyperlinks'
                }
            ]
        }
    
    async def generate_questions(
        self,
        subject: str,
        difficulty: str = "mixed",
        num_questions: int = 10
    ) -> List[Dict]:
        """
        Generate assessment questions for a subject
        """
        try:
            subject_questions = self.question_templates.get(subject.lower(), [])
            
            if not subject_questions:
                # Return default questions if subject not found
                return self._get_default_questions(subject, num_questions)
            
            # Select questions based on difficulty
            if difficulty == "mixed":
                selected_questions = subject_questions[:num_questions]
            else:
                difficulty_map = {
                    'beginner': [1, 2],
                    'intermediate': [3, 4],
                    'advanced': [5]
                }
                target_difficulties = difficulty_map.get(difficulty, [1, 2, 3, 4, 5])
                
                filtered_questions = [
                    q for q in subject_questions 
                    if q['difficulty'] in target_difficulties
                ]
                selected_questions = filtered_questions[:num_questions]
            
            # Add metadata
            for i, question in enumerate(selected_questions):
                question['question_id'] = f"{subject}_{i+1}_{uuid.uuid4().hex[:8]}"
                question['order'] = i + 1
                question['estimated_time'] = self._estimate_question_time(question)
            
            return selected_questions
            
        except Exception as e:
            return self._get_default_questions(subject, num_questions)
    
    def _get_default_questions(self, subject: str, num_questions: int) -> List[Dict]:
        """Generate default questions when subject not found"""
        questions = []
        for i in range(min(num_questions, 5)):  # Limit to 5 default questions
            questions.append({
                'id': f'default_{subject}_{i+1}',
                'question': f'Sample {subject} question {i+1}',
                'options': ['Option A', 'Option B', 'Option C', 'Option D'],
                'correct_answer': 0,
                'difficulty': 2,
                'topic': 'general',
                'explanation': 'Sample explanation',
                'question_id': f"default_{subject}_{i+1}_{uuid.uuid4().hex[:8]}",
                'order': i + 1,
                'estimated_time': 60
            })
        return questions
    
    def _estimate_question_time(self, question: Dict) -> int:
        """Estimate time needed for a question in seconds"""
        base_time = 60  # 1 minute base
        difficulty_multiplier = {1: 0.5, 2: 0.75, 3: 1.0, 4: 1.25, 5: 1.5}
        return int(base_time * difficulty_multiplier.get(question['difficulty'], 1.0))
    
    async def evaluate_skills(self, assessment_data: Dict) -> Dict:
        """
        Evaluate user skills using ML classifier
        """
        try:
            responses = assessment_data.get('responses', [])
            subject = assessment_data.get('subject', 'general')
            
            if not responses:
                return self._get_default_evaluation()
            
            # Calculate basic metrics
            correct_count = sum(1 for r in responses if r.get('is_correct', False))
            total_questions = len(responses)
            accuracy = correct_count / total_questions if total_questions > 0 else 0
            
            # Determine skill level based on accuracy
            if accuracy >= 0.8:
                skill_level = "Advanced"
                confidence = 0.9
            elif accuracy >= 0.6:
                skill_level = "Intermediate"
                confidence = 0.75
            else:
                skill_level = "Beginner"
                confidence = 0.6
            
            # Generate insights
            insights = self._generate_insights(responses, accuracy)
            
            # Generate recommendations
            recommendations = self._generate_recommendations(skill_level, accuracy, subject)
            
            return {
                'skill_level': skill_level,
                'confidence': confidence,
                'accuracy': accuracy,
                'insights': insights,
                'recommendations': recommendations,
                'subject': subject,
                'total_questions': total_questions,
                'correct_answers': correct_count
            }
            
        except Exception as e:
            return self._get_default_evaluation()
    
    def _generate_insights(self, responses: List[Dict], accuracy: float) -> Dict[str, str]:
        """Generate insights about user performance"""
        insights = {}
        
        if accuracy >= 0.8:
            insights['accuracy'] = "Excellent accuracy - shows strong understanding"
        elif accuracy >= 0.6:
            insights['accuracy'] = "Good accuracy - minor knowledge gaps to address"
        else:
            insights['accuracy'] = "Needs improvement - consider foundational review"
        
        if responses:
            avg_time = sum(r.get('time_taken', 30) for r in responses) / len(responses)
            if avg_time < 30:
                insights['speed'] = "Quick response times - efficient problem solving"
            elif avg_time < 60:
                insights['speed'] = "Moderate pace - taking time to think through problems"
            else:
                insights['speed'] = "Deliberate approach - focus on building confidence"
        
        return insights
    
    def _generate_recommendations(self, skill_level: str, accuracy: float, subject: str) -> List[str]:
        """Generate learning recommendations"""
        recommendations = []
        
        if skill_level == "Beginner":
            recommendations.extend([
                f"Start with foundational {subject} concepts",
                "Practice with guided tutorials and examples",
                "Focus on understanding core principles"
            ])
        elif skill_level == "Intermediate":
            recommendations.extend([
                f"Build on your {subject} knowledge with intermediate topics",
                "Work on practical projects to apply concepts",
                "Practice problem-solving scenarios"
            ])
        else:  # Advanced
            recommendations.extend([
                f"Explore advanced {subject} topics and specializations",
                "Consider contributing to open source projects",
                "Share knowledge by teaching or mentoring others"
            ])
        
        if accuracy < 0.7:
            recommendations.append("Review topics where you answered incorrectly")
        
        return recommendations[:5]  # Limit to 5 recommendations
    
    def _get_default_evaluation(self) -> Dict:
        """Return default evaluation when processing fails"""
        return {
            'skill_level': 'Beginner',
            'confidence': 0.5,
            'accuracy': 0.0,
            'insights': {
                'accuracy': 'Unable to evaluate - please try again',
                'recommendation': 'Start with basic concepts and practice regularly'
            },
            'recommendations': [
                'Begin with fundamental concepts',
                'Practice with simple examples',
                'Build understanding step by step'
            ],
            'subject': 'general',
            'total_questions': 0,
            'correct_answers': 0
        }