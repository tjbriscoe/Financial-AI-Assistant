# Plutos — AI Financial Assistant

A personal finance chatbot powered by Google Vertex AI and FastAPI.

## Setup

1. Clone the repo
git clone https://github.com/yourusername/plutos.git
cd plutos

2. Create a virtual environment
python -m venv venv
source venv/bin/activate

3. Install dependencies
pip install -r requirements.txt

4. Set up environment variables
Create a .env file with:
GOOGLE_CLOUD_PROJECT=your_project_id
LANGCHAIN_TRACING_V2=false

5. Authenticate with Google Cloud
gcloud auth application-default login

6. Run the server
uvicorn api:app --reload --port 8002

7. Open your browser
http://127.0.0.1:8002