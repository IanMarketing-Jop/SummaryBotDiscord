import os
import discord
from discord.ext import commands
from google import genai

# Clipping Library & Creator Library forum channel IDs
FORUM_CHANNEL_IDS = {
    1575561389223976980,  # clipping library
    1575561716941586573,  # creator library
}

DISCORD_TOKEN = os.environ["DISCORD_TOKEN"]
GEMINI_API_KEY = os.environ["GEMINI_API_KEY"]

client_ai = genai.Client(api_key=GEMINI_API_KEY)

intents = discord.Intents.default()
intents.message_content = True
bot = commands.Bot(command_prefix="!", intents=intents)


class SummaryView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="⚡ Quick Summary", style=discord.ButtonStyle.secondary, custom_id="creator_library_tldr")
    async def summarize_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        await interaction.response.defer(ephemeral=True)

        thread = interaction.channel
        starter_msg = thread.starter_message or await thread.fetch_message(thread.id)
        post_text = starter_msg.content

        if not post_text.strip():
            await interaction.followup.send("Could not find any text in the main post.", ephemeral=True)
            return

        prompt = (
            "Summarize this guide into 4-5 short, plain-English bullet points for an adolescent or non-native "
            "English speaker. Keep it punchy and actionable:\n\n" + post_text
        )

        response = client_ai.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt,
        )

        await interaction.followup.send(f"**⚡ Quick Summary:**\n{response.text}", ephemeral=True)


@bot.event
async def on_ready():
    bot.add_view(SummaryView())
    print(f"Logged in as {bot.user} | Watching forums: {FORUM_CHANNEL_IDS}")


@bot.event
async def on_thread_create(thread: discord.Thread):
    if thread.parent_id not in FORUM_CHANNEL_IDS:
        return

    await thread.send(
        content="Short on time? Tap below for a private TL;DR of this post:",
        view=SummaryView(),
    )


@bot.command()
@commands.has_permissions(manage_threads=True)
async def addbutton(ctx):
    if isinstance(ctx.channel, discord.Thread) and ctx.channel.parent_id in FORUM_CHANNEL_IDS:
        await ctx.message.delete()
        await ctx.send("Short on time? Tap below for a private TL;DR of this post:", view=SummaryView())


bot.run(DISCORD_TOKEN)
