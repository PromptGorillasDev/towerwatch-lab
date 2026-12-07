# Telemetry frame format

Every sensor on a tower sends short binary frames. Our logger writes them as hex text,
one frame per line, for example:

```
A5 01 02 2E E0 CD
```

Spaces are optional and hex may be upper or lower case (`a50102...` is the same frame).

## Layout

| byte | name | meaning |
|---|---|---|
| 0 | start | always `0xA5` |
| 1 | type | which sensor, see below |
| 2 | length | number of payload bytes, N |
| 3 … 3+N-1 | payload | depends on the type |
| 3+N | checksum | XOR of bytes 1 up to and including the last payload byte |

A frame with more or fewer bytes than `3 + N + 1` has a length mismatch.

## Types

| type | sensor | payload | decoded dict |
|---|---|---|---|
| `0x01` | battery | 2 bytes, unsigned, big-endian, millivolts | `{"type": "battery", "millivolts": 12000, "percent": 56}` |
| `0x02` | temperature | 2 bytes, **signed**, big-endian, tenths of a degree | `{"type": "temperature", "celsius": -3.5}` |
| `0x03` | tilt | 2 bytes: flags, angle | `{"type": "tilt", "alarm": True, "degrees": 12}` |
| `0x04` | door | 1 byte: 0 closed, 1 open | `{"type": "door", "open": False}` |

### Battery percent

The battery is a 12 V lead battery. 11 000 mV is empty (0 %) and 12 800 mV is full (100 %).
Percent is linear in between, rounded to the nearest whole number with Python's `round()`,
and clamped to 0–100.

### Tilt

Flags byte: bit 0 is the alarm bit. The other bits are reserved and must be ignored.
Angle byte: whole degrees, unsigned.

### Door

Any value other than 0 or 1 is an error: `bad door value 2`.

## Errors

`decode_frame` raises `FrameError` with one of these messages, checked in this order:

1. `bad start byte` – byte 0 is not `0xA5`, or the text is not valid hex
2. `length mismatch` – the frame is not exactly `3 + N + 1` bytes long
3. `bad checksum` – the last byte does not match
4. `unknown type 0x05` – the type is not one of the four above (hex, two digits, lower case)
5. type-specific errors such as `bad door value 2`

A frame of fewer than 4 bytes is a `length mismatch` (when the start byte is right).
