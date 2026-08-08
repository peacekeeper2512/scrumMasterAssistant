from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from AIEngine import AIEngine
from langchain_core.messages import HumanMessage
from fastapi.middleware.cors import CORSMiddleware
import random
import asyncio
from contextlib import asynccontextmanager



@asynccontextmanager
async def application_lifespan(app:FastAPI):
    # Startup logic goes here
    print("Application is starting...")
    asyncio.create_task(start_thread_monitoring())
    yield
    # Shutdown logic goes here
    print("Application is shutting down...")


# Initialize the FastAPI application instance
app = FastAPI(title="My Base API", version="1.0.0", lifespan=application_lifespan)

# Define the origins (URLs) that are allowed to make requests to your API
origins = [
    "http://localhost:8085", 
    "http://127.0.0.1:8085"
]

# Add the CORS middleware to your FastAPI application instance
app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,            # Allows requests from your frontend origins
    allow_credentials=True,           # Allows cookies and credentials
    allow_methods=["*"],              # Allows all HTTP methods (GET, POST, etc.)
    allow_headers=["*"],              # Allows all headers
)


# Initialize

agentic_scrum = AIEngine(model="llama-3.3-70b-versatile")

# Define the structured request body payload
class ChatRequest(BaseModel):
    thread_id: str
    message: str


async def start_thread_monitoring():
    while True:
        print("Thread monitoring started...FASTAPI")
        agentic_scrum.monitor_threads()
        await asyncio.sleep(5)


@app.post("/agent/chat")
async def chat_with_agent(payload: ChatRequest):
    """
    Accepts user prompts, appends them to the persistent graph state,
    and returns the latest compiled Scrum Master assistant output.
    """
    try:
        if payload.thread_id not in agentic_scrum.threads.keys():
            raise HTTPException(status_code = 400,detail="Thread ID has expired")
        # Wrap string input into a LangChain HumanMessage object
        human_msg = HumanMessage(content=payload.message)
        
        # Execute the state graph using your stream utility method
        final_response = None
        for update in agentic_scrum.stream_query(human_message=human_msg, thread_id=payload.thread_id):
            # Extract the active node content from the stream
            for node_name, node_output in update.items():
                if "messages" in node_output and node_output["messages"]:
                    final_response = node_output["messages"][-1].content

        if not final_response:
            raise HTTPException(status_code=500, detail="Agent failed to produce a valid response.")
        print("thread_id: " + payload.thread_id + "  response: " + final_response)
        return {
            "thread_id": payload.thread_id,
            "response": final_response
        }

    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


# 1. Basic GET route (Root / Health check)
@app.get("/")
def read_root():
    return {"status": "healthy", "message": "Welcome to FastAPI"}

@app.get("/chat/history/")
def read_chat_history(thread_id:str):
    history = agentic_scrum.chat_history(thread_id=thread_id)
    
    chats = []
 
    for msg in history.values.get("messages", []):
        #print(f"  {msg.type}: {msg.content}")
        chats.append({msg.type:msg.content}) 
    return chats

@app.get("/remove/chat/history/")
def remove_chat_history(thread_id:str):
    if agentic_scrum.remove_chat_history(thread_id=thread_id) is None:
        print("Yes")
        return {"result":True}
    
    return {"result":False}

@app.get("/total_connections/")
def get_total_connections():
    return {"result":len(agentic_scrum.threads)}


@app.get("/get_new_connection/")
def get_new_connections():
    with agentic_scrum.thread_id_lock:
        if len(agentic_scrum.threads) < 2:
            thread_id = str(random.randint(1,20))
            while thread_id in agentic_scrum.threads.keys():
                thread_id = str(random.randint(1,20))
            print("New Thread: ",thread_id)
            return{"thread_id": thread_id, "result": agentic_scrum.create_new_connection(thread_id=thread_id)} 
            
        return{"result": "too many connections !"} 



def main():
    print("Hello from scrum-master!")


if __name__ == "__main__":
    main()
