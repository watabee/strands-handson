import feedparser
import asyncio
import streamlit as st
from strands import Agent, tool
from dotenv import load_dotenv

load_dotenv()

# ツール定義
@tool
def get_aws_updates(service_name: str) -> list:
    # AWS What's New の RSS フィードをパース
    feed = feedparser.parse("https://aws.amazon.com/about-aws/whats-new/recent/feed/")
    result = []

    for entry in feed.entries:
        if service_name.lower() in entry.title.lower():
            result.append({
                "published": entry.get("published", "N/A"),
                "summary": entry.get("summary", "")
            })

            if len(result) >= 3:
                break

    return result

agent = Agent(
    model="us.anthropic.claude-3-7-sonnet-20250219-v1:0",
    tools=[get_aws_updates]
)

st.title("AWSアップデート確認くん")
service_name = st.text_input("アップデートを知りたいAWSサービスを入力してください:")

async def process_stream(service_name, container):
    text_holder = container.empty()
    response = ""
    prompt = f"AWSの{service_name.strip()}の最新アップデートを、日付付きで要約して。"

    async for chunk in agent.stream_async(prompt):
        if isinstance(chunk, dict):
            event = chunk.get("event", {})

            if "contentBlockStart" in event:
                tool_use = event["contentBlockStart"].get("start", {}).get("toolUse", {})
                tool_name = tool_use.get("name")

                if response:
                    text_holder.markdown(response)
                    response = ""

                container.info(f"🔧 {tool_name} ツール実行中...")
                text_holder = container.empty()

            if text := chunk.get("data"):
                response += text
                text_holder.markdown(response)

if st.button("確認"):
    if service_name:
        with st.spinner("アップデートを確認中..."):
            container = st.container()
            asyncio.run(process_stream(service_name, container))

