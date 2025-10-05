"""
Data Validation Script for Course Enrollment Data
Checks data quality, consistency, and logical constraints

This script helps catch data entry errors early!
"""

import pandas as pd
import numpy as np
from typing import Dict, List, Tuple
import sys


class CourseDataValidator:
    """
    Validates course enrollment data for quality and consistency
    """
    
    def __init__(self, filepath: str):
        """
        Initialize validator with data file
        
        Args:
            filepath: Path to CSV file to validate
        """
        self.filepath = filepath
        self.df = None
        self.errors = []
        self.warnings = []
        
        # Define expected columns and their data types
        self.expected_columns = {
            'course_code': 'object',
            'course_name': 'object',
            'department': 'object',
            'semester_offered': 'object',
            'semester': 'object',
            'year': 'int64',
            'enrollment_cap': 'int64',
            'actual_enrollment': 'int64',
            'prerequisites': 'object',
            'professor': 'object',
            'course_level': 'int64'
        }
        
        # Define valid values for categorical columns
        self.valid_values = {
            'semester_offered': ['Fall', 'Spring', 'Both'],
            'semester': ['Fall', 'Spring'],
            'course_level': [100, 200, 300, 400]
        }
    
    def load_data(self) -> bool:
        """
        Load the CSV file
        
        Returns:
            True if successful, False otherwise
        """
        try:
            self.df = pd.read_csv(self.filepath)
            print(f"✅ Successfully loaded data from {self.filepath}")
            print(f"   Shape: {self.df.shape[0]} rows × {self.df.shape[1]} columns")
            return True
        except FileNotFoundError:
            self.errors.append(f"ERROR: File not found: {self.filepath}")
            return False
        except pd.errors.EmptyDataError:
            self.errors.append(f"ERROR: File is empty: {self.filepath}")
            return False
        except Exception as e:
            self.errors.append(f"ERROR: Failed to load file: {str(e)}")
            return False
    
    def check_required_columns(self) -> bool:
        """
        Verify all required columns are present
        
        Returns:
            True if all columns present, False otherwise
        """
        print("\n🔍 Checking required columns...")
        
        missing_columns = set(self.expected_columns.keys()) - set(self.df.columns)
        extra_columns = set(self.df.columns) - set(self.expected_columns.keys())
        
        if missing_columns:
            self.errors.append(f"CRITICAL: Missing required columns: {missing_columns}")
            return False
        
        if extra_columns:
            self.warnings.append(f"WARNING: Extra columns found: {extra_columns}")
        
        print("   ✓ All required columns present")
        return True
    
    def check_data_types(self) -> None:
        """
        Check if columns have correct data types
        """
        print("\n🔍 Checking data types...")
        
        for col, expected_dtype in self.expected_columns.items():
            if col not in self.df.columns:
                continue
                
            actual_dtype = str(self.df[col].dtype)
            
            # Handle numeric types that might be stored as float but should be int
            if expected_dtype == 'int64' and actual_dtype == 'float64':
                if self.df[col].isna().any():
                    self.warnings.append(
                        f"WARNING: '{col}' has missing values, stored as float instead of int"
                    )
                else:
                    # Convert to int if possible
                    try:
                        self.df[col] = self.df[col].astype('int64')
                        print(f"   ℹ️  Converted '{col}' from float to int")
                    except:
                        self.warnings.append(f"WARNING: Could not convert '{col}' to int")
            
            elif expected_dtype not in actual_dtype:
                self.warnings.append(
                    f"WARNING: '{col}' has type {actual_dtype}, expected {expected_dtype}"
                )
        
        print("   ✓ Data type check complete")
    
    def check_missing_values(self) -> None:
        """
        Identify missing values in the dataset
        """
        print("\n🔍 Checking for missing values...")
        
        missing_counts = self.df.isnull().sum()
        missing_cols = missing_counts[missing_counts > 0]
        
        if len(missing_cols) == 0:
            print("   ✓ No missing values found")
        else:
            print("   ⚠️  Missing values detected:")
            for col, count in missing_cols.items():
                percentage = (count / len(self.df)) * 100
                print(f"      - {col}: {count} ({percentage:.1f}%)")
                
                # Critical columns should not have missing values
                critical_cols = ['course_code', 'year', 'semester', 'enrollment_cap', 'actual_enrollment']
                if col in critical_cols:
                    self.errors.append(
                        f"CRITICAL: '{col}' has {count} missing values (required field)"
                    )
                else:
                    self.warnings.append(
                        f"WARNING: '{col}' has {count} missing values"
                    )
    
    def check_logical_constraints(self) -> None:
        """
        Verify logical constraints are satisfied
        """
        print("\n🔍 Checking logical constraints...")
        
        # 1. Actual enrollment should not exceed cap (with small tolerance for waitlists)
        over_enrolled = self.df[self.df['actual_enrollment'] > self.df['enrollment_cap'] * 1.05]
        if len(over_enrolled) > 0:
            self.errors.append(
                f"ERROR: {len(over_enrolled)} courses have enrollment > 105% of cap"
            )
            print(f"   ❌ {len(over_enrolled)} courses over-enrolled")
        else:
            print("   ✓ Enrollment vs capacity constraint satisfied")
        
        # 2. Enrollment numbers should be positive
        negative_cap = self.df[self.df['enrollment_cap'] <= 0]
        negative_enrolled = self.df[self.df['actual_enrollment'] < 0]
        
        if len(negative_cap) > 0:
            self.errors.append(f"ERROR: {len(negative_cap)} courses have non-positive capacity")
        
        if len(negative_enrolled) > 0:
            self.errors.append(f"ERROR: {len(negative_enrolled)} courses have negative enrollment")
        
        # 3. Year should be reasonable (2020-2030)
        invalid_years = self.df[(self.df['year'] < 2020) | (self.df['year'] > 2030)]
        if len(invalid_years) > 0:
            self.warnings.append(
                f"WARNING: {len(invalid_years)} records have unusual years"
            )
        
        # 4. Enrollment cap should be reasonable (5-200 students)
        unusual_caps = self.df[(self.df['enrollment_cap'] < 5) | (self.df['enrollment_cap'] > 200)]
        if len(unusual_caps) > 0:
            self.warnings.append(
                f"WARNING: {len(unusual_caps)} courses have unusual enrollment caps (<5 or >200)"
            )
        
        print("   ✓ Logical constraints check complete")
    
    def check_categorical_values(self) -> None:
        """
        Verify categorical columns have valid values
        """
        print("\n🔍 Checking categorical values...")
        
        for col, valid_vals in self.valid_values.items():
            if col not in self.df.columns:
                continue
            
            invalid_values = self.df[~self.df[col].isin(valid_vals)][col].unique()
            
            if len(invalid_values) > 0:
                self.errors.append(
                    f"ERROR: '{col}' has invalid values: {invalid_values.tolist()}"
                )
                print(f"   ❌ Invalid values in '{col}': {invalid_values.tolist()}")
            else:
                print(f"   ✓ '{col}' values are valid")
    
    def check_duplicates(self) -> None:
        """
        Check for duplicate records
        """
        print("\n🔍 Checking for duplicates...")
        
        # Check for exact duplicates
        duplicates = self.df.duplicated()
        num_duplicates = duplicates.sum()
        
        if num_duplicates > 0:
            self.warnings.append(f"WARNING: {num_duplicates} exact duplicate rows found")
            print(f"   ⚠️  {num_duplicates} exact duplicate rows")
        
        # Check for duplicate course offerings in same semester/year
        # (same course_code, year, semester should be unique)
        duplicate_offerings = self.df.duplicated(
            subset=['course_code', 'year', 'semester'], 
            keep=False
        )
        num_duplicate_offerings = duplicate_offerings.sum()
        
        if num_duplicate_offerings > 0:
            self.errors.append(
                f"ERROR: {num_duplicate_offerings} duplicate course offerings (same course, year, semester)"
            )
            print(f"   ❌ {num_duplicate_offerings} duplicate course offerings")
        else:
            print("   ✓ No duplicate course offerings")
    
    def check_course_code_format(self) -> None:
        """
        Verify course codes follow expected format (e.g., CS167, MATH125)
        """
        print("\n🔍 Checking course code formats...")
        
        # Expected format: 2-5 letters followed by 3 digits
        import re
        pattern = r'^[A-Z]{2,5}\d{3}$'
        
        invalid_codes = self.df[~self.df['course_code'].str.match(pattern, na=False)]
        
        if len(invalid_codes) > 0:
            self.warnings.append(
                f"WARNING: {len(invalid_codes)} courses have non-standard course codes"
            )
            print(f"   ⚠️  {len(invalid_codes)} non-standard course codes")
            print(f"      Examples: {invalid_codes['course_code'].head(3).tolist()}")
        else:
            print("   ✓ All course codes follow standard format")
    
    def generate_summary_stats(self) -> None:
        """
        Generate and display summary statistics
        """
        print("\n📊 Summary Statistics:")
        print("=" * 50)
        
        print(f"\n📚 Dataset Overview:")
        print(f"   - Total records: {len(self.df):,}")
        print(f"   - Unique courses: {self.df['course_code'].nunique()}")
        print(f"   - Departments: {self.df['department'].nunique()}")
        print(f"   - Years: {sorted(self.df['year'].unique())}")
        print(f"   - Date range: {self.df['year'].min()} - {self.df['year'].max()}")
        
        print(f"\n📈 Enrollment Statistics:")
        print(f"   - Avg enrollment cap: {self.df['enrollment_cap'].mean():.1f}")
        print(f"   - Avg actual enrollment: {self.df['actual_enrollment'].mean():.1f}")
        print(f"   - Total seats available: {self.df['enrollment_cap'].sum():,}")
        print(f"   - Total students enrolled: {self.df['actual_enrollment'].sum():,}")
        
        overall_fill_rate = (self.df['actual_enrollment'].sum() / 
                            self.df['enrollment_cap'].sum() * 100)
        print(f"   - Overall fill rate: {overall_fill_rate:.1f}%")
        
        # Fill rate by department
        print(f"\n🏫 Top 5 Departments by Fill Rate:")
        dept_fill_rates = (
            self.df.groupby('department')
            .apply(lambda x: (x['actual_enrollment'].sum() / x['enrollment_cap'].sum() * 100))
            .sort_values(ascending=False)
            .head(5)
        )
        for dept, rate in dept_fill_rates.items():
            print(f"   - {dept}: {rate:.1f}%")
    
    def validate(self) -> bool:
        """
        Run all validation checks
        
        Returns:
            True if validation passes, False if critical errors found
        """
        print("\n" + "=" * 50)
        print("🔬 COURSE ENROLLMENT DATA VALIDATION")
        print("=" * 50)
        
        # Load data
        if not self.load_data():
            self.print_results()
            return False
        
        # Run all checks
        if not self.check_required_columns():
            self.print_results()
            return False
        
        self.check_data_types()
        self.check_missing_values()
        self.check_categorical_values()
        self.check_logical_constraints()
        self.check_duplicates()
        self.check_course_code_format()
        self.generate_summary_stats()
        
        # Print results
        self.print_results()
        
        # Return True only if no critical errors
        return len(self.errors) == 0
    
    def print_results(self) -> None:
        """
        Print validation results
        """
        print("\n" + "=" * 50)
        print("📋 VALIDATION RESULTS")
        print("=" * 50)
        
        if len(self.errors) == 0 and len(self.warnings) == 0:
            print("\n✅ ALL CHECKS PASSED! Data is ready for analysis.")
        else:
            if len(self.errors) > 0:
                print(f"\n❌ ERRORS FOUND: {len(self.errors)}")
                for error in self.errors:
                    print(f"   {error}")
            
            if len(self.warnings) > 0:
                print(f"\n⚠️  WARNINGS: {len(self.warnings)}")
                for warning in self.warnings:
                    print(f"   {warning}")
            
            if len(self.errors) == 0:
                print("\n✅ No critical errors. Data can be used but review warnings.")
            else:
                print("\n❌ Critical errors found. Please fix before proceeding.")
        
        print("\n" + "=" * 50)


def main():
    """
    Main function to run validation
    """
    # Check if filepath provided as command line argument
    if len(sys.argv) > 1:
        filepath = sys.argv[1]
    else:
        # Default path
        filepath = 'data/raw/course_enrollment_data.csv'
    
    # Run validation
    validator = CourseDataValidator(filepath)
    success = validator.validate()
    
    # Exit with appropriate code
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()
