import discord
from discord.ext import commands
import os
from dotenv import load_dotenv
from openai import OpenAI

# Load environment variables
load_dotenv()
OPENAI_KEY = os.getenv('OPENAI_KEY')
oa_client = OpenAI(api_key=OPENAI_KEY)

def call_openai(feature_description):
    response = oa_client.chat.completions.create(
        model="gpt-4o-mini",
        temperature=0.5,
        max_tokens=3000,
        messages=[{"role": "user", "content": f"Break down the following feature description into a list of features: {feature_description}"}]
    )
    answer = response.choices[0].message.content
    print(answer)
    return answer

def split_message(message, max_length=1900):
    """Split a long message into chunks that fit within Discord's character limit."""
    if len(message) <= max_length:
        return [message]
    
    chunks = []
    current_chunk = ""
    
    # Split by lines first to avoid breaking mid-sentence
    lines = message.split('\n')
    
    for line in lines:
        # If adding this line would exceed the limit, start a new chunk
        if len(current_chunk) + len(line) + 1 > max_length:
            if current_chunk:
                chunks.append(current_chunk.strip())
                current_chunk = line
            else:
                # If a single line is too long, split it by words
                words = line.split(' ')
                for word in words:
                    if len(current_chunk) + len(word) + 1 > max_length:
                        if current_chunk:
                            chunks.append(current_chunk.strip())
                            current_chunk = word
                        else:
                            # If a single word is too long, truncate it
                            chunks.append(word[:max_length])
                            current_chunk = ""
                    else:
                        current_chunk += " " + word if current_chunk else word
        else:
            current_chunk += "\n" + line if current_chunk else line
    
    # Add the last chunk if it's not empty
    if current_chunk.strip():
        chunks.append(current_chunk.strip())
    
    return chunks

# Bot configuration
intents = discord.Intents.default()
intents.message_content = True

client = discord.Client(intents=intents)

@client.event
async def on_ready():
    print(f'{client.user} has connected to Discord!')
    print(f'Bot is in {len(client.guilds)} guild(s)')
    
@client.event
async def on_message(message):
    if message.author == client.user:
        return
    
    if message.content.startswith('$breakdown'):
        feature_description = message.content.split('$breakdown ')[1]
        breakdown = call_openai(feature_description)
        
        # Split the response into chunks if it's too long
        message_chunks = split_message(breakdown)
        
        # Send each chunk as a separate message
        for i, chunk in enumerate(message_chunks):
            if i == 0:
                await message.channel.send(f"**Feature Breakdown:**\n{chunk}")
            else:
                await message.channel.send(chunk)

client.run(os.getenv('DISCORD_TOKEN'))