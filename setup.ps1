# Create virtual environment
python -m venv aero_env

# Activate and install requirements
.\aero_env\Scripts\Activate.ps1
pip install -r requirements.txt

echo "Setup complete! To run the app, activate the environment and run 'streamlit run app.py'"
