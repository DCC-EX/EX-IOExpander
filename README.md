# EX-IOExpander

EX-IOExpander is an I/O expander for EX-CommandStation utilising one or more additional microcontrollers as both analogue and digital I/O devices.

While there are many hardware I/O expander devices on the market, current supply issues are making these difficult to acquire and have driven some prices up significantly, so there is benefit to be had in utilising less expensive microcontrollers for this purpose, especially those less capable devices that have been set aside as they no longer meet new software requirements.

The initial release will have support for Arduino AVR platforms (Uno, Nano, and Mega), allowing all digital GPIO ports to be used as digital inputs (with/without pullups) or outputs. Analogue ports will be able to be used for for anlogue inputs or digital inputs/outputs.

Refer to the [DCC-EX website](https://dcc-ex.com) for the full documentation.

## Optional TCP server mode

The expander can be built as a network-attached server by defining `ENABLE_WIFI` or
`ENABLE_ETHERNET` in `myConfig.h` and selecting a supported Arduino network stack.
TCP listens on `IP_PORT` (2560 by default). When TCP is enabled and a transport is
available, the firmware uses TCP instead of I2C; it does not run both transports at
the same time.

Frames use a two-byte header followed by the payload: `[command][payload length][payload]`.
Responses use the same shape, with the response command in the first byte. The server
accepts one client at a time. A new client replaces the old connection; a disconnect,
partial frame timeout (250 ms), oversized payload (more than 32 bytes), or failed write
drops the client. The listening server remains active and accepts a later reconnect.
Malformed commands receive the normal protocol error/status response where defined;
transport errors are handled by closing only the client connection.

The TCP implementation is intentionally server-side. CommandStation client changes
must be made and reviewed in the CommandStation-EX repository separately.
