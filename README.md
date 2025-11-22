\#  Financial Document RAG Chatbot



AI-powered chatbot that answers questions from financial documents using RAG and Claude AI.



\## Tech Stack



\- \*\*Backend:\*\* FastAPI, Python 3.10

\- \*\*LLM:\*\* Claude 3.7 Sonnet

\- \*\*Vector DB:\*\* FAISS

\- \*\*Embeddings:\*\* Sentence Transformers

\- \*\*Frontend:\*\* HTML/CSS/JS

\- \*\*Deployment:\*\* Docker, AWS ECS



\##  Quick Start



1\. \*\*Setup\*\*

```bash

&nbsp;  cd backend

&nbsp;  python -m venv venv

&nbsp;  venv\\Scripts\\activate

&nbsp;  pip install -r requirements.txt

&nbsp;  cp .env.example .env

&nbsp;  # Add your ANTHROPIC\_API\_KEY to .env

```



2\. \*\*Add Documents \& Process\*\*

```bash

&nbsp;  # Place PDFs in backend/KB/

&nbsp;  python document\_processor.py

```



3\. \*\*Run\*\*

```bash

&nbsp;  python main.py

&nbsp;  # Open http://localhost:8000

```



\##  Docker

```bash

docker build -t financial-chatbot .

docker run -p 8000:8000 -e ANTHROPIC\_API\_KEY=your\_key financial-chatbot

```



\##  API Endpoints



| Endpoint | Method | Description |

|----------|--------|-------------|

| `/health` | GET | Health check |

| `/api/chat` | POST | Chat with bot |

| `/api/examples` | GET | Example queries |



\##  Author



\*\*Mohanesh Barge\*\* - https://linkedin.com/in/mohaneshbarge



\##  License



MIT License

