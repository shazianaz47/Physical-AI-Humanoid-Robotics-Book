"""
Content validation for robotics examples and technical content
"""
import re
from typing import List, Tuple
from ..models.book_content import BookContent


def validate_robotics_content(content: str) -> List[Tuple[str, str]]:
    """
    Validate robotics content for technical accuracy and proper formatting.
    Returns a list of (level, message) tuples where level is 'error', 'warning', or 'info'.
    """
    issues = []
    
    # Check for proper mathematical notation (e.g., kinematic equations)
    math_patterns = [
        (r'\\begin\{equation\}.*?\\end\{equation\}', 'LaTeX equation'),
        (r'\$\$.*?\$\$', 'display math'),
        (r'\$.*?\$', 'inline math')
    ]
    
    for pattern, desc in math_patterns:
        matches = re.findall(pattern, content, re.DOTALL)
        if matches and '\\begin{equation}' in pattern:
            # Verify LaTeX is used correctly
            for match in matches:
                if not re.search(r'\\label\{.*?\}', match):
                    issues.append(('info', f'Consider adding labels to your {desc} for referencing'))
    
    # Check for proper code blocks
    code_blocks = re.findall(r'```.*?\n(.*?)```', content, re.DOTALL)
    for block in code_blocks:
        # Check for ROS-related code patterns
        if re.search(r'ros::|rospy.|rclpy.', block, re.IGNORECASE):
            # Check if ROS code has proper headers/includes
            if not re.search(r'#include|import', block) and 'ros::' in block:
                issues.append(('warning', 'ROS code block might be missing proper imports'))
        
        # Check for Python code patterns
        if re.search(r'import|def |class |if __name__', block):
            # Check for proper ROS Python imports
            if 'rospy' in block and 'import rospy' not in block:
                issues.append(('error', 'ROS Python code is missing import rospy'))
    
    # Check for proper terminology usage
    terminology_issues = [
        (r'forward kinematics', 'Forward kinematics'),
        (r'inverse kinematics', 'Inverse kinematics'),
        (r'denavit-hartenberg', 'Denavit-Hartenberg'),
        (r'zero moment point', 'Zero Moment Point'),
        (r'center of mass', 'Center of Mass')
    ]
    
    for issue_pattern, correct_term in terminology_issues:
        if re.search(issue_pattern, content, re.IGNORECASE) and not re.search(correct_term, content):
            issues.append(('warning', f'Consider using proper terminology: {correct_term}'))
    
    # Check for robotics concepts that should be explained
    important_concepts = [
        ('Jacobian', 'Jacobian matrix and its use in robotics'),
        ('homogeneous transformation', 'Homogeneous transformation matrices'),
        ('quaternion', 'Quaternions for rotation representation'),
        ('PID control', 'PID controllers in robotics'),
        ('trajectory planning', 'Trajectory planning concepts')
    ]
    
    for concept, desc in important_concepts:
        if concept.lower() in content.lower():
            # Check if the concept is properly defined/formatted as equation or explanation
            if not re.search(r'\\begin\{equation\}|=.*?=', content, re.IGNORECASE):
                issues.append(('info', f'{desc} mentioned but might benefit from mathematical formulation'))
    
    # Check for proper citation format (for academic clarity)
    if 'cite' in content.lower():
        citation_pattern = r'\[@\w+\]|\[.*,.*\]'
        citations = re.findall(citation_pattern, content)
        if citations:
            for citation in citations:
                if not re.match(r'\[@\w+\]', citation):  # Standard academic citation format
                    issues.append(('warning', f'Citation format "{citation}" may not follow academic standards'))
    
    # Check for proper use of technical diagrams/figures references
    if 'figure' in content.lower() or 'fig.' in content.lower():
        fig_refs = re.findall(r'Figure\s+\d+|Fig\.\s+\d+', content)
        if fig_refs:
            for ref in fig_refs:
                issues.append(('info', f'Ensure "{ref}" has corresponding visual content in the published material'))
    
    return issues


def validate_content_structure(content: str, content_type: str) -> List[Tuple[str, str]]:
    """
    Validate content structure based on its type (module, chapter, lesson, etc.)
    """
    issues = []
    
    # Check if content has proper heading structure
    headers = re.findall(r'^(#+)\s+(.*)', content, re.MULTILINE)
    if not headers:
        issues.append(('error', f'{content_type.title()} content should include at least one heading'))
    
    # For lessons, we expect learning objectives, content, and exercises
    if content_type == 'lesson':
        has_objectives = bool(re.search(r'(learning objectives|objectives|what you will learn)', content, re.IGNORECASE))
        if not has_objectives:
            issues.append(('warning', 'Lesson should include learning objectives'))
        
        has_exercises = bool(re.search(r'(exercise|practice|quiz|question)', content, re.IGNORECASE))
        if not has_exercises:
            issues.append(('warning', f'Lesson should include exercises or practice questions'))
    
    # For modules, we expect an overview and multiple subtopics
    if content_type == 'module':
        if len(headers) < 3:  # At least 1 main header and 2 subsections
            issues.append(('warning', 'Module should have multiple sub-sections'))
    
    # Check for proper use of examples
    examples = re.findall(r'example|e\.g\.|for instance', content, re.IGNORECASE)
    if content_type in ['lesson', 'chapter'] and not examples:
        issues.append(('info', f'{content_type.title()} could benefit from practical examples'))
    
    return issues


def validate_all_content(content_obj: BookContent) -> List[Tuple[str, str]]:
    """
    Run all validations on a content object
    """
    all_issues = []
    
    # Validate technical robotics content
    all_issues.extend(validate_robotics_content(content_obj.content))
    
    # Validate content structure
    all_issues.extend(validate_content_structure(content_obj.content, content_obj.content_type))
    
    # Check learning objectives format if present
    if content_obj.learning_objectives:
        for obj in content_obj.learning_objectives:
            # Check if objectives are measurable
            if not re.search(r'(demonstrate|explain|apply|calculate|identify|analyze)', obj, re.IGNORECASE):
                all_issues.append(('info', f'Learning objective "{obj}" may not be measurable'))
    
    return all_issues


def is_content_valid(content_obj: BookContent) -> bool:
    """
    Check if content passes all validations (no errors, only warnings/info)
    """
    issues = validate_all_content(content_obj)
    errors = [issue for issue in issues if issue[0] == 'error']
    return len(errors) == 0