"""
Synthetic Course Enrollment Data Generator
Generates realistic course enrollment data for Whitman College analytics project

This creates data with realistic patterns:
- Popular courses fill up quickly
- Upper-level courses have lower enrollment
- STEM courses tend to fill faster
- Seasonal variations (Fall vs Spring)
"""

import pandas as pd
import numpy as np
from datetime import datetime
import random

# Set random seed for reproducibility
np.random.seed(42)
random.seed(42)

class CourseDataGenerator:
    """
    Generates synthetic but realistic course enrollment data
    """
    
    def __init__(self):
        # Define departments with typical course counts
        self.departments = {
            'Computer Science': {'abbrev': 'CS', 'courses': 15},
            'Mathematics': {'abbrev': 'MATH', 'courses': 18},
            'Economics': {'abbrev': 'ECON', 'courses': 12},
            'Biology': {'abbrev': 'BIO', 'courses': 14},
            'Chemistry': {'abbrev': 'CHEM', 'courses': 12},
            'Psychology': {'abbrev': 'PSYC', 'courses': 13},
            'English': {'abbrev': 'ENG', 'courses': 16},
            'History': {'abbrev': 'HIST', 'courses': 14},
            'Physics': {'abbrev': 'PHYS', 'courses': 10},
            'Art': {'abbrev': 'ART', 'courses': 11}
        }
        
        # Course name templates by level
        self.course_names = {
            100: ['Introduction to {}', 'Fundamentals of {}', 'Beginning {}', 'Principles of {}'],
            200: ['Intermediate {}', 'Topics in {}', '{} Methods', 'Advanced Introduction to {}'],
            300: ['Advanced {}', '{} Theory', 'Special Topics in {}', '{} Seminar'],
            400: ['Senior Seminar in {}', 'Advanced {} Research', '{} Capstone', 'Graduate {}']
        }
        
        # Typical professors (mix of common last names)
        self.professors = [
            'Dr. Smith', 'Dr. Johnson', 'Dr. Williams', 'Dr. Brown', 'Dr. Jones',
            'Dr. Garcia', 'Dr. Miller', 'Dr. Davis', 'Dr. Rodriguez', 'Dr. Martinez',
            'Dr. Anderson', 'Dr. Taylor', 'Prof. Wilson', 'Prof. Moore', 'Prof. Jackson',
            'Dr. Lee', 'Dr. Thompson', 'Dr. White', 'Dr. Harris', 'Dr. Clark'
        ]
        
    def generate_course_code(self, dept_abbrev, level, number):
        """Generate a course code like 'CS167'"""
        return f"{dept_abbrev}{level + number}"
    
    def generate_course_name(self, dept_name, level):
        """Generate a realistic course name"""
        template = random.choice(self.course_names[level])
        # Create subject-specific terms
        subject_terms = {
            'Computer Science': ['Programming', 'Algorithms', 'Data Structures', 'AI', 'Databases'],
            'Mathematics': ['Algebra', 'Analysis', 'Topology', 'Statistics', 'Geometry'],
            'Economics': ['Markets', 'Game Theory', 'Policy', 'Development', 'Finance'],
            'Biology': ['Ecology', 'Genetics', 'Cell Biology', 'Evolution', 'Anatomy'],
            'Chemistry': ['Organic Chemistry', 'Physical Chemistry', 'Biochemistry', 'Analytical Methods'],
            'Psychology': ['Cognition', 'Development', 'Social Psychology', 'Neuroscience'],
            'English': ['Literature', 'Writing', 'Composition', 'Creative Writing', 'Poetry'],
            'History': ['American History', 'World History', 'European History', 'Ancient Civilizations'],
            'Physics': ['Mechanics', 'Electromagnetism', 'Quantum Theory', 'Thermodynamics'],
            'Art': ['Drawing', 'Painting', 'Sculpture', 'Digital Media', 'Art History']
        }
        
        term = random.choice(subject_terms.get(dept_name, ['Studies']))
        return template.format(term)
    
    def determine_prerequisites(self, level, dept_abbrev):
        """
        Determine if a course has prerequisites
        - 100-level: Usually no prerequisites
        - 200-level: 30% chance of prerequisite
        - 300-level: 70% chance of prerequisite
        - 400-level: 90% chance of prerequisite
        """
        prereq_probabilities = {100: 0.05, 200: 0.30, 300: 0.70, 400: 0.90}
        
        if random.random() < prereq_probabilities[level]:
            # Create a lower-level prerequisite
            prereq_level = level - 100 if level > 100 else 100
            prereq_num = random.randint(1, 99)
            return f"{dept_abbrev}{prereq_level + prereq_num}"
        return "None"
    
    def calculate_enrollment_cap(self, level, dept_name):
        """
        Calculate realistic enrollment caps
        - Intro courses: 25-40 students
        - Mid-level: 20-30 students
        - Upper-level: 12-25 students
        - Seminar/400-level: 10-18 students
        """
        # STEM courses tend to have slightly lower caps
        stem_depts = ['Computer Science', 'Mathematics', 'Physics', 'Chemistry', 'Biology']
        is_stem = dept_name in stem_depts
        
        base_caps = {
            100: (25, 40),
            200: (20, 30),
            300: (15, 25),
            400: (10, 18)
        }
        
        min_cap, max_cap = base_caps[level]
        
        # STEM courses have slightly lower caps due to lab requirements
        if is_stem:
            min_cap = max(10, min_cap - 5)
            max_cap = max_cap - 5
        
        return random.randint(min_cap, max_cap)
    
    def calculate_actual_enrollment(self, cap, level, semester, dept_name, year):
        """
        Calculate realistic enrollment based on multiple factors
        
        Factors affecting enrollment:
        - Course level (intro courses fill faster)
        - Department popularity
        - Semester (Fall typically higher)
        - Year trend (slight increase over time)
        """
        # Base fill rate by level
        base_fill_rates = {
            100: 0.92,  # Intro courses fill up
            200: 0.78,  # Mid-level courses
            300: 0.68,  # Upper-level
            400: 0.62   # Seminars/capstones
        }
        
        base_rate = base_fill_rates[level]
        
        # Popular departments get +10% fill rate
        popular_depts = ['Computer Science', 'Economics', 'Psychology', 'Biology']
        if dept_name in popular_depts:
            base_rate = min(1.0, base_rate + 0.10)
        
        # Fall semester typically 5% higher enrollment
        if semester == 'Fall':
            base_rate = min(1.0, base_rate + 0.05)
        
        # Slight upward trend over years
        year_factor = (year - 2022) * 0.02
        base_rate = min(1.0, base_rate + year_factor)
        
        # Add some randomness (±10%)
        randomness = random.uniform(-0.10, 0.10)
        final_rate = max(0.3, min(1.0, base_rate + randomness))
        
        # Calculate actual enrollment
        enrollment = int(cap * final_rate)
        
        # Some courses have waitlists (can exceed cap by 1-2 students)
        if random.random() < 0.15 and level in [100, 200]:  # 15% chance for popular courses
            enrollment = min(cap + random.randint(0, 2), int(cap * 1.05))
        
        return min(enrollment, cap)
    
    def generate_dataset(self, years=[2022, 2023, 2024], include_2025=True):
        """
        Generate complete dataset
        
        Args:
            years: List of years to generate data for
            include_2025: Whether to include partial 2025 data
        
        Returns:
            pandas DataFrame with all course enrollment data
        """
        all_courses = []
        
        # Generate courses for each department
        for dept_name, info in self.departments.items():
            dept_abbrev = info['abbrev']
            num_courses = info['courses']
            
            # Generate different courses at each level
            courses_by_level = {
                100: int(num_courses * 0.30),  # 30% intro
                200: int(num_courses * 0.35),  # 35% intermediate
                300: int(num_courses * 0.25),  # 25% advanced
                400: int(num_courses * 0.10)   # 10% seminars
            }
            
            course_counter = 1
            
            for level, count in courses_by_level.items():
                for i in range(count):
                    # Generate base course information
                    course_code = self.generate_course_code(dept_abbrev, level, course_counter)
                    course_name = self.generate_course_name(dept_name, level)
                    prerequisites = self.determine_prerequisites(level, dept_abbrev)
                    professor = random.choice(self.professors)
                    
                    # Determine when course is offered
                    offering_pattern = random.choice(['Fall', 'Spring', 'Both'])
                    
                    # Generate data for each year and semester
                    for year in years:
                        semesters = ['Fall', 'Spring'] if offering_pattern == 'Both' else [offering_pattern]
                        
                        for semester in semesters:
                            cap = self.calculate_enrollment_cap(level, dept_name)
                            actual = self.calculate_actual_enrollment(
                                cap, level, semester, dept_name, year
                            )
                            
                            all_courses.append({
                                'course_code': course_code,
                                'course_name': course_name,
                                'department': dept_name,
                                'semester_offered': offering_pattern,
                                'semester': semester,
                                'year': year,
                                'enrollment_cap': cap,
                                'actual_enrollment': actual,
                                'prerequisites': prerequisites,
                                'professor': professor,
                                'course_level': level
                            })
                    
                    # Add Fall 2025 data if requested
                    if include_2025:
                        semesters = ['Fall'] if offering_pattern in ['Fall', 'Both'] else []
                        for semester in semesters:
                            cap = self.calculate_enrollment_cap(level, dept_name)
                            actual = self.calculate_actual_enrollment(
                                cap, level, semester, dept_name, 2025
                            )
                            
                            all_courses.append({
                                'course_code': course_code,
                                'course_name': course_name,
                                'department': dept_name,
                                'semester_offered': offering_pattern,
                                'semester': semester,
                                'year': 2025,
                                'enrollment_cap': cap,
                                'actual_enrollment': actual,
                                'prerequisites': prerequisites,
                                'professor': professor,
                                'course_level': level
                            })
                    
                    course_counter += 1
        
        # Create DataFrame
        df = pd.DataFrame(all_courses)
        
        # Sort by year, semester, department, and course code
        semester_order = {'Spring': 0, 'Fall': 1}
        df['semester_rank'] = df['semester'].map(semester_order)
        df = df.sort_values(['year', 'semester_rank', 'department', 'course_code'])
        df = df.drop('semester_rank', axis=1)
        df = df.reset_index(drop=True)
        
        return df


def main():
    """
    Main function to generate and save the dataset
    """
    print("🎓 Course Enrollment Data Generator")
    print("=" * 50)
    
    # Initialize generator
    generator = CourseDataGenerator()
    
    # Generate data
    print("\n📊 Generating synthetic course enrollment data...")
    df = generator.generate_dataset(years=[2022, 2023, 2024], include_2025=True)
    
    # Display statistics
    print(f"\n✅ Generated {len(df)} enrollment records")
    print(f"   - Unique courses: {df['course_code'].nunique()}")
    print(f"   - Departments: {df['department'].nunique()}")
    print(f"   - Years covered: {sorted(df['year'].unique())}")
    print(f"   - Semesters: {df['semester'].unique().tolist()}")
    
    # Display sample data
    print("\n📋 Sample of generated data:")
    print(df.head(10).to_string(index=False))
    
    # Save to CSV
    output_path = 'data/raw/course_enrollment_data.csv'
    df.to_csv(output_path, index=False)
    print(f"\n💾 Data saved to: {output_path}")
    
    # Display summary statistics
    print("\n📈 Quick Statistics:")
    print(f"   - Average enrollment cap: {df['enrollment_cap'].mean():.1f}")
    print(f"   - Average actual enrollment: {df['actual_enrollment'].mean():.1f}")
    print(f"   - Overall fill rate: {(df['actual_enrollment'].sum() / df['enrollment_cap'].sum() * 100):.1f}%")
    
    print("\n✨ Data generation complete! Ready for analysis.")
    

if __name__ == "__main__":
    main()
