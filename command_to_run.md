Commands to run on Mac : 

git clone https://github.com/DarshanCHMSR/voice-text.git 
cd /Users/advik/Documents/LearnCurve/VTT:STT/voice-text
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
python -m uvicorn app.main:app --host 127.0.0.1 --port 8001 --reload

Open browser: http://localhost:8001

