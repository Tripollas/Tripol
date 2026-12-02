import * as readline from 'node:readline';
import { EventEmitter } from 'node:events';
import { EmbedBuilder, ActionRowBuilder, ButtonBuilder, ButtonStyle, ContainerBuilder, TextDisplayBuilder } from 'discord.js';

function classic(): string {
    const embed = new EmbedBuilder().setTitle('TRIPOL').setDescription('Discord').setColor(0x00a0ff)
        .addFields({ name: 'Version', value: '0.28', inline: false });
    const row = new ActionRowBuilder<ButtonBuilder>().addComponents(
        new ButtonBuilder().setCustomId('confirm').setLabel('Confirm').setStyle(ButtonStyle.Success),
    );
    return JSON.stringify([embed.toJSON(), [row.toJSON()]]);
}

function modern(): string {
    const container = new ContainerBuilder().setAccentColor(0x00a0ff).addTextDisplayComponents(
        new TextDisplayBuilder().setContent('TRIPOL'),
    );
    return JSON.stringify({ flags: 32768, components: [container.toJSON()], allowed_mentions: { parse: [] } });
}

type Payload = {
    op: number; t: string; s: number;
    d: { id: string; name: string; channel_id: string; user_id: string };
};
type Event = { sequence: number; guild_id: string; channel_id: string; user_id: string; data: Payload['d'] };
type Percentiles = { p50_ns: number; p95_ns: number; p99_ns: number };

function dispatch(count: number): [bigint, number, Percentiles] {
    const fixture = '{"op":0,"t":"GUILD_CREATE","s":42,"d":{"id":"123456789012345678","name":"TRIPOL","channel_id":"234567890123456789","user_id":"345678901234567890"}}';
    const events = new EventEmitter();
    let sum = 0;
    events.on('GUILD_CREATE', (event: Event) => {
        if (event.guild_id === '123456789012345678' && event.channel_id === '234567890123456789' &&
            event.user_id === '345678901234567890') sum += event.sequence;
    });
    const samples = new Array<number>(count);
    const started = process.hrtime.bigint();
    for (let i = 0; i < count; i++) {
        const before = process.hrtime.bigint();
        const event: Payload = JSON.parse(fixture);
        if (event.op === 0) events.emit(event.t, {
            sequence: event.s, guild_id: event.d.id, channel_id: event.d.channel_id,
            user_id: event.d.user_id, data: event.d,
        });
        samples[i] = Number(process.hrtime.bigint() - before);
    }
    const elapsed = process.hrtime.bigint() - started;
    samples.sort((a, b) => a - b);
    const percentile = (percent: number) => samples[Math.ceil(count * percent / 100) - 1];
    return [elapsed, sum, { p50_ns: percentile(50), p95_ns: percentile(95), p99_ns: percentile(99) }];
}

(async () => {
    const input = readline.createInterface({ input: process.stdin })[Symbol.asyncIterator]();
    console.log('READY');
    const count = Number((await input.next()).value);
    const mode = Number((await input.next()).value);
    if (mode === 2) {
        const [elapsed, sum, latencies] = dispatch(count);
        console.log(String(elapsed) + ' ' + sum);
        console.log(JSON.stringify(latencies));
        await input.next();
        return;
    }
    let sum = 0;
    const work = mode === 0 ? classic : modern;
    const start = process.hrtime.bigint();
    for (let i = 0; i < count; i++) sum += work().length;
    console.log(String(process.hrtime.bigint() - start) + ' ' + sum);
    console.log(work());
    await input.next();
})().catch(error => { console.error(error); process.exitCode = 1; });
