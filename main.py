import discord
from discord import app_commands
from openai import AsyncOpenAI
import os

DISCORD_TOKEN = os.getenv("DISCORD_TOKEN")
OPENAI_KEY = os.getenv("OPENAI_KEY")

# =========================
# DISCORD SETUP
# =========================

intents = discord.Intents.default()
client = discord.Client(intents=intents)
tree = app_commands.CommandTree(client)

# =========================
# ROUTEWAY CLIENT
# =========================

openai = AsyncOpenAI(
    api_key=OPENAI_KEY,
    base_url="https://api.routeway.ai/v1",
)

# =========================
# AI RESPONSE
# =========================

async def generate_answer(question):

    prompt = f"""
Bạn là chuyên gia về phần mềm mã nguồn mở (Open Source).

Yêu cầu:
- Trả lời hoàn toàn bằng tiếng Việt.
- Giải thích rõ ràng, dễ hiểu.
- Nếu có lệnh terminal hoặc code, đặt trong khối markdown.
- Không lan man.
- Ưu tiên tính thực tế.

Câu hỏi:
{question}
"""

    response = await openai.chat.completions.create(
        model="devstral-2512:free",
        messages=[
            {
                "role": "system",
                "content": "Bạn là chuyên gia Open Source, Linux, DevOps và lập trình."
            },
            {"role": "user", "content": prompt}
        ],
        temperature=0.3
    )

    return response.choices[0].message.content


# =========================
# SLASH COMMAND
# =========================

@tree.command(name="arch", description="Arch Master")
@app_commands.describe(query="Nhập câu hỏi về linux")
async def oss_command(interaction: discord.Interaction, query: str):

    await interaction.response.defer()

    try:
        answer = await generate_answer(query)

        # Discord giới hạn 2000 ký tự
        chunks = [answer[i:i+1900] for i in range(0, len(answer), 1900)]

        for chunk in chunks:
            await interaction.followup.send(chunk)

    except Exception as e:
        await interaction.followup.send(f"Có lỗi xảy ra:\n{e}")


# =========================
# READY EVENT
# =========================

@client.event
async def on_ready():
    await tree.sync()
    print(f"Arch đã sẵn sàng: {client.user}")


client.run(DISCORD_TOKEN)
