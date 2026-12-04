import { Client, GatewayIntentBits, MessageFlags, type InteractionReplyOptions } from 'discord.js';

const client = new Client({
  intents: [GatewayIntentBits.Guilds],
  allowedMentions: { parse: [] },
  rest: { api: process.env.BUTTON_ENDPOINT + '/api', timeout: 5000 },
});
const count = Number(process.env.BUTTON_COUNT);
let received = 0;

client.on('interactionCreate', async interaction => {
  const arrived = process.hrtime.bigint();
  try {
    if (!interaction.isButton() || interaction.customId !== 'confirm') throw Error('Unexpected fixture interaction');
    const content = 'Confirmed';
    const decided = process.hrtime.bigint();
    const options: InteractionReplyOptions = { content, flags: MessageFlags.Ephemeral };
    const built = process.hrtime.bigint();
    await interaction.reply(options);
    const acknowledged = process.hrtime.bigint();
    console.log('sample', interaction.id, ...[arrived, decided, built, acknowledged].map(String));
    if (++received === count) await client.destroy();
  } catch (error) {
    console.error(error);
    process.exitCode = 1;
    await client.destroy();
  }
});

client.login(process.env.DISCORD_TOKEN).catch(error => {
  console.error(error);
  process.exitCode = 1;
});
