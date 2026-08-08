from schemas import MessageState

def route(state:MessageState):
        if state['messages'][-1].content == "calling expert_assistant":
            return "expert"
        return "END"