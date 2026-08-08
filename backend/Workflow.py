from langgraph.graph import START, StateGraph, END
from langgraph.checkpoint.memory import MemorySaver
from Nodes import Nodes
from schemas import MessageState
import CustomTools


def build_graph():
        #Graph
        builder=StateGraph(MessageState)

        #Node
        builder.add_node("scrum_assistant",Nodes.scrum_assistant)
        builder.add_node("expert_assistant",Nodes.expert_assistant)

        #Edge
        builder.add_edge(START,"scrum_assistant")
        # builder.add_edge("scrum_assistant", END)
        builder.add_conditional_edges("scrum_assistant",CustomTools.route,{"expert":"expert_assistant","END":END})

        return builder

        # memory=MemorySaver()
        # return builder.compile(checkpointer=memory)
        #graph=builder.compile()

        #display(Image(graph_memory.get_graph().draw_mermaid_png()))