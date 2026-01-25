import pandas as pd
from typing import Tuple, Optional
import io


def read_excel_file(file) -> Tuple[Optional[pd.DataFrame], Optional[str]]:
    try:
        df = pd.read_excel(file)
        
        is_valid, error_msg = validate_excel_structure(df)
        if not is_valid:
            return None, error_msg
        
        df = df.dropna(subset=['ID', 'Name', 'Score'])
        
        return df, None
        
    except Exception as e:
        return None, f"Error reading Excel file: {str(e)}"


def validate_excel_structure(df: pd.DataFrame) -> Tuple[bool, Optional[str]]:
    required_columns = ['ID', 'Name', 'Score']
    
    missing_columns = [col for col in required_columns if col not in df.columns]
    
    if missing_columns:
        return False, f"Missing required columns: {', '.join(missing_columns)}. Expected columns: ID, Name, Score"
    
    if not pd.api.types.is_numeric_dtype(df['Score']):
        try:
            columns=['المجموع','المجموع الكلي','الدرحة التهائية','Score','Total']
            for col in columns:
                df[col] = pd.to_numeric(df[col])
        except:
            return False, "Score column must contain numeric values"
    
    return True, None


def write_grades_to_excel(df: pd.DataFrame, grades: list, max_possible_score: float = 100) -> bytes:
    """
    Add grades and pass/fail status to the DataFrame and return as Excel bytes.
    
    Args:
        df: Original DataFrame with student data
        grades: List of grades corresponding to each student
        max_possible_score: Maximum possible score for the subject (default: 100)
        
    Returns:
        Excel file as bytes
    """
    result_df = df.copy()
    
    # Add grades column in Arabic
    result_df['التقديرات'] = grades
    
    # Add pass/fail status column (الحالة)
    # Student passes if score >= 50% of maximum possible score
    passing_threshold = max_possible_score * 0.5
    result_df['الحالة'] = result_df['Score'].apply(
        lambda score: 'ناجح' if score >= passing_threshold else 'راسب'
    )
    
    output = io.BytesIO()
    with pd.ExcelWriter(output, engine='openpyxl') as writer:
        result_df.to_excel(writer, index=False, sheet_name='Students')
    
    output.seek(0)
    return output.getvalue()
