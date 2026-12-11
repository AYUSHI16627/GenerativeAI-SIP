from itertools import count

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field

app = FastAPI(title="Quest Tracker")


class QuestCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    description: str = Field("", max_length=500)
    hearts: int = Field(..., ge=1, le=3)  # must be 1, 2, or 3


class Quest(QuestCreate):
    id: int


quests: dict[int, Quest] = {}
_next_id = count(1)


@app.post("/quests", status_code=201)
def create_quest(payload: QuestCreate):
    quest = Quest(id=next(_next_id), **payload.model_dump())
    quests[quest.id] = quest
    return {"success": True, "message": "Quest created", "quest": quest}


@app.get("/quests/{quest_id}")
def get_quest(quest_id: int):
    quest = quests.get(quest_id)
    if quest is None:
        raise HTTPException(status_code=404, detail=f"Quest {quest_id} not found")
    return {"success": True, "quest": quest}


PAGE = """
<!doctype html>
<html>
<head>
  <title>Quest Tracker</title>
  <style>
    body { font-family: Arial, sans-serif; max-width: 600px; margin: 2rem auto; padding: 0 1rem; }
    .box { border: 2px solid #444; border-radius: 8px; padding: 1rem; margin-bottom: 1.5rem; }
    input { padding: 6px; margin: 4px 0; width: 100%; box-sizing: border-box; }
    button { padding: 8px 16px; margin-top: 6px; cursor: pointer; }
    pre { background: #f4f4f4; padding: 10px; white-space: pre-wrap; }
  </style>
</head>
<body>
  <h1>Quest Tracker</h1>

  <div class="box">
    <h2>Create Quest</h2>
    <input id="name" placeholder="Quest name">
    <input id="description" placeholder="Description (optional)">
    <input id="hearts" type="number" min="1" max="3" placeholder="Hearts (1-3)">
    <button onclick="createQuest()">Create Quest</button>
    <pre id="createResult"></pre>
  </div>

  <div class="box">
    <h2>Fetch Quest</h2>
    <input id="questId" type="number" placeholder="Quest ID">
    <button onclick="fetchQuest()">Fetch Quest</button>
    <pre id="fetchResult"></pre>
  </div>

  <script>
    function show(elementId, status, data) {
      const label = status >= 200 && status < 300 ? "SUCCESS" : "ERROR";
      document.getElementById(elementId).textContent =
        label + " (HTTP " + status + ")\\n" + JSON.stringify(data, null, 2);
    }

    async function createQuest() {
      const body = {
        name: document.getElementById("name").value,
        description: document.getElementById("description").value,
        hearts: Number(document.getElementById("hearts").value),
      };
      const r = await fetch("/quests", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(body),
      });
      show("createResult", r.status, await r.json());
    }

    async function fetchQuest() {
      const id = document.getElementById("questId").value;
      const r = await fetch("/quests/" + id);
      show("fetchResult", r.status, await r.json());
    }
  </script>
</body>
</html>
"""


@app.get("/", response_class=HTMLResponse)
def home():
    return PAGE