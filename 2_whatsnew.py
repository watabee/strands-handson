import feedparser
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

service_name = input("アップデートを知りたいAWSサービスを入力してください: ").strip()

prompt = f"AWSの{service_name}の最新アップデートを、日付付きで要約して。"
response = agent(prompt)
