import google.generativeai as genai
from typing import List, Dict, Optional
import os
from dotenv import load_dotenv
import time


class GradingAgent:
    def __init__(self, api_key: str = None):
        """
        Initialize the Gemini model.
        
        Args:
            api_key: Optional API key. If not provided, will try to load from environment.
        """
        if not api_key:
            # Try loading from .env file (for local development)
            load_dotenv()
            api_key = os.getenv('GOOGLE_API_KEY')
        
        if not api_key:
            raise ValueError("GOOGLE_API_KEY not found. Please provide API key or set it in environment variables.")
        
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-2.5-flash')
    
    def generate_grade(self, score: float, criteria: str, student_name: str = "") -> str:
        prompt = f"""You are an expert grading assistant. Based on the following grading criteria, assign the appropriate grade to a student.

Grading Criteria:
{criteria}

Student Score: {score}
{f'Student Name: {student_name}' if student_name else ''}

Instructions:
1. Carefully analyze the grading criteria provided
2. Match the student's score to the appropriate grade level
3. Return ONLY the grade letter/symbol (e.g., 'A', 'B+', 'Pass', 'Excellent', etc.)
4. Do not include any explanation, just the grade itself

Grade:"""

        try:
            response = self.model.generate_content(prompt)
            grade = response.text.strip()
            return grade
        except Exception as e:
            return f"Error: {str(e)}"
    
    def batch_grade_students(self, students_data: List[Dict], criteria: str, 
                            progress_callback=None) -> List[str]:
        grades = []
        total = len(students_data)
        
        for idx, student in enumerate(students_data):
            grade = self.generate_grade(
                score=student['Score'],
                criteria=criteria,
                student_name=student['Name']
            )
            grades.append(grade)
            
            if progress_callback:
                progress_callback(idx + 1, total)
            
            if idx < total - 1:  
                time.sleep(0.5)
        
        return grades
    
    def validate_criteria(self, criteria: str) -> tuple[bool, str]:
        if not criteria or len(criteria.strip()) < 10:
            return False, "Grading criteria is too short. Please provide detailed criteria."
        
        validation_prompt = f"""Analyze the following grading criteria and determine if it's clear and usable for grading students.

Grading Criteria:
{criteria}

Is this criteria clear enough to assign grades? Respond with only 'YES' or 'NO' followed by a brief reason."""

        try:
            response = self.model.generate_content(validation_prompt)
            result = response.text.strip()
            
            if result.upper().startswith('YES'):
                return True, "Criteria looks good!"
            else:
                return False, f"Criteria may need improvement: {result}"
        except:
            return True, "Criteria accepted (validation skipped)"
