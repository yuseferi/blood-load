# blood-load

Load-test an HTTP server from the command line: how many requests a second it answers, and how quickly. Like `wrk` or `oha`, written in [Blood](https://github.com/anomalyco/blood).

```console
$ blood-load -c 50 -d 2 http://127.0.0.1:18099/
http://127.0.0.1:18099/
50 connections, 3 workers, 2.00 s

  Requests   231230  (115599/s)
  Body data  451.6 KiB
  Connects   50

  Latency (ms)
    mean     0.410
    min      0.097
    50%      0.393
    90%      0.498
    99%      1.393
    99.9%    3.178
    max      6.298

  Status 200  231230
  36 requests had no answer yet when time ran out; they are not counted above
```

Only test servers you own or have permission to test.

## Build

Needs Blood 0.0.22.

```sh
git clone https://github.com/yuseferi/blood-load && cd blood-load
blood pkg fetch
blood build -o blood-load
```

## Use

| Option | Meaning |
|---|---|
| `-c N` | Connections to keep busy (default 50) |
| `-d SECONDS` | How long to run (default 10) |
| `-n N` | Send N requests instead of running for a duration |
| `-r N` | Send N requests a second in total, instead of as fast as answers arrive |
| `-w N` | Worker threads |
| `-X`, `-H`, `-b` | Method, header (repeatable) and body |
| `-t SECONDS` | Give up on a request after this long (default 10) |
| `--json` | Print the results as JSON |

It exits 1 if any request failed or got a 4xx or 5xx answer, or if none was answered, and 2 if the test could not run. That makes it usable as a CI check.

With `-r`, latency counts from when a request was *due*, not from when it was sent. If the server falls behind, the queue it causes shows up in the numbers instead of being hidden.

## How it compares

Measured on one Mac against a 4-process Node.js server on the same machine, with 50 connections for 4 seconds:

| Tool | Requests a second |
|---|---|
| `wrk` 4.2.0 | about 150,000 |
| `oha` 1.17.0 | about 122,000 |
| `blood-load` | about 114,000 |

So `blood-load` is the slowest of the three, and against a very fast server it may be what you are measuring. At a fixed rate it agrees with `oha --latency-correction`: at 5,000 requests a second to a server that takes 20 ms, the median was 20.1 ms against 20.6 ms. With a server that could not keep up, it was 1,099 ms against 1,085 ms.

## Limits

- HTTP/1.1 only, and HTTPS needs TLS 1.3.
- Blood's TLS and cryptography are unaudited. Do not send real passwords or keys through it.
- Redirects are not followed; they are counted as answers.
- Tested on macOS (Apple silicon) only so far.

## Tests

```sh
blood test
python3 e2e.py ./blood-load
```

The second one compares the reported counts with a server's own.

Written with AI assistance. MIT licensed.
