# QUICKSTART - Get the Election Assistant Running

## Installation (5 minutes)

1. Install Python dependencies:
   pip install -r requirements.txt

2. Copy environment template:
   cp .env.template .env

3. Run the application:
   python run.py

4. Open browser: http://localhost:5000

## Test It Works
python -m unittest tests -v

## Main Pages
- Home: /
- Process Guide: /process
- Timeline: /timeline
- FAQs: /faq
- Resources: /resources

## API Examples
- curl http://localhost:5000/api/steps
- curl http://localhost:5000/api/timeline
- curl http://localhost:5000/api/faq

## Keyboard Shortcuts
- Alt+H: Home
- Alt+P: Process
- Tab: Navigate
- Enter: Activate

See README.md for detailed documentation.

