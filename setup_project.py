"""
Project Setup Script for Course Enrollment Analytics Dashboard
Run this script to create the complete project structure
"""

import os

def create_project_structure():
    """
    Creates the complete folder structure for the project
    """
    
    # Define the project structure
    structure = {
        'data': ['raw', 'processed'],
        'notebooks': [],
        'src': ['models', 'utils', 'visualization'],
        'visualizations': [],
        'tests': [],
        'dashboard': []
    }
    
    # Create main project directory
    project_name = 'course-enrollment-analytics'
    
    print(f"Creating project structure for: {project_name}")
    print("=" * 50)
    
    # Create root directory if it doesn't exist
    if not os.path.exists(project_name):
        os.makedirs(project_name)
        print(f"✓ Created: {project_name}/")
    
    # Create subdirectories
    for folder, subfolders in structure.items():
        folder_path = os.path.join(project_name, folder)
        
        # Create main folder
        if not os.path.exists(folder_path):
            os.makedirs(folder_path)
            print(f"✓ Created: {folder_path}/")
        
        # Create subfolders
        for subfolder in subfolders:
            subfolder_path = os.path.join(folder_path, subfolder)
            if not os.path.exists(subfolder_path):
                os.makedirs(subfolder_path)
                print(f"  ✓ Created: {subfolder_path}/")
        
        # Create __init__.py for Python packages
        if folder == 'src':
            init_file = os.path.join(folder_path, '__init__.py')
            if not os.path.exists(init_file):
                with open(init_file, 'w') as f:
                    f.write('# Course Enrollment Analytics Package\n')
                print(f"  ✓ Created: {init_file}")
            
            # Create __init__.py in subfolders too
            for subfolder in subfolders:
                subfolder_init = os.path.join(folder_path, subfolder, '__init__.py')
                if not os.path.exists(subfolder_init):
                    with open(subfolder_init, 'w') as f:
                        f.write(f'# {subfolder.capitalize()} module\n')
                    print(f"  ✓ Created: {subfolder_init}")
    
    # Create .gitignore
    gitignore_path = os.path.join(project_name, '.gitignore')
    if not os.path.exists(gitignore_path):
        gitignore_content = """# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
env/
venv/
ENV/
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg

# Jupyter Notebook
.ipynb_checkpoints
*.ipynb_checkpoints/

# Data files (keep structure, ignore large files)
data/raw/*.csv
data/raw/*.xlsx
data/processed/*.csv
data/processed/*.pkl

# IDE
.vscode/
.idea/
*.swp
*.swo

# OS
.DS_Store
Thumbs.db

# Streamlit
.streamlit/secrets.toml
"""
        with open(gitignore_path, 'w') as f:
            f.write(gitignore_content)
        print(f"✓ Created: {gitignore_path}")
    
    # Create README.md skeleton
    readme_path = os.path.join(project_name, 'README.md')
    if not os.path.exists(readme_path):
        readme_content = """# Course Enrollment Analytics Dashboard

A data-driven solution for optimizing 4-year academic planning at Whitman College.

## 🎯 Project Overview
This dashboard analyzes historical course enrollment data to predict course availability and provide actionable recommendations for students.

## 📊 Features
- Exploratory Data Analysis of enrollment patterns
- Machine Learning models to predict course fill rates
- Interactive Streamlit dashboard
- 4-year course planning assistant

## 🛠️ Tech Stack
- **Data Analysis**: Python, Pandas, NumPy
- **Machine Learning**: Scikit-learn
- **Visualization**: Plotly, Matplotlib, Seaborn
- **Web App**: Streamlit
- **Development**: Jupyter Notebooks

## 📁 Project Structure
```
course-enrollment-analytics/
├── data/
│   ├── raw/          # Original datasets
│   └── processed/    # Cleaned and feature-engineered data
├── notebooks/        # Jupyter notebooks for EDA
├── src/              # Source code
│   ├── models/       # ML model training and evaluation
│   ├── utils/        # Helper functions
│   └── visualization/# Plotting functions
├── dashboard/        # Streamlit app files
├── visualizations/   # Saved plots and figures
└── tests/           # Unit tests

```

## 🚀 Getting Started

### Installation
1. Clone this repository
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

### Usage
(To be added as we build the project)

## 📈 Results
(To be added after analysis)

## 👤 Author
Built as a portfolio project to demonstrate data science and ML engineering skills.

## 📝 License
MIT License
"""
        with open(readme_path, 'w') as f:
            f.write(readme_content)
        print(f"✓ Created: {readme_path}")
    
    print("\n" + "=" * 50)
    print("✅ Project structure created successfully!")
    print("\nNext steps:")
    print(f"1. cd {project_name}")
    print("2. python -m venv venv")
    print("3. source venv/bin/activate  (or 'venv\\Scripts\\activate' on Windows)")
    print("4. pip install -r requirements.txt")
    print("\nYou're all set to start building! 🚀")

if __name__ == "__main__":
    create_project_structure()
