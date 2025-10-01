# -*- coding: utf-8 -*-
"""
EOC AI Agent - Emergency Operations Centre Assistant
Full app with ChatGPT-style input icons (attach +, mic, black send).
Mic button placed outside the pill, before send button.
"""

from fastapi import FastAPI, HTTPException, Depends, UploadFile, File, Form, Header
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse, StreamingResponse, JSONResponse
from pydantic import BaseModel
import uvicorn
import os
import io
import re
import time
from datetime import datetime, timedelta
from typing import Optional, List

from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import sessionmaker, declarative_base, relationship, Session

from jose import JWTError, jwt
from passlib.context import CryptContext

from PyPDF2 import PdfReader
import os as _os
OPENAI_API_KEY = _os.getenv("OPENAI_API_KEY")
try:
    if OPENAI_API_KEY:
        from openai import OpenAI
        openai_client = OpenAI()
    else:
        openai_client = None
except Exception:
    openai_client = None

app = FastAPI(title="EOC AI Agent")

# =====================
# Database Setup
# =====================
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:////workspace/eoc_agent.db")
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class User(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(String(5), unique=True, index=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    conversations = relationship("Conversation", back_populates="user", cascade="all, delete-orphan")
    documents = relationship("Document", back_populates="user", cascade="all, delete-orphan")


class Conversation(Base):
    __tablename__ = "conversations"
    id = Column(Integer, primary_key=True)
    user_id_fk = Column(Integer, ForeignKey("users.id"), nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow, index=True)

    user = relationship("User", back_populates="conversations")
    messages = relationship("Message", back_populates="conversation", cascade="all, delete-orphan")


class Message(Base):
    __tablename__ = "messages"
    id = Column(Integer, primary_key=True)
    conversation_id = Column(Integer, ForeignKey("conversations.id"), nullable=False)
    role = Column(String(16), nullable=False)  # 'user' or 'assistant'
    content = Column(Text, nullable=False)
    created_at = Column(DateTime, default=datetime.utcnow)

    conversation = relationship("Conversation", back_populates="messages")


class Document(Base):
    __tablename__ = "documents"
    id = Column(Integer, primary_key=True)
    user_id_fk = Column(Integer, ForeignKey("users.id"), nullable=False)
    filename = Column(String(255), nullable=False)
    text_excerpt = Column(Text, nullable=True)
    word_count = Column(Integer, default=0)
    created_at = Column(DateTime, default=datetime.utcnow)

    user = relationship("User", back_populates="documents")


Base.metadata.create_all(bind=engine)


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# =====================
# Auth Setup
# =====================
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
SECRET_KEY = os.getenv("JWT_SECRET", "dev-secret-change-me")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 60 * 12


def hash_password(password: str) -> str:
    return pwd_context.hash(password)


def verify_password(plain_password: str, password_hash: str) -> bool:
    return pwd_context.verify(plain_password, password_hash)


def create_access_token(data: dict, expires_delta: Optional[timedelta] = None) -> str:
    to_encode = data.copy()
    expire = datetime.utcnow() + (expires_delta or timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES))
    to_encode.update({"exp": expire})
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)


def validate_user_id(user_id: str) -> bool:
    return bool(re.fullmatch(r"\d{5}", user_id))


def validate_password_policy(password: str) -> bool:
    # Alphanumeric, at least one uppercase, one special char, one digit
    if len(password) < 8:
        return False
    has_upper = any(c.isupper() for c in password)
    has_digit = any(c.isdigit() for c in password)
    has_special = any(c in "!@#$%^&*()-_=+[]{}|;:'\",.<>/?`~" for c in password)
    return has_upper and has_digit and has_special

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ChatRequest(BaseModel):
    question: str
    user_name: str = "Emergency Manager"


class AuthRequest(BaseModel):
    user_id: str
    password: str


class ChatResponse(BaseModel):
    response: str
    as_pdf: bool = False
    as_speech: bool = False

def get_ai_response(question: str) -> str:
    q = question.lower()
    if "evacuation" in q: return "🚨 **EVACUATION PROCEDURES**: Follow emergency routes, alert personnel, stay calm..."
    if "fire" in q: return "🔥 **FIRE EMERGENCY PROCEDURES**: Pull alarm, call 911, evacuate safely..."
    if "medical" in q: return "🏥 **MEDICAL EMERGENCY PROCEDURES**: Call 911, apply first aid, stay with injured..."
    return f"🤖 Thank you for your question: '{question}'"


def clarification_prompt() -> str:
    return "I'm sorry, I couldn't interpret that. Could you please rephrase your query?"

@app.get("/", response_class=HTMLResponse)
async def root():
    return """
<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8" />
<meta name="viewport" content="width=device-width,initial-scale=1" />
<title>EOC AI Agent</title>
<style>
:root{
  --bg:#f9fafb; --card:#ffffff; --border:#e5e7eb; --text:#111827; --muted:#6b7280; --accent:#111827;
}
*{box-sizing:border-box}
html,body{height:100%;margin:0;font-family:-apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,Arial,sans-serif;background:var(--bg);color:var(--text);}

/* layout: sidebar + main */
.app-grid{display:grid;grid-template-columns:64px 1fr;min-height:100vh;transition: grid-template-columns .25s ease;}
.app-grid.open{grid-template-columns:240px 1fr}

/* sidebar */
.pill-bar{background:var(--card);border-right:1px solid var(--border);padding:12px;display:flex;flex-direction:column;align-items:flex-start;gap:8px}
.pill-toggle{cursor:pointer;padding:8px;border-radius:8px;font-size:18px;user-select:none}
.pill-list{list-style:none;padding:0;margin:8px 0 0 0;width:100%}
.pill-list li{display:flex;align-items:center;gap:12px;padding:10px 12px;border-radius:8px;cursor:pointer}
.pill-list li:hover{background:#f3f4f6}
.pill-list .label{opacity:0;transition:opacity .18s}
.app-grid.open .pill-list .label{opacity:1}

/* main */
.page{display:flex;flex-direction:column;align-items:center;justify-content:center;padding:32px}
.greet{margin:0;font-weight:700;font-size:18px;margin-bottom:16px}

/* chatbox */
.chatbox{width:min(760px,92vw);background:var(--card);border:1px solid var(--border);border-radius:12px;box-shadow:0 6px 18px rgba(17,24,39,0.06);display:flex;flex-direction:column;overflow:hidden}
#chat-container{padding:16px;max-height:300px;overflow:auto;display:flex;flex-direction:column;gap:10px}
.message{max-width:78%;padding:10px 14px;border-radius:12px;line-height:1.4;font-size:14px}
.user-message{align-self:flex-end;background:#f1f5f9;text-align:right}
.assistant-message{align-self:flex-start;background:#e0e7ff;text-align:left}

/* Input row */
.input-row{display:flex;align-items:center;padding:12px;background:transparent;gap:8px}

/* attach button */
.attach-btn{
  width:36px;height:36px;border-radius:50%;
  border:1px solid var(--border);background:#fff;
  display:flex;align-items:center;justify-content:center;
  cursor:pointer;box-shadow:0 1px 2px rgba(0,0,0,0.04);
}

/* pill input */
.input-field{
  flex:1;display:flex;align-items:center;
  border:1px solid var(--border);border-radius:999px;
  background:#fff;padding:8px 14px;
}
.input-field textarea{
  flex:1;border:0;outline:none;resize:none;font-size:15px;line-height:1.3;background:transparent;min-height:22px;
}

/* mic + send outside pill */
.mic-btn,.send-btn{
  width:40px;height:40px;border-radius:50%;
  display:flex;align-items:center;justify-content:center;
  cursor:pointer;border:none;
}

.mic-btn svg{width:16px;height:16px}
.send-btn{background:var(--accent);color:#fff;box-shadow:0 6px 18px rgba(17,24,39,0.12)}
.send-btn svg{width:18px;height:18px}
.mic-btn {
  width:40px;
  height:40px;
  border-radius:50%;
  display:flex;
  align-items:center;
  justify-content:center;
  cursor:pointer;
  border:1px solid var(--border);
  background:#fff;
  transition: box-shadow 0.2s, background 0.2s;
}

/* hover effect */
.mic-btn:hover {
  background:#fff;
  box-shadow:0 2px 6px rgba(0,0,0,0.12);
}

/* cards */
.cards-row{display:flex;justify-content:center;gap:20px;margin-top:18px}
.card{width:220px;padding:14px;border-radius:10px;background:var(--card);border:1px solid var(--border);box-shadow:0 6px 18px rgba(17,24,39,0.04);text-align:center}
.card h4{margin:10px 0 6px;font-size:15px}
.card p{margin:0;color:var(--muted);font-size:13px}
</style>
</head>
<body>
  <div class="app-grid" id="appGrid">
    <aside class="pill-bar">
      <div class="pill-toggle" id="pillToggle">☰</div>
      <ul class="pill-list">
        <li><span>💬</span><span class="label">New Chat</span></li>
        <li><span>🔍</span><span class="label">Search</span></li>
        <li><span>📚</span><span class="label">Library</span></li>
        <li><span>⚙️</span><span class="label">Settings</span></li>

        <!-- 🔹 Role Selector -->
        <li>
          <span>👤</span>
          <span class="label">
            <select id="roleSelect" style="border:none;background:transparent;font:inherit;outline:none;">
              <option value="">Select Role</option>
              <option>EOC Director</option>
              <option>Information Officer</option>
              <option>Risk Officer</option>
              <option>Liaison Officer</option>
              <option>Operations Section</option>
              <option>Planning Section</option>
              <option>Logistics Section</option>
            </select>
          </span>
        </li>
      </ul>
    </aside>

    <main class="page">
      <h2 class="greet">Hello User!</h2>

      <!-- Simple Auth Bar -->
      <div style="width:min(760px,92vw);display:flex;gap:8px;align-items:center;justify-content:flex-start;margin-bottom:10px;">
        <input id="uid" placeholder="User ID (5 digits)" style="padding:8px;border:1px solid #e5e7eb;border-radius:6px;width:150px" />
        <input id="pwd" placeholder="Password" type="password" style="padding:8px;border:1px solid #e5e7eb;border-radius:6px;width:180px" />
        <button id="loginBtn" style="padding:8px 10px;border-radius:6px;border:1px solid #e5e7eb;cursor:pointer;background:#fff">Login</button>
        <button id="registerBtn" style="padding:8px 10px;border-radius:6px;border:1px solid #e5e7eb;cursor:pointer;background:#fff">Register</button>
        <span id="authStatus" style="color:#6b7280;margin-left:6px"></span>
      </div>

      <section class="chatbox">
        <div id="chat-container"></div>

        <!-- input row -->
        <div class="input-row">
          <!-- attach -->
          <button class="attach-btn" id="attachBtn" title="Attach">
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none">
              <path d="M12 5v14M5 12h14" stroke="#111827" stroke-width="2" stroke-linecap="round"/>
            </svg>
          </button>
          <input type="file" id="fileInput" style="display:none" />

          <!-- text input pill -->
          <div class="input-field" style="position:relative">
            <textarea id="question-input" rows="1" placeholder="Type your question..." oninput="autoResize(this)" onkeydown="handleKeyPress(event)"></textarea>
            <div id="interim" style="position:absolute;left:14px;right:14px;bottom:10px;color:#9ca3af;font-size:12px"></div>
          </div>

          <!-- mic -->
          <button class="mic-btn" id="micBtn" title="Voice input">
            <svg viewBox="0 0 24 24" fill="none">
              <path d="M12 14a3 3 0 0 0 3-3V7a3 3 0 0 0-6 0v4a3 3 0 0 0 3 3z" stroke="#111827" stroke-width="1.6"/>
              <path d="M19 11a7 7 0 0 1-14 0" stroke="#111827" stroke-width="1.6"/>
              <path d="M12 19v3" stroke="#111827" stroke-width="1.6"/>
            </svg>
          </button>

          <label style="display:flex;align-items:center;gap:6px;color:#6b7280;font-size:12px">
            <input type="checkbox" id="speakToggle" /> 🔊 Speak
          </label>
          <label style="display:flex;align-items:center;gap:6px;color:#6b7280;font-size:12px">
            <input type="checkbox" id="pdfToggle" /> ⬇️ PDF
          </label>

          <!-- send -->
          <button class="send-btn" id="sendBtn" title="Send">
            <svg viewBox="0 0 24 24" fill="none">
              <path d="M12 19V6" stroke="#fff" stroke-width="2" stroke-linecap="round"/>
              <path d="M5 12l7-7 7 7" stroke="#fff" stroke-width="2" stroke-linecap="round"/>
            </svg>
          </button>
        </div>
      </section>

      <div class="cards-row">
        <div class="card"><div>🗺️</div><h4>Stay Updated</h4><p>Live info about critical situations.</p></div>
        <div class="card"><div>▶️</div><h4>Browse Tutorials</h4><p>Learn about Emergency Management.</p></div>
        <div class="card"><div>🔍</div><h4>Explore Search</h4><p>Discover how AI Agent helps you find answers.</p></div>
        <div class="card"><div>🌐</div><h4>Talk in Your Language</h4><p>Converse in your preferred language.</p></div>
      </div>
    </main>
  </div>

<script>
  document.getElementById('pillToggle').addEventListener('click',()=>document.getElementById('appGrid').classList.toggle('open'));

  document.getElementById('attachBtn').addEventListener('click',()=>document.getElementById('fileInput').click());
  document.getElementById('fileInput').addEventListener('change', async (e)=>{
    const f=e.target.files[0];
    if(!f) return;
    const token = localStorage.getItem('token');
    const form = new FormData();
    form.append('file', f);
    try{
      const r = await fetch('/api/upload', {method:'POST', headers: token? {'Authorization':'Bearer '+token}: {}, body: form});
      const d = await r.json();
      if(!r.ok) throw new Error(d.detail||'Upload failed');
      addMessage(`✅ Uploaded: ${f.name} (${d.words} words)`, 'assistant');
    }catch(err){
      addMessage(`❌ Upload error: ${err.message||err}`, 'assistant');
    }
  });

  // Voice recognition
  const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
  let rec = null; let recognizing=false; let finalBuffer='';
  function ensureRec(){
    if(!SR) return null;
    if(rec) return rec;
    rec = new SR();
    rec.continuous = true; rec.interimResults = true; rec.lang = 'en-US';
    rec.onresult = (ev)=>{
      let interim='';
      for(let i=ev.resultIndex;i<ev.results.length;i++){
        const res=ev.results[i];
        if(res.isFinal){ finalBuffer += res[0].transcript + ' '; }
        else { interim += res[0].transcript; }
      }
      document.getElementById('interim').textContent = interim;
      const ta=document.getElementById('question-input');
      ta.value = (finalBuffer + interim).trim().slice(0,60);
      autoResize(ta);
    };
    rec.onend = ()=>{ recognizing=false; document.getElementById('micBtn').style.boxShadow=''; };
    return rec;
  }
  document.getElementById('micBtn').addEventListener('click',()=>{
    if(!SR){ addMessage('🎤 Voice not supported in this browser','assistant'); return; }
    if(!recognizing){ finalBuffer=''; document.getElementById('interim').textContent=''; recognizing=true; ensureRec().start(); document.getElementById('micBtn').style.boxShadow='0 0 0 3px rgba(59,130,246,0.4)'; }
    else { ensureRec().stop(); recognizing=false; document.getElementById('micBtn').style.boxShadow=''; }
  });

  document.getElementById('sendBtn').addEventListener('click',askQuestion);

  // Auth
  async function doAuth(path){
    const user_id = document.getElementById('uid').value.trim();
    const password = document.getElementById('pwd').value;
    try{
      const r = await fetch(path,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({user_id, password})});
      const d = await r.json();
      if(!r.ok) throw new Error(d.detail||'Auth failed');
      localStorage.setItem('token', d.token);
      document.getElementById('authStatus').textContent = 'Logged in as '+user_id;
      loadHistory();
    }catch(err){ document.getElementById('authStatus').textContent = 'Auth error: '+(err.message||err); }
  }
  document.getElementById('loginBtn').addEventListener('click',()=>doAuth('/api/login'));
  document.getElementById('registerBtn').addEventListener('click',()=>doAuth('/api/register'));

  function autoResize(t){t.style.height='auto';t.style.height=(t.scrollHeight)+'px';}

  async function askQuestion(){
    const ta=document.getElementById('question-input');let q=ta.value.trim();if(!q)return;
    if(q.length>60){ addMessage('⚠️ Input too long. Please limit to 60 characters.','assistant'); return; }
    ta.value='';autoResize(ta);
    addMessage(q,'user');
    const loadingId=addMessage('🤖 AI is thinking...','assistant');
    try{
      const token = localStorage.getItem('token');
      const r=await fetch('/api/chat',{method:'POST',headers:{'Content-Type':'application/json', ...(token? {'Authorization':'Bearer '+token}:{})},body:JSON.stringify({question:q})});
      const d=await r.json();document.getElementById(loadingId).remove();
      if(!r.ok){ addMessage(d.detail||'❌ Error','assistant'); return; }
      const msgId = addMessage(d.response,'assistant');
      if(document.getElementById('speakToggle').checked){ try{ const u = new SpeechSynthesisUtterance(d.response); speechSynthesis.speak(u);}catch(e){} }
      if(document.getElementById('pdfToggle').checked){
        const form = new FormData(); form.append('text', d.response);
        const res = await fetch('/api/response/pdf',{method:'POST', body: form});
        if(res.ok){ const blob = await res.blob(); const url = URL.createObjectURL(blob); const a=document.createElement('a'); a.href=url; a.download='response.pdf'; a.click(); URL.revokeObjectURL(url);} else { addMessage('⚠️ Could not generate PDF','assistant'); }
      }
    }catch{document.getElementById(loadingId).remove();addMessage('❌ Error','assistant');}
  }
  function handleKeyPress(e){if(e.key==='Enter'&&!e.shiftKey){e.preventDefault();askQuestion();}}
  function addMessage(msg,type){const c=document.getElementById('chat-container');const d=document.createElement('div');const id='msg-'+Date.now();d.id=id;d.className='message '+(type==='user'?'user-message':'assistant-message');d.textContent=msg;c.appendChild(d);c.scrollTop=c.scrollHeight;return id;}

  async function loadHistory(){
    const token = localStorage.getItem('token'); if(!token) return;
    try{
      const r = await fetch('/api/history',{headers:{'Authorization':'Bearer '+token}});
      const d = await r.json();
      if(!r.ok) return;
      document.getElementById('chat-container').innerHTML='';
      if(d.length){
        const latest = d[0];
        for(const m of latest.messages){ addMessage(m.role==='user'? m.content : m.content, m.role); }
      }
    }catch{}
  }
  // Restore session
  (function(){ const token=localStorage.getItem('token'); if(token){ document.getElementById('authStatus').textContent='Session active'; loadHistory(); } })();

  // 🔹 Update greeting when role is selected
  document.getElementById('roleSelect').addEventListener('change', function() {
    const role = this.value;
    if(role){
      document.querySelector('.greet').textContent = "Hello " + role + "!";
    } else {
      document.querySelector('.greet').textContent = "Hello User!";
    }
  });
</script>
</body>
</html>
"""

def get_current_user(db: Session = Depends(get_db), authorization: Optional[str] = Header(default=None)) -> Optional[User]:
    if not authorization:
        return None
    try:
        scheme, _, token = authorization.partition(" ")
        if scheme.lower() != "bearer":
            return None
        payload = jwt.decode(token, SECRET_KEY, algorithms=[ALGORITHM])
        uid = payload.get("sub")
        if not uid:
            return None
        return db.query(User).filter(User.user_id == uid).first()
    except JWTError:
        return None


@app.post("/api/register")
async def register(auth: AuthRequest, db: Session = Depends(get_db)):
    if not validate_user_id(auth.user_id):
        raise HTTPException(status_code=400, detail="User ID must be exactly 5 digits")
    if not validate_password_policy(auth.password):
        raise HTTPException(status_code=400, detail="Password must include uppercase, digit, and special character, min 8 chars")
    if db.query(User).filter(User.user_id == auth.user_id).first():
        raise HTTPException(status_code=409, detail="User ID already exists")
    user = User(user_id=auth.user_id, password_hash=hash_password(auth.password))
    db.add(user)
    db.commit()
    db.refresh(user)
    token = create_access_token({"sub": user.user_id})
    return {"token": token}


@app.post("/api/login")
async def login(auth: AuthRequest, db: Session = Depends(get_db)):
    user = db.query(User).filter(User.user_id == auth.user_id).first()
    if not user or not verify_password(auth.password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid credentials")
    token = create_access_token({"sub": user.user_id})
    return {"token": token}


@app.post("/api/chat", response_model=ChatResponse)
async def chat_with_ai(request: ChatRequest, db: Session = Depends(get_db), current_user: Optional[User] = Depends(get_current_user)):
    q = (request.question or "").strip()
    if not q:
        raise HTTPException(status_code=400, detail=clarification_prompt())
    if len(q) > 60:
        raise HTTPException(status_code=400, detail="Input exceeds 60 characters")
    if not current_user:
        raise HTTPException(status_code=401, detail="Authentication required")

    start_ts = time.time()
    # Create conversation and add user message
    conv = Conversation(user_id_fk=current_user.id)
    db.add(conv)
    db.flush()
    db.add(Message(conversation_id=conv.id, role="user", content=q))

    # Context from user's uploaded documents (simple concat of excerpts)
    docs = db.query(Document).filter(Document.user_id_fk == current_user.id).order_by(Document.created_at.desc()).limit(3).all()
    doc_context = "\n\n".join([d.text_excerpt or "" for d in docs])

    # If OpenAI is available, use it; else fallback
    answer = None
    if openai_client:
        try:
            system_prompt = "You are an Emergency Operations Centre AI assistant. Provide concise, accurate guidance."
            if doc_context:
                system_prompt += "\nUse the following reference material if relevant:\n" + doc_context[:3000]
            completion = openai_client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": q},
                ],
                temperature=0.2,
                max_tokens=300,
            )
            answer = completion.choices[0].message.content.strip()
        except Exception:
            answer = None
    if not answer:
        answer = get_ai_response(q)

    if conv:
        db.add(Message(conversation_id=conv.id, role="assistant", content=answer))
        db.commit()

        # Auto-archive older conversations beyond 5 most recent
        subq = db.query(Conversation.id).filter(Conversation.user_id_fk == current_user.id).order_by(Conversation.created_at.desc()).offset(5)
        old_ids = [cid for (cid,) in db.query(Conversation.id).filter(Conversation.id.in_(subq)).all()]
        if old_ids:
            db.query(Message).filter(Message.conversation_id.in_(old_ids)).delete(synchronize_session=False)
            db.query(Conversation).filter(Conversation.id.in_(old_ids)).delete(synchronize_session=False)
            db.commit()

    # Performance check
    elapsed = time.time() - start_ts
    if elapsed > 10:
        # Not raising, but could log; requirement is under normal conditions
        pass

    return ChatResponse(response=answer)


@app.post("/api/upload")
async def upload_pdf(file: UploadFile = File(...), db: Session = Depends(get_db), current_user: Optional[User] = Depends(get_current_user)):
    if not current_user:
        raise HTTPException(status_code=401, detail="Authentication required")
    if file.content_type not in ("application/pdf", "application/x-pdf", "binary/octet-stream"):
        raise HTTPException(status_code=400, detail="Only PDF files are allowed")
    try:
        content = await file.read()
        reader = PdfReader(io.BytesIO(content))
        text = []
        for page in reader.pages:
            try:
                text.append(page.extract_text() or "")
            except Exception:
                continue
        joined = "\n".join(text)
        words = len([w for w in re.findall(r"\b\w+\b", joined)])
        if words > 1000:
            raise HTTPException(status_code=400, detail="PDF exceeds 1000 words limit")
        doc = Document(user_id_fk=current_user.id, filename=file.filename, text_excerpt=joined[:1000], word_count=words)
        db.add(doc)
        db.commit()
        return {"filename": file.filename, "words": words}
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to process PDF: {e}")


@app.post("/api/response/pdf")
async def generate_pdf(text: str = Form(...)):
    # Minimal PDF generation using reportlab if available, else fallback to plain text download
    try:
        from reportlab.lib.pagesizes import letter
        from reportlab.pdfgen import canvas
        buf = io.BytesIO()
        c = canvas.Canvas(buf, pagesize=letter)
        width, height = letter
        y = height - 72
        for line in text.splitlines() or [text]:
            c.drawString(72, y, line[:100])
            y -= 18
            if y < 72:
                c.showPage()
                y = height - 72
        c.save()
        buf.seek(0)
        headers = {"Content-Disposition": "attachment; filename=response.pdf"}
        return StreamingResponse(buf, media_type="application/pdf", headers=headers)
    except Exception:
        return JSONResponse({"content": text}, media_type="application/json")


@app.get("/api/history")
async def get_history(db: Session = Depends(get_db), current_user: Optional[User] = Depends(get_current_user)):
    if not current_user:
        raise HTTPException(status_code=401, detail="Authentication required")
    convs = (
        db.query(Conversation)
        .filter(Conversation.user_id_fk == current_user.id)
        .order_by(Conversation.created_at.desc())
        .limit(5)
        .all()
    )
    out = []
    for c in convs:
        msgs = db.query(Message).filter(Message.conversation_id == c.id).order_by(Message.created_at.asc()).all()
        out.append({
            "id": c.id,
            "created_at": c.created_at.isoformat(),
            "messages": [{"role": m.role, "content": m.content, "created_at": m.created_at.isoformat()} for m in msgs]
        })
    return out

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
