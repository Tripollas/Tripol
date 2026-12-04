"""Sources for the interleaved byte, array and arithmetic benchmark."""

TRI = '''import tripol.time
n=input_int()
source=input()
length=len(source)
values=ints(1024)
checksum=0
start=time.now_ns()
for i in range(n) {
    slot=i%1024
    value=values[slot]
    key=byte_at(source,(i+value)%length)
    value=(value*17+key)%65521
    values[slot]=value
    checksum+=value
}
elapsed=time.elapsed_ns(start)
show checksum
show "TRIPOL_NS:",elapsed
'''

C = r'''#include <stdint.h>
#include <inttypes.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>

static int64_t ns(void) {
    struct timespec t;
    if (clock_gettime(CLOCK_MONOTONIC, &t)) abort();
    return (int64_t)t.tv_sec * 1000000000 + t.tv_nsec;
}

int main(void) {
    int n;
    char source[128];
    if (scanf("%d%127s", &n, source) != 2 || n < 0 || n > 500000) return 1;
    size_t length = strlen(source);
    int64_t values[1024] = {0};
    int64_t checksum = 0;
    int64_t start = ns();
    for (int i = 0; i < n; ++i) {
        int slot = i % 1024;
        int64_t value = values[slot];
        unsigned char key = source[(i + value) % length];
        value = (value * 17 + key) % 65521;
        values[slot] = value;
        checksum += value;
    }
    int64_t elapsed = ns() - start;
    printf("%" PRId64 "\nTRIPOL_NS: %" PRId64 "\n", checksum, elapsed);
}
'''

RUST = r'''use std::io::{self, BufRead};
use std::time::Instant;

fn main() {
    let mut lines = io::stdin().lock().lines();
    let n: usize = lines.next().unwrap().unwrap().parse().unwrap();
    assert!(n <= 500_000);
    let source = lines.next().unwrap().unwrap().into_bytes();
    let mut values = [0; 1024];
    let mut checksum = 0i64;
    let start = Instant::now();
    for i in 0..n {
        let slot = i % 1024;
        let value = values[slot];
        let key = source[(i + value) % source.len()] as usize;
        let next = (value * 17 + key) % 65521;
        values[slot] = next;
        checksum += next as i64;
    }
    let elapsed = start.elapsed().as_nanos();
    println!("{}\nTRIPOL_NS: {}", checksum, elapsed);
}
'''

GO = r'''package main

import ("fmt"; "time")

func main() {
    var n int
    var source string
    if _, err := fmt.Scan(&n, &source); err != nil || n < 0 || n > 500000 { panic("input") }
    var values [1024]int
    var checksum int64
    start := time.Now()
    for i := 0; i < n; i++ {
        slot := i % 1024
        value := values[slot]
        key := int(source[(i + value) % len(source)])
        value = (value * 17 + key) % 65521
        values[slot] = value
        checksum += int64(value)
    }
    elapsed := time.Since(start).Nanoseconds()
    fmt.Printf("%d\nTRIPOL_NS: %d\n", checksum, elapsed)
}
'''

PYTHON = '''import time

n = int(input())
assert 0 <= n <= 500_000
source = input().encode("ascii")
values = [0] * 1024
checksum = 0
start = time.perf_counter_ns()
for i in range(n):
    slot = i % 1024
    value = values[slot]
    key = source[(i + value) % len(source)]
    value = (value * 17 + key) % 65521
    values[slot] = value
    checksum += value
elapsed = time.perf_counter_ns() - start
print(checksum)
print("TRIPOL_NS:", elapsed)
'''

JS = r'''const [line, source] = require("node:fs").readFileSync(0, "utf8").trim().split("\n");
const n = Number(line);
if (!Number.isInteger(n) || n < 0 || n > 500000) throw Error("input");
const values = new Float64Array(1024);
let checksum = 0;
const start = process.hrtime.bigint();
for (let i = 0; i < n; i++) {
    const slot = i % 1024;
    let value = values[slot];
    const key = source.charCodeAt((i + value) % source.length);
    value = (value * 17 + key) % 65521;
    values[slot] = value;
    checksum += value;
}
const elapsed = process.hrtime.bigint() - start;
console.log(checksum);
console.log("TRIPOL_NS:", elapsed.toString());
'''

TS = '''declare const require: (name: string) => {readFileSync: (fd: number, encoding: string) => string};
declare const process: {hrtime: {bigint: () => bigint}};
''' + JS.replace("let checksum = 0;", "let checksum: number = 0;")

INPUT = "alpha:beta_gamma=delta-123456"
OPERATIONS = 500_000


def checksum():
    source = INPUT.encode("ascii")
    values = [0] * 1024
    total = 0
    for index in range(OPERATIONS):
        slot = index % 1024
        value = values[slot]
        value = (value * 17 + source[(index + value) % len(source)]) % 65521
        values[slot] = value
        total += value
    return str(total)
