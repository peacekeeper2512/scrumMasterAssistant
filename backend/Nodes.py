# from langgraph.graph import MessagesState
from langchain_core.messages import AIMessage,SystemMessage
from schemas import MessageState, CraftResponse, BreakdownResponse
import LLMaaS


class Nodes:
    llm = None
    @staticmethod
    def init_model(model):
        Nodes.llm = LLMaaS.GroqLLM(model)


    @staticmethod
    def scrum_assistant(state:MessageState):
        """
        Handles the topics related to Scrum.

        Args:
            state (messages): The current state

        Returns:
            dict: The updated state with agent response and question for filling missing information. 
        """
        sys_msg = SystemMessage(content="You are an expert Scrum Master and Agile Project Manager. Your task is to take vague, unclear inputs from stakeholders or product managers and transform them into a crystal-clear, actionable Goal and Product Backlog Scope.\n\n In case of insufficient information, do not assume. Instead craft appropriate question.\n\n If User asks to end the chat simply end it.")


        llm_with_tool = Nodes.llm.with_structured_output(CraftResponse)
        response = llm_with_tool.invoke([sys_msg] + state["messages"])
        
        if response.question == "":
            # response.question = "No more question required"
            return {"messages": [SystemMessage(content="calling expert_assistant")]}

        return {"messages": [AIMessage(content=response.answer + "\n\n Questions:\n" + response.question )]}



    @staticmethod
    def expert_assistant(state:MessageState):
            """
            Break the work into backlog items.

            Args:
                state (messages): The current state

            Returns:
                dict: The updated state with agent response.
            """

            sys_msg = SystemMessage(content="""Act as an expert Scrum Master and Agile Coach. I need your help breaking down a large initiative into a structured Scrum hierarchy: Epics, User Stories, and Tasks.

            Here is the context of the work:
            - Initiative/Main Goal: [Insert a brief summary of the big project or feature]
            - Target Users: [Insert who will use this, e.g., end-customers, internal admins, developers]
            - Key Constraints or Technical Stack: [Insert any specific requirements, tech stack, or limitations, if known]

            Please generate the following breakdown:

            1. EPIC
            - Title: Clear, outcome-focused title.
            - Summary: 2-3 sentences explaining the overarching business value.

            2. USER STORIES
            Break the Epic down into [Insert Number, e.g., 3 to 5] distinct User Stories. For each story, provide:
            - Story Title: Descriptive name.
            - Persona Format: "As a [user type], I want to [action] so that [benefit]."
            - Acceptance Criteria: 3-5 clear, testable bullet points using the Given-When-Then format or a checklist.

            3. TECHNICAL TASKS
            For each User Story, list the concrete, actionable technical tasks required to complete it. Include:
            - Backend/Frontend development steps.
            - QA/Testing steps.
            - Code review and deployment tasks.

            Please format the output using clear markdown headers and bullet points for easy copying into a project management tool like Jira.
            """)

        

            llm_with_tool_2 = Nodes.llm.with_structured_output(BreakdownResponse)
            response = llm_with_tool_2.invoke([sys_msg] + state["messages"])

            return {"messages": [AIMessage(content="Epics: \n\n"+ response.epics + "\n\nStories: \n\n"+ response.stories + "\n\nTasks: \n\n"+ response.tasks)]}
