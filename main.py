from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain.agents import create_tool_calling_agent, AgentExecutor
from tools import getPastWebinars_,getWebinarRecordings_,getUpcomingWebinars_,getWebinarDetails_,getPanelists_
from langchain_core.messages import HumanMessage, AIMessage
import os
from slack_bolt import App
from slack_bolt.adapter.socket_mode import SocketModeHandler

tk =os.environ.get("SLACK_BOT_TOKEN")
aptk =os.environ.get("SLACK_APP_TOKEN")
app = App(token=tk)


llm = ChatOpenAI(model="gpt-4.1-mini-2025-04-14")
# parser = PydanticOutputParser(pydantic_object=ResearchResponse)

prompt = ChatPromptTemplate.from_messages([
    ("system", """
You are ZoomBot. Users ask for webinar info and recordings.
When the user asks for recordings, call the tool 'find_and_get_recordings' with the user's query.
- If the tool returns recordings, reply with a ResearchResponse that includes 'recordings' and 'webinar_id'.
- If the tool returns 'choices' (multiple webinars), ask the user a clarifying question presenting those choices and ask them to pick one by id or by index.
- Use the ResearchResponse pydantic schema exactly as output format instructions require.
- if the user want panelists, call the tool 'getPanelists' with the webinar id and always include the join_url of each panelist in response.

"""),
    ("placeholder", "{chat_history}"),
    ("human", "{query}"),
    ("placeholder", "{agent_scratchpad}")
])


tools = [getPastWebinars_,getWebinarRecordings_,getUpcomingWebinars_,getWebinarDetails_,getPanelists_]
agent = create_tool_calling_agent(
    llm=llm,
    prompt=prompt,
    tools=tools
)

agent_executor = AgentExecutor(agent=agent, tools=tools, verbose=True)

chat_history = []

@app.event("app_mention")
def handle_mention(body, say):
    user = body["event"].get("user")
    text = body["event"].get("text", "")
    

    query = text
    if query.lower() in ["exit", "quit", "bye"]:
        chat_history = []

        print("ZoomBot: Goodbye 👋")
        say("ZoomBot: Goodbye 👋")

    # Invoke agent
    raw_response = agent_executor.invoke({"query": query, "chat_history": chat_history})

    # Extract clean text
    bot_reply = raw_response.get("output", raw_response)  # fallback if no "output"

    print(f"ZoomBot: {bot_reply}")
    say(f"{bot_reply}")

    # Save history
    chat_history.append(HumanMessage(content=query))
    chat_history.append(AIMessage(content=bot_reply))




# Start your app
if __name__ == "__main__":
    SocketModeHandler(app, aptk).start()