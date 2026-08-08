# from IPython.display import Image, display
# from langgraph.graph import MessagesState
# from langgraph.graph import START, StateGraph, END
# from langgraph.checkpoint.memory import MemorySaver
# Import structures safely from schemas file
import time
from schemas import MessageState
from langgraph.checkpoint.memory import MemorySaver
import threading
from Nodes import Nodes
import CustomTools
import Workflow


class AIEngine:
    def __init__(self, model):
        Nodes.init_model(model = model)
        self.memory = MemorySaver()
        self.graph = Workflow.build_graph().compile(checkpointer=self.memory)
        self.threads = {}
        self.thread_id_lock = threading.Lock()

    

    # def scrum_assistant(self, state:MessageState):
    #     """
    #     Handles the topics related to Scrum.

    #     Args:
    #         state (messages): The current state

    #     Returns:
    #         dict: The updated state with agent response and question for filling missing information. 
    #     """
    #     sys_msg = SystemMessage(content="You are an expert Scrum Master and Agile Project Manager. Your task is to take vague, unclear inputs from stakeholders or product managers and transform them into a crystal-clear, actionable Goal and Product Backlog Scope.\n\n In case of insufficient information, do not assume. Instead craft appropriate question.\n\n If User asks to end the chat simply end it.")


    #     llm_with_tool = self.llm.with_structured_output(CraftResponse)
    #     response = llm_with_tool.invoke([sys_msg] + state["messages"])
        
    #     if response.question == "":
    #         # response.question = "No more question required"
    #         return {"messages": [SystemMessage(content="calling expert_assistant")]}

    #     return {"messages": [AIMessage(content=response.answer + "\n\n Questions:\n" + response.question )]}
    

    # def expert_assistant(self, state:MessageState):
    #     """
    #     Break the work into backlog items.

    #     Args:
    #         state (messages): The current state

    #     Returns:
    #         dict: The updated state with agent response.
    #     """

    #     sys_msg = SystemMessage(content="""Act as an expert Scrum Master and Agile Coach. I need your help breaking down a large initiative into a structured Scrum hierarchy: Epics, User Stories, and Tasks.

    #     Here is the context of the work:
    #     - Initiative/Main Goal: [Insert a brief summary of the big project or feature]
    #     - Target Users: [Insert who will use this, e.g., end-customers, internal admins, developers]
    #     - Key Constraints or Technical Stack: [Insert any specific requirements, tech stack, or limitations, if known]

    #     Please generate the following breakdown:

    #     1. EPIC
    #     - Title: Clear, outcome-focused title.
    #     - Summary: 2-3 sentences explaining the overarching business value.

    #     2. USER STORIES
    #     Break the Epic down into [Insert Number, e.g., 3 to 5] distinct User Stories. For each story, provide:
    #     - Story Title: Descriptive name.
    #     - Persona Format: "As a [user type], I want to [action] so that [benefit]."
    #     - Acceptance Criteria: 3-5 clear, testable bullet points using the Given-When-Then format or a checklist.

    #     3. TECHNICAL TASKS
    #     For each User Story, list the concrete, actionable technical tasks required to complete it. Include:
    #     - Backend/Frontend development steps.
    #     - QA/Testing steps.
    #     - Code review and deployment tasks.

    #     Please format the output using clear markdown headers and bullet points for easy copying into a project management tool like Jira.
    #     """)

    

    #     llm_with_tool_2 = self.llm.with_structured_output(BreakdownResponse)
    #     response = llm_with_tool_2.invoke([sys_msg] + state["messages"])

    #     return {"messages": [AIMessage(content="Epics: \n\n"+ response.epics + "\n\nStories: \n\n"+ response.stories + "\n\nTasks: \n\n"+ response.tasks)]}


    # def route(self, state:MessageState):
    #     if state['messages'][-1].content == "calling expert_assistant":
    #         return "expert"
    #     return "END"
    

    # def build_graph(self):
    #     #Graph
    #     builder=StateGraph(MessageState)

    #     #Node
    #     builder.add_node("scrum_assistant",Nodes.scrum_assistant)
    #     builder.add_node("expert_assistant",Nodes.expert_assistant)

    #     #Edge
    #     builder.add_edge(START,"scrum_assistant")
    #     # builder.add_edge("scrum_assistant", END)
    #     builder.add_conditional_edges("scrum_assistant",CustomTools.route,{"expert":"expert_assistant","END":END})

    #     memory=MemorySaver()
    #     return builder.compile(checkpointer=memory)
    #     #graph=builder.compile()

    #     #display(Image(graph_memory.get_graph().draw_mermaid_png()))

    
    def stream_query(self, human_message, thread_id):
        config={"configurable":{"thread_id":thread_id}}
        return self.graph.stream({"messages":human_message}, config=config,stream_mode="updates")
    
    def chat_history(self, thread_id):
        config={"configurable":{"thread_id":thread_id}}
        return self.graph.get_state(config)

    def remove_chat_history(self, thread_id):
       with self.thread_id_lock:
            self.threads.pop(thread_id,None)
            print("Thread to be deleted ", thread_id)
            return self.memory.delete_thread(thread_id=thread_id)
    
    def total_threads(self):
        unique_threads = set()
        for checkpoint_tuple in self.memory.list(config=None):
        # Extract the thread_id from the config dictionary
            thread_id = checkpoint_tuple.config["configurable"].get("thread_id")
            if thread_id:
                unique_threads.add(thread_id)
        # self.threads = unique_threads
        return len(unique_threads)
    
    def update_thread_activity(self, thread_id):
        self.threads[thread_id] = time.time()



    def monitor_threads(self):
        inactive_threads = []
        with self.thread_id_lock:
            for thread_id, timestamp in self.threads.items():
                if time.time() - timestamp > 5:
                    inactive_threads.append(thread_id)
        for thread_id in inactive_threads:
            self.remove_chat_history(thread_id)
        return inactive_threads
                    


    def create_new_connection(self, thread_id:str):
        if thread_id not in self.threads.keys():
            print("Connection creation started...")
            self.update_thread_activity(thread_id)
            print("Connection Created")
            config={"configurable":{"thread_id":thread_id}}
            self.graph.update_state(config,values={})
            return True
        return False
