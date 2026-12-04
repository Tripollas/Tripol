import asyncio
import os
import ssl
import time

import aiohttp
import discord
import yarl


async def main():
    endpoint = os.environ['BUTTON_ENDPOINT']
    discord.http.Route.BASE = endpoint + '/api/v10'
    discord.gateway.DiscordWebSocket.DEFAULT_GATEWAY = yarl.URL(endpoint.replace('https:', 'wss:') + '/')
    connector = aiohttp.TCPConnector(ssl=ssl.create_default_context(cafile=os.environ['BUTTON_CA']))
    client = discord.Client(intents=discord.Intents(guilds=True), connector=connector,
                            allowed_mentions=discord.AllowedMentions.none())
    total = int(os.environ['BUTTON_COUNT'])
    received = 0
    failure = None

    @client.event
    async def on_interaction(interaction):
        nonlocal received, failure
        arrived = time.monotonic_ns()
        try:
            assert interaction.type is discord.InteractionType.component and interaction.data['custom_id'] == 'confirm'
            content = 'Confirmed'
            decided = time.monotonic_ns()
            options = {'content': content, 'ephemeral': True}
            built = time.monotonic_ns()
            await interaction.response.send_message(**options)
            acknowledged = time.monotonic_ns()
            print('sample', interaction.id, arrived, decided, built, acknowledged, flush=True)
            received += 1
            if received == total:
                await client.close()
        except Exception as error:
            failure = error
            await client.close()

    await client.start(os.environ['DISCORD_TOKEN'], reconnect=False)
    if failure is not None:
        raise failure
    assert received == total


asyncio.run(main())
