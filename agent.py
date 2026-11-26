import asyncio
from langchain_mcp_adapters.client import MultiServerMCPClient
from langchain_openai import ChatOpenAI
from langgraph.graph import StateGraph, MessagesState, START
from langgraph.prebuilt import ToolNode, tools_condition
from langgraph.checkpoint.memory import MemorySaver
from dotenv import load_dotenv
load_dotenv()
# OPENAI_API_KEY from .env for gpt token

async def main():
    client = MultiServerMCPClient({
        "calc": {
            "command": "python", 
            "args": ["server.py"], 
            "transport": "stdio"
        },
    })

    tools = await client.get_tools()
    # print(tools)

    # 2 LLM
    llm = ChatOpenAI(model="gpt-4o-mini", max_tokens=300).bind_tools(
        tools,
        parallel_tool_calls=False
        )

    # 3 узел LLM
    async def call_llm(state: MessagesState):
        response = await llm.ainvoke(state["messages"])
        return {"messages": [response]}

    # 4
    graph = StateGraph(MessagesState)
    graph.add_node("llm", call_llm)
    graph.add_node("tools", ToolNode(tools))

    graph.add_edge(START, "llm")
    graph.add_conditional_edges("llm", tools_condition)
    graph.add_edge("tools", "llm")

    # agent = graph.compile()
    agent = graph.compile(checkpointer=MemorySaver())

    # 5
    config = {"configurable": {"thread_id": "malik-1"}}

    await agent.ainvoke({
        "messages": [("user", "Сколько будет (2 + 2) * 5?")]
    }, config)

    r = await agent.ainvoke({"messages": [("user", "А теперь умножь результат на 2")]}, config)
    r["messages"][-1].pretty_print()

    other = {"configurable": {"thread_id": "someone-else"}}
    r2 = await agent.ainvoke({"messages": [("user", "Умножь результат на 2")]}, other)
    r2["messages"][-1].pretty_print()

    state = await agent.aget_state(config)
    for m in state.values["messages"]:
        m.pretty_print()


asyncio.run(main())