# -*- coding: utf-8 -*-
"""
EOC AI Agent - Emergency Operations Centre Assistant
Full app with ChatGPT-style input icons (attach +, mic, black send).
Mic button placed outside the pill, before send button.
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
import uvicorn

app = FastAPI(title="EOC AI Agent")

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

def get_ai_response(question: str) -> str:
    q = question.lower()
    if "evacuation" in q: return "🚨 **EVACUATION PROCEDURES**: Follow emergency routes, alert personnel, stay calm..."
    if "fire" in q: return "🔥 **FIRE EMERGENCY PROCEDURES**: Pull alarm, call 911, evacuate safely..."
    if "medical" in q: return "🏥 **MEDICAL EMERGENCY PROCEDURES**: Call 911, apply first aid, stay with injured..."
    return f"🤖 Thank you for your question: '{question}'"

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
          <div class="input-field">
            <textarea id="question-input" rows="1" placeholder="Type your question..." oninput="autoResize(this)" onkeydown="handleKeyPress(event)"></textarea>
          </div>

          <!-- mic -->
          <button class="mic-btn" id="micBtn" title="Voice input">
            <svg viewBox="0 0 24 24" fill="none">
              <path d="M12 14a3 3 0 0 0 3-3V7a3 3 0 0 0-6 0v4a3 3 0 0 0 3 3z" stroke="#111827" stroke-width="1.6"/>
              <path d="M19 11a7 7 0 0 1-14 0" stroke="#111827" stroke-width="1.6"/>
              <path d="M12 19v3" stroke="#111827" stroke-width="1.6"/>
            </svg>
          </button>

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
  document.getElementById('fileInput').addEventListener('change',(e)=>{const f=e.target.files[0];if(f)addMessage(`📄 Uploaded: ${f.name}`,'user');});

  document.getElementById('micBtn').addEventListener('click',()=>addMessage('🎤 Voice input (not implemented)','user'));
  document.getElementById('sendBtn').addEventListener('click',askQuestion);

  function autoResize(t){t.style.height='auto';t.style.height=(t.scrollHeight)+'px';}

  async function askQuestion(){
    const ta=document.getElementById('question-input');const q=ta.value.trim();if(!q)return;
    ta.value='';autoResize(ta);
    addMessage(q,'user');
    const loadingId=addMessage('🤖 AI is thinking...','assistant');
    try{
      const r=await fetch('/api/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({question:q})});
      const d=await r.json();document.getElementById(loadingId).remove();
      addMessage(d.response,'assistant');
    }catch{document.getElementById(loadingId).remove();addMessage('❌ Error','assistant');}
  }
  function handleKeyPress(e){if(e.key==='Enter'&&!e.shiftKey){e.preventDefault();askQuestion();}}
  function addMessage(msg,type){const c=document.getElementById('chat-container');const d=document.createElement('div');const id='msg-'+Date.now();d.id=id;d.className='message '+(type==='user'?'user-message':'assistant-message');d.textContent=msg;c.appendChild(d);c.scrollTop=c.scrollHeight;return id;}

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

@app.post("/api/chat")
async def chat_with_ai(request: ChatRequest):
    try:
        return {"response": get_ai_response(request.question)}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
